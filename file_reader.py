
from io import BytesIO
from pypdf import PdfReader
from docx import Document


def read_file(uploaded_file):
    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    if not file_bytes:
        raise ValueError("The selected document is empty")

    if file_name.endswith(".txt"):
        text = file_bytes.decode("utf-8-sig", errors="replace")
    elif file_name.endswith(".pdf"):
        try:
            pdf = PdfReader(BytesIO(file_bytes))
            text = "\n".join(
                page.extract_text() or ""
                for page in pdf.pages
            )
        except Exception as error:
            raise ValueError("Could not read this PDF document") from error
    elif file_name.endswith(".docx"):
        try:
            document = Document(BytesIO(file_bytes))
            sections = [
                paragraph.text
                for paragraph in document.paragraphs
                if paragraph.text
            ]
            for table in document.tables:
                for row in table.rows:
                    sections.append(
                        "\t".join(
                            cell.text
                            for cell in row.cells
                            if cell.text
                        )
                    )
            text = "\n".join(sections)
        except Exception as error:
            raise ValueError("Could not read this DOCX document") from error
    else:
        raise ValueError("Unsupported file format")

    if not text.strip():
        raise ValueError("No readable text found in this document")

    return text
