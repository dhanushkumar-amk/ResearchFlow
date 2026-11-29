from io import BytesIO

from docx import Document
from fastapi.testclient import TestClient

from verirag.main import create_app


def test_document_qa_and_persistence(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    database = tmp_path / "test.sqlite3"
    with TestClient(create_app(database)) as client:
        upload = client.post("/api/documents", files={"file": ("survey.txt", b"The shade survey found 28 percent canopy coverage.")})
        assert upload.status_code == 201
        document = upload.json()
    with TestClient(create_app(database)) as client:
        result = client.post("/api/ask", json={"question": "What canopy coverage did the survey find?"}).json()
        assert "28 percent" in result["answer"]
        assert result["excerpts"][0]["citation"]["document_id"] == document["id"]
        assert client.delete("/api/documents/" + document["id"]).status_code == 204
        missing = client.post("/api/ask", json={"question": "What canopy coverage did the survey find?"}).json()
        assert missing["excerpts"] == []
        assert len([step for step in missing["trace"] if step["stage"] == "retrieve"]) == 2


def test_docx_and_unsupported_file(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    document = Document()
    document.add_paragraph("Watering requires 45 liters per week.")
    output = BytesIO()
    document.save(output)
    with TestClient(create_app(tmp_path / "test.sqlite3")) as client:
        assert client.post("/api/documents", files={"file": ("watering.docx", output.getvalue())}).status_code == 201
        assert client.post("/api/documents", files={"file": ("invalid.bin", b"binary")}).status_code == 422
        assert client.post("/api/ask", json={"question": "   "}).status_code == 422


def test_invalid_model_citation_is_rejected(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr("verirag.graph.select_evidence", lambda question, passages: (
        [{"id": passages[0]["id"], "quote": "An invented quotation."}], "fixture"
    ))
    with TestClient(create_app(tmp_path / "test.sqlite3")) as client:
        client.post("/api/documents", files={"file": ("survey.txt", b"The survey recorded canopy coverage.")})
        result = client.post("/api/ask", json={"question": "What canopy coverage was recorded?"}).json()
        assert not result["excerpts"]
        assert any(step["stage"].startswith("retry") for step in result["trace"])
