# Product Requirements Document (PRD)
## Task 13: Developer Video Generator & Multimodal Retrieval Engine

---

## 1. Executive Summary & Objective

Software repositories often suffer from documentation friction: developers skim or overlook long READMEs, architectural designs are buried across nested directories, and onboarding engineers struggle to grasp system dataflow rapidly.

The **Developer Video Generator** is an automated, deterministic video synthesis and retrieval engine. It ingests any software repository (via local path or Git URL), statically inspects the codebase (AST, docstrings, configuration, dependency graphs, and CLI entry points), and deterministically produces a professional, high-resolution (1080p, 30fps) developer video strictly **under 60 seconds** (target: 45–55 seconds).

In addition, it features an integrated **Video Understanding & Retrieval Engine** that indexes scenes, keyframes, transcripts, and code visual markers to enable instant semantic and timestamped navigation (e.g. querying "Where is the authentication guardrail?" or "Show terminal usage").

---

## 2. Target Personas & Use Cases

1. **New Developer Onboarding**: Rapidly assimilate repository architecture, key abstractions, and CLI usage in under 1 minute.
2. **Open-Source Maintainers**: Automatically generate video release walkthroughs alongside changelogs on every minor/major release.
3. **Engineering Leads & Reviewers**: Audit repository capabilities, test coverage, and guardrails via an audiovisual executive summary.
4. **Developer Advocates**: Produce consistent, high-fidelity technical overviews without manual screen recording or video editing suites.

---

## 3. Core Functional Requirements

### 3.1 Repository Ingestion & Code Understanding
- **Local & Remote Ingestion**: Accept local directory paths or GitHub repository URLs (via clone or shallow fetch).
- **AST & Symbol Extraction**: Parse Python (and generic language) AST to identify module hierarchy, primary classes, core functions, and entry points.
- **Documentation & Metadata Extraction**: Extract repository title, description, license, dependencies (`requirements.txt`, `pyproject.toml`), and test statistics.
- **Grounding Verification**: Reject or flag ungrounded elements; prevent hallucinated APIs, fictitious modules, or fake terminal outputs.

### 3.2 Grounded Storyboard Generation (5–7 Scenes)
Generate a strictly timed 5–7 scene storyboard structured as:
1. **Scene 1: Title & System Overview** (Project name, badges, core value proposition, tech stack).
2. **Scene 2: System Architecture & Dataflow** (Component relationship diagram, flow pipeline).
3. **Scene 3: Core Engine & API Deep Dive** (Syntax-highlighted real source code snippet with highlighted lines).
4. **Scene 4: Execution Workflow & CLI Simulation** (Terminal recording/simulation showing command execution and sample output).
5. **Scene 5: Reliability, Security & Testing** (Guardrail enforcement, test suite status, test coverage metrics).
6. **Scene 6: Summary & Quickstart** (Installation command, next steps, repository links).

### 3.3 Strict Hard Duration Limit (<60 Seconds)
- **Hard Enforcement**: Total video runtime MUST NOT exceed 60.00 seconds.
- **Pacing Engine**: Calculate narration speech rate (approx. 140–160 WPM) and dynamically calibrate per-scene visual duration.
- **Safety Margin**: Target total duration of 48.0–54.0 seconds to guarantee compliance across all rendering environments.

### 3.4 Deterministic Visual Asset Generation
- **Dark Developer Theme**: Modern slate/navy palette (`#0d1117`, `#161b22`, `#58a6ff`, `#2ea043`).
- **Pygments Code Highlighting**: True-to-life syntax highlighting on custom terminal/editor cards with line numbers and focus highlights.
- **Dynamic Architecture Diagram**: Vector-rendered modular flowcharts showing module inputs, engines, and outputs.
- **Terminal Simulation**: Realistic terminal chrome with window buttons, active prompt styling (`$ command`), and stdout streaming.
- **Captions & Lower Thirds**: High-contrast, accessibility-compliant subtitles embedded in the bottom frame.

### 3.5 Audio Synthesis & Synchronization
- **Deterministic Offline TTS**: Synthesize technical voiceover using `pyttsx3` (Windows SAPI5 / Linux eSpeak), producing localized WAV audio without cloud API dependencies.
- **Silent Fallback Mode**: If running in headless audio-less environments, generate synchronized silent audio tracks with full embedded subtitles, avoiding rendering failures.
- **Exact Track Alignment**: Align audio duration with video frame sequences using MoviePy's `CompositeAudioClip`.

### 3.6 Multimodal Video Understanding & Retrieval Engine
- **Scene & Timestamp Indexing**: Automatically generate a structured index (`video_index.json`) mapping scene IDs, timestamps (`start_time`, `end_time`), narration transcripts, visual OCR tokens, and code symbols.
- **Search & Retrieval API**: Query the index via keyword, regex, or semantic match to retrieve exact timestamps, scene previews, and transcripts.

---

## 4. Non-Functional Requirements & Guardrails

- **Anti-Hallucination Guardrail**: Never fabricate code, functions, or CLI flags not present in the ingested repository.
- **100% Deterministic & Reproducible**: Identical inputs yield identical storyboards and video compositions.
- **Performance Budget**: Full video rendering completed in $<45$ seconds on standard multi-core CPU hardware without GPU acceleration.
- **Zero Cloud Video Diffusion**: No generative AI video models (Runway, Sora, Pika) that invent fictional UI elements.
- **Offline Capable**: All core rendering, syntax highlighting, diagramming, and TTS must operate fully offline.

---

## 5. Success Metrics & Verification Standards

| Metric | Target | Verification Method |
| :--- | :--- | :--- |
| **Duration Compliance** | $\le 58.0$ seconds | Automated Pytest check (`clip.duration < 60.0`) |
| **Video Resolution** | 1920x1080 (Full HD) | Automated probe (`clip.size == (1920, 1080)`) |
| **Framerate** | 30.0 fps | Automated probe (`clip.fps == 30`) |
| **Scene Count** | 5 to 7 scenes | Storyboard validator |
| **Code Grounding** | 100% verified files | AST symbol locator validation |
| **Search Accuracy** | 100% top-1 recall for known tokens | Retrieval test suite |
