"""Core multimodal vector retrieval engine implementation."""

from typing import Dict, List, Optional
import numpy as np
from pydantic import BaseModel, Field


class DocumentEmbedding(BaseModel):
    doc_id: str
    vector: List[float]
    metadata: Dict[str, str] = Field(default_factory=dict)


class MultimodalIndex:
    """In-memory index supporting cosine similarity nearest neighbor search."""

    def __init__(self, dimension: int = 128):
        self.dimension = dimension
        self.documents: Dict[str, DocumentEmbedding] = {}
        self._matrix: Optional[np.ndarray] = None
        self._doc_ids: List[str] = []

    def add_document(self, doc_id: str, vector: List[float], metadata: Optional[Dict[str, str]] = None) -> None:
        """Add embedding vector to the index."""
        if len(vector) != self.dimension:
            raise ValueError(f"Vector length {len(vector)} does not match dimension {self.dimension}")
        self.documents[doc_id] = DocumentEmbedding(
            doc_id=doc_id,
            vector=vector,
            metadata=metadata or {},
        )
        self._doc_ids.append(doc_id)
        self._matrix = None  # Invalidate cached matrix

    def search(self, query_vector: List[float], top_k: int = 5) -> List[Dict[str, float]]:
        """Perform vectorized cosine similarity retrieval."""
        if not self.documents:
            return []

        if self._matrix is None:
            self._matrix = np.array([doc.vector for doc in self.documents.values()], dtype=np.float32)
            # Normalize matrix rows
            norms = np.linalg.norm(self._matrix, axis=1, keepdims=True)
            norms[norms == 0] = 1e-10
            self._matrix = self._matrix / norms

        q = np.array(query_vector, dtype=np.float32)
        q_norm = np.linalg.norm(q)
        if q_norm > 0:
            q = q / q_norm

        scores = np.dot(self._matrix, q)
        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            doc_id = self._doc_ids[idx]
            results.append({
                "doc_id": doc_id,
                "score": float(scores[idx]),
                "metadata": self.documents[doc_id].metadata,
            })
        return results
