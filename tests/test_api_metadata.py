from backend.app.main import create_app


def test_api_metadata_names_the_cross_lingual_bm25_search_method(tmp_path):
    app = create_app(db_path=tmp_path / "metadata.db")

    assert app.title == "Urdu-English Cross-Lingual Search Engine"
    assert "BM25" in app.description
    assert "RRF" in app.description
    assert "semantic" not in f"{app.title} {app.description}".lower()
