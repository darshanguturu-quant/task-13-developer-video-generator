"""Text-to-speech synthesis engine using isolated pyttsx3 subprocess with automatic silent fallback."""

import os
import subprocess
import sys
import wave
from pathlib import Path
from typing import Optional
from src.audio.silent_audio import SilentAudioGenerator
from src.config import TARGET_WPM

_SUBPROCESS_SCRIPT = """
import sys
import pyttsx3

text = sys.argv[1]
out_file = sys.argv[2]
rate = int(sys.argv[3]) if len(sys.argv) > 3 else 145

engine = pyttsx3.init()
engine.setProperty('rate', rate)
engine.save_to_file(text, out_file)
engine.runAndWait()
"""


class TTSSynthesizer:
    """Synthesizes technical voiceover to WAV files using isolated local TTS subprocess."""

    def __init__(self, rate: int = TARGET_WPM):
        self.rate = rate

    def synthesize(self, text: str, output_path: Path, target_duration: Optional[float] = None) -> float:
        """Synthesize text to WAV file and return actual audio duration in seconds."""
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        success = False

        try:
            res = subprocess.run(
                [sys.executable, "-c", _SUBPROCESS_SCRIPT, text, str(output_path), str(self.rate)],
                capture_output=True,
                text=True,
                timeout=8,
                check=False,
            )
            if res.returncode == 0 and output_path.is_file() and output_path.stat().st_size > 44:
                success = True
        except Exception:
            success = False

        if not success:
            # Fall back to deterministic silent audio
            fallback_duration = target_duration if target_duration else max(3.0, len(text.split()) / 2.5)
            SilentAudioGenerator.generate_silent_wav(output_path, fallback_duration)
            return fallback_duration

        # Measure duration of created WAV
        try:
            with wave.open(str(output_path), "rb") as wf:
                frames = wf.getnframes()
                rate = wf.getframerate()
                duration = frames / float(rate)
                return round(duration, 2)
        except Exception:
            return target_duration or 5.0
