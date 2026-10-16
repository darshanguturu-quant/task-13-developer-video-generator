"""Pytest fixtures for Developer Video Generator tests."""

import pytest
from pathlib import Path
from src.analysis.repo_inspector import RepoInspector, RepoMetadata
from src.analysis.code_extractor import CodeExtractor, CodeSnippet
from src.storyboard.builder import StoryboardBuilder
from src.storyboard.models import Storyboard
from src.config import DATA_DIR


@pytest.fixture
def sample_repo_path() -> Path:
    """Path to the built-in sample repository."""
    return DATA_DIR / "sample_repo"


@pytest.fixture
def sample_metadata(sample_repo_path: Path) -> RepoMetadata:
    """Inspected metadata of sample repository."""
    inspector = RepoInspector(sample_repo_path)
    return inspector.inspect()


@pytest.fixture
def sample_snippet(sample_repo_path: Path) -> CodeSnippet:
    """Extracted code snippet from sample repository."""
    extractor = CodeExtractor(sample_repo_path)
    return extractor.extract_key_snippet()


@pytest.fixture
def sample_storyboard(sample_metadata: RepoMetadata, sample_snippet: CodeSnippet) -> Storyboard:
    """Grounded 6-scene storyboard."""
    builder = StoryboardBuilder()
    return builder.build_storyboard(sample_metadata, sample_snippet)
