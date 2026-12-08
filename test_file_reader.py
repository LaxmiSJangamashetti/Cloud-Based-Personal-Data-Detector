from io import BytesIO

from docx import Document

from file_reader import read_file


class UploadedDocument:
    def __init__(self, name, content):
        self.name = name
        self._content = content

    def getvalue(self):
        return self._content


def test_read_text_document():
    uploaded = UploadedDocument("sample.txt", b"Email: test@example.com")
    assert "test@example.com" in read_file(uploaded)


def test_read_docx_table_content():
    document = Document()
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Aadhaar"
    table.cell(0, 1).text = "1234-5678-9012"

    output = BytesIO()
    document.save(output)
    uploaded = UploadedDocument("sample.docx", output.getvalue())

    text = read_file(uploaded)
    assert "Aadhaar" in text
    assert "1234-5678-9012" in text


def test_empty_document_is_rejected():
    uploaded = UploadedDocument("empty.txt", b"")

    try:
        read_file(uploaded)
    except ValueError as error:
        assert str(error) == "The selected document is empty"
    else:
        raise AssertionError("Empty document should be rejected")
