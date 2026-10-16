"""Tests for repository inspection and code extraction."""

import pytest
from pathlib import Path
from src.analysis.repo_inspector import RepoInspector
from src.analysis.code_extractor import CodeExtractor


def test_repo_inspector_nonexistent_path(tmp_path: Path):
    non_existent = tmp_path / "does_not_exist"
    with pytest.raises(FileNotFoundError):
        RepoInspector(non_existent)


def test_repo_inspector_sample_repo(sample_repo_path: Path):
    inspector = RepoInspector(sample_repo_path)
    meta = inspector.inspect()

    assert "FastRetriever" in meta.repo_name
    assert meta.total_files >= 3
    assert meta.primary_language == "Python"
    assert len(meta.dependencies) >= 1
    assert "numpy" in meta.dependencies
    assert meta.has_tests is True
    assert meta.test_files_count >= 1

    # Check discovered symbols
    symbol_names = [s.name for s in meta.symbols]
    assert "MultimodalIndex" in symbol_names
    assert "DocumentEmbedding" in symbol_names


def test_code_extractor_finds_real_code(sample_repo_path: Path):
    extractor = CodeExtractor(sample_repo_path)
    snippet = extractor.extract_key_snippet()

    assert snippet.file_name.endswith(".py")
    assert "class " in snippet.code_text or "def " in snippet.code_text
    assert snippet.start_line > 0
    assert snippet.end_line >= snippet.start_line
    assert snippet.language == "python"


def test_code_extractor_preferred_file(sample_repo_path: Path):
    extractor = CodeExtractor(sample_repo_path)
    snippet = extractor.extract_key_snippet(preferred_file="cli.py")

    assert snippet.file_name == "cli.py"
    assert "typer" in snippet.code_text or "app" in snippet.code_text
