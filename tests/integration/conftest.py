"""Integration tests: real Milvus, no mocks.

Locally they use a throwaway Milvus Lite file. In CI the workflow sets
PORTAL_MILVUS_URI=http://localhost:19530 so they hit a real Milvus server.
"""
import os
import uuid

os.environ.setdefault("PORTAL_MILVUS_URI", "./milvus_test.db")

import pytest  # noqa: E402
from pymilvus import utility  # noqa: E402

from core import database  # noqa: E402


@pytest.fixture(scope="session")
def milvus():
    database._connect_milvus()
    yield database


@pytest.fixture
def collection_name(milvus):
    name = f"test_{uuid.uuid4().hex[:8]}"
    yield name
    if utility.has_collection(name):
        utility.drop_collection(name)
