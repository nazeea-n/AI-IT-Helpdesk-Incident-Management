"""
Unit tests for Similarity Engine.
"""

import pytest
import tempfile
import os
import gc
from app.similarity_engine import SimilarityEngine
from app.database import init_db, seed_sample_tickets


@pytest.fixture
def temp_db():
    tmp_dir = tempfile.mkdtemp()
    db_path = os.path.join(tmp_dir, "test_similarity.db")
    init_db(db_path)
    seed_sample_tickets(db_path)
    yield db_path
    # Explicit garbage collection to close unreferenced SQLite connection handles before cleanup
    gc.collect()
    try:
        if os.path.exists(db_path):
            os.remove(db_path)
        if os.path.exists(tmp_dir):
            os.rmdir(tmp_dir)
    except OSError:
        pass


def test_find_similar_vpn_ticket(temp_db):
    engine = SimilarityEngine(threshold=0.40)
    results = engine.find_similar_tickets(
        "GlobalProtect VPN connection drops repeatedly",
        "VPN disconnects every 5 minutes when accessing internal server",
        db_path=temp_db
    )

    assert len(results) > 0
    top_match = results[0]
    assert "VPN" in top_match["title"] or "Network" in top_match["category"]
    assert top_match["similarity_pct"] >= 30.0


def test_similarity_threshold_filtering(temp_db):
    high_threshold_engine = SimilarityEngine(threshold=0.99)
    results = high_threshold_engine.find_similar_tickets(
        "Random uncommon issue text xyz123",
        "Description with completely unrelated contents qwerty",
        db_path=temp_db
    )

    # Above threshold items should be empty or have is_above_threshold=False
    above_thresh = [r for r in results if r["is_above_threshold"]]
    assert len(above_thresh) == 0
