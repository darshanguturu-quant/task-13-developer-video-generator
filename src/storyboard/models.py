"""Data models for Storyboard, Scenes, and Multimodal Video Index."""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator
from src.config import MAX_VIDEO_DURATION_SECONDS, HARD_DURATION_LIMIT, MIN_SCENE_COUNT, MAX_SCENE_COUNT


class SceneType(str, Enum):
    TITLE = "TITLE"
    ARCHITECTURE = "ARCHITECTURE"
    CODE = "CODE"
    TERMINAL = "TERMINAL"
    TESTS = "TESTS"
    SUMMARY = "SUMMARY"


class Scene(BaseModel):
    """A single storyboard scene."""
    scene_id: str
    scene_number: int
    scene_type: SceneType
    title: str
    subtitle: Optional[str] = None
    narration_text: str
    duration_seconds: float = Field(gt=0.0, description="Duration in seconds")
    visual_props: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("duration_seconds")
    @classmethod
    def validate_scene_duration(cls, v: float) -> float:
        if v < 2.0:
            raise ValueError(f"Scene duration {v}s is too short (min 2.0s)")
        if v > 20.0:
            raise ValueError(f"Scene duration {v}s is too long (max 20.0s)")
        return round(v, 2)


class Storyboard(BaseModel):
    """The complete grounded storyboard for video rendering."""
    repo_name: str
    repo_description: str
    scenes: List[Scene]
    total_duration: float = Field(default=0.0)
    created_at: Optional[str] = None

    @field_validator("scenes")
    @classmethod
    def validate_scene_count(cls, scenes: List[Scene]) -> List[Scene]:
        count = len(scenes)
        if count < MIN_SCENE_COUNT or count > MAX_SCENE_COUNT:
            raise ValueError(
                f"Storyboard must contain between {MIN_SCENE_COUNT} and {MAX_SCENE_COUNT} scenes (received {count})"
            )
        return scenes

    def compute_total_duration(self) -> float:
        total = sum(s.duration_seconds for s in self.scenes)
        if total > MAX_VIDEO_DURATION_SECONDS:
            raise ValueError(
                f"Total storyboard duration {total:.2f}s exceeds guardrail limit of {MAX_VIDEO_DURATION_SECONDS}s "
                f"(Hard limit is {HARD_DURATION_LIMIT}s)"
            )
        self.total_duration = round(total, 2)
        return self.total_duration


class SceneIndexEntry(BaseModel):
    """Metadata entry for multimodal video retrieval."""
    scene_id: str
    scene_number: int
    scene_type: SceneType
    title: str
    start_time: float
    end_time: float
    narration_text: str
    code_symbols: List[str] = Field(default_factory=list)
    search_tokens: List[str] = Field(default_factory=list)


class VideoIndex(BaseModel):
    """Comprehensive index for seeking and semantic retrieval."""
    repo_name: str
    video_path: str
    total_duration_seconds: float
    scene_count: int
    scenes: List[SceneIndexEntry]
    inverted_index: Dict[str, List[int]] = Field(default_factory=dict)


class SearchMatch(BaseModel):
    """A single matched scene from query."""
    scene_id: str
    scene_number: int
    scene_type: SceneType
    title: str
    start_time: float
    end_time: float
    timestamp_formatted: str
    narration_snippet: str
    relevance_score: float


class SearchResult(BaseModel):
    """Overall search response."""
    query: str
    total_matches: int
    matches: List[SearchMatch]
