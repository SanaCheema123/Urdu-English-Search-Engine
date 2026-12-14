from fastapi.testclient import TestClient

from backend.app.main import create_app
from backend.app.document_processing.storage import initialize_database


def make_client(tmp_path):
    db_path = tmp_path / "history.db"
    initialize_database(db_path)
    return TestClient(create_app(db_path=db_path)), db_path


def test_successful_search_persists_query_language_and_result_count(tmp_path):
    client, _ = make_client(tmp_path)
    with client:
        response = client.post(
            "/search",
            json={"query": "internet kya hai aur kaise kaam karta", "top_k": 5},
        )
        history = client.get("/history")
    with TestClient(create_app(db_path=tmp_path / "history.db")) as restarted_client:
        persisted_history = restarted_client.get("/history")

    assert response.status_code == 200
    item = history.json()["searches"][0]
    assert item["query_text"] == "internet kya hai aur kaise kaam karta"
    assert item["result_count"] == response.json()["result_count"]
    assert item["detected_language"] == "roman_urdu"
    assert item["created_at"]
    assert history.json()["total_searches"] == 1
    assert persisted_history.json()["searches"][0]["query_text"] == item["query_text"]


def test_search_api_accepts_english_urdu_roman_urdu_and_mixed_queries(tmp_path):
    client, _ = make_client(tmp_path)
    queries = [
        "What is the internet and how does it work?",
        "\u0627\u0646\u0679\u0631\u0646\u06cc\u0679 \u06a9\u06cc\u0627 \u06c1\u06d2 \u0627\u0648\u0631 \u06a9\u06cc\u0633\u06d2 \u06a9\u0627\u0645 \u06a9\u0631\u062a\u0627 \u06c1\u06d2\u061f",
        "internet kya hai aur kaise kaam karta hai",
        "internet \u06a9\u06cc\u0627 \u06c1\u06d2 and how does it work",
    ]

    with client:
        responses = [
            client.post("/search", json={"query": query, "top_k": 5})
            for query in queries
        ]

    assert all(response.status_code == 200 for response in responses)
    assert all(response.json()["result_count"] > 0 for response in responses)
    assert all(response.json()["results"] for response in responses)


def test_history_returns_most_recent_twenty_searches(tmp_path):
    client, _ = make_client(tmp_path)
    with client:
        for index in range(21):
            response = client.post(
                "/search",
                json={"query": f"internet search number {index}", "top_k": 1},
            )
            assert response.status_code == 200
        history = client.get("/history?limit=20")

    payload = history.json()
    assert len(payload["searches"]) == 20
    assert payload["total_searches"] == 21
    assert payload["searches"][0]["query_text"] == "internet search number 20"
    assert payload["searches"][-1]["query_text"] == "internet search number 1"


def test_clear_history_removes_records_and_resets_dashboard_search_total(tmp_path):
    client, _ = make_client(tmp_path)
    with client:
        client.post("/search", json={"query": "internet", "top_k": 1})
        cleared = client.delete("/history")
        history = client.get("/history")
        stats = client.get("/stats")

    assert cleared.status_code == 200
    assert cleared.json() == {"deleted": 1, "total_searches": 0}
    assert history.json()["searches"] == []
    assert history.json()["total_searches"] == 0
    assert stats.json()["total_searches"] == 0


def test_dashboard_statistics_include_canonical_upload_and_search_counts(tmp_path):
    client, _ = make_client(tmp_path)
    with client:
        upload = client.post(
            "/upload",
            files={"file": ("dashboard-notes.txt", b"Zorblax dashboard statistics marker.", "text/plain")},
        )
        search = client.post(
            "/search",
            json={"query": "Zorblax dashboard statistics marker", "top_k": 5},
        )
        stats = client.get("/stats").json()

    assert upload.status_code == 200
    assert search.status_code == 200
    assert stats["canonical_chunks"] == 805
    assert stats["uploaded_documents"] == 1
    assert stats["uploaded_chunks"] == upload.json()["total_chunks"]
    assert stats["total_chunks"] == 805 + stats["uploaded_chunks"]
    assert stats["total_searches"] == 1

