
from pathlib import Path
from difflib import SequenceMatcher
import re
import csv

BASE_DIR = Path(__file__).resolve().parents[1]

tess_dir = BASE_DIR / "outputs" / "tesseract"
paddle_dir = BASE_DIR / "outputs" / "paddleocr"
output_dir = BASE_DIR / "experiments"
output_dir.mkdir(exist_ok=True)

rows = []

for page in ["page_001", "page_002"]:
    tess = (tess_dir / f"{page}.txt").read_text(encoding="utf-8")
    paddle = (paddle_dir / f"{page}.txt").read_text(encoding="utf-8")

    # Normalize whitespace for comparison
    tess_clean = re.sub(r"\s+", " ", tess).strip().lower()
    paddle_clean = re.sub(r"\s+", " ", paddle).strip().lower()

    similarity = SequenceMatcher(
        None, tess_clean, paddle_clean
    ).ratio()

    rows.append({
        "Page": page,
        "Tesseract characters": len(tess),
        "PaddleOCR characters": len(paddle),
        "Tesseract words": len(tess.split()),
        "PaddleOCR words": len(paddle.split()),
        "Agreement (%)": round(similarity * 100, 2)
    })

    print(f"\n{page}")
    print("Tesseract:\n", tess[:500])
    print("\nPaddleOCR:\n", paddle[:500])
    print("\nAgreement:", round(similarity * 100, 2), "%")

csv_path = output_dir / "ocr_comparison.csv"

with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print("\nComparison saved to:", csv_path)

