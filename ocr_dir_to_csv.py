#!/usr/bin/env python3
"""
Usage:
  python ocr_dir_to_csv.py /path/to/images output.csv --recursive
Defaults:
  input dir = current directory
  output csv = ocr_output.csv
  recursive = True
"""
import argparse
import csv
from pathlib import Path
from PIL import Image, ImageOps, ImageFilter
import pytesseract
import sys

# If Tesseract isn't on PATH, set this (example for Windows):
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def parse_args():
    p = argparse.ArgumentParser(description="OCR all PNG/JPEG files in a directory to CSV.")
    p.add_argument("input_dir", nargs="?", default=".", help="Directory with images")
    p.add_argument("output_csv", nargs="?", default="ocr_output.csv", help="CSV output path")
    p.add_argument("--no-recursive", dest="recursive", action="store_false",
                   help="Do not search subdirectories")
    p.add_argument("--lang", default=None, help="Tesseract language code(s), e.g. 'eng' or 'eng+spa'")
    return p.parse_args()

def find_images(directory: Path, recursive: bool):
    patterns = ("*.png", "*.PNG", "*.jpg", "*.JPG", "*.jpeg", "*.JPEG")
    files = []
    if recursive:
        for pat in patterns:
            files.extend(directory.rglob(pat))
    else:
        for pat in patterns:
            files.extend(directory.glob(pat))
    return sorted(files)

def preprocess_image(img: Image.Image) -> Image.Image:
    # Convert to grayscale, auto-contrast, and slight sharpening
    img = ImageOps.exif_transpose(img)  # respect orientation EXIF
    img = img.convert("L")
    img = ImageOps.autocontrast(img)
    img = img.filter(ImageFilter.SHARPEN)
    return img

def ocr_image(path: Path, lang: str | None) -> tuple[str, float]:
    try:
        with Image.open(path) as img:
            img = preprocess_image(img)
            # Get OCR text
            config = "--psm 3"  # Default page segmentation; change if needed
            text = pytesseract.image_to_string(img, lang=lang, config=config) if lang else pytesseract.image_to_string(img, config=config)
            text = text.strip()
            # Get mean confidence if available via TSV; fallback -1 if not parseable
            try:
                tsv = pytesseract.image_to_data(img, lang=lang, config=config, output_type=pytesseract.Output.DICT)
                confidences = [int(c) for c in tsv.get("conf", []) if c.strip() and c != '-1']
                mean_conf = float(sum(confidences)) / len(confidences) if confidences else -1.0
            except Exception:
                mean_conf = -1.0
            return text, mean_conf
    except Exception as e:
        return f"[ERROR: {e}]", -1.0

def main():
    args = parse_args()
    input_dir = Path(args.input_dir)
    output_csv = Path(args.output_csv)
    if not input_dir.exists() or not input_dir.is_dir():
        print(f"Input directory does not exist: {input_dir}", file=sys.stderr)
        sys.exit(1)

    images = find_images(input_dir, args.recursive)
    if not images:
        print("No PNG/JPEG files found.", file=sys.stderr)
        sys.exit(1)

    with output_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["filename", "text", "mean_confidence"])
        for p in images:
            text, mean_conf = ocr_image(p, args.lang)
            writer.writerow([str(p), text, f"{mean_conf:.2f}"])
    print(f"Wrote {len(images)} rows to {output_csv}")

if __name__ == "__main__":
    main()
