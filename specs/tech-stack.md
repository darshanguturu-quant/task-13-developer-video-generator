# Technology Stack & Implementation Decisions
## Task 13: Developer Video Generator & Multimodal Retrieval Engine

---

## 1. Selected Technologies & Rationale

| Layer | Component | Selected Technology | Rationale & Tradeoffs |
| :--- | :--- | :--- | :--- |
| **Language Runtime** | Python 3.12 | Python 3.12 64-bit | Native typing, modern AST features, cross-platform performance. |
| **Video Assembly** | Video & Audio Compositing | **MoviePy 2.x** + **imageio-ffmpeg** | High-level compositing of image clips, audio clips, and transitions. `imageio-ffmpeg` provides a bundled, self-contained FFmpeg binary, eliminating system-level FFmpeg installation headaches. |
| **Visual Rendering** | 1080p Canvas & Layout | **Pillow (PIL) 11.x** | Sub-millisecond rasterization of dark-themed UI cards, glassmorphic headers, window chrome, and diagrams. Deterministic to the single pixel without headless browser overhead. |
| **Code Syntax Highlighting** | Terminal & Code Panels | **Pygments 2.x** | Industry standard syntax tokenization for 300+ languages. Formats real repo snippets into styled RGB tokens for Pillow rendering. |
| **Audio Voiceover** | Text-to-Speech (TTS) | **pyttsx3 2.99** + Fallback Synthesizer | 100% offline, zero cloud API fees, no network latency. Direct SAPI5 integration on Windows. Includes an automated silent audio generator for headless CI/CD runners. |
| **Code Inspection** | Repository Analysis | Python `ast` & `pathlib` | Fast, deterministic parsing of syntax trees, function signatures, docstrings, classes, and entry points. No LLM needed for code parsing. |
| **Reasoning Layer** | Narrative Refinement | `claude -p` Thin Wrapper | Optional narrative polish and executive elevator pitch generation. Deterministic template fallback ensures zero downtime when offline. |
| **Schema Validation** | Data Contracts | **Pydantic v2** | Strict validation of Storyboard, Scene, Asset, and VideoIndex models with automated duration constraint checking. |
| **CLI & User Interface** | Command Line Tool | **Typer** + **Rich** | Ergonomic subcommands (`generate`, `storyboard`, `index`, `search`, `demo`), formatted tables, and progress bars. |
| **Testing & Evaluation** | Test Framework | **Pytest** + **Pytest-Cov** | Fast, comprehensive unit and integration tests verifying duration bounds, resolution, video track integrity, and retrieval accuracy. |

---

## 2. Dependency Specification (`requirements.txt`)

```text
moviepy>=2.1.0
imageio-ffmpeg>=0.5.0
pillow>=11.0.0
pygments>=2.17.0
pyttsx3>=2.90.0
pydantic>=2.0.0
typer>=0.12.0
rich>=13.7.0
pyyaml>=6.0.0
pytest>=8.0.0
pytest-cov>=4.0.0
```

---

## 3. Architecture Trade-Off Analysis

### 3.1 Deterministic Video Rendering vs. Generative Diffusion Models
- **Generative Diffusion (Sora / Runway / Pika)**:
  - *Cons*: Prone to severe hallucinations (fake code, garbled text, non-existent terminal commands), excessive latency (5–15 minutes per generation), expensive API tokens, and variable durations.
  - *Decision*: **REJECTED**.
- **Deterministic Canvas + Real Code AST**:
  - *Pros*: 100% grounded in real codebase, pixel-crisp typography, deterministic runtime ($<30$s rendering), zero token costs, strict duration compliance ($\le 58$s).
  - *Decision*: **ADOPTED**.

### 3.2 Offline TTS vs. Cloud Neural Voice
- **Cloud TTS (ElevenLabs, Azure Speech, OpenAI Audio)**:
  - *Cons*: Requires active API keys, introduces network failure points, incurs per-character billing, fails in offline/isolated test grading environments.
  - *Decision*: **REJECTED for core workflow**.
- **Local SAPI5 / pyttsx3 + Deterministic Wave Synthesizer**:
  - *Pros*: Operates locally, instant audio generation, exact duration calculation, zero external network calls.
  - *Decision*: **ADOPTED**.
