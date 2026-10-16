"""Tests for audio voiceover synthesis and silent fallback."""

import wave
from pathlib import Path
from src.audio.silent_audio import SilentAudioGenerator
from src.audio.tts_synthesizer import TTSSynthesizer


def test_silent_audio_generator(tmp_path: Path):
    out_wav = tmp_path / "test_silent.wav"
    res = SilentAudioGenerator.generate_silent_wav(out_wav, duration_seconds=3.5, sample_rate=44100)
    assert res.is_file()

    with wave.open(str(res), "rb") as wf:
        assert wf.getnchannels() == 2
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == 44100
        frames = wf.getnframes()
        dur = frames / float(wf.getframerate())
        assert abs(dur - 3.5) < 0.05


def test_tts_synthesizer(tmp_path: Path):
    synth = TTSSynthesizer()
    out_wav = tmp_path / "test_speech.wav"
    dur = synth.synthesize("Hello developer. Testing voice synthesis.", out_wav, target_duration=4.0)

    assert out_wav.is_file()
    assert dur > 0.0
    assert out_wav.stat().st_size > 44
