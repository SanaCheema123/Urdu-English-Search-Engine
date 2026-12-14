from backend.app.document_processing.pipeline import process_document


def test_process_bilingual_document():

    file_path = "backend/data/uploads/sample_bilingual.txt"

    result = process_document(file_path)

    assert result["document_name"] == "sample_bilingual.txt"
    assert result["language"] == "mixed"
    assert result["total_chunks"] >= 1
    assert len(result["chunks"]) == result["total_chunks"]


def test_chunk_metadata():

    file_path = "backend/data/uploads/sample_bilingual.txt"

    result = process_document(
        file_path,
        chunk_size=20,
        overlap=5
    )

    first_chunk = result["chunks"][0]

    assert first_chunk["chunk_id"] == "sample_bilingual.txt_chunk_1"
    assert first_chunk["document_name"] == "sample_bilingual.txt"
    assert first_chunk["language"] == "mixed"
    assert first_chunk["chunk_index"] == 0
    assert "original_text" in first_chunk
    assert "text" in first_chunk


def test_original_text_is_preserved():

    file_path = "backend/data/uploads/sample_bilingual.txt"

    result = process_document(file_path)

    assert result["original_text"]
    assert result["normalized_text"]

    first_chunk = result["chunks"][0]

    assert first_chunk["original_text"]
    assert first_chunk["text"]