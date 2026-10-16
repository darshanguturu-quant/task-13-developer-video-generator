# Detailed Implementation Blueprint
## Task 13: Developer Video Generator & Multimodal Retrieval Engine

---

## 1. Directory & File Organization

```
task-13-developer-video-generator/
├── README.md
├── requirements.txt
├── run.yaml
├── specs/
│   ├── prd.md
│   ├── tech-stack.md
│   ├── architecture.md
│   ├── rules.md
│   ├── implementation.md
│   └── progress.md
├── docs/
│   └── README.md
├── data/
│   └── sample_repo/
│       ├── README.md
│       ├── requirements.txt
│       └── src/
│           ├── __init__.py
│           ├── core_engine.py
│           └── cli.py
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── main.py
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── repo_inspector.py
│   │   └── code_extractor.py
│   ├── storyboard/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── builder.py
│   │   └── script_writer.py
│   ├── renderer/
│   │   ├── __init__.py
│   │   ├── canvas.py
│   │   ├── title_slide.py
│   │   ├── architecture_slide.py
│   │   ├── code_slide.py
│   │   ├── terminal_slide.py
│   │   └── summary_slide.py
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── tts_synthesizer.py
│   │   └── silent_audio.py
│   ├── video/
│   │   ├── __init__.py
│   │   ├── assembler.py
│   │   └── validator.py
│   └── retrieval/
│       ├── __init__.py
│       ├── indexer.py
│       └── search_engine.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_analysis.py
    ├── test_storyboard.py
    ├── test_renderer.py
    ├── test_audio.py
    ├── test_video.py
    └── test_retrieval.py
```

---

## 2. Component Implementation Details

### 2.1 Configuration (`src/config.py`)
- Canvas dimensions: `CANVAS_WIDTH = 1920`, `CANVAS_HEIGHT = 1080`.
- Frame rate: `VIDEO_FPS = 30`.
- Max duration ceiling: `MAX_VIDEO_DURATION_SECONDS = 58.0` (Hard ceiling 60.0s).
- Target duration: `TARGET_DURATION_SECONDS = 50.0`.
- Dark palette tokens:
  - Background: `(13, 17, 23)` (`#0d1117`)
  - Surface: `(22, 27, 34)` (`#161b22`)
  - Border: `(48, 54, 61)` (`#30363d`)
  - Text Primary: `(240, 246, 252)` (`#f0f6fc`)
  - Text Muted: `(139, 148, 158)` (`#8b949e`)
  - Accent Blue: `(88, 166, 255)` (`#58a6ff`)
  - Accent Green: `(63, 185, 80)` (`#3fb950`)
  - Accent Purple: `(188, 140, 255)` (`#bc8cff`)

### 2.2 Repository Analysis (`src/analysis/`)
- `RepoInspector`:
  - `inspect(repo_path: Path) -> RepoMetadata`: Traverses filesystem, reads `README.md` for title and descriptions, parses Python files into AST, identifies primary entry points and classes.
- `CodeExtractor`:
  - `extract_snippet(file_path: Path, max_lines: int = 20) -> CodeSnippet`: Reads real source code, identifies key function or class, extracts verbatim lines and genuine line numbers.
  - Verifies file exists inside repository root (anti-hallucination guardrail).

### 2.3 Storyboard Engine (`src/storyboard/`)
- Models:
  - `SceneType`: Enum (`TITLE`, `ARCHITECTURE`, `CODE`, `TERMINAL`, `TESTS`, `SUMMARY`).
  - `Scene`: Pydantic model with `scene_id`, `type`, `title`, `narration`, `duration_seconds`, `visual_props`.
  - `Storyboard`: List of scenes, total duration validator enforcing `<= 58.0s`.
- `StoryboardBuilder`:
  - Assembles standard 6-scene sequence grounded in repository analysis.
  - Balances narration length and duration budgets.

### 2.4 Visual Renderer (`src/renderer/`)
- `Canvas`: Base Pillow class handling header chrome, window controls, title breadcrumb, subtle background grid, and lower-third subtitle banner.
- `TitleSlide`: Repo name, badges, description, tech stack tags.
- `ArchitectureSlide`: Multi-stage pipeline boxes with connecting arrows and labels.
- `CodeSlide`: Pygments-based syntax highlighting with line numbers and focus highlighting.
- `TerminalSlide`: Terminal window simulation with prompt, executed commands, and colored status output.
- `SummarySlide`: Key takeaways, installation snippet, and repository link.

### 2.5 Audio Engine (`src/audio/`)
- `TTSSynthesizer`:
  - Calls `pyttsx3` to export narration text to `.wav` files.
  - Fallback: `SilentAudioGenerator` creates 16-bit 44.1kHz stereo silent WAV files if pyttsx3 or sound driver is unavailable.

### 2.6 Video Assembler & Validator (`src/video/`)
- `VideoAssembler`:
  - Combines slide images and audio WAVs using MoviePy's `ImageClip` and `AudioFileClip`.
  - Applies 0.3s crossfade transitions between scenes.
  - Renders to MP4 using `imageio-ffmpeg` bundled binary with preset `fast`.
- `VideoValidator`:
  - Asserts `clip.duration < 60.0`.
  - Asserts `clip.size == (1920, 1080)`.
  - Asserts audio clip is present and synchronized.

### 2.7 Video Understanding & Retrieval (`src/retrieval/`)
- `VideoIndexer`:
  - Exports `video_index.json` containing scene metadata, timestamps, narration transcripts, and visual tokens.
- `SearchEngine`:
  - Ingests `video_index.json`.
  - Searches for keywords, code symbols, or natural language topics.
  - Returns ranked matches with exact `start_time` and `end_time` timestamps for instant seeking.

### 2.8 CLI Interface (`src/main.py`)
- Commands:
  - `generate`: Full end-to-end video generation and index creation.
  - `storyboard`: Exports JSON storyboard without video rendering.
  - `index`: Indexes an existing video and storyboard.
  - `search`: Queries video index by topic or keyword.
  - `demo`: Generates a complete developer video from `data/sample_repo/`.
