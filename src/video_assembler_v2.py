"""
Video Assembler V2 - ffmpeg combines silent Manim video + audio + burned-in subtitles.
"""
import subprocess
import logging
import sys
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


# Subtitle style for YouTube Shorts (1080x1920).
# libass default PlayResY=288, so rendered_px = FontSize * (video_height/288).
# FontSize=8 → ~53px rendered. MarginV=75 → ~500px from bottom (above YouTube's
# channel/title overlay which covers ~300-350px from the bottom).
SUBTITLE_STYLE = (
    "FontName=Arial,"
    "FontSize=8,"
    "Bold=1,"
    "PrimaryColour=&H00FFFFFF,"   # white
    "OutlineColour=&H00000000,"   # black outline
    "BackColour=&H80000000,"      # semi-transparent black bg box
    "BorderStyle=3,"
    "Outline=3,"
    "Shadow=0,"
    "Alignment=2,"                # bottom-center
    "MarginV=75"                  # script units (~500px rendered) — above YT overlay
)


class VideoAssemblerV2:
    """Combine silent video + audio + SRT into final mp4."""

    def assemble(
        self,
        video_path: Path,
        audio_path: Path,
        srt_path: Path,
        output_path: Path,
        burn_subtitles: bool = True,
    ) -> Path:
        """
        Combine video + audio + subtitles.

        Args:
            video_path:      Silent .mp4 from Manim
            audio_path:      .mp3 from edge-tts
            srt_path:        .srt subtitle file
            output_path:     Destination .mp4
            burn_subtitles:  True = burn in (always visible), False = soft track

        Returns:
            Path to final video
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Convert SRT to absolute path with forward slashes (ffmpeg on Windows needs this)
        srt_abs = str(srt_path.resolve()).replace("\\", "/").replace(":", "\\:")

        if burn_subtitles:
            # Burn subtitles into video pixels
            vf = f"subtitles='{srt_abs}':force_style='{SUBTITLE_STYLE}'"
            cmd = [
                "ffmpeg", "-y",
                "-i", str(video_path),
                "-i", str(audio_path),
                "-vf", vf,
                "-c:v", "libx264",
                "-c:a", "aac",
                "-shortest",           # trim to shorter of video/audio
                "-movflags", "+faststart",
                str(output_path),
            ]
        else:
            # Soft subtitle track (separate, YouTube can replace with auto-captions)
            cmd = [
                "ffmpeg", "-y",
                "-i", str(video_path),
                "-i", str(audio_path),
                "-i", str(srt_path),
                "-c:v", "libx264",
                "-c:a", "aac",
                "-c:s", "mov_text",
                "-metadata:s:s:0", "language=eng",
                "-shortest",
                "-movflags", "+faststart",
                str(output_path),
            ]

        logger.info(f"  Assembling: {output_path.name}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        if result.returncode != 0:
            logger.error(f"  ffmpeg error:\n{result.stderr[-1000:]}")
            raise RuntimeError(f"ffmpeg failed: {result.stderr[-500:]}")

        logger.info(f"  ✅ Final video: {output_path} ({output_path.stat().st_size // 1024} KB)")
        return output_path

    def pad_video_to_duration(self, video_path: Path, target_duration: float, output_path: Path) -> Path:
        """
        If Manim rendered shorter than audio, freeze-pad the last frame.
        If longer, trim to target_duration.
        """
        output_path = Path(output_path)
        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_path),
            "-vf", f"tpad=stop_mode=clone:stop_duration={target_duration}",
            "-t", str(target_duration),
            "-c:v", "libx264",
            str(output_path),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode != 0:
            raise RuntimeError(f"Pad/trim failed: {result.stderr[-300:]}")
        return output_path

    @staticmethod
    def get_video_duration(video_path: Path) -> float:
        """Get video duration in seconds via ffprobe."""
        result = subprocess.run(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(video_path),
            ],
            capture_output=True, text=True, timeout=10
        )
        try:
            return float(result.stdout.strip())
        except ValueError:
            return 0.0


# Quick test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asm = VideoAssemblerV2()
    # asm.assemble(Path("silent.mp4"), Path("audio.mp3"), Path("subs.srt"), Path("final.mp4"))
    print("VideoAssemblerV2 loaded OK")
