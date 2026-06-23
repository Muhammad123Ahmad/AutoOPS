"""
Knowledge Manager
High-level interface for managing the error knowledge base.
Handles seeding, adding, searching, and maintaining the knowledge base.
"""

from knowledge.vector_store import VectorStore
from knowledge.seed_data import get_seed_data
from auto_ops.utils import setup_logger

logger = setup_logger("auto_ops.knowledge")


class KnowledgeManager:
    """Manages the error-fix knowledge base backed by ChromaDB."""

    def __init__(self):
        self.store = VectorStore()
        logger.info(f"Knowledge Manager initialized | Items: {self.store.get_count()}")

    def seed_if_empty(self) -> int:
        """
        Seed the knowledge base with initial error-fix pairs if it's empty.
        
        Returns:
            Number of items seeded (0 if already populated).
        """
        current_count = self.store.get_count()
        if current_count > 0:
            logger.info(f"Knowledge base already has {current_count} items — skipping seed")
            return 0

        logger.info("Seeding knowledge base with initial error-fix pairs...")
        seed_data = get_seed_data()

        error_texts = [d["error_text"] for d in seed_data]
        fix_texts = [d["fix_text"] for d in seed_data]
        metadatas = []
        for d in seed_data:
            meta = {
                "error_text": d["error_text"],
                "fix_text": d["fix_text"],
                "error_category": d.get("error_category", "general"),
                "pipeline_type": d.get("pipeline_type", "unknown"),
                "tags": ",".join(d.get("tags", [])),
            }
            metadatas.append(meta)

        doc_ids = [f"seed_{i+1}" for i in range(len(seed_data))]
        self.store.add_batch(error_texts, fix_texts, doc_ids, metadatas)

        logger.info(f"Seeded {len(seed_data)} error-fix pairs into knowledge base")
        return len(seed_data)

    def add_error_fix(self, error_text: str, fix_text: str, metadata: dict = None) -> str:
        """Add a new error-fix pair to the knowledge base."""
        return self.store.add_error_fix(error_text, fix_text, metadata=metadata)

    def search_similar(self, error_text: str, top_k: int = None) -> list:
        """Search for similar errors in the knowledge base."""
        return self.store.search_similar(error_text, top_k)

    def get_all_entries(self) -> list:
        """Get all entries in the knowledge base."""
        return self.store.get_all()

    def get_stats(self) -> dict:
        """Get knowledge base statistics."""
        count = self.store.get_count()
        entries = self.store.get_all()
        
        categories = {}
        for entry in entries:
            cat = entry.get("metadata", {}).get("error_category", "unknown")
            categories[cat] = categories.get(cat, 0) + 1

        return {
            "total_entries": count,
            "categories": categories,
        }

    def clear(self):
        """Clear the knowledge base."""
        self.store.clear()
        logger.info("Knowledge base cleared")
