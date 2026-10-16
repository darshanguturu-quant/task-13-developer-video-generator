"""Title slide renderer for Developer Video Generator."""

from PIL import Image
from src.config import PALETTE
from src.renderer.canvas import BaseCanvas, get_font
from src.storyboard.models import Scene


class TitleSlideRenderer:
    """Renders high-impact developer title slide with badges and key stats."""

    def render(self, scene: Scene) -> Image.Image:
        canvas = BaseCanvas(scene_title="01 / Overview", subtitle_text=scene.narration_text)
        draw = canvas.draw
        props = scene.visual_props

        # Hero Title Container
        hero_x = 80
        hero_y = 130

        # Repository Name
        title_font = get_font(size=56, bold=True)
        repo_name = props.get("repo_name", scene.title)
        draw.text((hero_x, hero_y), repo_name, font=title_font, fill=PALETTE["text_primary"])

        # Tagline / Description
        tagline_font = get_font(size=26)
        summary = props.get("summary", "A high performance developer solution.")
        # Truncate or wrap tagline
        draw.text((hero_x, hero_y + 80), summary[:90], font=tagline_font, fill=PALETTE["text_muted"])

        # Badges Row
        badge_y = hero_y + 140
        badge_font = get_font(size=18, bold=True)
        bx = hero_x
        badges = props.get("badges", ["v1.0.0", "Python 3.12+", "100% Offline"])
        for b in badges:
            w = canvas.draw_badge(
                bx, badge_y, b,
                font=badge_font,
                bg=PALETTE["bg_subtle"],
                border_color=PALETTE["accent_blue"],
                text_color=PALETTE["accent_blue"]
            )
            bx += w + 16

        # Metric Stats Cards (4 grid cards)
        cards_y = hero_y + 240
        card_w = 400
        card_h = 240
        card_spacing = 30

        stats = [
            ("TOTAL FILES", str(props.get("total_files", 12)), "Inspected modules", PALETTE["accent_blue"]),
            ("LINES OF CODE", f"{props.get('total_lines', 1450):,}", "Verified syntax", PALETTE["accent_green"]),
            ("LANGUAGE", props.get("language", "Python 3.12"), "Native execution", PALETTE["accent_purple"]),
            ("EXECUTION TIME", "< 60s Target", "Deterministic video", PALETTE["accent_amber"]),
        ]

        for i, (label, val, desc, accent) in enumerate(stats):
            cx = hero_x + (i * (card_w + card_spacing))
            if cx + card_w > canvas.width - 60:
                continue

            # Card background
            canvas.draw_rounded_rect(
                [cx, cards_y, cx + card_w, cards_y + card_h],
                radius=14,
                fill=PALETTE["bg_subtle"],
                outline=PALETTE["border"],
                width=2,
            )

            # Left accent pill
            canvas.draw_rounded_rect(
                [cx + 20, cards_y + 24, cx + 24, cards_y + 54],
                radius=2,
                fill=accent,
            )

            # Label
            lbl_font = get_font(size=16, bold=True, mono=True)
            draw.text((cx + 36, cards_y + 28), label, font=lbl_font, fill=PALETTE["text_muted"])

            # Value
            val_font = get_font(size=44, bold=True)
            draw.text((cx + 24, cards_y + 80), val, font=val_font, fill=PALETTE["text_primary"])

            # Description
            desc_font = get_font(size=18)
            draw.text((cx + 24, cards_y + 160), desc, font=desc_font, fill=accent)

        return canvas.get_image()
