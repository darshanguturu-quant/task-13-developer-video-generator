"""Unit tests for sample FastRetriever."""

import pytest
from src.core_engine import MultimodalIndex


def test_index_and_search():
    idx = MultimodalIndex(dimension=4)
    idx.add_document("doc1", [1.0, 0.0, 0.0, 0.0], {"title": "Scene 1"})
    idx.add_document("doc2", [0.0, 1.0, 0.0, 0.0], {"title": "Scene 2"})

    results = idx.search([1.0, 0.0, 0.0, 0.0], top_k=1)
    assert len(results) == 1
    assert results[0]["doc_id"] == "doc1"
    assert pytest.approx(results[0]["score"], 0.01) == 1.0
