# OCR Directory to CSV

A Python script which transcribes text from a directory of PNG and JPEG images and outputs results to a CSV file.

## Features
- Supports PNG, JPG, JPEG (case-insensitive)
- Optional recursive search through subdirectories (default: recursive)
- Respects EXIF orientation
- Basic preprocessing: grayscale, autocontrast, sharpen
- Outputs CSV with: filename, extracted text, mean confidence (or -1 if unavailable)
- Optional Tesseract language selection

## Requirements
- Tesseract OCR engine installed and on PATH
  - macOS: brew install tesseract
  - Ubuntu/Debian: sudo apt install tesseract-ocr
  - Windows: download from https://github.com/tesseract-ocr/tesseract/releases and add to PATH
- Python 3.8+
- Python packages:
  pip install pillow pytesseract

If Tesseract is not on PATH, set the path in the script:
```python
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## Usage
Save the script as `ocr_dir_to_csv.py`.

Basic:
```bash
python ocr_dir_to_csv.py /path/to/images output.csv
```

Defaults:
- input directory: current directory (.)
- output CSV: ocr_output.csv
- recursive: True

Options:
- --no-recursive : do not search subdirectories
- --lang LANG     : Tesseract language code(s), e.g. "eng" or "eng+spa"

Examples:
```bash
# OCR current directory recursively and write to ocr_output.csv
python ocr_dir_to_csv.py

# OCR a specific folder, write to results.csv, specify English language
python ocr_dir_to_csv.py /data/images results.csv --lang eng

# OCR without recursion
python ocr_dir_to_csv.py /data/images results.csv --no-recursive
```

## Output CSV
Columns:
- filename — path to the image file
- text — extracted text (trimmed)
- mean_confidence — mean of per-word confidences (0–100) or -1.00 if not available

Notes:
- Large images or noisy scans may reduce OCR accuracy. Consider additional preprocessing with OpenCV if needed.
- For multi-language OCR, use `--lang` with combined codes (e.g., `eng+spa`).

## Troubleshooting
- "TesseractNotFoundError": ensure tesseract is installed and on PATH, or set `pytesseract.pytesseract.tesseract_cmd` to the executable path.
- No files found: confirm directory path and file extensions.
- Low accuracy: try different `--psm` or additional preprocessing (binarization, denoising).

## License
MIT License — use and modify freely.
