"""Tests for 1080p slide canvas rendering."""

from src.renderer import SlideRenderer
from src.storyboard.models import Storyboard
from src.config import CANVAS_WIDTH, CANVAS_HEIGHT


def test_render_all_storyboard_scenes(sample_storyboard: Storyboard):
    renderer = SlideRenderer()

    for scene in sample_storyboard.scenes:
        img = renderer.render_scene(scene)
        assert img is not None
        assert img.size == (CANVAS_WIDTH, CANVAS_HEIGHT)
        assert img.mode == "RGB"
