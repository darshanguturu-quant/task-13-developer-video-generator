"""Search and retrieval engine for querying developer video moments."""

import json
import re
from pathlib import Path
from typing import List, Optional
from src.storyboard.models import SearchMatch, SearchResult, VideoIndex


def format_timestamp(seconds: float) -> str:
    """Format float seconds into MM:SS timestamp string."""
    m = int(seconds // 60)
    s = int(seconds % 60)
    return f"{m:02d}:{s:02d}"


class VideoSearchEngine:
    """Multimodal search engine retrieving exact timestamps and scenes from video index."""

    def __init__(self, index_source: Path | VideoIndex):
        if isinstance(index_source, VideoIndex):
            self.index = index_source
        else:
            path = Path(index_source)
            if not path.is_file():
                raise FileNotFoundError(f"Video index file not found: {path}")
            data = json.loads(path.read_text(encoding="utf-8"))
            self.index = VideoIndex.model_validate(data)

    def search(self, query: str, max_results: int = 5) -> SearchResult:
        """Search video index for relevant timestamps and scenes."""
        query_clean = query.strip().lower()
        if not query_clean:
            return SearchResult(query=query, total_matches=0, matches=[])

        tokens = re.sub(r"[^a-zA-Z0-9_\-\.]", " ", query_clean).split()
        if not tokens:
            return SearchResult(query=query, total_matches=0, matches=[])

        scene_scores: List[tuple[int, float]] = []

        for idx, scene in enumerate(self.index.scenes):
            score = 0.0
            title_lower = scene.title.lower()
            narration_lower = scene.narration_text.lower()
            type_lower = scene.scene_type.value.lower()
            symbols_lower = " ".join(scene.code_symbols).lower()

            for t in tokens:
                # 1. Exact match in code symbols
                if t in symbols_lower:
                    score += 4.0
                # 2. Exact match in title
                if t in title_lower:
                    score += 3.0
                # 3. Exact match in scene type
                if t == type_lower or t in type_lower:
                    score += 2.5
                # 4. Inverted index token hit
                if t in scene.search_tokens:
                    score += 1.5
                # 5. Narration text hit
                if t in narration_lower:
                    score += 1.0

            if score > 0.0:
                scene_scores.append((idx, score))

        # Sort descending by relevance score
        scene_scores.sort(key=lambda x: x[1], reverse=True)

        matches: List[SearchMatch] = []
        for idx, score in scene_scores[:max_results]:
            sc = self.index.scenes[idx]
            formatted_time = f"{format_timestamp(sc.start_time)} - {format_timestamp(sc.end_time)}"
            # Excerpt narration snippet
            snippet = sc.narration_text[:120] + ("..." if len(sc.narration_text) > 120 else "")
            matches.append(SearchMatch(
                scene_id=sc.scene_id,
                scene_number=sc.scene_number,
                scene_type=sc.scene_type,
                title=sc.title,
                start_time=sc.start_time,
                end_time=sc.end_time,
                timestamp_formatted=formatted_time,
                narration_snippet=snippet,
                relevance_score=round(score, 2),
            ))

        return SearchResult(
            query=query,
            total_matches=len(matches),
            matches=matches,
        )
