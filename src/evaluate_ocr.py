
from pathlib import Path
import re
import csv

BASE_DIR = Path(__file__).resolve().parents[1]

GT_DIR = BASE_DIR / "data" / "ground_truth"
TESS_DIR = BASE_DIR / "outputs" / "tesseract"
PADDLE_DIR = BASE_DIR / "outputs" / "paddleocr"

def edit_distance(reference, hypothesis):
    previous = list(range(len(hypothesis) + 1))

    for i, r in enumerate(reference, 1):
        current = [i]
        for j, h in enumerate(hypothesis, 1):
            cost = 0 if r == h else 1
            current.append(min(
                current[-1] + 1,
                previous[j] + 1,
                previous[j - 1] + cost
            ))
        previous = current

    return previous[-1]

def normalize(text):
    return re.sub(r"\s+", " ", text).strip().lower()

def calculate_metrics(reference, hypothesis):
    ref = normalize(reference)
    hyp = normalize(hypothesis)

    cer = edit_distance(ref, hyp) / max(len(ref), 1)

    ref_words = ref.split()
    hyp_words = hyp.split()

    wer = edit_distance(ref_words, hyp_words) / max(len(ref_words), 1)

    return round(cer * 100, 2), round(wer * 100, 2)

results = []

for page in ["page_001", "page_002"]:

    reference = (GT_DIR / f"{page}.txt").read_text(encoding="utf-8")

    for engine, folder in [
        ("Tesseract", TESS_DIR),
        ("PaddleOCR", PADDLE_DIR)
    ]:
        hypothesis = (
            folder / f"{page}.txt"
        ).read_text(encoding="utf-8")

        cer, wer = calculate_metrics(reference, hypothesis)

        results.append({
            "Page": page,
            "Engine": engine,
            "CER (%)": cer,
            "WER (%)": wer
        })

        print(
            f"{page} | {engine} | CER: {cer}% | WER: {wer}%"
        )

output_file = BASE_DIR / "experiments" / "ocr_accuracy_results.csv"

with open(output_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("\nEvaluation saved:", output_file)
