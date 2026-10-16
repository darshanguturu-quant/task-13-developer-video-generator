"""Terminal simulation slide renderer for Developer Video Generator."""

from typing import List
from PIL import Image
from src.config import PALETTE, WINDOW_BUTTONS
from src.renderer.canvas import BaseCanvas, get_font
from src.storyboard.models import Scene


class TerminalSlideRenderer:
    """Renders realistic terminal console simulation with command execution and colored output."""

    def render(self, scene: Scene) -> Image.Image:
        canvas = BaseCanvas(scene_title="04 / Command Line Execution", subtitle_text=scene.narration_text)
        draw = canvas.draw
        props = scene.visual_props

        # Terminal Container Box
        term_x = 80
        term_y = 100
        term_w = canvas.width - 160
        term_h = 630

        # Draw terminal frame
        canvas.draw_rounded_rect(
            [term_x, term_y, term_x + term_w, term_y + term_h],
            radius=14,
            fill=PALETTE["terminal_bg"],
            outline=PALETTE["border"],
            width=2,
        )

        # Terminal Chrome Title Bar
        header_h = 44
        draw.rectangle(
            [term_x, term_y, term_x + term_w, term_y + header_h],
            fill=PALETTE["bg_elevated"],
        )
        draw.line(
            [(term_x, term_y + header_h), (term_x + term_w, term_y + header_h)],
            fill=PALETTE["border"],
            width=2,
        )

        # Window control dots on terminal bar
        dot_y = term_y + (header_h // 2)
        dot_start_x = term_x + 24
        for i, (bname, color) in enumerate(WINDOW_BUTTONS.items()):
            cx = dot_start_x + (i * 18)
            draw.ellipse([cx - 5, dot_y - 5, cx + 5, dot_y + 5], fill=color)

        # Title in terminal bar
        title_font = get_font(size=16, mono=True)
        draw.text((term_x + 90, term_y + 12), "bash - 80x24", font=title_font, fill=PALETTE["text_muted"])

        # Terminal Content
        content_y = term_y + header_h + 30
        content_x = term_x + 36
        term_font = get_font(size=22, mono=True)
        line_height = 36

        # Command prompt
        prompt_user = "developer@workspace:~/repo$ "
        command = props.get("command", "python src/main.py demo")

        draw.text((content_x, content_y), prompt_user, font=term_font, fill=PALETTE["accent_green"])
        pw = int(term_font.getlength(prompt_user)) if hasattr(term_font, "getlength") else len(prompt_user) * 13
        draw.text((content_x + pw, content_y), command, font=term_font, fill=PALETTE["text_primary"])

        # Outputs
        outputs: List[str] = props.get("outputs", [
            "[INFO] Initializing static AST inspection engine...",
            "[OK] Discovered modules and extracted grounded symbols",
            "[OK] Generated 6-scene grounded storyboard (50.0s)",
            "[OK] Synthesizing 1080p canvas and local audio tracks...",
            "[SUCCESS] Rendered developer_video.mp4 (50.0s runtime)",
        ])

        for idx, line in enumerate(outputs):
            curr_y = content_y + ((idx + 1) * line_height) + 12
            # Colorize status tag
            if "[SUCCESS]" in line:
                tag = "[SUCCESS]"
                rest = line.replace("[SUCCESS]", "").strip()
                draw.text((content_x, curr_y), tag, font=term_font, fill=PALETTE["accent_green"])
                tw = int(term_font.getlength(tag)) if hasattr(term_font, "getlength") else 120
                draw.text((content_x + tw + 12, curr_y), rest, font=term_font, fill=PALETTE["text_primary"])
            elif "[OK]" in line:
                tag = "[OK]"
                rest = line.replace("[OK]", "").strip()
                draw.text((content_x, curr_y), tag, font=term_font, fill=PALETTE["accent_blue"])
                tw = int(term_font.getlength(tag)) if hasattr(term_font, "getlength") else 60
                draw.text((content_x + tw + 12, curr_y), rest, font=term_font, fill=PALETTE["text_primary"])
            elif "[INFO]" in line:
                tag = "[INFO]"
                rest = line.replace("[INFO]", "").strip()
                draw.text((content_x, curr_y), tag, font=term_font, fill=PALETTE["accent_purple"])
                tw = int(term_font.getlength(tag)) if hasattr(term_font, "getlength") else 80
                draw.text((content_x + tw + 12, curr_y), rest, font=term_font, fill=PALETTE["text_muted"])
            else:
                draw.text((content_x, curr_y), line, font=term_font, fill=PALETTE["text_primary"])

        # Blinking cursor block
        final_y = content_y + ((len(outputs) + 1) * line_height) + 24
        draw.text((content_x, final_y), prompt_user, font=term_font, fill=PALETTE["accent_green"])
        draw.rectangle([content_x + pw, final_y + 4, content_x + pw + 12, final_y + 26], fill=PALETTE["accent_blue"])

        return canvas.get_image()
