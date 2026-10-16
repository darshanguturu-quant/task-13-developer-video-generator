"""Base 1080p canvas and styling framework for Developer Video Generator."""

import os
from pathlib import Path
from typing import List, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont
from src.config import (
    CANVAS_WIDTH,
    CANVAS_HEIGHT,
    PALETTE,
    WINDOW_BUTTONS,
)


def get_font(size: int = 24, bold: bool = False, mono: bool = False) -> ImageFont.ImageFont:
    """Load system font with cross-platform fallbacks."""
    # Common font search paths
    font_candidates = []
    if mono:
        font_candidates = [
            "consola.ttf", "consolas.ttf", "cour.ttf", "courier.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/System/Library/Fonts/Menlo.ttc",
        ]
    elif bold:
        font_candidates = [
            "segoeuib.ttf", "arialbd.ttf", "calibrib.ttf", "DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/HelveticaNeue-Bold.otf",
        ]
    else:
        font_candidates = [
            "segoeui.ttf", "arial.ttf", "calibri.ttf", "DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/HelveticaNeue.otf",
        ]

    for name in font_candidates:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue

    # Fallback to default
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        return ImageFont.load_default()


class BaseCanvas:
    """Provides the 1920x1080 Full HD dark mode canvas, chrome, and lower thirds."""

    def __init__(self, scene_title: str, subtitle_text: str):
        self.width = CANVAS_WIDTH
        self.height = CANVAS_HEIGHT
        self.scene_title = scene_title
        self.subtitle_text = subtitle_text

        # Create base RGBA surface
        self.image = Image.new("RGB", (self.width, self.height), color=PALETTE["bg"])
        self.draw = ImageDraw.Draw(self.image)
        self._render_background_pattern()
        self._render_header_chrome()
        self._render_lower_third_subtitles()

    def _render_background_pattern(self) -> None:
        """Render subtle background dot grid for a modern developer UI feel."""
        grid_spacing = 48
        dot_color = (25, 33, 44)
        for x in range(24, self.width, grid_spacing):
            for y in range(80, self.height - 140, grid_spacing):
                self.draw.point((x, y), fill=dot_color)

    def _render_header_chrome(self) -> None:
        """Render top navigation header and macOS/Linux window controls."""
        header_height = 68
        self.draw.rectangle([0, 0, self.width, header_height], fill=PALETTE["bg_subtle"])
        self.draw.line([(0, header_height), (self.width, header_height)], fill=PALETTE["border"], width=2)

        # Window control dots
        dot_y = header_height // 2
        start_x = 40
        spacing = 22
        radius = 7

        for i, (btn_name, color) in enumerate(WINDOW_BUTTONS.items()):
            cx = start_x + (i * spacing)
            self.draw.ellipse([cx - radius, dot_y - radius, cx + radius, dot_y + radius], fill=color)

        # Breadcrumb Title
        font_title = get_font(size=22, bold=True)
        font_muted = get_font(size=20)
        prefix = "AIntropy Video Engine  /  "
        self.draw.text((start_x + 80, dot_y - 12), prefix, font=font_muted, fill=PALETTE["text_muted"])

        prefix_width = int(font_muted.getlength(prefix)) if hasattr(font_muted, "getlength") else 240
        self.draw.text((start_x + 80 + prefix_width, dot_y - 13), self.scene_title, font=font_title, fill=PALETTE["accent_blue"])

        # Right-side spec badges
        badge_font = get_font(size=16, mono=True)
        badge_text = "1080p | 30 FPS | <60s Hard Limit"
        bw = int(badge_font.getlength(badge_text)) if hasattr(badge_font, "getlength") else 260
        bx = self.width - bw - 48
        self.draw_badge(bx, dot_y - 14, badge_text, font=badge_font, border_color=PALETTE["border_bright"], text_color=PALETTE["text_muted"])

    def _render_lower_third_subtitles(self) -> None:
        """Render accessibility-compliant, high-contrast lower-third subtitle bar."""
        bar_height = 96
        bar_y = self.height - bar_height - 24
        bar_x = 60
        bar_w = self.width - 120

        # Subtitle container with dark slate fill and blue glow border
        self.draw_rounded_rect(
            [bar_x, bar_y, bar_x + bar_w, bar_y + bar_height],
            radius=14,
            fill=PALETTE["subtitle_bg"],
            outline=PALETTE["border_bright"],
            width=2,
        )

        # CC Badge
        cc_font = get_font(size=16, bold=True, mono=True)
        self.draw_badge(bar_x + 24, bar_y + 18, "CC", font=cc_font, bg=PALETTE["accent_blue"], text_color=(0, 0, 0))

        # Narration subtitle text
        text_font = get_font(size=22, bold=False)
        tx = bar_x + 84
        ty = bar_y + 18

        # Wrap text if long
        wrapped_lines = self._wrap_text(self.subtitle_text, max_chars=110)
        for i, line in enumerate(wrapped_lines[:2]):
            self.draw.text((tx, ty + (i * 28)), line, font=text_font, fill=PALETTE["text_primary"])

    def draw_rounded_rect(
        self,
        box: List[int],
        radius: int = 12,
        fill: Optional[Tuple[int, int, int]] = None,
        outline: Optional[Tuple[int, int, int]] = None,
        width: int = 1,
    ) -> None:
        """Draw a rounded rectangle with antialiased borders."""
        self.draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

    def draw_badge(
        self,
        x: int,
        y: int,
        text: str,
        font: ImageFont.ImageFont,
        bg: Optional[Tuple[int, int, int]] = None,
        border_color: Optional[Tuple[int, int, int]] = None,
        text_color: Tuple[int, int, int] = (255, 255, 255),
    ) -> int:
        """Draw a pill badge and return its computed width."""
        pad_x = 12
        pad_y = 6
        tw = int(font.getlength(text)) if hasattr(font, "getlength") else len(text) * 10
        th = 18
        bw = tw + (pad_x * 2)
        bh = th + (pad_y * 2)
        self.draw_rounded_rect([x, y, x + bw, y + bh], radius=bh // 2, fill=bg, outline=border_color, width=1)
        self.draw.text((x + pad_x, y + pad_y - 2), text, font=font, fill=text_color)
        return bw

    def _wrap_text(self, text: str, max_chars: int = 110) -> List[str]:
        words = text.split()
        lines = []
        curr = []
        curr_len = 0
        for w in words:
            if curr_len + len(w) + 1 > max_chars:
                lines.append(" ".join(curr))
                curr = [w]
                curr_len = len(w)
            else:
                curr.append(w)
                curr_len += len(w) + 1
        if curr:
            lines.append(" ".join(curr))
        return lines

    def get_image(self) -> Image.Image:
        """Return final PIL image."""
        return self.image
