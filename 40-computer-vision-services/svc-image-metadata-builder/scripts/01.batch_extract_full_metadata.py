# ------------------------------------------------------------------------------
# Script Name: pixlex_metadata_extractor.py
#
# Description:
# This script recursively scans the governed batch input directory for image files, extracts
# comprehensive metadata using ExifTool, and transforms it into a custom structured
# JSON format. It includes editable metadata tags, GPS coordinates, and raw file
# header data (via hex dump). The output is saved in the governed per-image JSON directory,
# with one JSON file per image. Metadata keys are standardised in snake_case, and
# GPS fields are stored separately. This is an upstream component of the PixLex
# metadata processing pipeline, designed for preparing and auditing image datasets
# for use in licensing, AI training, post-processing and archival.
#
# Version: 1.0
# Processor Signature: PixLex Metadata Extractor
# Author: Jonathan Bowker
#
# © Copyright Advanced Analytica Ltd, January 2025. All rights reserved.
# ------------------------------------------------------------------------------

#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.runtime import BATCHES_DIR, OUTPUT_JSON_DIR, path_str

LOCAL_EXIFTOOL_PATH = REPO_ROOT / "tools" / "Image-ExifTool-13.53" / "exiftool"

# ----------------------------------------------------------------------------
# 1. DEFINITIONS for editable metadata fields
# ----------------------------------------------------------------------------
EDITABLE_FIELDS = {
    "make", "model", "artist", "software", "planar_configuration", "image_description",
    "modify_date", "date_time_original", "create_date", "caption_abstract", "by_line",
    "metadata_date", "creator_tool", "raw_file_name", "white_balance", "color_temperature",
    "tint", "exposure", "shadows", "brightness", "luminance_smoothing", "color_noise_reduction",
    "chromatic_aberration_r", "chromatic_aberration_b", "vignette_amount", "shadow_tint", "red_hue",
    "red_saturation", "green_hue", "green_saturation", "blue_hue", "blue_saturation", "fill_light",
    "vibrance", "highlight_recovery", "clarity", "defringe", "hue_adjustment_red", "hue_adjustment_orange",
    "hue_adjustment_yellow", "hue_adjustment_green", "hue_adjustment_aqua", "hue_adjustment_blue",
    "hue_adjustment_purple", "hue_adjustment_magenta", "saturation_adjustment_red", "saturation_adjustment_orange",
    "saturation_adjustment_yellow", "saturation_adjustment_green", "saturation_adjustment_aqua",
    "saturation_adjustment_blue", "saturation_adjustment_purple", "saturation_adjustment_magenta",
    "luminance_adjustment_red", "luminance_adjustment_orange", "luminance_adjustment_yellow",
    "luminance_adjustment_green", "luminance_adjustment_aqua", "luminance_adjustment_blue",
    "luminance_adjustment_purple", "luminance_adjustment_magenta", "split_toning_shadow_hue",
    "split_toning_shadow_saturation", "split_toning_highlight_hue", "split_toning_highlight_saturation",
    "split_toning_balance", "parametric_shadows", "parametric_darks", "parametric_lights",
    "parametric_highlights", "sharpen_radius", "sharpen_detail", "sharpen_edge_masking",
    "convert_to_grayscale", "tone_curve_name", "camera_profile_digest", "has_crop", "already_applied",
    "legacy_iptc_digest", "date_created", "preserved_file_name", "derived_from_instance_id",
    "title", "creator"
}

# ----------------------------------------------------------------------------
# 2. HELPER FUNCTION: Convert a tag name to "snake_case"
# ----------------------------------------------------------------------------
def format_key_as_snake_case(tag):
    txt = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", tag)
    return txt.lower()


def resolve_exiftool_binary() -> str | None:
    if LOCAL_EXIFTOOL_PATH.exists():
        return str(LOCAL_EXIFTOOL_PATH)
    return shutil.which("exiftool")


def _normalize_exif_value(value):
    if isinstance(value, bytes):
        for encoding in ("utf-16-le", "utf-8", "latin1"):
            try:
                decoded = value.decode(encoding, errors="ignore").replace("\x00", "").strip()
                if decoded:
                    return decoded
            except Exception:
                continue
        return ""
    return value


def _extract_pillow_metadata(image_path):
    from PIL import ExifTags, Image

    tag_lookup = {value: key for key, value in ExifTags.TAGS.items()}
    file_stats = os.stat(image_path)
    image = Image.open(image_path)
    exif = image.getexif()

    metadata = {
        "source_file": image_path,
        "directory": os.path.dirname(image_path),
        "file_name": os.path.basename(image_path),
        "file_size": file_stats.st_size,
        "file_modify_date": datetime.fromtimestamp(file_stats.st_mtime, timezone.utc).isoformat(),
        "create_date": datetime.fromtimestamp(file_stats.st_ctime, timezone.utc).isoformat(),
        "image_width": image.width,
        "image_height": image.height,
        "exif_image_width": image.width,
        "exif_image_height": image.height,
        "mime_type": Image.MIME.get(image.format, "image/jpeg"),
    }

    for exif_name in (
        "ImageDescription",
        "Make",
        "Model",
        "Artist",
        "Copyright",
        "DateTime",
        "DateTimeOriginal",
        "XPTitle",
        "XPKeywords",
        "XPAuthor",
    ):
        tag_id = tag_lookup.get(exif_name)
        if tag_id is None or tag_id not in exif:
            continue
        value = _normalize_exif_value(exif.get(tag_id))
        if value in ("", None):
            continue
        metadata[format_key_as_snake_case(exif_name)] = value

    image.close()
    return metadata

