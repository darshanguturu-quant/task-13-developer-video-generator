"""Slide renderer package and unified scene dispatcher."""

from PIL import Image
from src.storyboard.models import Scene, SceneType
from src.renderer.canvas import BaseCanvas, get_font
from src.renderer.title_slide import TitleSlideRenderer
from src.renderer.architecture_slide import ArchitectureSlideRenderer
from src.renderer.code_slide import CodeSlideRenderer
from src.renderer.terminal_slide import TerminalSlideRenderer
from src.renderer.summary_slide import TestsSlideRenderer, SummarySlideRenderer


class SlideRenderer:
    """Unified dispatcher for rendering 1080p slide images for any Scene."""

    def __init__(self):
        self.title_renderer = TitleSlideRenderer()
        self.arch_renderer = ArchitectureSlideRenderer()
        self.code_renderer = CodeSlideRenderer()
        self.term_renderer = TerminalSlideRenderer()
        self.tests_renderer = TestsSlideRenderer()
        self.summary_renderer = SummarySlideRenderer()

    def render_scene(self, scene: Scene) -> Image.Image:
        """Render the given Scene into a PIL Image."""
        if scene.scene_type == SceneType.TITLE:
            return self.title_renderer.render(scene)
        elif scene.scene_type == SceneType.ARCHITECTURE:
            return self.arch_renderer.render(scene)
        elif scene.scene_type == SceneType.CODE:
            return self.code_renderer.render(scene)
        elif scene.scene_type == SceneType.TERMINAL:
            return self.term_renderer.render(scene)
        elif scene.scene_type == SceneType.TESTS:
            return self.tests_renderer.render(scene)
        elif scene.scene_type == SceneType.SUMMARY:
            return self.summary_renderer.render(scene)
        else:
            return self.title_renderer.render(scene)


__all__ = [
    "SlideRenderer",
    "BaseCanvas",
    "get_font",
    "TitleSlideRenderer",
    "ArchitectureSlideRenderer",
    "CodeSlideRenderer",
    "TerminalSlideRenderer",
    "TestsSlideRenderer",
    "SummarySlideRenderer",
]
