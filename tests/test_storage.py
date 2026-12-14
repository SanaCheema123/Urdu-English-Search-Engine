from backend.app.document_processing.storage import (
    initialize_database,
    save_processed_document,
    get_document,
    get_document_chunks,
)

from backend.app.document_processing.pipeline import process_document


def test_database_initialization(tmp_path):

    db_path = tmp_path / "test.db"

    initialize_database(db_path)

    assert db_path.exists()


def test_save_and_retrieve_document(tmp_path):

    db_path = tmp_path / "test.db"

    initialize_database(db_path)

    processed = process_document(
        "backend/data/uploads/sample_bilingual.txt"
    )

    document_id = save_processed_document(
        processed,
        db_path
    )

    document = get_document(
        document_id,
        db_path
    )

    assert document is not None
    assert document["document_name"] == "sample_bilingual.txt"
    assert document["language"] == "mixed"


def test_retrieve_document_chunks(tmp_path):

    db_path = tmp_path / "test.db"

    initialize_database(db_path)

    processed = process_document(
        "backend/data/uploads/sample_bilingual.txt",
        chunk_size=20,
        overlap=5
    )

    document_id = save_processed_document(
        processed,
        db_path
    )

    chunks = get_document_chunks(
        document_id,
        db_path
    )

    assert len(chunks) == processed["total_chunks"]

    assert chunks[0]["chunk_id"] == "sample_bilingual.txt_chunk_1"
    assert chunks[0]["document_id"] == document_id
    assert chunks[0]["original_text"]
    assert chunks[0]["normalized_text"]


def test_missing_document_returns_none(tmp_path):

    db_path = tmp_path / "test.db"

    initialize_database(db_path)

    document = get_document(
        999,
        db_path
    )

    assert document is None