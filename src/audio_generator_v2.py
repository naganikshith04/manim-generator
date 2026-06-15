"""
Audio Generator V2 - TTS → mp3 + word-level SRT.
Decoupled from Manim: generates audio independently, returns duration.

Backend: Kokoro-82M (default) — more natural neural TTS, runs locally.
Fallback: edge-tts (commented out below, swap BACKEND to switch back).
"""
import subprocess
import sys
from pathlib import Path
from typing import Tuple

# ── Backend selection ──────────────────────────────────────────────────────────
BACKEND = "kokoro"   # "kokoro" | "edge_tts"
# ──────────────────────────────────────────────────────────────────────────────

# Kokoro voice — af_heart is warm/natural female US English
# Full voice list: https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md
KOKORO_VOICE = "af_bella"   # Options: af_heart, af_bella, am_adam, am_michael, bf_emma, bm_george

# edge-tts voices (kept for reference / fallback)
EDGE_TTS_VOICES = {
    "female_us": "en-US-AriaNeural",
    "male_us":   "en-US-GuyNeural",
    "female_uk": "en-GB-SoniaNeural",
    "male_uk":   "en-GB-RyanNeural",
}

# Words per subtitle cue — 4 keeps it readable without covering the animation
WORDS_PER_CUE = 4


class AudioGeneratorV2:
    """Generate mp3 + SRT from narration text."""

    def __init__(self, voice: str = "female_us"):
        self.voice_key = voice
        if BACKEND == "kokoro":
            self._init_kokoro()
        else:
            self._init_edge_tts()

    def _init_kokoro(self):
        try:
            from kokoro import KPipeline
            self.pipeline = KPipeline(lang_code="a")  # 'a' = American English
            self.kokoro_voice = KOKORO_VOICE
        except ImportError:
            raise ImportError("Install kokoro: pip install kokoro --break-system-packages")

    def _init_edge_tts(self):
        try:
            import edge_tts
            self._edge_tts = edge_tts
            self.voice = EDGE_TTS_VOICES.get(self.voice_key, EDGE_TTS_VOICES["female_us"])
        except ImportError:
            raise ImportError("Install edge-tts: pip install edge-tts")

    def generate(self, text: str, output_dir: Path, problem_id: str) -> Tuple[Path, Path, float]:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        mp3_path = output_dir / f"{problem_id}_narration.mp3"
        srt_path = output_dir / f"{problem_id}_subs.srt"

        if BACKEND == "kokoro":
            self._generate_kokoro(text, mp3_path, srt_path)
        else:
            import asyncio
            asyncio.run(self._generate_edge_tts(text, mp3_path, srt_path))

        duration = self._get_duration(mp3_path)
        return mp3_path, srt_path, duration

    # ── Kokoro backend ─────────────────────────────────────────────────────────
    def _generate_kokoro(self, text: str, mp3_path: Path, srt_path: Path):
        import soundfile as sf
        import numpy as np

        samples = []
        word_timestamps = []  # list of (word, start_sec, end_sec)

        # KPipeline yields (graphemes, phonemes, audio_chunk)
        # We accumulate audio and build approximate word timestamps from chunk boundaries
        current_sec = 0.0
        sample_rate = 24000  # Kokoro default

        generator = self.pipeline(text, voice=self.kokoro_voice, speed=1.0, split_pattern=r'\n+')
        for gs, ps, audio in generator:
            if audio is None:
                continue
            chunk_samples = audio.numpy() if hasattr(audio, 'numpy') else np.array(audio)
            chunk_duration = len(chunk_samples) / sample_rate

            # Approximate word timestamps from grapheme segments
            words = gs.split() if gs else []
            if words:
                word_dur = chunk_duration / len(words)
                for i, word in enumerate(words):
                    w_start = current_sec + i * word_dur
                    w_end   = current_sec + (i + 1) * word_dur
                    word_timestamps.append((word, w_start, w_end))

            samples.append(chunk_samples)
            current_sec += chunk_duration

        # Write wav then convert to mp3 via ffmpeg
        if not samples:
            raise RuntimeError("Kokoro produced no audio")

        combined = np.concatenate(samples)
        wav_path = mp3_path.with_suffix('.wav')
        sf.write(str(wav_path), combined, sample_rate)

        # Convert wav → mp3
        subprocess.run([
            "ffmpeg", "-y", "-i", str(wav_path),
            "-codec:a", "libmp3lame", "-qscale:a", "2",
            str(mp3_path)
        ], capture_output=True, check=True)
        wav_path.unlink(missing_ok=True)

        # Build SRT from word timestamps
        srt_content = self._build_srt_from_words(word_timestamps)
        srt_path.write_text(srt_content, encoding="utf-8")

    def _build_srt_from_words(self, word_timestamps: list) -> str:
        """Group word timestamps into WORDS_PER_CUE-word SRT cues."""
        if not word_timestamps:
            return ""
        groups = []
        for i in range(0, len(word_timestamps), WORDS_PER_CUE):
            chunk = word_timestamps[i:i + WORDS_PER_CUE]
            start_ms = int(chunk[0][1] * 1000)
            end_ms   = int(chunk[-1][2] * 1000)
            words    = " ".join(w for w, _, _ in chunk)
            groups.append((start_ms, end_ms, words))

        lines = []
        for idx, (start_ms, end_ms, words) in enumerate(groups, 1):
            lines.append(str(idx))
            lines.append(f"{self._fmt_ms(start_ms)} --> {self._fmt_ms(end_ms)}")
            lines.append(words)
            lines.append("")
        return "\n".join(lines)

    # ── edge-tts backend (kept, swap BACKEND = "edge_tts" to use) ─────────────
    async def _generate_edge_tts(self, text: str, mp3_path: Path, srt_path: Path):
        communicate = self._edge_tts.Communicate(text, self.voice, boundary="WordBoundary")
        sub_maker = self._edge_tts.SubMaker()
        with open(mp3_path, "wb") as audio_f:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    sub_maker.feed(chunk)
        srt_content = self._group_srt_edge(sub_maker)
        srt_path.write_text(srt_content, encoding="utf-8")

    def _group_srt_edge(self, sub_maker) -> str:
        try:
            cues = sub_maker.cues
        except AttributeError:
            return sub_maker.get_srt()
        if not cues:
            return ""

        def parse(c):
            if hasattr(c, "start"):
                return int(c.start.total_seconds() * 1000), int(c.end.total_seconds() * 1000), c.content
            if isinstance(c, dict):
                return c["offset"] // 10_000, (c["offset"] + c["duration"]) // 10_000, c.get("text", "")
            return c[0] // 10_000, (c[0] + c[1]) // 10_000, c[2]

        groups = []
        for i in range(0, len(cues), WORDS_PER_CUE):
            chunk = cues[i:i + WORDS_PER_CUE]
            start_ms, _, _ = parse(chunk[0])
            _, end_ms, _   = parse(chunk[-1])
            words = " ".join(parse(c)[2] for c in chunk)
            groups.append((start_ms, end_ms, words))

        lines = []
        for idx, (start_ms, end_ms, words) in enumerate(groups, 1):
            lines.append(str(idx))
            lines.append(f"{self._fmt_ms(start_ms)} --> {self._fmt_ms(end_ms)}")
            lines.append(words)
            lines.append("")
        return "\n".join(lines)

    # ── Shared utils ───────────────────────────────────────────────────────────
    @staticmethod
    def _fmt_ms(ms: int) -> str:
        h  = ms // 3_600_000; ms %= 3_600_000
        m  = ms //    60_000; ms %=    60_000
        s  = ms //     1_000; ms %=     1_000
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    @staticmethod
    def _get_duration(mp3_path: Path) -> float:
        try:
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", str(mp3_path)],
                capture_output=True, text=True, timeout=10,
            )
            return float(result.stdout.strip())
        except Exception:
            return mp3_path.stat().st_size / (128 * 1024 / 8)


# Quick test
if __name__ == "__main__":
    gen = AudioGeneratorV2(voice="female_us")
    text = (
        "Here's a mind-bending math paradox. "
        "Two rings drilled from spheres of completely different sizes — "
        "yet they hold the exact same volume. "
        "Sounds impossible, right? "
        "The secret is that the math cancels perfectly. "
        "The sphere size doesn't matter at all — only the ring height does. "
        "Follow for more daily math surprises."
    )
    mp3, srt, dur = gen.generate(text, Path("/tmp/manim_test_kokoro"), "test_kokoro")
    print(f"MP3: {mp3}  ({dur:.1f}s)")
    print(f"SRT: {srt}")
    print("\nSRT content:")
    print(srt.read_text())
