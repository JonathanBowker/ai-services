"""Normalize per-image PixLex metadata into governed batch-level exports.

Inputs:
- per-image JSON metadata under `runs/outputs/image_json/` by default
- optional downloader logs under `data/inputs/batches/<batch>/`

Outputs:
- per-batch JSON and CSV exports under `runs/outputs/batch_exports/`

Side effects:
- creates batch output directories as needed
- optionally writes combined JSON and CSV exports

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

import os
import json
import csv
import re
import ast
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.runtime import BATCHES_DIR, OUTPUT_BATCHES_DIR, OUTPUT_JSON_DIR, path_str

PROCESSOR_SIGNATURE = "PixLex V.1.0.0"
URL_MAP_SOURCE = f"{path_str(BATCHES_DIR)}/<batch>/download*.log"

def format_key_as_snake_case(tag):
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", tag).lower()

def extract_shoot_number(file_name):
    match = re.search(r"MON(\d{4})", file_name)
    return match.group(1) if match else None

def extract_batch_number_from_path(path):
    match = re.search(r"batch[_\-]?(\d{3,4})", path.lower())
    return match.group(1) if match else None

def extract_keywords(values):
    keyword_fields = ["subject", "keywords", "xpkeywords", "caption-abstract"]
    extracted_keywords = []
    for field in keyword_fields:
        if field in values and isinstance(values[field], dict) and "value" in values[field]:
            keyword_value = values[field]["value"]
            if isinstance(keyword_value, str):
                try:
                    parsed_keywords = ast.literal_eval(keyword_value)
                    keyword_list = parsed_keywords if isinstance(parsed_keywords, list) else keyword_value.split(",")
                except (SyntaxError, ValueError):
                    keyword_list = keyword_value.split(",")
            elif isinstance(keyword_value, list):
                keyword_list = keyword_value
            else:
                continue
            filtered_keywords = [str(kw).strip() for kw in keyword_list if isinstance(kw, (str, int, float)) and len(str(kw).split()) <= 4]
            extracted_keywords.extend(filtered_keywords)
    return extracted_keywords

def determine_orientation(width, height):
    if width and height:
        return "Portrait" if height > width else "Landscape"
    return None

def extract_aperture(values):
    for key in ["aperture", "fnumber", "aperture_value"]:
        if key in values and isinstance(values[key], dict) and "value" in values[key]:
            return values[key]["value"]
    return None

def extract_focal_length(values):
    for key in ["focal_length", "focal_length35efl", "lens"]:
        if key in values and isinstance(values[key], dict) and "value" in values[key]:
            focal_value = str(values[key]["value"])
            match = re.search(r"(\d+(\.\d+)?)", focal_value)
            if match:
                return float(match.group(1))
    return None

def categorize_lens(focal_length):
    if focal_length is None:
        return None
    elif focal_length <= 23:
        return "Ultra-wide"
    elif 24 <= focal_length <= 34:
        return "Wide"
    elif 35 <= focal_length <= 69:
        return "Standard"
    elif 70 <= focal_length <= 124:
        return "Short Telephoto/Portrait"
    else:
        return "Telephoto"

def sentence_case(text):
    return text.capitalize() if isinstance(text, str) else text

def format_date_ddmmyyyy(date_string):
    try:
        dt = datetime.fromisoformat(date_string)
        return dt.strftime("%d/%m/%Y")
    except ValueError:
        pass
    exif_pattern = r"(\d{4}):(\d{2}):(\d{2})[ T](\d{2}):(\d{2}):(\d{2})"
    match = re.match(exif_pattern, date_string)
    if match:
        try:
            dt = datetime.strptime(":".join(match.groups()[:3]) + " " + ":".join(match.groups()[3:]), "%Y:%m:%d %H:%M:%S")
            return dt.strftime("%d/%m/%Y")
        except ValueError:
            pass
    return date_string

def _build_url_map_from_batch_download_logs(batch_folder: str) -> dict[str, str]:
    """
    Build a mapping of local filenames -> source URLs from the downloader logs.

    Keys are stored lowercased to be resilient to filename case differences
    (e.g. JPG vs jpg).
    """
    batch_dir = os.path.join(path_str(BATCHES_DIR), batch_folder)
    if not os.path.isdir(batch_dir):
        return {}

    log_files = sorted(
        [
            os.path.join(batch_dir, f)
            for f in os.listdir(batch_dir)
            if f.startswith("download") and f.endswith(".log")
        ]
    )
    if not log_files:
        return {}

    url_map: dict[str, str] = {}
    line_re = re.compile(r"^✅\s+(.+?)\s+<=\s+(https?://\S+)\s*$")

    for log_path in log_files:
        try:
            with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
                for raw in f:
                    line = raw.strip()
                    if not line.startswith("✅"):
                        continue
                    m = line_re.match(line)
                    if not m:
                        continue
                    filename = m.group(1).strip()
                    url = m.group(2).strip()
                    if not filename or not url:
                        continue
                    url_map[filename.lower()] = url
        except OSError:
            continue

    return url_map

def transform_metadata(json_data, source_json):
    processed_timestamp = datetime.now(timezone.utc).isoformat()
    batch_folder = None
    transformed_data = {
        "source_json": source_json,
        "shoot_number": None,
        "batch_number": None,
        "source_directory": None,
        "image_id": None,
        "title": None,
        "title_final": None,
        "image_description": None,
        "image_description_final": None,
        "keywords": [],
        "keywords_exif": [],
        "keywords_gpt": [],
        "keywords_final": [],
        "total_keywords": 0,
        "total_keywords_exif": 0,
        "total_keywords_gpt": 0,
        "total_keywords_final": 0,
        "gpt_title": None,
        "gpt_description": None,
        "gpt_model": None,
        "gpt_timestamp": None,
        "gpt_prompt_version": None,
        "gpt_lighting": None,
        "gpt_camera_distance": None,
        "gpt_lens_look": None,
        "gpt_composition": None,
        "gpt_primary_subject": None,
        "artist": "Walt Disney Company",
        "ip_protection": "© Disney",
        "file_size": None,
        "metadata_created": None,
        "image_created": None,
        "width": None,
        "height": None,
        "resolution": None,
        "aspect_ratio": None,
        "orientation": None,
        "aperture": None,
        "focal_length": None,
        "lens_category": None,
        "directory_hash": None,
        "source_url": None,
        "mime_type": None,
        "property_release": None,
        "model_release": None,
        "location": None,
        "city": None,
        "state": None,
        "region": None,
        "country": None,
        "timestamp": processed_timestamp,
        "processed_by": PROCESSOR_SIGNATURE
    }

    batch_folder = "batch_unknown"

    gpt_section = json_data.get("gpt") if isinstance(json_data, dict) else None
    if isinstance(gpt_section, dict):
        transformed_data["gpt_model"] = gpt_section.get("model")
        transformed_data["gpt_timestamp"] = gpt_section.get("timestamp")
        transformed_data["gpt_prompt_version"] = gpt_section.get("prompt_version")
        transformed_data["gpt_title"] = sentence_case(gpt_section.get("title"))
        transformed_data["gpt_description"] = sentence_case(gpt_section.get("description"))
        transformed_data["gpt_lighting"] = gpt_section.get("lighting")
        transformed_data["gpt_camera_distance"] = gpt_section.get("camera_distance")
        transformed_data["gpt_lens_look"] = gpt_section.get("lens_look")
        transformed_data["gpt_composition"] = gpt_section.get("composition")
        transformed_data["gpt_primary_subject"] = gpt_section.get("primary_subject")
        gpt_keywords = gpt_section.get("keywords")
        if isinstance(gpt_keywords, list):
            transformed_data["keywords_gpt"] = [str(x).strip() for x in gpt_keywords if str(x).strip()]

    for section, values in json_data.items():
        if section == "1" and isinstance(values, dict):
            transformed_data["keywords_exif"] = extract_keywords(values)
            transformed_data["aperture"] = extract_aperture(values)
            transformed_data["focal_length"] = extract_focal_length(values)
            transformed_data["lens_category"] = categorize_lens(transformed_data["focal_length"])

            for key, value in values.items():
                if isinstance(value, dict) and "value" in value:
                    formatted_key = format_key_as_snake_case(key)

                    if formatted_key == "directory":
                        transformed_data["source_directory"] = value["value"]
                        transformed_data["batch_number"] = extract_batch_number_from_path(value["value"])
                        batch_folder = os.path.basename(value["value"])

                    elif formatted_key == "file_name":
                        transformed_data["image_id"] = value["value"]
                        transformed_data["shoot_number"] = extract_shoot_number(value["value"])

                    elif formatted_key == "title":
                        transformed_data["title"] = sentence_case(value["value"])

                    elif formatted_key in ["description", "image_description", "object_name", "xptitle"]:
                        transformed_data["image_description"] = sentence_case(value["value"])

                    elif formatted_key == "artist":
                        transformed_data["artist"] = value["value"]

                    elif formatted_key == "file_size":
                        if isinstance(value["value"], str) and value["value"].isdigit():
                            transformed_data["file_size"] = int(value["value"])
                        else:
                            transformed_data["file_size"] = value["value"]

                    elif formatted_key == "file_modify_date":
                        transformed_data["metadata_created"] = format_date_ddmmyyyy(value["value"])

                    elif formatted_key == "create_date":
                        transformed_data["image_created"] = format_date_ddmmyyyy(value["value"])

                    elif formatted_key in ["exif_image_width", "image_width"]:
                        transformed_data["width"] = value["value"]

                    elif formatted_key in ["exif_image_height", "image_height"]:
                        transformed_data["height"] = value["value"]

                    elif formatted_key == "directory_hash":
                        transformed_data["directory_hash"] = value["value"]

                    elif formatted_key == "source_url":
                        transformed_data["source_url"] = value["value"]

                    elif formatted_key in ["mime_type", "property_release", "model_release", "location", "city", "state", "region", "country"]:
                        transformed_data[formatted_key] = value["value"]

    if transformed_data["width"] and transformed_data["height"]:
        transformed_data["resolution"] = transformed_data["width"] * transformed_data["height"]
        transformed_data["aspect_ratio"] = round(transformed_data["width"] / transformed_data["height"], 2)
        transformed_data["orientation"] = determine_orientation(transformed_data["width"], transformed_data["height"])

    # Merge keywords (EXIF + GPT) into the primary keywords field.
    merged_keywords = []
    seen = set()
    for kw in (transformed_data["keywords_exif"] or []) + (transformed_data["keywords_gpt"] or []):
        k = str(kw).strip()
        if not k:
            continue
        lk = k.lower()
        if lk in seen:
            continue
        seen.add(lk)
        merged_keywords.append(k)

    transformed_data["keywords"] = merged_keywords
    transformed_data["total_keywords_exif"] = len(transformed_data["keywords_exif"] or [])
    transformed_data["total_keywords_gpt"] = len(transformed_data["keywords_gpt"] or [])
    transformed_data["total_keywords"] = len(transformed_data["keywords"])

    transformed_data["title_final"] = transformed_data["gpt_title"] or transformed_data["title"]
    transformed_data["image_description_final"] = transformed_data["gpt_description"] or transformed_data["image_description"]
    transformed_data["keywords_final"] = (transformed_data["keywords_gpt"] or []) or (transformed_data["keywords_exif"] or [])
    transformed_data["total_keywords_final"] = len(transformed_data["keywords_final"] or [])
    return transformed_data, batch_folder

def _normalize_batch_name(batch):
    if batch is None:
        return None
    batch = str(batch).strip()
    if not batch:
        return None
    if batch.isdigit():
        return f"batch_{int(batch):03d}"
    if batch.lower().startswith("batch_"):
        return batch
    return batch

def main(json_dir="output/json/", output_batches_dir="output_batches/", batch=None, write_combined=True):
    os.makedirs(output_batches_dir, exist_ok=True)
    batch_filter = _normalize_batch_name(batch)

    all_data = []
    batch_data = {}
    url_maps: dict[str, dict[str, str]] = {}

    for root, _, files in os.walk(json_dir):
        for filename in files:
            if filename.endswith(".json"):
                json_path = os.path.join(root, filename)
                try:
                    with open(json_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        transformed, batch_folder = transform_metadata(data, filename)
                        if batch_filter and batch_folder != batch_filter:
                            continue

                        if batch_folder:
                            url_map = url_maps.get(batch_folder)
                            if url_map is None:
                                url_map = _build_url_map_from_batch_download_logs(batch_folder)
                                url_maps[batch_folder] = url_map

                            if not transformed.get("source_url") and url_map:
                                candidates: list[str] = []
                                if transformed.get("image_id"):
                                    candidates.append(str(transformed["image_id"]))

                                src = transformed.get("source_json")
                                if isinstance(src, str) and src:
                                    stem = src
                                    if stem.endswith("_metadata.json"):
                                        stem = stem[: -len("_metadata.json")]
                                    elif stem.endswith(".json"):
                                        stem = stem[: -len(".json")]
                                    for ext in [".jpg", ".jpeg", ".png", ".tif", ".tiff", ".gif", ".webp", ".bmp"]:
                                        candidates.append(stem + ext)

                                for c in candidates:
                                    url = url_map.get(c.lower())
                                    if url:
                                        transformed["source_url"] = url
                                        break

                        batch_data.setdefault(batch_folder, []).append(transformed)
                        all_data.append(transformed)
                except Exception as e:
                    print(f"❌ Error processing {filename}: {e}")

    for batch_folder, records in batch_data.items():
        json_path = os.path.join(output_batches_dir, f"{batch_folder}_metadata.json")
        with open(json_path, "w", encoding="utf-8") as f_json:
            json.dump(records, f_json, indent=4, ensure_ascii=False)

        if records:
            csv_path = os.path.join(output_batches_dir, f"{batch_folder}_metadata.csv")
            fieldnames = list(records[0].keys())
            fieldnames.insert(0, fieldnames.pop(fieldnames.index("image_id")))
            fieldnames.append(fieldnames.pop(fieldnames.index("processed_by")))
            with open(csv_path, "w", newline="", encoding="utf-8") as f_csv:
                writer = csv.DictWriter(f_csv, fieldnames=fieldnames)
                writer.writeheader()
                for record in records:
                    if isinstance(record.get("keywords"), list):
                        record["keywords"] = ", ".join(record["keywords"])
                    if isinstance(record.get("keywords_exif"), list):
                        record["keywords_exif"] = ", ".join(record["keywords_exif"])
                    if isinstance(record.get("keywords_gpt"), list):
                        record["keywords_gpt"] = ", ".join(record["keywords_gpt"])
                    if isinstance(record.get("keywords_final"), list):
                        record["keywords_final"] = ", ".join(record["keywords_final"])
                    writer.writerow(record)

    if write_combined:
        combined_json_path = os.path.join(output_batches_dir, "combined_metadata.json")
        with open(combined_json_path, "w", encoding="utf-8") as f_json:
            json.dump(all_data, f_json, indent=4, ensure_ascii=False)

        if all_data:
            combined_csv_path = os.path.join(output_batches_dir, "combined_metadata.csv")
            fieldnames = list(all_data[0].keys())
            fieldnames.insert(0, fieldnames.pop(fieldnames.index("image_id")))
            fieldnames.append(fieldnames.pop(fieldnames.index("processed_by")))
            with open(combined_csv_path, "w", newline="", encoding="utf-8") as f_csv:
                writer = csv.DictWriter(f_csv, fieldnames=fieldnames)
                writer.writeheader()
                for record in all_data:
                    if isinstance(record.get("keywords"), list):
                        record["keywords"] = ", ".join(record["keywords"])
                    if isinstance(record.get("keywords_exif"), list):
                        record["keywords_exif"] = ", ".join(record["keywords_exif"])
                    if isinstance(record.get("keywords_gpt"), list):
                        record["keywords_gpt"] = ", ".join(record["keywords_gpt"])
                    if isinstance(record.get("keywords_final"), list):
                        record["keywords_final"] = ", ".join(record["keywords_final"])
                    writer.writerow(record)

    print(f"✅ Processed {len(all_data)} JSON files successfully.")
    print(f"✅ Generated {len(batch_data)} batch-wise JSON & CSV files.")
    if write_combined:
        print("✅ Combined JSON & CSV files created in the output_batches directory.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Transform PixLex per-image JSON into per-batch JSON/CSV exports.")
    parser.add_argument(
        "--json-dir",
        default=path_str(OUTPUT_JSON_DIR),
        help=f"Directory containing per-image JSON (default: {path_str(OUTPUT_JSON_DIR)}).",
    )
    parser.add_argument(
        "--output-dir",
        default=path_str(OUTPUT_BATCHES_DIR),
        help=f"Directory to write batch exports (default: {path_str(OUTPUT_BATCHES_DIR)}).",
    )
    parser.add_argument(
        "--batch",
        default=None,
        help="Limit outputs to a single batch (e.g. 102 or batch_102). This will only write that batch's files.",
    )
    parser.add_argument(
        "--no-combined",
        action="store_true",
        help="Do not write combined_metadata.json/csv (useful when processing a single batch).",
    )
    args = parser.parse_args()
    main(json_dir=args.json_dir, output_batches_dir=args.output_dir, batch=args.batch, write_combined=not args.no_combined)
