
import sqlite3

from backend.app.document_processing.storage import DEFAULT_DB_PATH


def migrate_chunk_ids():

    connection = sqlite3.connect(DEFAULT_DB_PATH)

    try:
        connection.execute("BEGIN")

        rows = connection.execute("""
            SELECT
                chunks.id,
                chunks.chunk_id,
                documents.document_name
            FROM chunks
            INNER JOIN documents
                ON chunks.document_id = documents.id
        """).fetchall()

        updated = 0

        for row_id, old_chunk_id, document_name in rows:

            new_chunk_id = f"{document_name}_chunk_1"

            # Existing chunk_index is zero-based.
            chunk_index = connection.execute(
                "SELECT chunk_index FROM chunks WHERE id = ?",
                (row_id,)
            ).fetchone()[0]

            new_chunk_id = (
                f"{document_name}_chunk_{chunk_index + 1}"
            )

            if old_chunk_id != new_chunk_id:

                connection.execute("""
                    UPDATE chunks
                    SET chunk_id = ?
                    WHERE id = ?
                """, (new_chunk_id, row_id))

                updated += 1

        connection.commit()

        print("Migration completed successfully!")
        print("Total records checked:", len(rows))
        print("Total records updated:", updated)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_chunk_ids()
