'''
python -m pip install paddlepaddle==3.2.0 -i https://www.paddlepaddle.org.cn/packages/stable/cpu/
python -c "import paddle; print(paddle.__version__)"
python -m pip install paddleocr
python -c "import paddleocr; print(paddleocr.__version__)"
'''
from pathlib import Path
import json
import time
from paddleocr import PaddleOCR

# Project directories
BASE_DIR = Path(__file__).resolve().parents[1]
IMAGE_DIR = BASE_DIR / "data" / "processed" / "rendered"
OUTPUT_DIR = BASE_DIR / "outputs" / "paddleocr"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Initialize PaddleOCR (English, CPU)
ocr = PaddleOCR(
    lang="en",
    use_textline_orientation=True
)

def find_ocr_data(obj):
    """Find recognized text and confidence scores in PaddleOCR output."""
    if isinstance(obj, dict):
        if "rec_texts" in obj:
            return obj
        for value in obj.values():
            found = find_ocr_data(value)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for value in obj:
            found = find_ocr_data(value)
            if found is not None:
                return found
    return None


total_start = time.perf_counter()

for image_path in sorted(IMAGE_DIR.glob("*.png")):

    print(f"\nProcessing: {image_path.name}")

    start = time.perf_counter()

    results = ocr.predict(str(image_path))

    elapsed = time.perf_counter() - start

    all_text = []
    all_scores = []

    for result in results:
        data = result.json
        ocr_data = find_ocr_data(data)

        if ocr_data:
            texts = ocr_data.get("rec_texts", [])
            scores = ocr_data.get("rec_scores", [])

            all_text.extend(texts)
            all_scores.extend(scores)

        # Save detailed OCR output, including available box information
        result.save_to_json(
            str(OUTPUT_DIR / f"{image_path.stem}_details.json")
        )

    extracted_text = "\n".join(all_text)

    # Save recognized text
    text_file = OUTPUT_DIR / f"{image_path.stem}.txt"
    text_file.write_text(extracted_text, encoding="utf-8")

    print(extracted_text)
    print("Character count:", len(extracted_text))
    print("Average confidence:",
          round(sum(all_scores) / len(all_scores), 4)
          if all_scores else "Unavailable")
    print("Processing time:", round(elapsed, 2), "seconds")

total_time = time.perf_counter() - total_start

print("\nTotal processing time:", round(total_time, 2), "seconds")
print("PaddleOCR processing completed.")
