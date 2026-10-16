"""System configuration, color palettes, typography, and guardrail limits for Developer Video Generator."""

import os
from pathlib import Path
from typing import Dict, Tuple

# Video Geometry & Timing
CANVAS_WIDTH: int = 1920
CANVAS_HEIGHT: int = 1080
VIDEO_FPS: int = 30

# Hard Guardrail Ceilings
MAX_VIDEO_DURATION_SECONDS: float = 58.0
HARD_DURATION_LIMIT: float = 60.0
TARGET_VIDEO_DURATION_SECONDS: float = 50.0
MIN_SCENE_COUNT: int = 5
MAX_SCENE_COUNT: int = 7

# Narration Pacing (Words Per Minute)
TARGET_WPM: int = 165
WORDS_PER_SECOND: float = TARGET_WPM / 60.0

# Dark Developer Color Palette (RGB Tuples)
PALETTE: Dict[str, Tuple[int, int, int]] = {
    "bg": (13, 17, 23),             # Slate Black (#0d1117)
    "bg_subtle": (22, 27, 34),      # Card Surface (#161b22)
    "bg_elevated": (33, 38, 45),    # Elevated Panel (#21262d)
    "border": (48, 54, 61),         # Hairline Border (#30363d)
    "border_bright": (110, 118, 129),
    "text_primary": (240, 246, 252),# Crisp White (#f0f6fc)
    "text_muted": (139, 148, 158),  # Cool Gray (#8b949e)
    "accent_blue": (88, 166, 255),  # Electric Blue (#58a6ff)
    "accent_green": (63, 185, 80),  # Emerald (#3fb950)
    "accent_purple": (188, 140, 255),# Vivid Lavender (#bc8cff)
    "accent_amber": (210, 153, 34), # Warm Amber (#d29922)
    "accent_red": (248, 81, 73),    # Crimson (#f85149)
    "terminal_bg": (10, 12, 16),    # Deep Terminal Black (#0a0c10)
    "subtitle_bg": (15, 23, 42),    # Subtitle Overlay (#0f172a)
}

# Terminal Window Buttons (macOS / Linux Window Chrome)
WINDOW_BUTTONS: Dict[str, Tuple[int, int, int]] = {
    "close": (255, 95, 86),
    "minimize": (255, 189, 46),
    "maximize": (39, 201, 63),
}

# Directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "output"
DATA_DIR = PROJECT_ROOT / "data"
CACHE_DIR = PROJECT_ROOT / ".cache"
