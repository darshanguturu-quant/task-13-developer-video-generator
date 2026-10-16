# Engineering Rules, Guardrails & Quality Standards
## Task 13: Developer Video Generator & Multimodal Retrieval Engine

---

## 1. Non-Negotiable Guardrails

### Guardrail 1: Hard Duration Ceiling (<60 Seconds)
- **Constraint**: Total generated video runtime MUST be strictly $<60.00$ seconds.
- **Enforcement**:
  - The Storyboard Builder enforces a target budget of 50.0 seconds.
  - The Video Assembler trims or rejects any composition exceeding 58.00 seconds.
  - An automated validator raises `DurationExceededError` if the final rendered MP4 duration exceeds 59.5 seconds.
  - CI test suite asserts `assert clip.duration < 60.0`.

### Guardrail 2: Anti-Hallucination & Code Grounding
- **Constraint**: No fabricated code snippets, artificial class names, or hallucinated CLI flags.
- **Enforcement**:
  - Visual code panels MUST display real lines extracted directly from files present in the ingested repository.
  - The code extractor checks file existence via `Path.is_file()` before snippet generation.
  - Terminal simulation commands MUST be verified against actual repository entry points or documented CLI commands.
  - No generative AI video diffusion models (Sora, Runway, Pika) may be invoked to invent synthetic UI.

### Guardrail 3: 100% Offline & Deterministic Execution
- **Constraint**: The entire pipeline (ingestion, storyboard, visual rasterization, TTS, assembly, indexing) must run without internet access.
- **Enforcement**:
  - `pyttsx3` (Windows SAPI5 / Linux eSpeak) handles TTS locally.
  - A fallback silent PCM generator is provided for headless CI containers without audio devices.
  - Bundled FFmpeg (via `imageio-ffmpeg`) ensures no external downloads or system PATH dependencies.
  - `claude -p` is an optional enhancer; deterministic template generation is the primary offline engine.

### Guardrail 4: Accessibility & Subtitle Grounding
- **Constraint**: Developers frequently watch technical videos with audio muted or in noisy environments.
- **Enforcement**:
  - Every scene must render an antialiased lower-third subtitle bar displaying the exact narration script text.
  - Subtitle contrast ratio must exceed WCAG AAA standards (white text `#ffffff` on `#161b22e6` dark container).

---

## 2. Coding & Quality Standards

- **Strict Type Annotations**: All function signatures must have full Python type hints (`str`, `int`, `Path`, `Optional[T]`, `List[T]`, `Dict[str, Any]`).
- **Pydantic Validation**: All intermediate data structures (scenes, storyboards, metadata, search results) must be validated via Pydantic v2 schemas.
- **Resource Cleanup**: All temporary image slides, audio buffers, and moviepy clips must be deterministically closed (`clip.close()`) to avoid file lock issues on Windows.
- **Path Portability**: Use `pathlib.Path` exclusively; no hardcoded OS-specific path separators.
- **Log Formatting**: Use `rich.console.Console` with ASCII-safe formatting to avoid encoding crashes on Windows `cp1252` terminals.
