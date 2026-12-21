LegalDocAI – Robust OCR and Legal Document Understanding

1. Overview

LegalDocAI is a prototype for automated legal document processing using Optical Character Recognition (OCR) and rule-based information extraction.

The system processes PDF documents, identifies whether pages contain selectable text or require OCR, extracts document content, and identifies important legal metadata such as court name, case number, parties, order date, directions and deadlines.

Two OCR engines, Tesseract and PaddleOCR, are evaluated to study their recognition performance on legal document images.

2. Objectives

- Process digital and scanned PDF documents.
- Extract text from image-based legal documents.
- Compare Tesseract and PaddleOCR.
- Evaluate OCR using Character Error Rate (CER) and Word Error Rate (WER).
- Extract legal metadata and directions.
- Provide an interactive document-processing interface.

3. System Architecture

PDF Input → PDF Inspection → Page Rendering → OCR / Direct Text Extraction → Text Processing → Legal Metadata Extraction → JSON Output

4. Technologies Used

| Component | Technology |
|---|---|
| Programming language | Python 3.11 |
| PDF processing | PyMuPDF |
| Baseline OCR | Tesseract |
| Deep-learning OCR | PaddleOCR |
| Image processing | Pillow |
| Evaluation | CER and WER |
| Metadata extraction | Python Regex |
| Web interface | Streamlit |

5. OCR Evaluation

Tesseract and PaddleOCR were evaluated using manually verified reference transcripts from a two-page illustrative training document.

| Page | OCR Engine | CER (%) | WER (%) |
|---|---|---:|---:|
| 1 | Tesseract | 0.42 | 0.61 |
| 1 | PaddleOCR | 0.31 | 1.83 |
| 2 | Tesseract | 2.65 | 5.56 |
| 2 | PaddleOCR | 0.13 | 1.59 |

Lower CER and WER indicate better recognition accuracy.

PaddleOCR achieved lower character error rates on both pages. Tesseract achieved a lower word error rate on page 1, while PaddleOCR performed better on page 2.

The results illustrate how document layout can influence OCR performance.

PaddleOCR confidence and runtime

| Page | Average Confidence | Processing Time |
|---|---:|---:|
| 1 | 0.9898 | 52.94 seconds |
| 2 | 0.9973 | 57.57 seconds |

Runtime was measured in a CPU execution environment. Confidence scores are not equivalent to recognition accuracy.

6. Legal Information Extraction

The system extracts:

- Court name and location
- Case number
- Plaintiff and defendant
- Order date
- Directions and associated deadlines

The current implementation uses regular-expression-based extraction as an interpretable baseline.
7. Project Structure

LegalDocAI/
│
├── app.py
├── README.md
├── data/
│   ├── raw/
│   ├── processed/
│   └── ground_truth/
│
├── src/
│   ├── inspect_pdf.py
│   ├── ocr_tesseract.py
│   ├── ocr_paddle.py
│   ├── compare_ocr.py
│   ├── evaluate_ocr.py
│   └── extract_legal_info.py
│
├── outputs/
│   ├── tesseract/
│   ├── paddleocr/
│   └── legal_extraction/
│
└── experiments/
    ├── ocr_comparison.csv
    └── ocr_accuracy_results.csv

8. Installation

Create and activate a Python 3.11 virtual environment.

Install dependencies:


pip install pymupdf pillow pytesseract paddlepaddle paddleocr streamlit


Tesseract OCR must also be installed separately and configured in the system PATH.

9. Running the Application


streamlit run app.py


Upload a PDF to process the document and view extracted information.

10. Limitations and Future Work

- Evaluation currently uses only a small two-page illustrative training document.
- Broader evaluation requires diverse, authentic and appropriately permissioned legal documents.
- Table structure preservation needs more comprehensive evaluation.
- Metadata extraction currently relies on regular expressions.
- Future work includes layout-aware extraction, legal-domain named entity recognition, improved table reconstruction, and larger-scale benchmarking.

11. Dataset and Responsible Use

The initial mock document is fictional and intended exclusively for software testing. It is not a real court order.

Legal documents may contain confidential or sensitive information. Any future evaluation should use public or appropriately authorized documents.

This prototype is intended for document processing research and is not a substitute for legal review.

12. Project Status

Prototype implementation with PDF processing, two OCR engines, preliminary OCR evaluation, rule-based legal metadata extraction and a Streamlit interface.

Application Screenshot

![LegalDocAI](screenshots/screenshot1.jpg)
![LegalDocAI](screenshots/screenshot2.jpg)