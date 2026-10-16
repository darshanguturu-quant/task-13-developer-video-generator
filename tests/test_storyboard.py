"""Tests for storyboard models, builder, and duration guardrail limits."""

import pytest
from src.storyboard.models import Scene, SceneType, Storyboard
from src.storyboard.builder import StoryboardBuilder
from src.config import MAX_VIDEO_DURATION_SECONDS, HARD_DURATION_LIMIT


def test_storyboard_builder_scene_structure(sample_storyboard: Storyboard):
    assert len(sample_storyboard.scenes) == 6
    assert sample_storyboard.total_duration <= MAX_VIDEO_DURATION_SECONDS
    assert sample_storyboard.total_duration < HARD_DURATION_LIMIT

    types = [s.scene_type for s in sample_storyboard.scenes]
    assert types == [
        SceneType.TITLE,
        SceneType.ARCHITECTURE,
        SceneType.CODE,
        SceneType.TERMINAL,
        SceneType.TESTS,
        SceneType.SUMMARY,
    ]


def test_storyboard_guardrail_duration_exceeded():
    # Construct an oversized storyboard
    scenes = [
        Scene(
            scene_id=f"scene_{i}",
            scene_number=i,
            scene_type=SceneType.TITLE,
            title=f"Scene {i}",
            narration_text="Long scene description",
            duration_seconds=12.0,
        )
        for i in range(6)
    ]
    # Total = 72.0s, which exceeds MAX_VIDEO_DURATION_SECONDS (58.0s)
    sb = Storyboard(repo_name="Test", repo_description="Test", scenes=scenes)
    with pytest.raises(ValueError, match="exceeds guardrail limit"):
        sb.compute_total_duration()


def test_scene_duration_validation():
    # Too short (< 2.0s)
    with pytest.raises(ValueError, match="too short"):
        Scene(
            scene_id="s1",
            scene_number=1,
            scene_type=SceneType.TITLE,
            title="Short",
            narration_text="test",
            duration_seconds=1.0,
        )

    # Too long (> 20.0s)
    with pytest.raises(ValueError, match="too long"):
        Scene(
            scene_id="s2",
            scene_number=1,
            scene_type=SceneType.TITLE,
            title="Long",
            narration_text="test",
            duration_seconds=25.0,
        )


def test_storyboard_scene_count_validation():
    # Less than 5 scenes
    scenes = [
        Scene(
            scene_id=f"scene_{i}",
            scene_number=i,
            scene_type=SceneType.TITLE,
            title=f"Scene {i}",
            narration_text="test",
            duration_seconds=5.0,
        )
        for i in range(3)
    ]
    with pytest.raises(ValueError, match="must contain between"):
        Storyboard(repo_name="Test", repo_description="Test", scenes=scenes)
