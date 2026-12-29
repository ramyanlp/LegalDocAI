import tempfile
import json
import re
from pathlib import Path
import os
os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"

import streamlit as st
import pymupdf
from paddleocr import PaddleOCR
st.set_page_config(
    page_title="LegalDocAI",
    page_icon="⚖️",
    layout="wide"
)

st.title("⚖️ LegalDocAI")
st.subheader("Legal Document OCR and Information Extraction")
st.write(
    "Upload a PDF to extract document text, legal metadata "
    "and important directions."
)

@st.cache_resource
@st.cache_resource
def load_ocr():
    return PaddleOCR(
        lang="en",
        text_detection_model_name="PP-OCRv5_mobile_det",
        text_recognition_model_name="en_PP-OCRv5_mobile_rec",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False
    )

def find_ocr_data(obj):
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

def extract_metadata(text):

    def find(pattern):
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else None

    court = find(r"(IN THE COURT OF [^\n]+)")
    location = find(r"AT\s+([^\n]+)")

    case_number = find(
        r"(O\.S\.\s*\(TRAINING\)\s*NO\.\s*\d+\s+OF\s+\d{4})"
    )

    plaintiff = find(
        r"\b([A-Z]\.[A-Z]\.)\s*\.{1,3}\s*Plaintiff"
    )

    defendant = find(
        r"\b([A-Z]\.[A-Z]\.)\s*\.{1,3}\s*Defendant"
    )

    order_date = find(
        r"Pronounced in open Court on\s+([^\n.]+)"
    )

    return {
        "court_name": court,
        "court_location": location,
        "case_number": case_number,
        "plaintiff": plaintiff,
        "defendant": defendant,
        "order_date": order_date
    }

def extract_directions(text):
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    directions = []

    for i, line in enumerate(lines):
        if re.fullmatch(r"\d+\.", line):
            if i + 2 < len(lines):
                directions.append({
                    "direction": lines[i + 1],
                    "deadline": lines[i + 2]
                })

    return directions

uploaded_file = st.file_uploader(
    "Upload a legal PDF",
    type=["pdf"]
)

if uploaded_file:

    if st.button("Process Document", type="primary"):

        with st.spinner("Processing document..."):

            ocr = load_ocr()

            pdf = pymupdf.open(
                stream=uploaded_file.getvalue(),
                filetype="pdf"
            )

            extracted_pages = []
            page_results = []

            for page_number, page in enumerate(pdf, start=1):

                digital_text = page.get_text().strip()

                if len(digital_text) > 30:
                    extracted_text = digital_text
                    method = "Direct PDF text extraction"
                    confidence = None

                else:
                    pix = page.get_pixmap(dpi=300)

                    with tempfile.NamedTemporaryFile(
                        suffix=".png",
                        delete=False
                    ) as temp:
                        image_path = Path(temp.name)

                    pix.save(str(image_path))
                    #st.write("PaddleOCR version:", __import__("paddleocr").__version__)
                    #st.write("Has predict:", hasattr(ocr, "predict"))
                    #st.write("Has ocr:", hasattr(ocr, "ocr"))
                    results = ocr.predict(str(image_path))

                    text_parts = []
                    scores = []

                    for result in results:
                        data = result.json
                        ocr_data = find_ocr_data(data)

                        if ocr_data:
                            text_parts.extend(
                                ocr_data.get("rec_texts", [])
                            )
                            scores.extend(
                                ocr_data.get("rec_scores", [])
                            )

                    extracted_text = "\n".join(text_parts)
                    method = "PaddleOCR"

                    confidence = (
                        round(sum(scores) / len(scores), 4)
                        if scores else None
                    )

                    image_path.unlink(missing_ok=True)

                extracted_pages.append(extracted_text)

                page_results.append({
                    "page": page_number,
                    "method": method,
                    "confidence": confidence,
                    "characters": len(extracted_text)
                })

            pdf.close()

            full_text = "\n\n".join(extracted_pages)

            metadata = extract_metadata(full_text)
            metadata["directions"] = extract_directions(full_text)

            output = {
                "filename": uploaded_file.name,
                "pages": page_results,
                "legal_metadata": metadata,
                "extracted_text": full_text
            }

            st.session_state["legaldoc_output"] = output

if "legaldoc_output" in st.session_state:

    output = st.session_state["legaldoc_output"]
    metadata = output["legal_metadata"]

    st.success("Document processing completed!")

    st.header("Document Processing Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Pages", len(output["pages"]))
    col2.metric(
        "Characters",
        len(output["extracted_text"])
    )
    col3.metric(
        "Directions found",
        len(metadata["directions"])
    )

    st.header("Page Processing Details")
    st.dataframe(output["pages"], use_container_width=True)

    st.header("Extracted Legal Metadata")

    for key, value in metadata.items():
        if key != "directions":
            st.write(f"**{key.replace('_', ' ').title()}:** {value or 'Not detected'}")

    st.header("Directions and Deadlines")

    if metadata["directions"]:
        st.dataframe(
            metadata["directions"],
            use_container_width=True
        )
    else:
        st.info("No numbered directions detected.")

    st.header("Extracted Document Text")

    st.text_area(
        "OCR / PDF text",
        output["extracted_text"],
        height=300
    )

    json_data = json.dumps(
        output,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        "Download extracted JSON",
        data=json_data,
        file_name="legaldocai_output.json",
        mime="application/json"
    )

    st.download_button(
        "Download extracted text",
        data=output["extracted_text"],
        file_name="extracted_legal_text.txt",
        mime="text/plain"
    )
