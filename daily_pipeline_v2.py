"""
Daily Pipeline V2 — Visual-only Manim + audio + burned-in CC subtitles.

Architecture:
  Gemini      → narration script (plain text)
  edge-tts    → audio.mp3 + word-level SRT
  Claude      → visual-only Manim code (no VoiceoverScene, no narration text)
  Manim       → silent.mp4
  Gemini Vision → frame validation
  ffmpeg      → final.mp4 (video + audio + burned-in subtitles)

Usage:
    python daily_pipeline_v2.py
    python daily_pipeline_v2.py --categories geometry algebra probability
    python daily_pipeline_v2.py --no-upload
    python daily_pipeline_v2.py --skip-validate   # skip Gemini Vision check
"""
import argparse
import gc
import json
import logging
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).parent / "src"))
sys.path.insert(0, str(Path(__file__).parent))

from config import settings


def _sanitize_manim_code(code: str) -> str:
    """Remove common AI-generated Manim patterns that break older versions."""
    import re
    # Remove weight= kwarg from MathTex/Tex (not supported; causes Mobject init error)
    code = re.sub(r',\s*weight\s*=\s*[A-Z_]+', '', code)
    code = re.sub(r'\bweight\s*=\s*[A-Z_]+\s*,?\s*', '', code)

    # ── 3D sanitizer (only fires when code contains 3D mobjects) ─────────
    # If the LLM generated ThreeDAxes / Dot3D / Arrow3D but used plain Scene,
    # patch the class declaration to ThreeDScene — leave 2D-only code alone.
    THREE_D_MARKERS = ('ThreeDAxes', 'Dot3D', 'Arrow3D', 'ThreeDScene',
                       'Surface', 'ParametricSurface')
    if any(m in code for m in THREE_D_MARKERS):
        # Patch Scene → ThreeDScene (only if not already ThreeDScene)
        code = re.sub(
            r'(class\s+\w+\s*\()\s*Scene\s*\)',
            r'\1ThreeDScene)',
            code,
        )
        # Fix LaggedStartMap(Anim, vgroup) → LaggedStart(*[Anim(d) for d in vgroup])
        # Pattern: LaggedStartMap(SomeAnim, some_vgroup, lag_ratio=X)
        code = re.sub(
            r'LaggedStartMap\(\s*(\w+)\s*,\s*(\w+)\s*,\s*lag_ratio\s*=\s*([\d.]+)\s*\)',
            r'LaggedStart(*[\1(d) for d in \2], lag_ratio=\3)',
            code,
        )
        # Also fix fix_in_frame() method calls → note for manual fix
        # (add_fixed_in_frame_mobjects must be called on self, so we can't
        # auto-rewrite it safely; flag it instead so the richness gate can
        # catch it as a render error and trigger fix())

    return code
