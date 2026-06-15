"""
Visual Validator V2 - Gemini Vision validates rendered preview frame.
Migrated from google.generativeai (deprecated) to google.genai.
Simpler job now: just check "is the animation visually clear"
(no text-layout fighting since narration is in subtitles, not on screen).
"""
import subprocess
import tempfile
import logging
import base64
import sys
from pathlib import Path
from typing import Tuple, List

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings

# Prefer new google.genai SDK
try:
    from google import genai as google_genai
    from google.genai import types as genai_types
    GENAI_NEW = True
except ImportError:
    GENAI_NEW = False

try:
    import google.generativeai as genai_old
    from PIL import Image
    GENAI_OLD = True
except ImportError:
    GENAI_OLD = False


VISION_PROMPT = """You are reviewing a frame from a math/science YouTube Shorts animation.
The video is VISUAL ONLY — narration happens via subtitles, not on-screen text.

Score this frame out of 15 for visual quality. Check:

1. Mathematical clarity (0-5): Are the shapes/equations clearly drawn and readable?
2. Layout (0-5): Is everything inside the frame? No cutoff objects? Nothing overlapping badly?
3. Visual appeal (0-5): Dark background, good colors, engaging composition?

Return your response as:
SCORE: <number>/15
ISSUES: <comma-separated list of issues, or "none">
FEEDBACK: <one sentence>

Be strict. A score < 8 means the frame will be retried."""


class VisualValidatorV2:
    """Validate a rendered Manim frame using Gemini Vision."""

    def __init__(self, logger: logging.Logger = None):
        self.logger = logger or logging.getLogger(__name__)
        self._check_availability()

    def _check_availability(self):
        if not GENAI_NEW and not GENAI_OLD:
            raise ImportError("Install google-genai: pip install google-genai")

    def validate(self, code: str, problem_id: str) -> Tuple[int, List[str]]:
        """
        Render one preview frame from code and validate with Gemini Vision.

        Returns:
            (score 0-15, feedback_list)
        """
        frame_path = self._render_frame(code, problem_id)
        if frame_path is None:
            self.logger.warning(f"  Frame render failed for {problem_id} — skipping visual check")
            return 0, ["Could not render preview frame"]

        try:
            score, issues, feedback = self._analyze_frame(frame_path)
            self.logger.info(f"  Visual score: {score}/15 — {feedback}")
            if issues and issues != ["none"]:
                for issue in issues:
                    self.logger.warning(f"    Issue: {issue}")
            return score, [feedback] + issues
        finally:
            try:
                frame_path.unlink()
            except Exception:
                pass

    # ------------------------------------------------------------------

    def _render_frame(self, code: str, problem_id: str) -> Path | None:
        """Write code to temp file and render a single low-quality frame."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            script = tmp / f"preview_{problem_id}.py"
            script.write_text(code, encoding="utf-8")

            # Extract class name
            import re
            match = re.search(r"class\s+(\w+)\s*\(", code)
            if not match:
                return None
            class_name = match.group(1)

            frame_dir = tmp / "frames"
            frame_dir.mkdir()

            # Render single frame at low quality
            cmd = [
                "manim", "-ql",
                "--save_last_frame",
                f"--media_dir={frame_dir}",
                str(script),
                class_name,
            ]
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True, text=True, timeout=60
                )
            except (subprocess.TimeoutExpired, FileNotFoundError):
                return None

            # Find the output frame
            frames = list(frame_dir.rglob("*.png"))
            if not frames:
                return None

            # Copy to a persistent temp file
            import shutil
            dest = Path(tempfile.mktemp(suffix=".png"))
            shutil.copy(frames[0], dest)
            return dest

    def _analyze_frame(self, frame_path: Path) -> Tuple[int, List[str], str]:
        """Send frame to Gemini Vision and parse response."""
        if GENAI_NEW:
            return self._analyze_new_sdk(frame_path)
        else:
            return self._analyze_old_sdk(frame_path)

    def _analyze_new_sdk(self, frame_path: Path) -> Tuple[int, List[str], str]:
        client = google_genai.Client(api_key=settings.GOOGLE_API_KEY)
        img_bytes = frame_path.read_bytes()

        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=[
                genai_types.Part.from_bytes(data=img_bytes, mime_type="image/png"),
                VISION_PROMPT,
            ],
        )
        return self._parse_response(response.text)

    def _analyze_old_sdk(self, frame_path: Path) -> Tuple[int, List[str], str]:
        genai_old.configure(api_key=settings.GOOGLE_API_KEY)
        model = genai_old.GenerativeModel("gemini-3-flash-preview")
        img = Image.open(frame_path)
        response = model.generate_content([VISION_PROMPT, img])
        return self._parse_response(response.text)

    @staticmethod
    def _parse_response(text: str) -> Tuple[int, List[str], str]:
        import re
        score = 0
        issues = []
        feedback = text.strip()

        score_match = re.search(r"SCORE:\s*(\d+)\s*/\s*15", text, re.IGNORECASE)
        if score_match:
            score = int(score_match.group(1))

        issues_match = re.search(r"ISSUES:\s*(.+)", text, re.IGNORECASE)
        if issues_match:
            raw = issues_match.group(1).strip()
            issues = [i.strip() for i in raw.split(",") if i.strip().lower() != "none"]

        fb_match = re.search(r"FEEDBACK:\s*(.+)", text, re.IGNORECASE)
        if fb_match:
            feedback = fb_match.group(1).strip()

        return score, issues, feedback
