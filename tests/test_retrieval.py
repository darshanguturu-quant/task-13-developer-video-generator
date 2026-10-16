"""Tests for video indexing and search retrieval engine."""

from pathlib import Path
from src.retrieval.indexer import VideoIndexer
from src.retrieval.search_engine import VideoSearchEngine, format_timestamp
from src.storyboard.models import Storyboard


def test_format_timestamp():
    assert format_timestamp(0.0) == "00:00"
    assert format_timestamp(16.5) == "00:16"
    assert format_timestamp(65.0) == "01:05"


def test_video_indexer_and_search(sample_storyboard: Storyboard, tmp_path: Path):
    indexer = VideoIndexer()
    video_dummy = tmp_path / "mock.mp4"
    index_out = tmp_path / "index.json"

    vindex = indexer.index_video(sample_storyboard, video_dummy, index_out)

    assert index_out.is_file()
    assert vindex.scene_count == 6
    assert vindex.total_duration_seconds > 0.0
    assert len(vindex.inverted_index) > 5

    # Test Search Engine
    searcher = VideoSearchEngine(index_out)

    # Search for "architecture"
    res1 = searcher.search("architecture")
    assert res1.total_matches > 0
    assert "Architecture" in res1.matches[0].title

    # Search for "terminal"
    res2 = searcher.search("terminal simulation")
    assert res2.total_matches > 0
    assert "Terminal" in res2.matches[0].title or "Command Line" in res2.matches[0].title

    # Search for empty query
    res3 = searcher.search("   ")
    assert res3.total_matches == 0
