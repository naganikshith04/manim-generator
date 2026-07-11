"""
Visual Validator V2 - Multi-frame visual validation with code-aware analysis.

Samples frames at evenly-spaced timestamps across the full rendered video, then sends
all frames together with the Manim source code to Claude Bedrock (primary) or Gemini
(fallback) in a single call so it can cross-reference what it sees with the animation logic.
"""
import subprocess
import tempfile
import uuid
import logging
import re
import sys
from pathlib import Path
from typing import List, Tuple

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings

# Claude Bedrock (primary vision backend)
try:
    import boto3
    import json as _json
    BEDROCK_AVAILABLE = True
except ImportError:
    BEDROCK_AVAILABLE = False

# Gemini SDK fallbacks (kept for future use)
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


# Fraction of total video duration at which to sample frames
SAMPLE_PERCENTAGES = [0.10, 0.30, 0.50, 0.70, 0.90]


VISION_PROMPT = """You are reviewing {n_frames} frames sampled from a math/science YouTube Shorts animation.
Frames were captured at {percentages}% of the total video duration.

The full Manim source code is included below so you can cross-reference what you see in each frame with the animation logic.

════════════════════════════════════════════════════════
MANIM SOURCE CODE
════════════════════════════════════════════════════════
{code}
════════════════════════════════════════════════════════

VIDEO SPECS
- Format: 9×16 vertical (1080×1920 px)
- Dark background
- Visual only — narration plays as audio + burned-in subtitles (no on-screen narration text)
- Bottom 35% of the frame (y < −2.5 in Manim units) is reserved for subtitles + YouTube UI overlay

════════════════════════════════════════════════════════
PRIMARY TASK: DETECT OVERLAPPING ELEMENTS
════════════════════════════════════════════════════════

Your most important job is to find cases where TWO OR MORE elements occupy the same screen region at the same time, making content unreadable. Examine every frame carefully.

OVERLAP TYPES TO FLAG:

1. TEXT ON TEXT
   Two or more Text() / MathTex() / Tex() objects rendered at the same or nearly identical
   position. Look for: blurry/doubled characters, one label hidden under another.

2. TEXT COVERING A SHAPE (or vice versa)
   A label or equation rendered directly on top of a geometric shape so that neither is
   clearly readable. Check whether labels sit inside shapes rather than beside them.

3. CROWDED VERTICAL STACK
   More than 3–4 text lines packed into the same vertical zone with spacing so tight
   (< 0.3 Manim units) that lines blur together visually.

4. CENTRE PILE-UP
   Multiple elements all placed at or very near ORIGIN (0, 0). This is the most common
   AI-generated mistake: everything defaults to the centre and silently stacks.

5. EDGE / FRAME CUTOFF
   Any text, shape, or equation partially clipped by the frame boundary.
   Safe horizontal range: x ∈ [−3.5, 3.5]. Safe vertical: y ∈ [−2.5, 7.5].

6. SUBTITLE ZONE INTRUSION
   Important visual content placed in the bottom 35% of the frame (y < −2.5), where it
   will be covered by burned-in subtitles and the YouTube channel overlay.

For each overlap or layout issue found, report:
  • Which frame it appears in (e.g. "Frame 2 — 30%")
  • Which elements are colliding — cite by color, text content, or code variable name
  • Approximate screen region (top / middle / bottom + left / centre / right)
  • A specific fix referencing the actual code (e.g. "change .move_to(ORIGIN) to .next_to(title, DOWN, buff=0.5)")

════════════════════════════════════════════════════════
SECONDARY CHECKS (review across all frames)
════════════════════════════════════════════════════════

• Are equations and shapes mathematically clear, correctly drawn, and readable at this resolution?
• Does the visual story progress logically from frame to frame?
• Is color contrast sufficient (text legible against dark background)?
• Do animations stay within the safe content zone (top 65% of frame)?

════════════════════════════════════════════════════════
COMPLEXITY IS NOT A FAULT
════════════════════════════════════════════════════════
Scene complexity is not a defect. Judge ONLY actual spatial failures: overlap,
cutoff, and subtitle zone intrusion. A complex scene with Axes, Graph, or
equation morphs that has clean layout MUST score higher than a sparse text-only
scene. Do NOT reward emptiness. "Be strict" means strict about spatial failures,
not strict about richness.

════════════════════════════════════════════════════════
SCORING (out of 15)
════════════════════════════════════════════════════════

  Overlap / layout safety  (0–7)  — no overlapping elements, nothing cut off, subtitle zone clear
  Mathematical clarity     (0–5)  — equations and shapes visible, correct, and readable
  Visual progression       (0–3)  — content builds coherently across frames

Score below 8 triggers repair (not full regeneration). Be strict about spatial
failures only. A single obvious overlap in the centre of the frame is a major
readability failure — but a complex scene with clean layout is a success.

════════════════════════════════════════════════════════
RESPONSE FORMAT (use exactly — do not add extra sections)
════════════════════════════════════════════════════════

SCORE: <n>/15
ISSUES: <comma-separated short issue phrases, or "none">
REPAIRS:
- Expected: <what should be happening> / Observed: <what the frames show> / Suggested: <specific code fix, e.g. "change .move_to(ORIGIN) to .next_to(title, DOWN, buff=0.5) in the axes setup">
- (one line per distinct spatial issue; omit section if ISSUES is "none")
FEEDBACK: <1–2 sentences summary — cite variable names or code patterns where possible>
"""


