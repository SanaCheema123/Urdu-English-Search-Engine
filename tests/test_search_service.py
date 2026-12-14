
import pytest

from backend.app.document_processing.pipeline import process_document

from backend.app.document_processing.storage import (
    initialize_database,
    save_processed_document
)

from backend.app.retrieval.search_service import SearchService


def prepare_database(db_path):

    initialize_database(db_path)

    files = [
        "backend/data/uploads/sample_bilingual.txt",
        "backend/data/uploads/sample_english.pdf"
    ]

    for file_path in files:

        processed = process_document(
            file_path,
            chunk_size=100,
            overlap=20
        )

        save_processed_document(processed, db_path)


def test_refresh_index(tmp_path):

    db_path = tmp_path / "test.db"
    prepare_database(db_path)

    service = SearchService(db_path)

    count = service.refresh_index()

    assert count > 0
    assert service.indexed_chunks == count


def test_search_database_chunks(tmp_path):

    db_path = tmp_path / "test.db"
    prepare_database(db_path)

    service = SearchService(db_path)
    service.refresh_index()

    results = service.search("Artificial Intelligence")

    assert len(results) > 0
    assert results[0]["document_name"] == "sample_bilingual.txt"


def test_search_result_contains_original_text(tmp_path):

    db_path = tmp_path / "test.db"
    prepare_database(db_path)

    service = SearchService(db_path)
    service.refresh_index()

    results = service.search("Artificial Intelligence")

    assert results
    assert results[0]["original_text"]
    assert results[0]["document_id"] > 0


def test_refresh_empty_database(tmp_path):

    db_path = tmp_path / "empty.db"
    initialize_database(db_path)

    service = SearchService(db_path)

    with pytest.raises(ValueError):
        service.refresh_index()
