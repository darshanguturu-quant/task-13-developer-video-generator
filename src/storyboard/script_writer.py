"""Narration script writer generating concise, developer-usable voiceovers."""

import shutil
import subprocess
from typing import Dict
from src.analysis.repo_inspector import RepoMetadata
from src.analysis.code_extractor import CodeSnippet


class ScriptWriter:
    """Generates direct, developer-focused voiceover narration scripts without marketing fluff."""

    def __init__(self, use_claude_enhancement: bool = False):
        self.use_claude = use_claude_enhancement and (shutil.which("claude") is not None)

    def write_scripts(self, meta: RepoMetadata, snippet: CodeSnippet) -> Dict[str, str]:
        """Generate scene narration scripts."""
        # Deterministic base scripts
        scripts = {
            "title": (
                f"Welcome to {meta.repo_name}. A high performance {meta.primary_language} solution "
                f"comprising {meta.total_files} files and {meta.total_lines} lines of code."
            ),
            "architecture": (
                f"The architecture follows a modular pipeline design, connecting ingestion, "
                f"core reasoning, and deterministic execution layers cleanly."
            ),
            "code": (
                f"Inspecting {snippet.file_name}. Here the implementation executes core business logic "
                f"with strict type validation and explicit error handling."
            ),
            "terminal": (
                f"Executing through the command line interface. The system boots instantly, "
                f"verifying configuration and processing inputs with zero latency."
            ),
            "tests": (
                f"Reliability is enforced through automated testing. The test suite validates "
                f"edge cases, error states, and strict deterministic guardrails."
            ),
            "summary": (
                f"Get started with pip install and run the CLI. {meta.repo_name} delivers "
                f"developer-first, reliable automation ready for production."
            ),
        }

        if self.use_claude:
            enhanced = self._refine_with_claude(scripts, meta)
            if enhanced:
                return enhanced

        return scripts

    def _refine_with_claude(self, base_scripts: Dict[str, str], meta: RepoMetadata) -> Dict[str, str]:
        """Optional LLM enhancement via claude -p."""
        prompt = (
            f"You are a technical developer video scriptwriter. Refine these 6 scene voiceover narrations "
            f"for '{meta.repo_name}'. Keep each scene under 25 words. Maintain concise, direct technical tone.\n"
            f"Base scripts:\n" + "\n".join(f"{k}: {v}" for k, v in base_scripts.items()) + "\n"
            f"Respond with JSON format: {{\"title\": \"...\", \"architecture\": \"...\", \"code\": \"...\", "
            f"\"terminal\": \"...\", \"tests\": \"...\", \"summary\": \"...\"}}"
        )
        try:
            res = subprocess.run(
                ["claude", "-p", prompt],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            if res.returncode == 0 and res.stdout.strip():
                import json
                text = res.stdout.strip()
                # Extract JSON block
                if "{" in text and "}" in text:
                    json_str = text[text.find("{"):text.rfind("}") + 1]
                    parsed = json.loads(json_str)
                    if all(k in parsed for k in base_scripts.keys()):
                        return parsed
        except Exception:
            pass
        return base_scripts
