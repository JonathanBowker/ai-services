#!/usr/bin/env python3
"""Download image URLs into a governed PixLex batch directory.

Inputs:
- URLs from a text file, stdin, or CLI arguments

Outputs:
- downloaded images and downloader logs under `data/inputs/batches/<batch>/`

Side effects:
- creates batch directories as needed
- may write network-fetched image files and download logs

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import os
import re
import shutil
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.runtime import BATCHES_DIR, path_str


DEFAULT_ALLOWED_EXTS = ("jpg", "jpeg", "png", "gif", "webp", "tif", "tiff", "bmp")


def _normalize_batch_name(batch: str | None) -> str | None:
    if batch is None:
        return None
    batch = str(batch).strip()
    if not batch:
        return None
    if os.path.isdir(batch):
        return batch
    if batch.isdigit():
        return f"batch_{int(batch):03d}"
    if batch.lower().startswith("batch_"):
        return batch
    return batch


def _iter_urls_from_text(text: str):
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        yield line


def _safe_filename(name: str) -> str:
    name = name.strip().replace(os.sep, "_")
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
    name = re.sub(r"_+", "_", name).strip("._")
    return name or "download"


def _url_to_basename(url: str) -> str | None:
    try:
        parsed = urllib.parse.urlparse(url)
    except Exception:
        return None
    if parsed.scheme not in ("http", "https"):
        return None
    base = os.path.basename(parsed.path)
    if not base:
        return None
    return urllib.parse.unquote(base)


def _ext_from_name(name: str) -> str:
    return os.path.splitext(name)[1].lstrip(".").lower()


def _pick_output_path(dest_dir: str, basename: str) -> str:
    base = _safe_filename(basename)
    candidate = os.path.join(dest_dir, base)
    if not os.path.exists(candidate):
        return candidate
    stem, ext = os.path.splitext(base)
    for i in range(2, 10_000):
        candidate = os.path.join(dest_dir, f"{stem}_{i}{ext}")
        if not os.path.exists(candidate):
            return candidate
    raise RuntimeError(f"Too many filename collisions for {basename!r}")


def _free_mb(path: str) -> int:
    try:
        usage = shutil.disk_usage(path)
        return int(usage.free / (1024 * 1024))
    except Exception:
        return 0


def _download_one(
    url: str,
    dest_dir: str,
    out_path: str,
    allowed_exts: set[str],
    timeout_s: int,
    min_free_mb: int,
) -> tuple[str, str, str]:
    basename = _url_to_basename(url)
    if not basename:
        return ("skipped", url, "invalid_url")
    ext = _ext_from_name(basename)
    if ext not in allowed_exts:
        return ("skipped", url, f"unsupported_ext:{ext or 'none'}")

    if os.path.exists(out_path):
        return ("skipped", url, "already_exists")

    if min_free_mb and _free_mb(dest_dir) < min_free_mb:
        return ("skipped", url, f"low_disk_free_mb<{min_free_mb}")

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "pixlex-downloader/1.0 (+https://localhost)",
            "Accept": "image/*,*/*;q=0.5",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            content_type = (resp.headers.get("Content-Type") or "").lower()
            if content_type and not content_type.startswith("image/"):
                return ("skipped", url, f"non_image_content_type:{content_type}")

            os.makedirs(dest_dir, exist_ok=True)
            with tempfile.NamedTemporaryFile(delete=False, dir=dest_dir, prefix=".tmp_", suffix=".partial") as tmp:
                tmp_path = tmp.name
                while True:
                    chunk = resp.read(1024 * 256)
                    if not chunk:
                        break
                    tmp.write(chunk)

        if os.path.getsize(tmp_path) == 0:
            os.unlink(tmp_path)
            return ("failed", url, "empty_download")

        os.replace(tmp_path, out_path)
        return ("ok", url, os.path.basename(out_path))
    except Exception as e:
        try:
            if "tmp_path" in locals() and os.path.exists(tmp_path):
                os.unlink(tmp_path)
        except Exception:
            pass
        return ("failed", url, f"{type(e).__name__}:{e}")


def main():
    parser = argparse.ArgumentParser(description="Download a list of image URLs into a PixLex batch folder.")
    parser.add_argument("--batch", default=None, help="Batch number/name/path (e.g. 102, batch_102, or batches/batch_102).")
    parser.add_argument(
        "--batches-dir",
        default=path_str(BATCHES_DIR),
        help=f"Root batches directory (default: {path_str(BATCHES_DIR)}).",
    )
    parser.add_argument("--dest-dir", default=None, help="Explicit destination directory (overrides --batch).")
    parser.add_argument("--urls-file", default=None, help="Read URLs from a file (one per line). Use '-' for stdin.")
    parser.add_argument("--timeout", type=int, default=30, help="Per-request timeout seconds (default: 30).")
    parser.add_argument("--workers", type=int, default=8, help="Concurrent download workers (default: 8).")
    parser.add_argument(
        "--min-free-mb",
        type=int,
        default=1024,
        help="Stop downloading when free disk space falls below this threshold (default: 1024). Use 0 to disable.",
    )
    parser.add_argument(
        "--allow-ext",
        default=",".join(DEFAULT_ALLOWED_EXTS),
        help=f"Comma-separated allowed extensions (default: {','.join(DEFAULT_ALLOWED_EXTS)}).",
    )
    parser.add_argument("urls", nargs="*", help="URLs to download (optional if --urls-file is used).")
    args = parser.parse_args()

    allowed_exts = {e.strip().lower().lstrip(".") for e in args.allow_ext.split(",") if e.strip()}
    if not allowed_exts:
        print("❌ No allowed extensions configured.", file=sys.stderr)
        return 2

    if args.dest_dir:
        dest_dir = args.dest_dir
    else:
        batch_norm = _normalize_batch_name(args.batch)
        if not batch_norm:
            print("❌ Provide --batch or --dest-dir.", file=sys.stderr)
            return 2
        dest_dir = batch_norm if os.path.isdir(batch_norm) else os.path.join(args.batches_dir, batch_norm)

    urls: list[str] = []
    if args.urls_file:
        if args.urls_file == "-":
            urls.extend(list(_iter_urls_from_text(sys.stdin.read())))
        else:
            with open(args.urls_file, "r", encoding="utf-8") as f:
                urls.extend(list(_iter_urls_from_text(f.read())))
    urls.extend(args.urls)

    urls = [u for u in urls if u]
    deduped_urls: list[str] = []
    seen = set()
    for u in urls:
        if u in seen:
            continue
        seen.add(u)
        deduped_urls.append(u)
    urls = deduped_urls
    if not urls:
        print("❌ No URLs provided.", file=sys.stderr)
        return 2

    os.makedirs(dest_dir, exist_ok=True)

    # Pre-assign output paths to avoid races and to handle duplicate basenames deterministically.
    assigned_paths: dict[str, str] = {}
    used_paths: set[str] = set()
    jobs: list[tuple[str, str]] = []
    for url in urls:
        basename = _url_to_basename(url) or "download"
        ext = _ext_from_name(basename)
        if ext not in allowed_exts:
            jobs.append((url, os.path.join(dest_dir, _safe_filename(basename))))
            continue

        base = _safe_filename(basename)
        stem, dot_ext = os.path.splitext(base)
        parsed = urllib.parse.urlparse(url)
        url_key = urllib.parse.urlunparse((parsed.scheme, parsed.netloc, parsed.path, "", parsed.query, ""))
        url_suffix = f"__{hashlib.sha1(url_key.encode('utf-8', errors='ignore')).hexdigest()[:8]}"
        preferred = os.path.join(dest_dir, base)

        if base in assigned_paths:
            candidate = os.path.join(dest_dir, f"{stem}{url_suffix}{dot_ext}")
        else:
            candidate = preferred

        if candidate in used_paths or os.path.exists(candidate):
            candidate = _pick_output_path(dest_dir, os.path.basename(candidate))

        assigned_paths[base] = candidate
        used_paths.add(candidate)
        jobs.append((url, candidate))

    ok = 0
    skipped = 0
    failed = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
        futures = [
            executor.submit(_download_one, url, dest_dir, out_path, allowed_exts, args.timeout, args.min_free_mb)
            for (url, out_path) in jobs
        ]
        for fut in concurrent.futures.as_completed(futures):
            status, url, info = fut.result()
            if status == "ok":
                ok += 1
                print(f"✅ {info} <= {url}")
            elif status == "skipped":
                skipped += 1
                print(f"⏭️  {info} <= {url}")
            else:
                failed += 1
                print(f"❌ {info} <= {url}", file=sys.stderr)

    print(f"\nSummary: ok={ok} skipped={skipped} failed={failed} dest={dest_dir}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
