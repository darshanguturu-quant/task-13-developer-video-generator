"""Code slide renderer with true syntax highlighting and line numbers."""

from typing import Any, Dict, List, Tuple
from PIL import Image
from pygments import lex
from pygments.lexers import PythonLexer, get_lexer_by_name
from pygments.token import Token
from src.config import PALETTE
from src.renderer.canvas import BaseCanvas, get_font
from src.storyboard.models import Scene


# Token Color Palette for Pygments syntax highlighting
TOKEN_COLORS: Dict[Any, Tuple[int, int, int]] = {
    Token.Keyword: (188, 140, 255),       # Lavender
    Token.Keyword.Constant: (121, 192, 255),
    Token.Keyword.Type: (255, 123, 114),
    Token.Name.Function: (210, 168, 255), # Cyan / Lilac
    Token.Name.Class: (255, 166, 87),     # Soft Orange
    Token.Name.Builtin: (121, 192, 255),
    Token.String: (126, 231, 135),        # Emerald Green
    Token.Number: (121, 192, 255),        # Soft Blue
    Token.Comment: (139, 148, 158),       # Muted Slate
    Token.Operator: (255, 123, 114),      # Coral
    Token.Punctuation: (240, 246, 252),   # White
    Token.Text: (240, 246, 252),
}


class CodeSlideRenderer:
    """Renders authentic code snippet inside an IDE editor chrome."""

    def render(self, scene: Scene) -> Image.Image:
        canvas = BaseCanvas(scene_title="03 / Core Implementation Walkthrough", subtitle_text=scene.narration_text)
        draw = canvas.draw
        props = scene.visual_props

        # Editor Window Box
        editor_x = 80
        editor_y = 100
        editor_w = canvas.width - 160
        editor_h = 630

        # Editor Background & Outline
        canvas.draw_rounded_rect(
            [editor_x, editor_y, editor_x + editor_w, editor_y + editor_h],
            radius=14,
            fill=PALETTE["bg_subtle"],
            outline=PALETTE["border"],
            width=2,
        )

        # Tab Bar Header
        tab_h = 48
        draw.rectangle(
            [editor_x, editor_y, editor_x + editor_w, editor_y + tab_h],
            fill=PALETTE["bg_elevated"],
        )
        draw.line(
            [(editor_x, editor_y + tab_h), (editor_x + editor_w, editor_y + tab_h)],
            fill=PALETTE["border"],
            width=2,
        )

        # Active File Tab
        tab_w = 320
        draw.rectangle(
            [editor_x, editor_y, editor_x + tab_w, editor_y + tab_h],
            fill=PALETTE["bg_subtle"],
        )
        # Tab blue indicator bar on top
        draw.rectangle([editor_x, editor_y, editor_x + tab_w, editor_y + 3], fill=PALETTE["accent_blue"])

        tab_font = get_font(size=18, mono=True)
        file_name = props.get("file_name", "core_engine.py")
        rel_path = props.get("relative_path", f"src/{file_name}")
        draw.text((editor_x + 24, editor_y + 14), f"🐍 {file_name}", font=tab_font, fill=PALETTE["text_primary"])

        # Breadcrumb in header
        path_font = get_font(size=16, mono=True)
        draw.text((editor_x + tab_w + 30, editor_y + 16), rel_path, font=path_font, fill=PALETTE["text_muted"])

        # Code Area
        code_y_start = editor_y + tab_h + 20
        code_text = props.get("code_text", "# No code available")
        start_line = props.get("start_line", 1)
        focus_lines = props.get("focus_lines", [])

        code_font = get_font(size=20, mono=True)
        num_font = get_font(size=18, mono=True)
        line_height = 28

        # Line number gutter
        gutter_w = 65
        gutter_x = editor_x + 20

        # Syntax tokenization
        lexer = PythonLexer()
        tokens = list(lex(code_text, lexer))

        # Reconstruct lines with tokens
        lines_tokens: List[List[Tuple[Any, str]]] = [[]]
        for token_type, val in tokens:
            parts = val.split("\n")
            for i, part in enumerate(parts):
                if i > 0:
                    lines_tokens.append([])
                if part:
                    lines_tokens[-1].append((token_type, part))

        for idx, line_toks in enumerate(lines_tokens[:20]):
            curr_y = code_y_start + (idx * line_height)
            actual_line_num = start_line + idx

            # Highlight bar if active focus line
            if actual_line_num in focus_lines or idx == 0:
                canvas.draw_rounded_rect(
                    [editor_x + gutter_w + 20, curr_y - 2, editor_x + editor_w - 20, curr_y + line_height - 2],
                    radius=6,
                    fill=(27, 40, 60),
                )

            # Draw Line Number
            draw.text((gutter_x, curr_y), f"{actual_line_num:3d}", font=num_font, fill=PALETTE["text_muted"])

            # Draw Line Tokens
            curr_x = editor_x + gutter_w + 35
            for ttype, text in line_toks:
                # Resolve color
                color = TOKEN_COLORS.get(ttype)
                if not color:
                    # Check parent token
                    parent = ttype.parent
                    while parent and parent not in TOKEN_COLORS:
                        parent = parent.parent
                    color = TOKEN_COLORS.get(parent, PALETTE["text_primary"])

                draw.text((curr_x, curr_y), text, font=code_font, fill=color)
                # Advance curr_x
                tw = int(code_font.getlength(text)) if hasattr(code_font, "getlength") else len(text) * 12
                curr_x += tw

        return canvas.get_image()
