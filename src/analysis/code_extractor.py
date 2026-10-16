"""Grounded code snippet extraction engine enforcing anti-hallucination guardrails."""

from pathlib import Path
from typing import List, Optional
from pydantic import BaseModel, Field


class CodeSnippet(BaseModel):
    """A grounded snippet of authentic repository source code."""
    file_name: str
    relative_path: str
    start_line: int
    end_line: int
    code_text: str
    language: str = "python"
    focus_lines: List[int] = Field(default_factory=list)
    symbol_name: Optional[str] = None


class CodeExtractor:
    """Safely extracts real code blocks from the repository."""

    def __init__(self, repo_path: Path):
        self.repo_path = repo_path.resolve()

    def extract_key_snippet(
        self,
        preferred_file: Optional[str] = None,
        max_lines: int = 22
    ) -> CodeSnippet:
        """Extract a high-value code snippet from authentic repository files."""
        target_path: Optional[Path] = None

        if preferred_file:
            candidate = self.repo_path / preferred_file
            if candidate.is_file():
                target_path = candidate
            else:
                # Search by filename
                for p in self.repo_path.rglob(f"*{preferred_file}*"):
                    if p.is_file() and p.suffix == ".py":
                        target_path = p
                        break

        # If not found or not specified, find core implementation file
        if not target_path:
            candidates = []
            for p in self.repo_path.rglob("*.py"):
                rel = str(p.relative_to(self.repo_path)).lower()
                if any(x in rel for x in [".git", "venv", "__pycache__", "test"]):
                    continue
                # Prefer files in src/
                score = 0
                if "src" in rel:
                    score += 5
                if any(k in rel for k in ["core", "engine", "service", "pipeline", "agent", "handler"]):
                    score += 3
                if "main" in rel or "cli" in rel:
                    score += 1
                candidates.append((score, p))

            if candidates:
                candidates.sort(key=lambda x: x[0], reverse=True)
                target_path = candidates[0][1]

        # Ultimate fallback to any .py file
        if not target_path:
            for p in self.repo_path.rglob("*.py"):
                if not any(x in str(p) for x in [".git", "venv", "__pycache__"]):
                    target_path = p
                    break

        if not target_path or not target_path.is_file():
            # If no Python files exist, return a generic placeholder
            return CodeSnippet(
                file_name="README.md",
                relative_path="README.md",
                start_line=1,
                end_line=10,
                code_text="# Project Overview\n\nNo executable Python source files located.",
                language="markdown",
                focus_lines=[],
            )

        # Anti-Hallucination Guardrail: Ensure file is inside repo_path
        try:
            rel_path = str(target_path.resolve().relative_to(self.repo_path)).replace("\\", "/")
        except ValueError:
            raise PermissionError(f"Attempted path traversal outside repository: {target_path}")

        lines = target_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        
        # Pick best snippet slice (skip docstring header if long, or take main function/class)
        start_idx = 0
        for i, line in enumerate(lines[:50]):
            stripped = line.strip()
            if stripped.startswith("class ") or stripped.startswith("def ") or stripped.startswith("async def "):
                start_idx = i
                break

        slice_lines = lines[start_idx : start_idx + max_lines]
        code_text = "\n".join(slice_lines)
        focus = [start_idx + 1]  # 1-indexed

        return CodeSnippet(
            file_name=target_path.name,
            relative_path=rel_path,
            start_line=start_idx + 1,
            end_line=start_idx + len(slice_lines),
            code_text=code_text,
            language="python",
            focus_lines=focus,
        )
