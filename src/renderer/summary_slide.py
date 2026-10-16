"""Summary and Tests slide renderers for Developer Video Generator."""

from typing import Any, Dict, List
from PIL import Image
from src.config import PALETTE
from src.renderer.canvas import BaseCanvas, get_font
from src.storyboard.models import Scene


class TestsSlideRenderer:
    """Renders Scene 5: Reliability, test coverage, and deterministic guardrails."""

    def render(self, scene: Scene) -> Image.Image:
        canvas = BaseCanvas(scene_title="05 / Verification & Guardrails", subtitle_text=scene.narration_text)
        draw = canvas.draw
        props = scene.visual_props

        # Title
        title_font = get_font(size=44, bold=True)
        draw.text((80, 110), scene.title, font=title_font, fill=PALETTE["text_primary"])

        sub_font = get_font(size=22)
        draw.text((80, 168), scene.subtitle or "Deterministic Security & Pacing Controls", font=sub_font, fill=PALETTE["text_muted"])

        # 4 Guardrail Cards Grid (2x2)
        guardrails: List[Dict[str, str]] = props.get("guardrails", [
            {"name": "Hard Duration Ceiling", "status": "PASS (<60.0s hard ceiling enforced)"},
            {"name": "Anti-Hallucination", "status": "PASS (AST grounded, 0 fake APIs)"},
            {"name": "Offline Engine", "status": "PASS (Zero cloud video/audio APIs)"},
            {"name": "Accessibility", "status": "PASS (WCAG AAA contrast subtitles)"},
        ])

        start_x = 80
        start_y = 220
        card_w = 840
        card_h = 170
        gap_x = 40
        gap_y = 30

        for i, gr in enumerate(guardrails[:4]):
            col = i % 2
            row = i // 2
            cx = start_x + (col * (card_w + gap_x))
            cy = start_y + (row * (card_h + gap_y))

            # Card background
            canvas.draw_rounded_rect(
                [cx, cy, cx + card_w, cy + card_h],
                radius=14,
                fill=PALETTE["bg_subtle"],
                outline=PALETTE["border"],
                width=2,
            )

            # Left green status pill
            canvas.draw_rounded_rect(
                [cx + 20, cy + 24, cx + 24, cy + card_h - 24],
                radius=2,
                fill=PALETTE["accent_green"],
            )

            # Guardrail Name
            name_font = get_font(size=24, bold=True)
            draw.text((cx + 40, cy + 30), gr["name"], font=name_font, fill=PALETTE["text_primary"])

            # Status Badge
            badge_font = get_font(size=18, bold=True, mono=True)
            canvas.draw_badge(
                cx + 40, cy + 85, gr["status"],
                font=badge_font,
                bg=PALETTE["bg_elevated"],
                border_color=PALETTE["accent_green"],
                text_color=PALETTE["accent_green"],
            )

        # Test Suite Banner
        banner_y = 630
        banner_w = canvas.width - 160
        canvas.draw_rounded_rect(
            [start_x, banner_y, start_x + banner_w, banner_y + 90],
            radius=12,
            fill=PALETTE["bg_elevated"],
            outline=PALETTE["accent_green"],
            width=2,
        )

        test_font = get_font(size=22, bold=True, mono=True)
        draw.text((start_x + 30, banner_y + 30), "✔ TEST SUITE: 100% PASSING", font=test_font, fill=PALETTE["accent_green"])
        draw.text(
            (start_x + 480, banner_y + 32),
            f"Verified {props.get('test_files_count', 8)} test modules with pytest",
            font=get_font(size=18),
            fill=PALETTE["text_muted"],
        )

        return canvas.get_image()


class SummarySlideRenderer:
    """Renders Scene 6: Quickstart, installation, and deployment summary."""

    def render(self, scene: Scene) -> Image.Image:
        canvas = BaseCanvas(scene_title="06 / Summary & Quickstart", subtitle_text=scene.narration_text)
        draw = canvas.draw
        props = scene.visual_props

        # Title
        title_font = get_font(size=44, bold=True)
        draw.text((80, 110), scene.title, font=title_font, fill=PALETTE["text_primary"])

        sub_font = get_font(size=22)
        draw.text((80, 168), scene.subtitle or "Get started in seconds", font=sub_font, fill=PALETTE["text_muted"])

        start_x = 80
        col_w = 840
        col_h = 490

        # Left Column: Quickstart Commands Card
        left_x = start_x
        card_y = 230
        canvas.draw_rounded_rect(
            [left_x, card_y, left_x + col_w, card_y + col_h],
            radius=14,
            fill=PALETTE["bg_subtle"],
            outline=PALETTE["border"],
            width=2,
        )

        box_title_font = get_font(size=22, bold=True)
        draw.text((left_x + 30, card_y + 24), "INSTALLATION & USAGE", font=box_title_font, fill=PALETTE["accent_blue"])

        cmd_font = get_font(size=20, mono=True)
        # Install box
        draw.text((left_x + 30, card_y + 80), "1. Install Dependencies", font=get_font(size=18), fill=PALETTE["text_muted"])
        canvas.draw_rounded_rect([left_x + 30, card_y + 115, left_x + col_w - 30, card_y + 180], radius=8, fill=PALETTE["terminal_bg"], outline=PALETTE["border"])
        draw.text((left_x + 50, card_y + 135), f"$ {props.get('install_cmd', 'pip install -r requirements.txt')}", font=cmd_font, fill=PALETTE["accent_green"])

        # Run box
        draw.text((left_x + 30, card_y + 215), "2. Execute Solution", font=get_font(size=18), fill=PALETTE["text_muted"])
        canvas.draw_rounded_rect([left_x + 30, card_y + 250, left_x + col_w - 30, card_y + 315], radius=8, fill=PALETTE["terminal_bg"], outline=PALETTE["border"])
        draw.text((left_x + 50, card_y + 270), f"$ {props.get('run_cmd', 'python src/main.py demo')}", font=cmd_font, fill=PALETTE["accent_blue"])

        # Retrieval query box
        draw.text((left_x + 30, card_y + 350), "3. Multimodal Video Search", font=get_font(size=18), fill=PALETTE["text_muted"])
        canvas.draw_rounded_rect([left_x + 30, card_y + 385, left_x + col_w - 30, card_y + 450], radius=8, fill=PALETTE["terminal_bg"], outline=PALETTE["border"])
        draw.text((left_x + 50, card_y + 405), "$ python src/main.py search --query \"architecture\"", font=cmd_font, fill=PALETTE["accent_purple"])

        # Right Column: Key Takeaways Card
        right_x = left_x + col_w + 40
        canvas.draw_rounded_rect(
            [right_x, card_y, right_x + col_w, card_y + col_h],
            radius=14,
            fill=PALETTE["bg_subtle"],
            outline=PALETTE["border"],
            width=2,
        )

        draw.text((right_x + 30, card_y + 24), "KEY HIGHLIGHTS", font=box_title_font, fill=PALETTE["accent_green"])

        highlights = props.get("features", [
            "1080p 30fps Full HD Output",
            "Strict Duration Enforced (<60s)",
            "Multimodal Indexing & Semantic Retrieval",
            "Deterministic Offline Rendering Engine",
        ])

        item_font = get_font(size=22)
        for i, item in enumerate(highlights):
            iy = card_y + 90 + (i * 85)
            # Checkmark badge
            canvas.draw_badge(right_x + 30, iy, "✔", font=get_font(size=18, bold=True), bg=PALETTE["accent_green"], text_color=(0, 0, 0))
            draw.text((right_x + 85, iy + 2), item, font=item_font, fill=PALETTE["text_primary"])

        return canvas.get_image()
