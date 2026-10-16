"""Audio synthesis package exports."""

from src.audio.silent_audio import SilentAudioGenerator
from src.audio.tts_synthesizer import TTSSynthesizer

__all__ = [
    "SilentAudioGenerator",
    "TTSSynthesizer",
]