# ----------------------------------------------------------------------------
# 3. MAIN FUNCTION: Extract metadata using ExifTool
# ----------------------------------------------------------------------------
def extract_exiftool_metadata(image_path):
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")
    exiftool_binary = resolve_exiftool_binary()
    if exiftool_binary is None:
        print("⚠️ exiftool not found; falling back to Pillow/file metadata extraction.")
        return _extract_pillow_metadata(image_path)
    cmd = [exiftool_binary, "-all", "-j", image_path]
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        data_list = json.loads(result.stdout)
        return {
            format_key_as_snake_case(k): v if k.lower() not in ["file_name", "artist", "image_description", "caption-abstract", "keywords", "subject"] else (
                str(v).upper() if k.lower() == "file_name" else (
                    str(v).title() if k.lower() == "artist" else (
                        str(v).lower() if k.lower() in ["image_description", "caption-abstract", "keywords", "subject"] else v
                    )
                )
            )
            for k, v in data_list[0].items()
        } if data_list else {}
    except subprocess.CalledProcessError as e:
        print("Error using exiftool:", e.stderr)
        return {}

# ----------------------------------------------------------------------------
# 4. EXTRACT RAW HEADER (HEXDUMP)
# ----------------------------------------------------------------------------
def extract_raw_header_hexdump(image_path):
    exiftool_binary = resolve_exiftool_binary()
    if exiftool_binary is None:
        with open(image_path, "rb") as handle:
            return handle.read(96).hex(" ")
    cmd = [exiftool_binary, "-v3", "-G", image_path]
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        output = result.stdout.decode("latin1", errors="ignore")
    except subprocess.CalledProcessError as e:
        print("Error retrieving raw header:", e.stderr)
        return ""
    lines = output.splitlines()
    hex_lines = [line.strip() for line in lines if re.search(r"[0-9A-Fa-f]{2}\s+[0-9A-Fa-f]{2}", line)]
    return " ".join(hex_lines[:30])

# ----------------------------------------------------------------------------
# 5. TRANSFORM METADATA INTO CUSTOM STRUCTURE WITH GPS DATA
# ----------------------------------------------------------------------------
def transform_metadata_to_custom_structure(exif_dict, raw_header_data):
    main_dict = {}
    gps_data = {}
    for tag, value in exif_dict.items():
        if tag == "source_file":
            continue
        simple_tag = tag.lower()
        editable = simple_tag in EDITABLE_FIELDS
        key_formatted = format_key_as_snake_case(simple_tag)
        if simple_tag.startswith("gps_"):
            gps_data[key_formatted] = value  # Store GPS data separately
        else:
            main_dict[simple_tag] = {"editable": editable, "key_formatted": key_formatted, "value": value}
    metadata_timestamp = datetime.now(timezone.utc).isoformat()
    metadata_version = "PixLex 1.0"
    return {
        "1": main_dict,
        "7": {"raw_header": {"editable": False, "key_formatted": "raw_header", "value": raw_header_data}},
        "gps": gps_data if gps_data else "No GPS data available",
        "metadata_processing": {
            "version": metadata_version,
            "timestamp": metadata_timestamp
        }
    }

# ----------------------------------------------------------------------------
# 6. RECURSIVELY FIND ALL IMAGES IN THE BATCHES DIRECTORY
# ----------------------------------------------------------------------------
def find_images(directory, valid_extensions=(".jpg", ".jpeg", ".png", ".tiff", ".bmp", ".gif")):
    image_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.lower().endswith(valid_extensions):
                image_files.append(os.path.join(root, file))
    return image_files

# ----------------------------------------------------------------------------
# 7. MAIN SCRIPT: Extract, transform, and save metadata
# ----------------------------------------------------------------------------
def _normalize_batch_name(batch):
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

def main(image_dir=path_str(BATCHES_DIR), output_dir=path_str(OUTPUT_JSON_DIR), batch=None):
    os.makedirs(output_dir, exist_ok=True)

    batch_normalized = _normalize_batch_name(batch)
    if batch_normalized and os.path.isdir(batch_normalized):
        search_dir = batch_normalized
    elif batch_normalized:
        search_dir = os.path.join(image_dir, batch_normalized)
    else:
        search_dir = image_dir

    image_files = find_images(search_dir)

    if not image_files:
        print(f"❌ No images found in input directory: {search_dir}")
        return

    for image_path in image_files:
        try:
            exif_data = extract_exiftool_metadata(image_path)
            raw_header_data = extract_raw_header_hexdump(image_path)
            custom_structure = transform_metadata_to_custom_structure(exif_data, raw_header_data)
            
            output_filename = os.path.join(output_dir, os.path.splitext(os.path.basename(image_path))[0] + "_metadata.json")
            with open(output_filename, "w", encoding="utf-8") as json_file:
                json.dump(custom_structure, json_file, indent=4, ensure_ascii=False)

            print(f"✅ Metadata saved to: {output_filename}")
        except Exception as e:
            print(f"❌ Failed to process {image_path}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract full ExifTool metadata for images and write PixLex JSON outputs.")
    parser.add_argument(
        "--input-dir",
        default=path_str(BATCHES_DIR),
        help=f"Directory to scan for images (default: {path_str(BATCHES_DIR)}).",
    )
    parser.add_argument(
        "--output-dir",
        default=path_str(OUTPUT_JSON_DIR),
        help=f"Directory to write per-image JSON (default: {path_str(OUTPUT_JSON_DIR)}).",
    )
    parser.add_argument(
        "--batch",
        default=None,
        help=f"Limit processing to a single batch (e.g. 102, batch_102, or a path like {path_str(BATCHES_DIR)}/batch_102).",
    )
    args = parser.parse_args()
    main(image_dir=args.input_dir, output_dir=args.output_dir, batch=args.batch)
