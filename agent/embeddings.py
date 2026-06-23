"""
Embedding Generator
Generates vector embeddings from text using sentence-transformers (local, free).
"""

from sentence_transformers import SentenceTransformer
from auto_ops.utils import setup_logger
import config

logger = setup_logger("auto_ops.embeddings")


class EmbeddingGenerator:
    """Generates text embeddings using a local sentence-transformer model."""

    def __init__(self, model_name: str = None):
        self.model_name = model_name or config.EMBEDDING_MODEL
        logger.info(f"Loading embedding model: {self.model_name}...")
        self.model = SentenceTransformer(self.model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        logger.info(f"Embedding model loaded | Dimension: {self.dimension}")

    def embed_text(self, text: str) -> list:
        """
        Generate an embedding vector for a single text string.

        Args:
            text: The text to embed.

        Returns:
            A list of floats representing the embedding vector.
        """
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def embed_batch(self, texts: list) -> list:
        """
        Generate embeddings for a batch of texts.

        Args:
            texts: List of text strings.

        Returns:
            List of embedding vectors (each a list of floats).
        """
        embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
        return [e.tolist() for e in embeddings]
