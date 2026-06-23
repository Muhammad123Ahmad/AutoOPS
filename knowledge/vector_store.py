"""
ChromaDB Vector Store
Handles storage and retrieval of error embeddings using ChromaDB.
"""

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from auto_ops.utils import setup_logger
import config

logger = setup_logger("auto_ops.vector_store")


class VectorStore:
    """ChromaDB-based vector store for error knowledge base."""

    def __init__(self, persist_dir: str = None, collection_name: str = None):
        self.persist_dir = persist_dir or config.CHROMA_PERSIST_DIR
        self.collection_name = collection_name or config.CHROMA_COLLECTION_NAME

        # Initialize embedding function
        self.embedding_function = SentenceTransformerEmbeddingFunction(
            model_name=config.EMBEDDING_MODEL
        )

        # Initialize ChromaDB with persistence
        logger.info(f"Initializing ChromaDB | Path: {self.persist_dir}")
        self.client = chromadb.PersistentClient(path=self.persist_dir)

        # Get or create the collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_function,
            metadata={"description": "Auto-Ops error knowledge base"},
        )
        logger.info(
            f"Collection '{self.collection_name}' ready | "
            f"Documents: {self.collection.count()}"
        )

    def add_error_fix(
        self,
        error_text: str,
        fix_text: str,
        doc_id: str = None,
        metadata: dict = None,
    ) -> str:
        """
        Add an error-fix pair to the knowledge base.

        Args:
            error_text: Description of the error.
            fix_text: How to fix this error.
            doc_id: Optional unique ID. Auto-generated if not provided.
            metadata: Optional metadata (pipeline_type, error_category, tags).

        Returns:
            The document ID.
        """
        if doc_id is None:
            doc_id = f"error_{self.collection.count() + 1}"

        # Store both error and fix as the document, error text for embedding
        combined_doc = f"ERROR: {error_text}\nFIX: {fix_text}"

        meta = metadata or {}
        meta["error_text"] = error_text
        meta["fix_text"] = fix_text

        self.collection.add(
            documents=[combined_doc],
            ids=[doc_id],
            metadatas=[meta],
        )

        logger.info(f"Added to knowledge base | ID: {doc_id}")
        return doc_id

    def add_batch(
        self,
        error_texts: list,
        fix_texts: list,
        doc_ids: list = None,
        metadatas: list = None,
    ) -> list:
        """Add multiple error-fix pairs at once."""
        count = self.collection.count()
        if doc_ids is None:
            doc_ids = [f"error_{count + i + 1}" for i in range(len(error_texts))]

        documents = [
            f"ERROR: {e}\nFIX: {f}" for e, f in zip(error_texts, fix_texts)
        ]

        if metadatas is None:
            metadatas = [
                {"error_text": e, "fix_text": f}
                for e, f in zip(error_texts, fix_texts)
            ]
        else:
            for i, meta in enumerate(metadatas):
                meta["error_text"] = error_texts[i]
                meta["fix_text"] = fix_texts[i]

        self.collection.add(
            documents=documents,
            ids=doc_ids,
            metadatas=metadatas,
        )

        logger.info(f"Batch added {len(doc_ids)} items to knowledge base")
        return doc_ids

    def search_similar(self, query_text: str, top_k: int = None) -> list:
        """
        Search for the most similar errors in the knowledge base.

        Args:
            query_text: The error text to search for.
            top_k: Number of results to return.

        Returns:
            List of dicts with keys: error_text, fix_text, similarity_score, metadata.
        """
        top_k = top_k or config.SIMILARITY_TOP_K

        # Don't search if collection is empty
        if self.collection.count() == 0:
            logger.warning("Knowledge base is empty — no similar errors found")
            return []

        # Ensure top_k doesn't exceed collection size
        actual_k = min(top_k, self.collection.count())

        results = self.collection.query(
            query_texts=[query_text],
            n_results=actual_k,
            include=["documents", "metadatas", "distances"],
        )

        similar_errors = []
        if results and results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                meta = results["metadatas"][0][i] if results["metadatas"] else {}
                distance = results["distances"][0][i] if results["distances"] else 1.0

                # ChromaDB returns L2 distance; convert to similarity score (0-1)
                similarity = max(0.0, 1.0 - (distance / 2.0))

                similar_errors.append({
                    "error_text": meta.get("error_text", ""),
                    "fix_text": meta.get("fix_text", ""),
                    "similarity_score": round(similarity, 3),
                    "metadata": meta,
                })

        logger.info(f"Found {len(similar_errors)} similar errors")
        return similar_errors

    def get_count(self) -> int:
        """Return the number of items in the knowledge base."""
        return self.collection.count()

    def get_all(self) -> list:
        """Return all items in the knowledge base."""
        if self.collection.count() == 0:
            return []
        
        results = self.collection.get(include=["documents", "metadatas"])
        items = []
        for i in range(len(results["ids"])):
            meta = results["metadatas"][i] if results["metadatas"] else {}
            items.append({
                "id": results["ids"][i],
                "error_text": meta.get("error_text", ""),
                "fix_text": meta.get("fix_text", ""),
                "metadata": meta,
            })
        return items

    def clear(self):
        """Clear all data from the knowledge base."""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "Auto-Ops error knowledge base"},
        )
        logger.info("Knowledge base cleared")
