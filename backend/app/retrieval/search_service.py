
from backend.app.document_processing.storage import get_all_chunks
from backend.app.retrieval.bm25_search import BM25Search


class SearchService:

    def __init__(self, db_path):
        self.db_path = db_path
        self.bm25 = BM25Search()
        self.indexed_chunks = 0

    def refresh_index(self):
        """
        Load saved database chunks and rebuild BM25 index.
        """

        chunks = get_all_chunks(self.db_path)

        if not chunks:
            # Prevent stale search results
            self.bm25 = BM25Search()
            self.indexed_chunks = 0

            raise ValueError(
                "No document chunks found in database"
            )

        documents = []

        for chunk in chunks:

            documents.append({
                "chunk_id": chunk["chunk_id"],
                "document_id": chunk["document_id"],
                "document_name": chunk["document_name"],
                "language": chunk["language"],
                "text": chunk["normalized_text"],
                "original_text": chunk["original_text"],
                "chunk_index": chunk["chunk_index"]
            })

        # Build a new index before replacing the existing one
        new_bm25 = BM25Search()
        new_bm25.fit(documents)

        self.bm25 = new_bm25
        self.indexed_chunks = len(documents)

        return self.indexed_chunks

    def search(self, query: str, top_k: int = 5):
        """
        Search indexed database chunks.
        """

        return self.bm25.search(query, top_k)
