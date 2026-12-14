from io import BytesIO

import pymupdf
from docx import Document
from fastapi.testclient import TestClient

from backend.app.document_processing.storage import (
    get_document,
    get_document_chunks,
    initialize_database,
)
from backend.app.main import create_app
from backend.app.retrieval.bm25_search import BM25Search
from backend.app.retrieval.corpus_loader import load_corpus_chunks


def make_txt(text):
    return text.encode("utf-8")


def make_docx(text):
    document = Document()
    document.add_paragraph(text)
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def make_pdf(text):
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    contents = document.tobytes()
    document.close()
    return contents


def make_client(tmp_path):
    db_path = tmp_path / "uploads.db"
    initialize_database(db_path)
    return TestClient(create_app(db_path=db_path)), db_path


def test_empty_upload_database_preserves_canonical_search(tmp_path):
    db_path = tmp_path / "empty-uploads.db"
    expected_engine = BM25Search()
    canonical_chunks = load_corpus_chunks()
    expected_engine.fit(canonical_chunks)
    expected = expected_engine.search("artificial intelligence kya hai", top_k=5)

    with TestClient(create_app(db_path=db_path)) as client:
        stats = client.get("/stats").json()
        response = client.post(
            "/search",
            json={"query": "artificial intelligence kya hai", "top_k": 5},
        )

    assert response.status_code == 200
    actual = response.json()["results"]
    assert stats["canonical_chunks"] == 805
    assert stats["uploaded_chunks"] == 0
    assert [row["chunk_id"] for row in actual] == [
        row["chunk_id"] for row in expected
    ]
    assert [row["score"] for row in actual] == [
        row["score"] for row in expected
    ]
    assert actual[0]["source"] == expected[0]["source"]
    assert actual[0]["source_url"] == expected[0]["source_url"]


def test_txt_docx_and_pdf_uploads_persist_and_search(tmp_path):
    client, db_path = make_client(tmp_path)
    uploads = [
        ("rare-notes.txt", make_txt("Zorblax quasar uploadneedle documentation."), "text/plain", "Zorblax quasar uploadneedle"),
        ("rare-notes.docx", make_docx("Qubbit nebula uploadtoken document."), "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "Qubbit nebula uploadtoken"),
        ("rare-notes.pdf", make_pdf("Vexillum pulsar uploadphrase material."), "application/pdf", "Vexillum pulsar uploadphrase"),
    ]

    with client:
        saved = []
        for filename, contents, content_type, query in uploads:
            response = client.post(
                "/upload",
                files={"file": (filename, contents, content_type)},
            )
            assert response.status_code == 200, response.text
            upload_data = response.json()
            assert upload_data["document_name"] == filename
            assert upload_data["source"] == "uploaded"
            assert upload_data["total_chunks"] >= 1
            saved.append((upload_data, query))

        for upload_data, query in saved:
            response = client.post("/search", json={"query": query, "top_k": 10})
            assert response.status_code == 200, response.text
            results = response.json()["results"]
            matching = next(
                result for result in results
                if result["document_id"] == upload_data["document_id"]
            )
            assert matching["document_name"] == upload_data["document_name"]
            assert matching["source"] == "uploaded"
            assert matching["original_text"]
            assert matching["text"]

    for upload_data, _ in saved:
        document = get_document(upload_data["document_id"], db_path)
        chunks = get_document_chunks(upload_data["document_id"], db_path)
        assert document["source"] == "uploaded"
        assert document["sha256"]
        assert len(chunks) == upload_data["total_chunks"]
        assert chunks[0]["original_text"]
        assert chunks[0]["normalized_text"]


def test_uploaded_quantum_hyphenated_phrase_and_component_are_searchable_after_restart(tmp_path):
    client, db_path = make_client(tmp_path)
    contents = make_txt(
        "Private research marker quantum-garden-5824 appears in this uploaded note."
    )

    with client:
        uploaded = client.post(
            "/upload",
            files={"file": ("quantum-notes.txt", contents, "text/plain")},
        )
        assert uploaded.status_code == 200, uploaded.text
        before_restart = {
            query: client.post(
                "/search",
                json={"query": query, "top_k": 5},
            )
            for query in ("quantum-garden-5824", "quantum")
        }
        assert all(response.status_code == 200 for response in before_restart.values())

    with TestClient(create_app(db_path=db_path)) as restarted_client:
        after_restart = {
            query: restarted_client.post(
                "/search",
                json={"query": query, "top_k": 5},
            )
            for query in ("quantum-garden-5824", "quantum")
        }

    uploaded_id = uploaded.json()["document_id"]
    for response_group in (before_restart, after_restart):
        for response in response_group.values():
            assert any(
                row["document_id"] == uploaded_id
                for row in response.json()["results"]
            )


def test_duplicate_file_upload_is_rejected(tmp_path):
    client, _ = make_client(tmp_path)
    contents = make_txt("Duplicate prevention marker: amber kestrel.")

    with client:
        first = client.post(
            "/upload",
            files={"file": ("first.txt", contents, "text/plain")},
        )
        second = client.post(
            "/upload",
            files={"file": ("renamed.txt", contents, "text/plain")},
        )

    assert first.status_code == 200
    assert second.status_code == 409
    assert "already uploaded" in second.json()["detail"].lower()


def test_upload_rejects_unsupported_types_and_oversized_files(tmp_path, monkeypatch):
    client, _ = make_client(tmp_path)
    with client:
        unsupported = client.post(
            "/upload",
            files={"file": ("notes.rtf", b"not supported", "application/rtf")},
        )
        monkeypatch.setattr("backend.app.main.MAX_UPLOAD_SIZE", 16)
        oversized = client.post(
            "/upload",
            files={"file": ("large.txt", b"x" * 17, "text/plain")},
        )

    assert unsupported.status_code == 415
    assert oversized.status_code == 413


def test_upload_rejects_mismatched_file_content(tmp_path):
    client, _ = make_client(tmp_path)
    with client:
        response = client.post(
            "/upload",
            files={"file": ("fake.pdf", b"this is not a pdf", "application/pdf")},
        )

    assert response.status_code == 400
    assert "valid pdf" in response.json()["detail"].lower()
