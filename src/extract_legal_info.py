
from pathlib import Path
import re
import json

BASE_DIR = Path(__file__).resolve().parents[1]
OCR_DIR = BASE_DIR / "outputs" / "paddleocr"
OUTPUT_DIR = BASE_DIR / "outputs" / "legal_extraction"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

page1 = (OCR_DIR / "page_001.txt").read_text(encoding="utf-8")
page2 = (OCR_DIR / "page_002.txt").read_text(encoding="utf-8")

full_text = page1 + "\n" + page2

def extract(pattern, text, group=0):
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(group).strip() if match else None

# Basic legal metadata
court_name = extract(
    r"(IN THE COURT OF [^\n]+)", full_text
)

court_location = extract(
    r"AT ([^\n]+)", full_text
)

case_number = extract(
    r"(O\.S\.\s*\(TRAINING\)\s*NO\.\s*\d+\s+OF\s+\d{4})",
    full_text
)


plaintiff = extract(
    r"([A-Z]\.[A-Z]\.)\s*\.{1,3}\s*Plaintiff",
    full_text
)

defendant = extract(
    r"([A-Z]\.[A-Z]\.)\s*\.{1,3}\s*Defendant",
    full_text
)

order_date = extract(
    r"Pronounced in open Court on\s+([^\n.]+)",
    full_text
)

court_location = extract(
    r"AT\s+([^\n]+)", full_text
)


# Extract directions from the PaddleOCR table output
lines = [line.strip() for line in page2.splitlines() if line.strip()]
directions = []

for i, line in enumerate(lines):
    if re.fullmatch(r"\d+\.", line):
        if i + 2 < len(lines):
            directions.append({
                "direction": lines[i + 1],
                "deadline": lines[i + 2]
            })

# Structured result
result = {
    "court_name": court_name,
    "court_location": court_location,
    "case_number": case_number,
    "plaintiff": plaintiff,
    "defendant": defendant,
    "order_date": order_date,
    "directions": directions
}

output_file = OUTPUT_DIR / "legal_metadata.json"

output_file.write_text(
    json.dumps(result, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print(json.dumps(result, indent=4, ensure_ascii=False))
print("\nSaved to:", output_file)