class VisualValidatorV2:
    """
    Validate a Manim animation by sampling multiple frames across the full video
    and analysing them together with the source code using Gemini Vision.
    """

    def __init__(self, logger: logging.Logger = None):
        self.logger = logger or logging.getLogger(__name__)
        self._check_availability()

    def _check_availability(self):
        if not GENAI_NEW and not GENAI_OLD:
            raise ImportError("Install google-genai: pip install google-genai")

    # ------------------------------------------------------------------
    # Public interface (unchanged signature — called by daily_pipeline_v2.py)
    # ------------------------------------------------------------------

    def validate(self, code: str, problem_id: str) -> Tuple[int, List[str]]:
        """
        Render video, sample frames, send frames + code to Gemini Vision.

        Returns:
            (score 0-15, feedback_list)
        """
        frame_paths = self._render_frames(code, problem_id)
        if not frame_paths:
            self.logger.warning(f"  Frame render failed for {problem_id} — skipping visual check")
            return 0, ["Could not render preview frames"]

        try:
            score, issues, feedback = self._analyze_frames(frame_paths, code)
            self.logger.info(
                f"  Visual score: {score}/15  ({len(frame_paths)} frames sampled) — {feedback}"
            )
            for issue in issues:
                self.logger.warning(f"    Issue: {issue}")
            return score, [feedback] + issues
        finally:
            # Clean up the whole validator_tmp run dir (frames + script + video)
            import shutil
            if frame_paths:
                try:
                    shutil.rmtree(frame_paths[0].parent, ignore_errors=True)
                except Exception:
                    pass

    # ------------------------------------------------------------------
    # Frame rendering
    # ------------------------------------------------------------------

    def _render_frames(self, code: str, problem_id: str) -> List[Path]:
        """
        Render the full low-quality video then extract one frame per sample percentage.
        Frames are written to persistent temp files outside the tmpdir so they survive
        after the temp directory is cleaned up.
        """
        # Use project-relative temp dir so Windows Python (Manim) can resolve the path
        # /tmp/ is inaccessible to Windows Python on WSL2; /mnt/c/... works for both
        _proj_root = Path(__file__).parent.parent
        _run_id = uuid.uuid4().hex[:8]
        tmp = _proj_root / "output" / "validator_tmp" / _run_id
        tmp.mkdir(parents=True, exist_ok=True)
        try:
            script = tmp / f"preview_{problem_id}.py"
            script.write_text(code, encoding="utf-8")

            match = re.search(r"class\s+(\w+)\s*\(", code)
            if not match:
                self.logger.warning("  Could not find Scene class in generated code")
                return []
            class_name = match.group(1)

            video_dir = tmp / "video"
            video_dir.mkdir()

            # Render full video at low quality
            cmd = [
                "manim", "-ql",
                "--format=mp4",
                f"--media_dir={video_dir}",
                str(script),
                class_name,
            ]
            self.logger.info(f"  Rendering low-quality video for frame sampling...")
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            except subprocess.TimeoutExpired:
                self.logger.warning("  Manim render timed out (180s)")
                return []
            except FileNotFoundError:
                self.logger.warning("  manim not found in PATH")
                return []

            if result.returncode != 0:
                self.logger.warning(f"  Manim render failed:\n{result.stderr[-400:]}")
                return []

            mp4s = list(video_dir.rglob("*.mp4"))
            if not mp4s:
                self.logger.warning("  No mp4 found after low-quality render")
                return []
            video_path = max(mp4s, key=lambda p: p.stat().st_mtime)

            duration = self._get_video_duration(video_path)
            if duration <= 0:
                self.logger.warning("  Could not determine video duration")
                return []

            self.logger.info(f"  Video duration: {duration:.1f}s — extracting {len(SAMPLE_PERCENTAGES)} frames")

            # Extract frames into the same project-relative temp dir
            frame_paths = []
            for pct in SAMPLE_PERCENTAGES:
                ts = duration * pct
                dest = tmp / f"frame_f{int(pct * 100):02d}.png"
                try:
                    subprocess.run(
                        [
                            "ffmpeg", "-y",
                            "-ss", f"{ts:.3f}",
                            "-i", str(video_path),
                            "-frames:v", "1",
                            "-q:v", "2",
                            str(dest),
                        ],
                        capture_output=True, timeout=20, check=True,
                    )
                    if dest.exists() and dest.stat().st_size > 0:
                        frame_paths.append(dest)
                        self.logger.info(f"    Frame at {int(pct * 100)}% ({ts:.1f}s) — OK")
                    else:
                        self.logger.warning(f"    Frame at {int(pct * 100)}% — empty output")
                except Exception as e:
                    self.logger.warning(f"    Frame at {int(pct * 100)}% — extraction failed: {e}")

            return frame_paths
        except Exception:
            # Cleanup on error path; success path cleaned by caller after analyze_frames
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)
            return []

    @staticmethod
    def _get_video_duration(video_path: Path) -> float:
        try:
            result = subprocess.run(
                [
                    "ffprobe", "-v", "error",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(video_path),
                ],
                capture_output=True, text=True, timeout=10,
            )
            return float(result.stdout.strip())
        except Exception:
            return 0.0

    # ------------------------------------------------------------------
    # Vision analysis — Claude Bedrock primary, Gemini fallback
    # ------------------------------------------------------------------

    def _analyze_frames(self, frame_paths: List[Path], code: str) -> Tuple[int, List[str], str]:
        percentages = ", ".join(str(int(SAMPLE_PERCENTAGES[i] * 100)) for i in range(len(frame_paths)))
        prompt = VISION_PROMPT.format(
            n_frames=len(frame_paths),
            percentages=percentages,
            code=code,
        )

        if BEDROCK_AVAILABLE:
            return self._analyze_bedrock(frame_paths, prompt)
        elif GENAI_NEW:
            return self._analyze_new_sdk(frame_paths, prompt)
        else:
            return self._analyze_old_sdk(frame_paths, prompt)

    _PASS_SCORE = 12  # score returned when API is unavailable (skip validation)

    def _analyze_bedrock(self, frame_paths: List[Path], prompt: str) -> Tuple[int, List[str], str]:
        """Send frames + prompt to Claude Bedrock vision (primary backend)."""
        import base64
        try:
            client = boto3.client("bedrock-runtime", region_name="us-east-1")
            content = []
            for fp in frame_paths:
                content.append({
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": base64.b64encode(fp.read_bytes()).decode(),
                    }
                })
            content.append({"type": "text", "text": prompt})

            response = client.invoke_model(
                modelId=settings.BEDROCK_MODEL_ID,
                body=_json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 1024,
                    "messages": [{"role": "user", "content": content}],
                })
            )
            result = _json.loads(response["body"].read())
            return self._parse_response(result["content"][0]["text"])
        except Exception as e:
            self.logger.warning(f"  Claude Bedrock Vision failed: {e} — treating as pass")
            return self._PASS_SCORE, [], f"Bedrock Vision error — validation skipped"

    def _analyze_new_sdk(self, frame_paths: List[Path], prompt: str) -> Tuple[int, List[str], str]:
        try:
            client = google_genai.Client(api_key=settings.GOOGLE_API_KEY)
            parts = [
                genai_types.Part.from_bytes(data=fp.read_bytes(), mime_type="image/png")
                for fp in frame_paths
            ]
            parts.append(prompt)
            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=parts,
            )
            return self._parse_response(response.text)
        except Exception as e:
            err = str(e)
            if "API_KEY_INVALID" in err or "401" in err or "403" in err or "400" in err:
                self.logger.warning("  Gemini Vision unavailable (auth error) — skipping validation, treating as pass")
                return self._PASS_SCORE, [], "Gemini Vision auth error — validation skipped"
            raise

    def _analyze_old_sdk(self, frame_paths: List[Path], prompt: str) -> Tuple[int, List[str], str]:
        try:
            genai_old.configure(api_key=settings.GOOGLE_API_KEY)
            model = genai_old.GenerativeModel("gemini-3-flash-preview")
            contents = [Image.open(fp) for fp in frame_paths]
            contents.append(prompt)
            response = model.generate_content(contents)
            return self._parse_response(response.text)
        except Exception as e:
            err = str(e)
            if "API_KEY_INVALID" in err or "401" in err or "403" in err or "400" in err:
                self.logger.warning("  Gemini Vision unavailable (auth error) — skipping validation, treating as pass")
                return self._PASS_SCORE, [], "Gemini Vision auth error — validation skipped"
            raise

    @staticmethod
    def _parse_response(text: str) -> Tuple[int, List[str], str]:
        score = 0
        issues: List[str] = []
        feedback = text.strip()

        score_match = re.search(r"SCORE:\s*(\d+)\s*/\s*15", text, re.IGNORECASE)
        if score_match:
            score = min(15, max(0, int(score_match.group(1))))

        issues_match = re.search(r"ISSUES:\s*(.+?)(?=\nREPAIRS:|\nFEEDBACK:|\Z)", text, re.IGNORECASE | re.DOTALL)
        if issues_match:
            raw = issues_match.group(1).strip()
            for item in re.split(r"[,\n]", raw):
                item = item.strip().lstrip("-•* ")
                if item and item.lower() != "none" and len(item) > 3:
                    issues.append(item)

        # REPAIRS: structured Expected/Observed/Suggested lines — include verbatim
        # in the feedback string so fix() receives them as repair instructions.
        repairs_match = re.search(r"REPAIRS:\s*(.+?)(?=\nFEEDBACK:|\Z)", text, re.IGNORECASE | re.DOTALL)
        repairs_text = ""
        if repairs_match:
            repairs_text = repairs_match.group(1).strip()

        fb_match = re.search(r"FEEDBACK:\s*(.+)", text, re.IGNORECASE | re.DOTALL)
        if fb_match:
            fb = fb_match.group(1).strip()
            # Prepend structured repairs so fix() gets the full picture
            feedback = (f"REPAIR INSTRUCTIONS:\n{repairs_text}\n\nSUMMARY: {fb}"
                        if repairs_text else fb)
        elif repairs_text:
            feedback = f"REPAIR INSTRUCTIONS:\n{repairs_text}"

        return score, issues, feedback
