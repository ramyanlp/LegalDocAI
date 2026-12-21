
from pathlib import Path
from PIL import Image
import pytesseract

# Project directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Input and output directories
image_dir = BASE_DIR / "data" / "processed" / "rendered"
output_dir = BASE_DIR / "outputs" / "tesseract"
output_dir.mkdir(parents=True, exist_ok=True)

# Process every rendered page
for image_path in sorted(image_dir.glob("*.png")):

    image = Image.open(image_path)

    extracted_text = pytesseract.image_to_string(
        image,
        lang="eng"
    )

    output_file = output_dir / f"{image_path.stem}.txt"
    output_file.write_text(extracted_text, encoding="utf-8")

    print(f"\n--- {image_path.name} ---")
    print(extracted_text)
    print("Character count:", len(extracted_text))
