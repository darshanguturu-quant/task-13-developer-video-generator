"""Multimodal video indexing engine for semantic and timestamped retrieval."""

import json
import re
from pathlib import Path
from typing import Dict, List, Set
from src.storyboard.models import Scene, Storyboard, SceneIndexEntry, VideoIndex


class VideoIndexer:
    """Indexes video scenes, transcripts, code symbols, and timestamps for multimodal retrieval."""

    TOKEN_CLEAN_REGEX = re.compile(r"[^a-zA-Z0-9_\-\.]")

    def index_video(self, storyboard: Storyboard, video_path: Path, output_index_path: Path) -> VideoIndex:
        """Create structured multimodal index and export to JSON."""
        video_path = Path(video_path)
        output_index_path = Path(output_index_path)
        output_index_path.parent.mkdir(parents=True, exist_ok=True)

        scene_entries: List[SceneIndexEntry] = []
        inverted_index: Dict[str, List[int]] = {}

        current_time = 0.0

        for idx, scene in enumerate(storyboard.scenes):
            start = round(current_time, 2)
            end = round(current_time + scene.duration_seconds, 2)
            current_time = end

            # Extract code symbols from visual props
            code_symbols = []
            if "file_name" in scene.visual_props:
                code_symbols.append(scene.visual_props["file_name"])
            if "relative_path" in scene.visual_props:
                code_symbols.append(scene.visual_props["relative_path"])
            if "command" in scene.visual_props:
                code_symbols.extend(scene.visual_props["command"].split())

            # Gather all searchable text
            text_corpus = f"{scene.title} {scene.subtitle or ''} {scene.narration_text} {' '.join(code_symbols)}"
            if "dependencies" in scene.visual_props:
                text_corpus += " " + " ".join(scene.visual_props["dependencies"])
            if "guardrails" in scene.visual_props:
                for gr in scene.visual_props["guardrails"]:
                    text_corpus += f" {gr.get('name', '')} {gr.get('status', '')}"

            tokens = self._tokenize(text_corpus)

            entry = SceneIndexEntry(
                scene_id=scene.scene_id,
                scene_number=scene.scene_number,
                scene_type=scene.scene_type,
                title=scene.title,
                start_time=start,
                end_time=end,
                narration_text=scene.narration_text,
                code_symbols=code_symbols,
                search_tokens=list(tokens),
            )
            scene_entries.append(entry)

            # Update inverted index
            for t in tokens:
                if t not in inverted_index:
                    inverted_index[t] = []
                if idx not in inverted_index[t]:
                    inverted_index[t].append(idx)

        video_index = VideoIndex(
            repo_name=storyboard.repo_name,
            video_path=str(video_path),
            total_duration_seconds=round(current_time, 2),
            scene_count=len(scene_entries),
            scenes=scene_entries,
            inverted_index=inverted_index,
        )

        # Export to JSON
        with open(output_index_path, "w", encoding="utf-8") as f:
            f.write(video_index.model_dump_json(indent=2))

        return video_index

    def _tokenize(self, text: str) -> Set[str]:
        words = self.TOKEN_CLEAN_REGEX.sub(" ", text.lower()).split()
        return {w for w in words if len(w) > 1}
