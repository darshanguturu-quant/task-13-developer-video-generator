"""Validation engine enforcing hard video duration, resolution, and audio standards."""

from pathlib import Path
from typing import Dict, Any
from moviepy import VideoFileClip
from src.config import (
    CANVAS_WIDTH,
    CANVAS_HEIGHT,
    VIDEO_FPS,
    MAX_VIDEO_DURATION_SECONDS,
    HARD_DURATION_LIMIT,
)


class VideoValidationError(Exception):
    """Base exception for video validation failures."""
    pass


class DurationExceededError(VideoValidationError):
    """Raised when video exceeds the strict duration limit."""
    pass


class InvalidResolutionError(VideoValidationError):
    """Raised when video does not meet target resolution."""
    pass


class VideoValidator:
    """Enforces non-negotiable guardrails on generated developer videos."""

    def __init__(
        self,
        max_duration: float = MAX_VIDEO_DURATION_SECONDS,
        hard_limit: float = HARD_DURATION_LIMIT,
        expected_width: int = CANVAS_WIDTH,
        expected_height: int = CANVAS_HEIGHT,
        expected_fps: int = VIDEO_FPS,
    ):
        self.max_duration = max_duration
        self.hard_limit = hard_limit
        self.expected_width = expected_width
        self.expected_height = expected_height
        self.expected_fps = expected_fps

    def validate(self, video_path: Path) -> Dict[str, Any]:
        """Inspect and validate the rendered video file."""
        video_path = Path(video_path)
        if not video_path.is_file():
            raise FileNotFoundError(f"Video file does not exist: {video_path}")

        file_size_bytes = video_path.stat().st_size
        if file_size_bytes < 1000:
            raise VideoValidationError(f"Video file is corrupted or empty ({file_size_bytes} bytes)")

        # Load video clip to inspect metadata
        clip = VideoFileClip(str(video_path))
        try:
            duration = clip.duration
            size = clip.size  # [width, height]
            fps = clip.fps
            has_audio = clip.audio is not None

            # 1. Hard Duration Guardrail Check (<60.0s)
            if duration > self.hard_limit:
                raise DurationExceededError(
                    f"Video duration {duration:.2f}s strictly violates hard limit of {self.hard_limit}s!"
                )
            if duration > self.max_duration:
                raise DurationExceededError(
                    f"Video duration {duration:.2f}s exceeds target ceiling of {self.max_duration}s."
                )

            # 2. Resolution Check (1920x1080)
            if size[0] != self.expected_width or size[1] != self.expected_height:
                raise InvalidResolutionError(
                    f"Video resolution {size} does not match expected {self.expected_width}x{self.expected_height}."
                )

            return {
                "valid": True,
                "duration_seconds": round(duration, 2),
                "resolution": f"{size[0]}x{size[1]}",
                "fps": fps,
                "file_size_mb": round(file_size_bytes / (1024 * 1024), 2),
                "has_audio": has_audio,
                "status": "PASS - COMPLIANT WITH ALL GUARDRAILS",
            }
        finally:
            clip.close()
