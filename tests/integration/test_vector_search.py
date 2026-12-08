"""Real vector-search tests against Milvus (Lite locally, server in CI)."""
import os
import sys

import numpy as np
import pytest
from pymilvus import Collection, FieldSchema, DataType, utility

DIM = 384  # must match core.database.EMBEDDING_DIM


def _fields(dim):
    return [
        FieldSchema("id", DataType.INT64, is_primary=True, auto_id=False),
        FieldSchema("embedding", DataType.FLOAT_VECTOR, dim=dim),
    ]


def _unit(v):
    v = np.asarray(v, dtype=np.float32)
    return (v / np.linalg.norm(v)).tolist()


def test_embedding_dim_matches_model(milvus):
    assert milvus.EMBEDDING_DIM == DIM


def test_collection_created_with_expected_dim(milvus, collection_name):
    milvus._ensure_collection(collection_name, _fields(DIM), "dim test", DIM)
    assert utility.has_collection(collection_name)
    assert int(milvus._get_dim(collection_name)) == DIM


def test_wrong_dim_collection_is_recreated(milvus, collection_name):
    milvus._ensure_collection(collection_name, _fields(8), "stale", 8)
    assert int(milvus._get_dim(collection_name)) == 8
    milvus._ensure_collection(collection_name, _fields(DIM), "fresh", DIM)
    assert int(milvus._get_dim(collection_name)) == DIM


def test_nearest_vector_comes_back_first(milvus, collection_name):
    milvus._ensure_collection(collection_name, _fields(DIM), "search", DIM)
    col = Collection(collection_name)
    rng = np.random.default_rng(42)
    vectors = [_unit(rng.normal(size=DIM)) for _ in range(20)]
    col.insert([list(range(20)), vectors])
    col.flush()
    col.load()

    query = _unit(np.asarray(vectors[7]) + 0.05 * rng.normal(size=DIM))
    hits = col.search(
        data=[query],
        anns_field="embedding",
        param={"metric_type": "COSINE", "params": {"nprobe": 16}},
        limit=3,
    )[0]

    assert hits[0].id == 7
    assert hits[0].distance > hits[1].distance


LITE_ON_MAC = sys.platform == "darwin" and os.environ.get("PORTAL_MILVUS_URI", "").endswith(".db")


@pytest.mark.skipif(LITE_ON_MAC, reason="faiss (Milvus Lite) and PyTorch crash together on macOS; needs a Milvus server")
def test_semantic_search_returns_relevant_paper(milvus, collection_name):
    """End to end with the real embedder: the right paper must rank first."""
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer("all-MiniLM-L6-v2")
    papers = [
        "Convolutional neural networks for image classification",
        "Crop rotation and soil nitrogen in wheat farming",
        "Monetary policy and inflation in emerging markets",
    ]
    vectors = model.encode(papers, normalize_embeddings=True).tolist()
    assert len(vectors[0]) == DIM

    milvus._ensure_collection(collection_name, _fields(DIM), "semantic", DIM)
    col = Collection(collection_name)
    col.insert([[0, 1, 2], vectors])
    col.flush()
    col.load()

    query = model.encode(
        ["deep learning to recognise objects in photos"], normalize_embeddings=True
    ).tolist()
    hits = col.search(
        data=query,
        anns_field="embedding",
        param={"metric_type": "COSINE", "params": {"nprobe": 16}},
        limit=3,
    )[0]

    assert hits[0].id == 0