from problem_curator import ProblemGenerator, ProblemScorer
from src.trend_scraper import get_trends
from src.narration_generator_v2 import NarrationGeneratorV2
from src.audio_generator_v2 import AudioGeneratorV2
from src.code_generator_v2 import CodeGeneratorV2
from src.visual_validator_v2 import VisualValidatorV2
from src.video_assembler_v2 import VideoAssemblerV2
from upload_all_videos import upload_videos_batch, upload_multi_platform_batch
from src.channel_router import channel_for_problem, get_display
from src.richness_gate import scan as richness_scan, diff_rich_apis, best_candidate

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[
        logging.FileHandler(settings.LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

MAX_CODE_ATTEMPTS = 3
MIN_VISUAL_SCORE  = 8   # out of 15


# ─────────────────────────────────────────────────────────────────────────────
class PipelineV2:

    def __init__(self, skip_validate: bool = False):
        self.problem_gen    = ProblemGenerator()
        self.problem_scorer = ProblemScorer()
        self.narration_gen  = NarrationGeneratorV2(backend="claude_bedrock")  # gemini 403'd, direct key 401'd
        self.audio_gen      = AudioGeneratorV2(voice="female_us")
        self.code_gen       = CodeGeneratorV2()
        self.assembler      = VideoAssemblerV2()
        self.skip_validate  = skip_validate

        try:
            self.validator = VisualValidatorV2(logger=logger)
        except Exception as e:
            logger.warning(f"Visual validator unavailable: {e}")
            self.validator = None

    # ── Problem selection ─────────────────────────────────────────────────
    def select_problems(self, categories: List[str]) -> List[Dict]:
        logger.info(f"🎲 Selecting problems for: {categories}")
        import json as _json, random as _random
        from pathlib import Path as _Path
        from src.channel_router import get_channel

        # Dedup source: ONLY uploaded_videos.json (source of truth — on YouTube)
        _bank_path     = _Path(__file__).parent / 'data' / 'problems.json'
        _uploaded_path = _Path(__file__).parent / 'output' / 'uploaded_videos.json'
        _bank     = _json.loads(_bank_path.read_text()) if _bank_path.exists() else []
        _uploaded = set(_json.loads(_uploaded_path.read_text())) if _uploaded_path.exists() else set()
        _session_ids = set()

        # ── Fetch trends once per channel type in this run ────────────────
        _trend_cache = {}
        def _get_trend_data(cat: str) -> dict:
            ch = get_channel(cat)
            if ch not in _trend_cache:
                logger.info(f"  🔍 Fetching trends for channel: {ch}")
                _trend_cache[ch] = get_trends(ch)
                td = _trend_cache[ch]
                logger.info(f"  📈 Concept: {td['concept']} | {len(td['titles'])} titles")
            return _trend_cache[ch]

        approved = []
        for cat in categories:
            # Try static bank first
            _candidates = [
                p for p in _bank
                if p.get('category', '').lower() == cat.lower()
                and p['id'] not in _uploaded
                and p['id'] not in _session_ids
            ]
            if _candidates:
                best = _random.choice(_candidates)
                best['quality_score'] = 85
                approved.append(best)
                _session_ids.add(best['id'])
                logger.info(f"  ✅ {cat} (bank): {best['title']}")
                continue

            # Generate with AI — now trend-aware + concept-locked
            td      = _get_trend_data(cat)
            channel = get_channel(cat)
            concept = td.get("concept") if channel in ("cs", "ai") else None
            # concept_titles first (topic-specific), then style_titles (hook patterns)
            hooks   = td.get("concept_titles", []) + td.get("style_titles", [])

            logger.info(f"  🤖 Generating for '{cat}' | concept={concept} | {len(hooks)} trend hooks")
            candidates = self.problem_gen.generate_problems(
                count=3,
                category=cat,
                trending_hooks=hooks,
                concept=concept,
                channel=channel,
            )
            if not candidates:
                logger.error(f"  ❌ No candidates for {cat}")
                continue

            scored = sorted(
                [(self.problem_scorer.score_problem(p)["total_score"], i, p)
                 for i, p in enumerate(candidates)],
                reverse=True
            )
            score, _, best = scored[0]
            best["quality_score"] = score
            if score >= 70:
                approved.append(best)
                logger.info(f"  ✅ {cat} (AI+trends): {best['title']} ({score}/100)")
            else:
                logger.warning(f"  ⚠️  {cat}: best score {score}/100 — skipped")
        return approved

    # ── Single video ──────────────────────────────────────────────────────
    def make_video(self, problem: Dict, upload: bool = True) -> Optional[Path]:
        pid = problem["id"]
        out_dir = settings.VIDEOS_DIR / pid
        out_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"\n{'─'*60}")
        logger.info(f"🎬  {pid}: {problem['title']}")
        logger.info(f"{'─'*60}")

        # 1. Narration
        logger.info("  [1/5] Generating narration script...")
        narration = self.narration_gen.generate(problem)
        word_count = len(narration.split())
        logger.info(f"  ✅ {word_count} words")

        # 2. Audio + SRT
        logger.info("  [2/5] Generating audio + subtitles...")
        mp3_path, srt_path, duration = self.audio_gen.generate(
            narration, settings.AUDIO_DIR, pid
        )
        logger.info(f"  ✅ Audio: {mp3_path.name} ({duration:.1f}s)")
        logger.info(f"  ✅ SRT:   {srt_path.name}")

        # 3. Manim code — with retries + richness gate
        logger.info("  [3/5] Generating visual-only Manim code...")
        script_path = None
        class_name  = None
        category    = problem.get("category", "")

        # Track all candidates (code, richness_result) to pick best on final failure
        candidates: list = []
        last_error:  str = ""
        prev_rich_apis: set = set()
        attempt_richness_log: list = []   # per-attempt richness % for trajectory logging
        gate_rejections: int = 0
        accepted_via_best: bool = False
        judge_rejections_on_gate_pass: int = 0  # pincer metric: gate passed but judge rejected

        for attempt in range(1, MAX_CODE_ATTEMPTS + 1):
            logger.info(f"    Attempt {attempt}/{MAX_CODE_ATTEMPTS}...")
            try:
                # First attempt: fresh generation; subsequent: targeted fix
                if attempt == 1 or not prev_rich_apis:
                    code = self.code_gen.generate(problem, duration=duration)
                else:
                    logger.info(f"    Using fix() — preserving: {prev_rich_apis}")
                    code = self.code_gen.fix(
                        problem, duration,
                        failed_code=candidates[-1][0],
                        error_msg=last_error,
                        prev_rich_apis=prev_rich_apis,
                    )
                    # AST diff: reject if retry dropped rich APIs
                    fixed_gate = richness_scan(code, category)
                    dropped, _ = diff_rich_apis(prev_rich_apis, fixed_gate.rich_apis_in_play)
                    if dropped:
                        last_error = (
                            f"Your fix dropped these rich APIs: {dropped}. "
                            f"You must restore them. Do not simplify to plain Text."
                        )
                        logger.warning(f"    ✗ Fix dropped rich APIs {dropped} — re-retrying")
                        candidates.append((code, fixed_gate))
                        prev_rich_apis = fixed_gate.rich_apis_in_play  # use what's left
                        continue

                code = _sanitize_manim_code(code)

                # ── Richness gate (AST, pre-render) ──────────────────────
                gate = richness_scan(code, category)
                logger.info(
                    f"    Richness gate: {gate.richness_pct:.0f}% rich, "
                    f"{gate.bland_pct:.0f}% bland, score={gate.score:.0f} "
                    f"({'PASS' if gate.passed else 'FAIL'})"
                )
                candidates.append((code, gate))
                attempt_richness_log.append(gate.richness_pct)
                logger.info(
                    f"    [richness trajectory] attempt {attempt}: "
                    f"{' → '.join(f'{r:.0f}%' for r in attempt_richness_log)}"
                )

                if not gate.passed:
                    gate_rejections += 1
                    last_error = gate.reject_reason
                    prev_rich_apis = gate.rich_apis_in_play  # preserve what exists
                    logger.warning(f"    ✗ Richness gate failed — {gate.reject_reason[:120]}")
                    if attempt == MAX_CODE_ATTEMPTS:
                        # Accept best candidate rather than giving up entirely
                        best_code, best_gate = best_candidate(candidates)
                        accepted_via_best = True
                        logger.warning(
                            f"  ⚠️  All attempts failed gate — using best candidate "
                            f"(score={best_gate.score:.0f}, richness={best_gate.richness_pct:.0f}%)"
                        )
                        code = best_code
                        gate = best_gate
                    else:
                        continue

                class_name  = self.code_gen.extract_class_name(code, pid)
                script_path = settings.SCRIPTS_DIR / f"{pid}_v2.py"
                script_path.parent.mkdir(parents=True, exist_ok=True)
                script_path.write_text(code, encoding="utf-8", newline="\n")
                logger.info(f"    Script: {script_path.name} (class: {class_name})")

                prev_rich_apis = gate.rich_apis_in_play  # update for next iteration if needed

                # Optional visual validation (frame-based)
                if self.validator and not self.skip_validate:
                    score, feedback = self.validator.validate(code, pid)
                    if score < MIN_VISUAL_SCORE:
                        # Gate passed but judge rejected — pincer metric
                        judge_rejections_on_gate_pass += 1
                        # Route through fix(), not regeneration — repair the spatial
                        # issue while preserving the rich scene (escalation ladder rule:
                        # plan sound → failure localized → repair, don't restart).
                        last_error = "Visual validator repair needed: " + "; ".join(feedback)
                        logger.warning(
                            f"    ✗ Visual score {score}/15 — routing to fix() "
                            f"(preserving rich APIs: {prev_rich_apis})"
                        )
                        for fb in feedback:
                            logger.warning(f"      {fb}")
                        continue
                    logger.info(f"    ✅ Visual score {score}/15")

                break  # code approved
            except Exception as e:
                last_error = str(e)
                logger.error(f"    Code gen error: {e}")
                if attempt == MAX_CODE_ATTEMPTS:
                    if candidates:
                        best_code, best_gate = best_candidate(candidates)
                        logger.warning(f"  ⚠️  Using best candidate after errors (score={best_gate.score:.0f})")
                        code = best_code
                        class_name  = self.code_gen.extract_class_name(code, pid)
                        script_path = settings.SCRIPTS_DIR / f"{pid}_v2.py"
                        script_path.parent.mkdir(parents=True, exist_ok=True)
                        script_path.write_text(code, encoding="utf-8", newline="\n")
                    else:
                        logger.error(f"  ❌ All {MAX_CODE_ATTEMPTS} attempts failed")
                        return None

        if not script_path:
            return None

        # ── Richness metrics summary (for post-run analysis) ──────────────
        final_richness = attempt_richness_log[-1] if attempt_richness_log else 0.0
        logger.info(
            f"  📊 Richness metrics | pid={pid} | "
            f"attempts={len(attempt_richness_log)} | "
            f"gate_rejections={gate_rejections} | "
            f"judge_on_gate_pass={judge_rejections_on_gate_pass} | "
            f"accept_via_best={accepted_via_best} | "
            f"trajectory={'→'.join(f'{r:.0f}' for r in attempt_richness_log)} | "
            f"final_richness={final_richness:.0f}%"
        )

        # 4. Render silent video
        logger.info("  [4/5] Rendering silent video with Manim...")
        silent_path = self._render(script_path, class_name, pid, out_dir, duration)
        if silent_path is None:
            return None

        # 5. Assemble final video
        logger.info("  [5/5] Assembling final video...")
        final_path = out_dir / f"{pid}_final.mp4"
        try:
            # Pad/trim if Manim duration drifted from audio
            rendered_dur = VideoAssemblerV2.get_video_duration(silent_path)
            if abs(rendered_dur - duration) > 2.0:
                logger.info(f"    Duration drift {rendered_dur:.1f}s vs {duration:.1f}s — padding/trimming")
                padded = out_dir / f"{pid}_padded.mp4"
                silent_path = self.assembler.pad_video_to_duration(silent_path, duration, padded)

            self.assembler.assemble(silent_path, mp3_path, srt_path, final_path)
            logger.info(f"  ✅ Final: {final_path}")
            return final_path
        except Exception as e:
            logger.error(f"  ❌ Assembly failed: {e}")
            return None

    # ── Manim render ──────────────────────────────────────────────────────
    def _render(
        self, script_path: Path, class_name: str, pid: str,
        out_dir: Path, expected_duration: float
    ) -> Optional[Path]:
        """Run Manim, return path to rendered mp4."""
        cmd = [
            "manim", "-qm",  # medium quality (1280x720/30fps) — less memory than -qh
            "--format=mp4",
            f"--media_dir={out_dir}",
            str(script_path),
            class_name,
        ]
        logger.info(f"    Running: {' '.join(cmd)}")
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600, encoding='utf-8', errors='replace')
        except subprocess.TimeoutExpired:
            logger.error("    ❌ Manim timed out (600s)")
            return None
        except FileNotFoundError:
            logger.error("    ❌ manim not found — is it installed?")
            return None

        if result.returncode != 0:
            logger.error(f"    ❌ Manim failed:\n{result.stderr[-800:]}")
            return None

        # Find rendered mp4
        mp4s = list(out_dir.rglob("*.mp4"))
        if not mp4s:
            logger.error("    ❌ No mp4 found after render")
            return None

        video = max(mp4s, key=lambda p: p.stat().st_mtime)
        logger.info(f"    ✅ Rendered: {video.name}")
        return video

    # ── Problem cache ─────────────────────────────────────────────────────
    @staticmethod
    def _save_problems_cache(problems: List[Dict]):
        """Upsert generated problems into data/pipeline_v2_cache.json keyed by id."""
        import json as _json
        cache_path = Path("data/pipeline_v2_cache.json")
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache = {}
        if cache_path.exists():
            try:
                cache = _json.loads(cache_path.read_text(encoding="utf-8"))
            except Exception:
                cache = {}
        for p in problems:
            cache[p["id"]] = p
        cache_path.write_text(_json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info(f"  Saved {len(problems)} problems to pipeline_v2_cache.json")

    # ── Full daily run ────────────────────────────────────────────────────
    def run(self, categories: List[str], upload: bool = True, platforms: List[str] = None) -> Dict:
        platforms = platforms or ["youtube"]
        start = datetime.now()

        logger.info("=" * 60)
        logger.info("🚀  DAILY PIPELINE V2")
        logger.info(f"    Date:       {start.strftime('%Y-%m-%d %H:%M')}")
        logger.info(f"    Categories: {categories}")
        logger.info(f"    Upload:     {upload}")
        logger.info(f"    Platforms:  {', '.join(platforms)}")
        logger.info("=" * 60)

        problems = self.select_problems(categories)
        if not problems:
            logger.error("❌ No problems approved — aborting")
            return {"success": False, "videos": 0}

        final_videos = []
        video_problems = []  # keep problem dict paired with video path
        for i, problem in enumerate(problems):
            path = self.make_video(problem, upload=upload)
            if path:
                final_videos.append(str(path))
                video_problems.append(problem)
            # Free memory between renders; Manim leaves large objects on the heap
            gc.collect()
            if i < len(problems) - 1:
                logger.info("  💤 Sleeping 15s between renders to let memory settle...")
                time.sleep(15)

        # Save generated problems to cache so uploader can find metadata by ID
        self._save_problems_cache(video_problems)

        uploaded = 0
        if upload and final_videos:
            # Log channel routing for visibility
            for p in video_problems:
                ch = channel_for_problem(p)
                display = get_display(ch)
                logger.info(f"  🎯 [{p['id']}] category={p.get('category','')} → channel={ch} ({display['name']})")
            logger.info(f"\n📤 Uploading {len(final_videos)} video(s) to: {', '.join(platforms)}...")
            # Free Manim render memory before upload to avoid OOM SIGKILL
            gc.collect()
            time.sleep(10)
            uploaded = upload_multi_platform_batch(
                video_files=final_videos,
                problems=video_problems,
                platforms=platforms,
                privacy="public",
            )

        duration_min = (datetime.now() - start).total_seconds() / 60
        logger.info("\n" + "=" * 60)
        logger.info(f"✅  DONE — {len(final_videos)}/{len(problems)} videos, {uploaded} uploaded")
        logger.info(f"    Duration: {duration_min:.1f} min")
        logger.info("=" * 60)

        return {
            "success": len(final_videos) > 0,
            "problems": len(problems),
            "videos": len(final_videos),
            "uploaded": uploaded,
        }


# ─────────────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Manim daily pipeline v2")
    parser.add_argument(
        "--categories", nargs="+",
        default=["geometry", "algebra", "probability", "dsa", "dsa"],
    )
    parser.add_argument("--no-upload",      action="store_true")
    parser.add_argument("--skip-validate",  action="store_true",
                        help="Skip Gemini Vision frame check (faster)")
    parser.add_argument(
        "--platforms", nargs="+",
        default=["youtube"],
        choices=["youtube", "instagram", "tiktok"],
        help="Platforms to upload to (default: youtube)",
    )
    args = parser.parse_args()

    pipeline = PipelineV2(skip_validate=args.skip_validate)
    result = pipeline.run(
        categories=args.categories,
        upload=not args.no_upload,
        platforms=args.platforms,
    )
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
