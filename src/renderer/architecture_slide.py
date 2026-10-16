"""Architecture slide renderer for Developer Video Generator."""

from typing import List, Tuple
from PIL import Image
from src.config import PALETTE
from src.renderer.canvas import BaseCanvas, get_font
from src.storyboard.models import Scene


class ArchitectureSlideRenderer:
    """Renders visual architecture pipeline diagram with connected nodes."""

    def render(self, scene: Scene) -> Image.Image:
        canvas = BaseCanvas(scene_title="02 / Architecture & Dataflow", subtitle_text=scene.narration_text)
        draw = canvas.draw
        props = scene.visual_props

        # Header Title
        title_font = get_font(size=44, bold=True)
        draw.text((80, 110), scene.title, font=title_font, fill=PALETTE["text_primary"])

        sub_font = get_font(size=22)
        draw.text((80, 168), scene.subtitle or "Modular Pipeline Architecture", font=sub_font, fill=PALETTE["text_muted"])

        # 4 Pipeline Stage Nodes
        nodes = props.get("nodes", [
            {"step": "01", "name": "Ingestion", "desc": "Repository AST & Config"},
            {"step": "02", "name": "Storyboard", "desc": "Pacing & Duration Guardrail"},
            {"step": "03", "name": "Rendering", "desc": "1080p Canvas + SAPI5 TTS"},
            {"step": "04", "name": "Compositing", "desc": "Deterministic MP4 Output"},
        ])

        start_x = 80
        node_w = 380
        node_h = 280
        gap = 75
        node_y = 230

        for i, node in enumerate(nodes):
            nx = start_x + (i * (node_w + gap))
            if nx + node_w > canvas.width - 40:
                continue

            # Node card container
            canvas.draw_rounded_rect(
                [nx, node_y, nx + node_w, node_y + node_h],
                radius=14,
                fill=PALETTE["bg_subtle"],
                outline=PALETTE["border"],
                width=2,
            )

            # Step number badge
            step_font = get_font(size=16, bold=True, mono=True)
            canvas.draw_badge(
                nx + 24, node_y + 24, f"STEP {node.get('step', str(i+1))}",
                font=step_font,
                bg=PALETTE["bg_elevated"],
                border_color=PALETTE["accent_blue"],
                text_color=PALETTE["accent_blue"]
            )

            # Stage Name
            name_font = get_font(size=30, bold=True)
            draw.text((nx + 24, node_y + 90), node["name"], font=name_font, fill=PALETTE["text_primary"])

            # Stage Description
            desc_font = get_font(size=18)
            draw.text((nx + 24, node_y + 145), node["desc"], font=desc_font, fill=PALETTE["text_muted"])

            # Connecting arrow to next node
            if i < len(nodes) - 1:
                arrow_x = nx + node_w + 14
                arrow_y = node_y + (node_h // 2)
                # Arrow line
                draw.line([(arrow_x, arrow_y), (arrow_x + gap - 28, arrow_y)], fill=PALETTE["accent_blue"], width=3)
                # Arrow head triangle
                ax_end = arrow_x + gap - 28
                draw.polygon(
                    [(ax_end, arrow_y - 8), (ax_end + 12, arrow_y), (ax_end, arrow_y + 8)],
                    fill=PALETTE["accent_blue"]
                )

        # Dependencies & Stack Bar
        dep_y = 570
        dep_box_w = canvas.width - 160
        canvas.draw_rounded_rect(
            [start_x, dep_y, start_x + dep_box_w, dep_y + 140],
            radius=14,
            fill=PALETTE["bg_subtle"],
            outline=PALETTE["border"],
            width=2,
        )

        dep_lbl_font = get_font(size=18, bold=True, mono=True)
        draw.text((start_x + 24, dep_y + 20), "STACK & DEPENDENCIES", font=dep_lbl_font, fill=PALETTE["accent_green"])

        # Dependency badges
        deps = props.get("dependencies", ["moviepy", "pillow", "pygments", "pyttsx3", "pydantic"])
        dx = start_x + 24
        dy = dep_y + 60
        bfont = get_font(size=18, mono=True)
        for dep in deps:
            w = canvas.draw_badge(
                dx, dy, f"📦 {dep}",
                font=bfont,
                bg=PALETTE["bg_elevated"],
                border_color=PALETTE["border_bright"],
                text_color=PALETTE["text_primary"]
            )
            dx += w + 16

        return canvas.get_image()
