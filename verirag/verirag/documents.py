from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader

MAX_BYTES = 10 * 1024 * 1024
MAX_CHARS = 300_000
CHUNK_SIZE = 1100
OVERLAP = 160


def extract(filename: str, data: bytes) -> list[tuple[int | None, str]]:
    extension = Path(filename).suffix.lower()
    if extension == ".pdf":
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted or len(reader.pages) > 150:
            raise ValueError("Use an unlocked PDF with no more than 150 pages.")
        return [(number, page.extract_text() or "") for number, page in enumerate(reader.pages, 1)]
    if extension == ".docx":
        doc = Document(BytesIO(data))
        text = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            text.extend(" | ".join(cell.text for cell in row.cells) for row in table.rows)
        return [(None, "\n".join(text))]
    if extension in {".txt", ".md", ".markdown"}:
        return [(None, data.decode("utf-8-sig"))]
    raise ValueError("Choose a PDF, DOCX, TXT, or Markdown file.")


def split(pages: list[tuple[int | None, str]]) -> list[tuple[int | None, str]]:
    if sum(len(text) for _, text in pages) > MAX_CHARS:
        raise ValueError("The extracted text exceeds the document size limit.")
    chunks = []
    for page, text in pages:
        text = text.strip()
        start = 0
        while start < len(text):
            end = min(start + CHUNK_SIZE, len(text))
            if end < len(text):
                for delimiter in ("\n\n", "\n", ". ", " "):
                    boundary = text.rfind(delimiter, start + CHUNK_SIZE // 2, end)
                    if boundary != -1:
                        end = boundary + len(delimiter)
                        break
            chunk = text[start:end].strip()
            if chunk:
                chunks.append((page, chunk))
            if end == len(text):
                break
            start = end - OVERLAP
    if not chunks:
        raise ValueError("No readable text was found. Scanned PDFs need OCR first.")
    return chunks
