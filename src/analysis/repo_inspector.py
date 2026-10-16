"""Repository inspection engine using AST parsing and metadata analysis."""

import ast
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from pydantic import BaseModel, Field


class DiscoveredSymbol(BaseModel):
    name: str
    symbol_type: str  # "class", "function", "entrypoint"
    file_path: str
    line_number: int
    docstring: Optional[str] = None


class RepoMetadata(BaseModel):
    """Structured metadata extracted from a software repository."""
    repo_name: str
    summary: str
    description: str
    primary_language: str = "Python"
    root_path: str
    total_files: int = 0
    total_lines: int = 0
    dependencies: List[str] = Field(default_factory=list)
    entry_points: List[str] = Field(default_factory=list)
    modules: List[str] = Field(default_factory=list)
    symbols: List[DiscoveredSymbol] = Field(default_factory=list)
    has_tests: bool = False
    test_files_count: int = 0
    cli_commands: List[str] = Field(default_factory=list)


class RepoInspector:
    """Deterministic static analyzer for software repositories."""

    IGNORE_DIRS: Set[str] = {
        ".git", ".venv", "venv", "env", "__pycache__", ".pytest_cache",
        "node_modules", "dist", "build", ".eggs", ".mypy_cache", ".ruff_cache",
        ".gemini", ".agents"
    }

    def __init__(self, repo_path: Path):
        self.repo_path = repo_path.resolve()
        if not self.repo_path.exists():
            raise FileNotFoundError(f"Target repository does not exist: {self.repo_path}")
        if not self.repo_path.is_dir():
            raise NotADirectoryError(f"Target path is not a directory: {self.repo_path}")

    def inspect(self) -> RepoMetadata:
        """Analyze the repository files, AST, and documentation."""
        repo_name = self.repo_path.name
        readme_info = self._parse_readme()
        if readme_info.get("title"):
            repo_name = readme_info["title"]

        summary = readme_info.get("summary", "Modular software solution.")
        description = readme_info.get("description", summary)
        dependencies = self._extract_dependencies()

        py_files: List[Path] = []
        total_files = 0
        total_lines = 0
        test_files = 0

        for root, dirs, files in os.walk(self.repo_path):
            # Prune ignored directories in place
            dirs[:] = [d for d in dirs if d not in self.IGNORE_DIRS and not d.startswith(".")]
            for file in files:
                total_files += 1
                fpath = Path(root) / file
                if file.endswith(".py"):
                    py_files.append(fpath)
                    try:
                        lines = len(fpath.read_text(encoding="utf-8", errors="ignore").splitlines())
                        total_lines += lines
                    except Exception:
                        pass
                    if "test" in file.lower() or "tests" in str(fpath).lower():
                        test_files += 1

        symbols: List[DiscoveredSymbol] = []
        entry_points: List[str] = []
        modules: List[str] = []

        for pf in py_files:
            rel = str(pf.relative_to(self.repo_path)).replace("\\", "/")
            modules.append(rel)
            file_symbols, is_entry = self._inspect_python_ast(pf, rel)
            symbols.extend(file_symbols)
            if is_entry:
                entry_points.append(rel)

        cli_commands = self._discover_cli_commands(readme_info.get("raw_text", ""), py_files)

        return RepoMetadata(
            repo_name=repo_name,
            summary=summary,
            description=description,
            primary_language="Python",
            root_path=str(self.repo_path),
            total_files=total_files,
            total_lines=total_lines,
            dependencies=dependencies[:10],
            entry_points=entry_points,
            modules=modules[:12],
            symbols=symbols[:30],
            has_tests=test_files > 0,
            test_files_count=test_files,
            cli_commands=cli_commands[:5],
        )

    def _parse_readme(self) -> Dict[str, str]:
        """Extract title, summary, and description from README.md."""
        for name in ["README.md", "readme.md", "README.rst", "README"]:
            readme_path = self.repo_path / name
            if readme_path.is_file():
                try:
                    text = readme_path.read_text(encoding="utf-8", errors="ignore")
                    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
                    title = ""
                    summary = ""
                    for line in lines:
                        if line.startswith("# ") and not title:
                            title = line.lstrip("# ").strip()
                        elif not summary and not line.startswith("#") and not line.startswith("!") and not line.startswith("["):
                            summary = line
                    return {
                        "title": title or self.repo_path.name,
                        "summary": summary or f"Repository {self.repo_path.name}",
                        "description": summary or "Clean architecture implementation.",
                        "raw_text": text,
                    }
                except Exception:
                    break
        return {
            "title": self.repo_path.name,
            "summary": f"Software repository for {self.repo_path.name}",
            "description": "Modular implementation and tools.",
            "raw_text": "",
        }

    def _extract_dependencies(self) -> List[str]:
        """Parse requirements.txt if present."""
        req_path = self.repo_path / "requirements.txt"
        if req_path.is_file():
            try:
                lines = req_path.read_text(encoding="utf-8", errors="ignore").splitlines()
                deps = []
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith("#") and not line.startswith("-"):
                        pkg = re.split(r"[><=~;]", line)[0].strip()
                        if pkg:
                            deps.append(pkg)
                return deps
            except Exception:
                pass
        return []

    def _inspect_python_ast(self, file_path: Path, rel_path: str) -> Tuple[List[DiscoveredSymbol], bool]:
        """Parse Python source file into AST to locate classes and functions."""
        symbols: List[DiscoveredSymbol] = []
        is_entry = False

        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
            tree = ast.parse(content, filename=str(file_path))
        except Exception:
            return symbols, is_entry

        if "if __name__ == '__main__':" in content or "app = typer.Typer()" in content or "def main(" in content:
            is_entry = True

        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.ClassDef):
                doc = ast.get_docstring(node)
                symbols.append(DiscoveredSymbol(
                    name=node.name,
                    symbol_type="class",
                    file_path=rel_path,
                    line_number=node.lineno,
                    docstring=doc,
                ))
            elif isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
                doc = ast.get_docstring(node)
                symbols.append(DiscoveredSymbol(
                    name=node.name,
                    symbol_type="function",
                    file_path=rel_path,
                    line_number=node.lineno,
                    docstring=doc,
                ))

        return symbols, is_entry

    def _discover_cli_commands(self, readme_text: str, py_files: List[Path]) -> List[str]:
        """Extract documented or actual CLI execution commands."""
        commands = []
        # Check README code blocks
        matches = re.findall(r"```(?:bash|sh|console)?\n(.*?)\n```", readme_text, re.DOTALL)
        for block in matches:
            for line in block.splitlines():
                line = line.strip()
                if line.startswith("python ") or line.startswith("$ python ") or line.startswith("pytest "):
                    clean_cmd = line.lstrip("$ ").strip()
                    if clean_cmd not in commands:
                        commands.append(clean_cmd)

        if not commands:
            for pf in py_files:
                if pf.name == "main.py":
                    commands.append("python src/main.py --help")
                elif pf.name == "cli.py":
                    commands.append("python src/cli.py --help")

        if not commands:
            commands.append("python -m pytest tests/ -v")

        return commands
