"""Tests for MoviePy video assembly and duration validation."""

import pytest
from pathlib import Path
from src.storyboard.models import Scene, SceneType, Storyboard
from src.video.assembler import VideoAssembler
from src.video.validator import (
    VideoValidator,
    DurationExceededError,
    InvalidResolutionError,
    VideoValidationError,
)


def test_video_validator_nonexistent(tmp_path: Path):
    val = VideoValidator()
    with pytest.raises(FileNotFoundError):
        val.validate(tmp_path / "missing.mp4")


def test_video_assembler_and_validator(tmp_path: Path):
    # Create a 5-scene compact storyboard for fast test execution
    scenes = [
        Scene(
            scene_id=f"test_scene_{i}",
            scene_number=i + 1,
            scene_type=SceneType.TITLE if i == 0 else SceneType.SUMMARY,
            title=f"Test Scene {i+1}",
            narration_text=f"Quick audio for scene {i+1}.",
            duration_seconds=2.0,
            visual_props={"repo_name": "TestRepo", "summary": "Fast video assembly"},
        )
        for i in range(5)
    ]
    sb = Storyboard(repo_name="TestRepo", repo_description="Unit Test Repo", scenes=scenes)
    sb.compute_total_duration()

    out_mp4 = tmp_path / "test_output.mp4"
    assembler = VideoAssembler(fps=10)  # Use 10 fps for super fast unit test
    res_path = assembler.assemble(sb, out_mp4, workdir=tmp_path / "scratch")

    assert res_path.is_file()
    assert res_path.stat().st_size > 1000

    # Validate output
    val = VideoValidator(expected_fps=10)
    report = val.validate(res_path)
    assert report["valid"] is True
    assert report["duration_seconds"] < 60.0
    assert report["resolution"] == "1920x1080"
