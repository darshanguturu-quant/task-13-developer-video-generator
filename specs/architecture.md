# System Architecture & Pipeline Specification
## Task 13: Developer Video Generator & Multimodal Retrieval Engine

---

## 1. High-Level Architectural Flow

```
                      +-----------------------------+
                      |   Target Repository / URL   |
                      +--------------+--------------+
                                     |
                                     v
                      +-----------------------------+
                      |     Repo Analysis Layer     |
                      |  - AST Syntax Inspection    |
                      |  - README & Config Parsing  |
                      |  - Entry Point & CLI Detect |
                      +--------------+--------------+
                                     |
                                     v
                      +-----------------------------+
                      |  Storyboard & Pacing Engine |
                      |  - 5 to 7 Timed Scenes      |
                      |  - Hard Duration Guardrail  |
                      |    (Total Runtime <= 58.0s) |
                      |  - Technical Narration Text |
                      +--------------+--------------+
                                     |
                 +-------------------+-------------------+
                 |                                       |
                 v                                       v
+---------------------------------+   +---------------------------------+
|      Visual Rendering Engine    |   |     Audio Synthesis Engine      |
|  - 1080p PIL Canvas (Dark Mode) |   |  - pyttsx3 Local SAPI5 TTS      |
|  - Pygments Code Highlighting   |   |  - Silent WAV Fallback Mode     |
|  - Terminal Execution Simulator |   |  - Precise Track Duration Sync  |
|  - Architecture Diagram Vectors |   +----------------+----------------+
|  - Subtitles & Lower Thirds     |                    |
+----------------+----------------+                    |
                 |                                     |
                 +-------------------+-----------------+
                                     |
                                     v
                      +-----------------------------+
                      |  MoviePy Video Assembler    |
                      |  - Bundled FFmpeg Pipeline  |
                      |  - Video + Audio Merge      |
                      |  - Format: MP4 (H.264/AAC)  |
                      +--------------+--------------+
                                     |
                 +-------------------+-------------------+
                 |                                       |
                 v                                       v
+---------------------------------+   +---------------------------------+
|        developer_video.mp4      |   |   Multimodal Video Indexer      |
|     (Strictly < 60 Seconds)     |   |   - Scene Timestamps & OCR      |
|                                 |   |   - Narration Transcripts       |
|                                 |   |   - Semantic Search Engine      |
+---------------------------------+   +---------------------------------+
```

---

## 2. Core Subsystems & Components

### 2.1 Repository Analysis Engine (`src/analysis/`)
- **`repo_inspector.py`**:
  - Recursively discovers Python source files, excluding `.git`, `venv`, `__pycache__`, and `node_modules`.
  - Parses AST using `ast.parse()` to extract top-level classes, methods, docstrings, and decorators.
  - Extracts README headings, setup instructions, and badges.
  - Detects entry points (e.g. `main()`, `cli = typer.Typer()`, `argparse`).
- **`code_extractor.py`**:
  - Pulls authentic, representative code snippets (15–25 lines) from the most significant module.
  - Formats snippet with genuine line numbers and docstrings.
  - Flags any attempt to use non-existent source files (Anti-Hallucination Guardrail).

### 2.2 Storyboard & Pacing Engine (`src/storyboard/`)
- **`models.py`**:
  - `Scene`: `scene_id`, `title`, `scene_type` (`TITLE`, `ARCHITECTURE`, `CODE`, `TERMINAL`, `TESTS`, `SUMMARY`), `narration_text`, `duration_seconds`, `visual_data`.
  - `Storyboard`: List of 5–7 `Scene` objects, `total_duration`, `repository_name`.
- **`builder.py`**:
  - Generates the standard 6-scene sequence.
  - Dynamically calculates scene durations:
    - Scene 1 (Overview): 7.0s
    - Scene 2 (Architecture): 9.0s
    - Scene 3 (Core Code): 10.0s
    - Scene 4 (Terminal/Usage): 9.0s
    - Scene 5 (Testing & Guardrails): 8.0s
    - Scene 6 (Quickstart Summary): 7.0s
    - **Total Duration**: 50.0 seconds (safely within the 60.0s hard ceiling).
- **`script_writer.py`**:
  - Synthesizes concise, direct narration scripts for each scene.
  - Word count budgeted at 2.2–2.5 words per second to ensure natural vocal pacing without clipping.

### 2.3 Visual Rendering Engine (`src/renderer/`)
- **`canvas.py`**:
  - Creates 1920x1080 Pillow `RGBA` / `RGB` surfaces.
  - Applies a modern dark developer theme (`#0d1117` background, subtle grid dots `#1e293b`).
  - Draws top window chrome with colored control dots (red `#ff5f56`, yellow `#ffbd2e`, green `#27c93f`) and breadcrumb title.
  - Draws lower-third subtitle bar (`#161b22ee`) with clean, antialiased text.
- **`code_slide.py`**:
  - Tokenizes code using `pygments.lexers.PythonLexer`.
  - Renders syntax-colored tokens (keywords in purple/magenta, strings in emerald green, functions in cyan, comments in muted slate).
  - Emphasizes target lines with a subtle translucent highlight bar.
- **`architecture_slide.py`**:
  - Renders a multi-node architecture diagram showing Ingestion $\rightarrow$ Reasoning $\rightarrow$ Action $\rightarrow$ Output.
  - Draws rounded containers, component badges, and directional arrows.
- **`terminal_slide.py`**:
  - Simulates a terminal emulator window.
  - Displays user prompt `developer@box:~/repo$ python src/main.py --help`.
  - Displays formatted console logs, progress indicators, and status badges `[OK]`, `[PASS]`.
- **`title_slide.py` & `summary_slide.py`**:
  - Renders repository title, tagline, release version, metric pills (e.g. `25 Tests Passed`, `100% Offline`), and quickstart code.

### 2.4 Audio Synthesis & Sync (`src/audio/`)
- **`tts_synthesizer.py`**:
  - Uses `pyttsx3` to export narration scripts to `.wav` files.
  - Calibrates rate to 150 words per minute.
  - Provides a deterministic fallback synthesizer generating silent PCM `.wav` files when audio hardware is absent (e.g. Docker/CI).
- **`audio_aligner.py`**:
  - Analyzes rendered audio files, verifies audio clip durations match or fit within scene duration budgets.
  - Pads with slight trailing silence (0.3s) for clean transition acoustics.

### 2.5 MoviePy Video Assembly (`src/video/`)
- **`assembler.py`**:
  - Converts PIL slide images into `ImageClip` instances.
  - Attaches corresponding `AudioFileClip` to each image clip.
  - Concatenates scene clips with crossfade transitions (0.4s).
  - Encodes final video to `.mp4` using `imageio-ffmpeg` (libx264 codec, aac audio).
- **`validator.py`**:
  - Programmatically inspects output MP4.
  - Asserts `duration <= 58.0` seconds.
  - Asserts `width == 1920 and height == 1080`.
  - Asserts audio track exists and has no desync.

### 2.6 Multimodal Retrieval Engine (`src/retrieval/`)
- **`indexer.py`**:
  - Generates `video_index.json` containing:
    - Scene ID, Name, Type
    - Exact `[start_time_s, end_time_s]` timestamps
    - Full narration transcript text
    - Visual OCR tokens and code symbols appearing in that scene
    - Keyframe frame index
- **`search_engine.py`**:
  - Accepts text queries (e.g., `"terminal run"`, `"architecture"`, `"test guardrails"`).
  - Returns ranked scene matches with direct timestamp jump points (e.g. `00:26`), matched tokens, and scene summaries.
