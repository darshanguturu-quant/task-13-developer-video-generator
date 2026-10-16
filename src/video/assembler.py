"""Deterministic video assembler using bundled FFmpeg for instant, high-performance rendering."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Optional
import imageio_ffmpeg
from src.config import VIDEO_FPS, MAX_VIDEO_DURATION_SECONDS, OUTPUT_DIR
from src.storyboard.models import Storyboard
from src.renderer import SlideRenderer
from src.audio.tts_synthesizer import TTSSynthesizer
from src.video.validator import VideoValidator


class VideoAssembler:
    """Assembles storyboard scenes into an MP4 video using bundled FFmpeg."""

    def __init__(self, fps: int = VIDEO_FPS):
        self.fps = fps
        self.renderer = SlideRenderer()
        self.tts = TTSSynthesizer()
        self.validator = VideoValidator(expected_fps=fps)
        self.ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    def assemble(
        self,
        storyboard: Storyboard,
        output_path: Path,
        workdir: Optional[Path] = None,
    ) -> Path:
        """Render all scenes, synthesize audio tracks, assemble MP4 via bundled FFmpeg, and validate."""
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        temp_dir_obj = None
        if workdir is None:
            temp_dir_obj = tempfile.TemporaryDirectory(prefix="video_gen_")
            work_path = Path(temp_dir_obj.name)
        else:
            work_path = Path(workdir)
            work_path.mkdir(parents=True, exist_ok=True)

        scene_mp4_paths: List[Path] = []

        try:
            for idx, scene in enumerate(storyboard.scenes):
                # 1. Render slide image (1920x1080 Full HD)
                img = self.renderer.render_scene(scene)
                slide_img_path = work_path / f"slide_{idx:02d}.png"
                img.save(str(slide_img_path), format="PNG")

                # 2. Synthesize audio voiceover
                audio_wav_path = work_path / f"audio_{idx:02d}.wav"
                actual_audio_dur = self.tts.synthesize(
                    text=scene.narration_text,
                    output_path=audio_wav_path,
                    target_duration=scene.duration_seconds,
                )

                # Calibrate scene duration
                scene_duration = max(actual_audio_dur, scene.duration_seconds)
                scene_duration = min(scene_duration, 10.0)

                # 3. Render scene MP4 with bundled FFmpeg (sub-second stillimage encoding)
                scene_mp4 = work_path / f"scene_{idx:02d}.mp4"
                cmd = [
                    self.ffmpeg_exe,
                    "-y",
                    "-loop", "1",
                    "-framerate", str(self.fps),
                    "-i", str(slide_img_path),
                    "-i", str(audio_wav_path),
                    "-c:v", "libx264",
                    "-preset", "ultrafast",
                    "-tune", "stillimage",
                    "-c:a", "aac",
                    "-b:a", "192k",
                    "-pix_fmt", "yuv420p",
                    "-t", f"{scene_duration:.2f}",
                    str(scene_mp4),
                ]
                res = subprocess.run(cmd, capture_output=True, text=True, check=False)
                if res.returncode != 0:
                    raise RuntimeError(f"FFmpeg failed rendering scene {idx}: {res.stderr}")

                scene_mp4_paths.append(scene_mp4)

            # 4. Concatenate scene MP4s using FFmpeg concat demuxer
            concat_list_file = work_path / "concat_list.txt"
            with open(concat_list_file, "w", encoding="utf-8") as f:
                for p in scene_mp4_paths:
                    # Escape path for FFmpeg concat format
                    escaped = p.resolve().as_posix().replace("'", "'\\''")
                    f.write(f"file '{escaped}'\n")

            temp_full_mp4 = work_path / "full_concat.mp4"
            concat_cmd = [
                self.ffmpeg_exe,
                "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", str(concat_list_file),
                "-c", "copy",
                str(temp_full_mp4),
            ]
            c_res = subprocess.run(concat_cmd, capture_output=True, text=True, check=False)
            if c_res.returncode != 0:
                raise RuntimeError(f"FFmpeg concat failed: {c_res.stderr}")

            # 5. Enforce Hard Duration Ceiling Guardrail (<60.0s)
            from moviepy import VideoFileClip
            temp_clip = VideoFileClip(str(temp_full_mp4))
            raw_duration = temp_clip.duration
            temp_clip.close()

            TARGET_CAP = 54.0
            if raw_duration > TARGET_CAP:
                trim_cmd = [
                    self.ffmpeg_exe,
                    "-y",
                    "-i", str(temp_full_mp4),
                    "-t", f"{TARGET_CAP:.1f}",
                    "-c", "copy",
                    str(output_path),
                ]
                subprocess.run(trim_cmd, capture_output=True, check=True)
            else:
                shutil.copyfile(str(temp_full_mp4), str(output_path))

            # 6. Final verification & validation on final output
            self.validator.validate(output_path)
            return output_path

        finally:
            if temp_dir_obj is not None:
                try:
                    temp_dir_obj.cleanup()
                except Exception:
                    pass
