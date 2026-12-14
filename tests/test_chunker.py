
from backend.app.document_processing.chunker import create_chunks


def test_empty_text():
    assert create_chunks("") == []


def test_single_chunk():
    text = "This is a simple test document."

    chunks = create_chunks(
        text,
        chunk_size=10,
        overlap=2
    )

    assert len(chunks) == 1


def test_multiple_chunks():
    text = " ".join([f"word{i}" for i in range(500)])

    chunks = create_chunks(
        text,
        chunk_size=200,
        overlap=40
    )

    assert len(chunks) == 4


def test_chunk_overlap():
    text = " ".join([f"word{i}" for i in range(250)])

    chunks = create_chunks(
        text,
        chunk_size=200,
        overlap=40
    )

    first_words = chunks[0].split()
    second_words = chunks[1].split()

    assert first_words[-40:] == second_words[:40]


def test_invalid_chunk_size():
    try:
        create_chunks("hello world", chunk_size=0)
    except ValueError:
        pass
    else:
        assert False, "Expected ValueError"


def test_invalid_overlap():
    try:
        create_chunks(
            "hello world",
            chunk_size=100,
            overlap=100
        )
    except ValueError:
        pass
    else:
        assert False, "Expected ValueError"


def test_urdu_chunking():
    text = " ".join(["مصنوعی ذہانت"] * 250)

    chunks = create_chunks(
        text,
        chunk_size=100,
        overlap=20
    )

    assert len(chunks) == 7
    assert "مصنوعی ذہانت" in chunks[0]
