
from io import BytesIO
from pypdf import PdfReader
from docx import Document


def read_file(uploaded_file):

    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    # Read TXT files
    if file_name.endswith(".txt"):

        text = file_bytes.decode("utf-8", errors="replace")

    # Read PDF files
    elif file_name.endswith(".pdf"):

        pdf = PdfReader(BytesIO(file_bytes))

        text = ""

        for page in pdf.pages:
            text += page.extract_text() or ""

    # Read DOCX files
    elif file_name.endswith(".docx"):

        document = Document(BytesIO(file_bytes))

        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    else:
        raise ValueError("Unsupported file format")

    if not text.strip():
        raise ValueError("No readable text found in this document")

    return text
