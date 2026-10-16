"""Deterministic silent PCM WAV generator for headless environments."""

import wave
from pathlib import Path


class SilentAudioGenerator:
    """Generates standard 16-bit 44.1kHz PCM silent WAV files."""

    @staticmethod
    def generate_silent_wav(output_path: Path, duration_seconds: float, sample_rate: int = 44100) -> Path:
        """Create a silent WAV file of exact duration."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        n_channels = 2
        sampwidth = 2  # 16-bit
        n_frames = int(sample_rate * duration_seconds)
        silent_frame = b"\x00\x00\x00\x00"  # 16-bit stereo silent sample

        with wave.open(str(output_path), "wb") as wav_file:
            wav_file.setnchannels(n_channels)
            wav_file.setsampwidth(sampwidth)
            wav_file.setframerate(sample_rate)
            # Write frames in chunks
            chunk_size = 4096
            chunk = silent_frame * chunk_size
            written = 0
            while written + chunk_size <= n_frames:
                wav_file.writeframes(chunk)
                written += chunk_size
            remaining = n_frames - written
            if remaining > 0:
                wav_file.writeframes(silent_frame * remaining)

        return output_path
