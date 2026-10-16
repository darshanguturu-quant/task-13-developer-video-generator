"""Tests for Typer CLI commands."""

from pathlib import Path
from typer.testing import CliRunner
from src.main import app

runner = CliRunner()


def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Developer Video Generator" in result.output
    assert "generate" in result.output
    assert "storyboard" in result.output
    assert "search" in result.output
    assert "demo" in result.output


def test_cli_storyboard(tmp_path: Path):
    out_json = tmp_path / "storyboard.json"
    result = runner.invoke(app, ["storyboard", "--output", str(out_json)])
    assert result.exit_code == 0
    assert out_json.is_file()
    assert out_json.stat().st_size > 100
