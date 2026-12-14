
import sqlite3
from pathlib import Path


DEFAULT_DB_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "search_engine.db"
)


def get_connection(db_path=DEFAULT_DB_PATH):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database(db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_name TEXT NOT NULL,
                language TEXT NOT NULL,
                original_text TEXT NOT NULL,
                normalized_text TEXT NOT NULL,
                source TEXT NOT NULL DEFAULT 'uploaded',
                sha256 TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER NOT NULL,
                chunk_id TEXT NOT NULL,
                chunk_index INTEGER NOT NULL,
                original_text TEXT NOT NULL,
                normalized_text TEXT NOT NULL,

                FOREIGN KEY (document_id)
                REFERENCES documents(id)
                ON DELETE CASCADE,

                UNIQUE(document_id, chunk_index)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_text TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                result_count INTEGER NOT NULL,
                detected_language TEXT
            )
        """)

        # Migrate databases created before upload provenance and duplicate
        # detection were added. Existing document rows remain unchanged.
        document_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(documents)")
        }
        if "source" not in document_columns:
            connection.execute(
                "ALTER TABLE documents ADD COLUMN source TEXT NOT NULL DEFAULT 'uploaded'"
            )
        if "sha256" not in document_columns:
            connection.execute(
                "ALTER TABLE documents ADD COLUMN sha256 TEXT"
            )

        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_documents_sha256_unique
            ON documents(sha256)
            WHERE sha256 IS NOT NULL
        """)


def save_search_history(query_text: str, result_count: int, detected_language: str, db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        cursor = connection.execute("""
            INSERT INTO search_history (query_text, result_count, detected_language)
            VALUES (?, ?, ?)
        """, (query_text, result_count, detected_language))
        row = connection.execute(
            "SELECT id, query_text, created_at, result_count, detected_language FROM search_history WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()
    return dict(row)


def get_recent_searches(limit: int = 20, db_path=DEFAULT_DB_PATH):
    safe_limit = max(1, min(int(limit), 100))
    with get_connection(db_path) as connection:
        rows = connection.execute("""
            SELECT id, query_text, created_at, result_count, detected_language
            FROM search_history
            ORDER BY id DESC
            LIMIT ?
        """, (safe_limit,)).fetchall()
    return [dict(row) for row in rows]


def get_search_count(db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        row = connection.execute("SELECT COUNT(*) AS total FROM search_history").fetchone()
    return row["total"]


def clear_search_history(db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        cursor = connection.execute("DELETE FROM search_history")
    return cursor.rowcount


def save_processed_document(
    processed_document: dict,
    db_path=DEFAULT_DB_PATH,
    *,
    sha256: str | None = None,
    source: str = "uploaded",
) -> int:

    required_fields = {
        "document_name",
        "language",
        "original_text",
        "normalized_text",
        "chunks"
    }

    if not required_fields.issubset(processed_document):
        raise ValueError("Processed document is missing required fields")

    with get_connection(db_path) as connection:

        cursor = connection.execute("""
            INSERT INTO documents (
                document_name,
                language,
                original_text,
                normalized_text,
                source,
                sha256
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            processed_document["document_name"],
            processed_document["language"],
            processed_document["original_text"],
            processed_document["normalized_text"],
            source,
            sha256,
        ))

        document_id = cursor.lastrowid

        for chunk in processed_document["chunks"]:

            connection.execute("""
                INSERT INTO chunks (
                    document_id,
                    chunk_id,
                    chunk_index,
                    original_text,
                    normalized_text
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                document_id,
                chunk["chunk_id"],
                chunk["chunk_index"],
                chunk["original_text"],
                chunk["text"]
            ))

    return document_id


def get_document_by_sha256(file_hash: str, db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        row = connection.execute("""
            SELECT * FROM documents
            WHERE sha256 = ?
        """, (file_hash,)).fetchone()

    return dict(row) if row else None


def get_document(document_id: int, db_path=DEFAULT_DB_PATH):

    with get_connection(db_path) as connection:

        row = connection.execute("""
            SELECT * FROM documents
            WHERE id = ?
        """, (document_id,)).fetchone()

    return dict(row) if row else None


def get_document_chunks(document_id: int, db_path=DEFAULT_DB_PATH):

    with get_connection(db_path) as connection:

        rows = connection.execute("""
            SELECT * FROM chunks
            WHERE document_id = ?
            ORDER BY chunk_index
        """, (document_id,)).fetchall()

    return [dict(row) for row in rows]

def get_all_chunks(db_path=DEFAULT_DB_PATH):

    with get_connection(db_path) as connection:

        rows = connection.execute("""
            SELECT
                chunks.chunk_id,
                chunks.document_id,
                chunks.chunk_index,
                chunks.original_text,
                chunks.normalized_text,
                documents.document_name,
                documents.language,
                documents.source
            FROM chunks
            INNER JOIN documents
                ON chunks.document_id = documents.id
            ORDER BY documents.id, chunks.chunk_index
        """).fetchall()

    return [dict(row) for row in rows]
