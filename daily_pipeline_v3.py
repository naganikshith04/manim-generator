"""
Daily Pipeline V3 — Mythos-chain Manim Shorts.

3-stage LLM chain per video:
  Stage 1: MathDirector     → math dossier (LaTeX parts + color identity)
  Stage 2: Cinematographer  → shot list (beat-by-beat camera grammar)
  Stage 3: CodeGeneratorV3  → ThreeDScene script (executes shot list literally)

Then: Manim render → audio (edge-tts) → ffmpeg assemble → upload

Usage:
    python daily_pipeline_v3.py                    # uses channel_router
    python daily_pipeline_v3.py --channel math     # math | cs | ai
    python daily_pipeline_v3.py --no-upload        # skip YouTube/IG upload
    python daily_pipeline_v3.py --dry-run          # stages 1-2 only, print dossier+shots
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
from typing import Dict, Optional

sys.path.insert(0, str(Path(__file__).parent / "src"))
sys.path.insert(0, str(Path(__file__).parent))

from config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("pipeline_v3")


# ---------------------------------------------------------------------------
# Imports (same as V2 where unchanged)
# ---------------------------------------------------------------------------
from problem_curator import ProblemGenerator, ProblemScorer
from src.trend_scraper import get_trends
from src.narration_generator_v2 import NarrationGeneratorV2
from src.audio_generator_v2 import AudioGeneratorV2
from src.video_assembler_v2 import VideoAssemblerV2
from src.manim_renderer import ManimRenderer
from src.visual_validator_v2 import VisualValidatorV2
from upload_all_videos import upload_multi_platform_batch
from src.channel_router import channel_for_problem, get_display
from src.richness_gate import scan as richness_scan

# Mythos chain
from src.mythos.math_director import MathDirector
from src.mythos.cinematographer_agent import CinematographerAgent
from src.mythos.code_generator_v3 import CodeGeneratorV3

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

MAX_RENDER_ATTEMPTS = 3


def _sanitize_manim_code(code: str) -> str:
    """Remove common AI-generated patterns that break Manim."""
    import re
    code = re.sub(r',\s*weight\s*=\s*[A-Z_]+', '', code)
    code = re.sub(r'\bweight\s*=\s*[A-Z_]+\s*,?\s*', '', code)
    return code


def select_problem(channel: str) -> Optional[Dict]:
    """Pick today's problem for the given channel."""
    from src.channel_router import get_display
    import os

    # Load series state for this channel
    state_files = {
        "math": "data/series_state.json",
        "cs":   "data/series_state_cs.json",
        "ai":   "data/series_state_ai.json",
    }
    state_file = Path(state_files.get(channel, "data/series_state.json"))
    state = {}
    if state_file.exists():
        state = json.loads(state_file.read_text())

    day = state.get("day", 1)
    concept = state.get("concept", "")

    # Get trends
    try:
        trends = get_trends(channel=channel)
    except Exception as e:
        log.warning(f"Trend scraper failed: {e} — using concept only")
        trends = []

    # Curate problem
    generator = ProblemGenerator()
    try:
        problem = generator.generate(
            channel=channel,
            concept=concept,
            trends=trends,
            day=day,
        )
    except Exception as e:
        log.error(f"Problem generation failed: {e}")
        return None

    # Advance state
    state["day"] = day + 1
    state_file.write_text(json.dumps(state, indent=2))

    return problem


def run_mythos_chain(problem: Dict, duration: float, dry_run: bool = False) -> Dict:
    """Run the 3-stage Mythos chain. Returns {code, math_dossier, shot_list}."""
    log.info("Stage 1: MathDirector → math dossier")
    math_director = MathDirector()
    math_dossier = math_director.run(problem)
    log.info(f"  Dossier: {len(math_dossier.get('formulas', []))} formulas, "
             f"key concept: {math_dossier.get('key_visual_concept', '')[:60]}")

    log.info("Stage 2: CinematographerAgent → shot list")
    cinematographer = CinematographerAgent()
    shot_list = cinematographer.run(problem, math_dossier, duration)
    shots = shot_list.get("shots", [])
    log.info(f"  Shot list: {len(shots)} beats, "
             f"camera score: {shot_list.get('camera_score', '')[:80]}")

    if dry_run:
        print("\n=== MATH DOSSIER ===")
        print(json.dumps(math_dossier, indent=2))
        print("\n=== SHOT LIST ===")
        print(json.dumps(shot_list, indent=2))
        return {"math_dossier": math_dossier, "shot_list": shot_list, "code": None}

    log.info("Stage 3: CodeGeneratorV3 → Manim ThreeDScene")
    code_gen = CodeGeneratorV3()
    code = code_gen.generate(problem, duration, math_dossier, shot_list)
    code = _sanitize_manim_code(code)
    log.info(f"  Generated {len(code)} chars of Manim code")

    return {
        "code": code,
        "math_dossier": math_dossier,
        "shot_list": shot_list,
        "code_gen": code_gen,
    }


def render_with_repair(
    problem: Dict,
    duration: float,
    code: str,
    chain_result: Dict,
    output_dir: Path,
) -> Optional[Path]:
    """Render Manim with up to MAX_RENDER_ATTEMPTS repair loops."""
    renderer = ManimRenderer()
    code_gen: CodeGeneratorV3 = chain_result["code_gen"]
    math_dossier = chain_result["math_dossier"]
    shot_list = chain_result["shot_list"]

    class_name = CodeGeneratorV3.extract_class_name(code, problem["id"])
    script_path = output_dir / f"mythos_{problem['id']}.py"

    for attempt in range(1, MAX_RENDER_ATTEMPTS + 1):
        log.info(f"  Render attempt {attempt}/{MAX_RENDER_ATTEMPTS}: {class_name}")
        script_path.write_text(code, encoding="utf-8")

        result = renderer.render(script_path, class_name, output_dir)
        if result.get("success"):
            log.info(f"  ✅ Render OK on attempt {attempt}")
            return Path(result["output_path"])

        error_msg = result.get("error", "unknown render error")
        log.warning(f"  ❌ Render failed: {error_msg[:200]}")

        if attempt < MAX_RENDER_ATTEMPTS:
            log.info(f"  Repairing...")
            code = code_gen.fix(
                problem, duration, code, error_msg, math_dossier, shot_list
            )
            code = _sanitize_manim_code(code)
            class_name = CodeGeneratorV3.extract_class_name(code, problem["id"])

    log.error(f"  All {MAX_RENDER_ATTEMPTS} render attempts failed.")
    return None


def run_pipeline(channel: str, no_upload: bool = False, dry_run: bool = False) -> bool:
    """Run the full V3 pipeline for one channel."""
    log.info(f"=== Mythos Pipeline V3 | channel={channel} | {datetime.now().strftime('%Y-%m-%d %H:%M')} ===")

    # 1. Select problem
    problem = select_problem(channel)
    if not problem:
        log.error("No problem selected — aborting")
        return False
    log.info(f"Problem: [{problem.get('id')}] {problem.get('title')}")

    # 2. Narration + audio (unchanged from V2)
    log.info("Generating narration...")
    narrator = NarrationGeneratorV2()
    narration = narrator.generate(problem)

    log.info("Generating audio...")
    audio_gen = AudioGeneratorV2()
    audio_result = audio_gen.generate(narration, problem["id"])
    duration = audio_result.get("duration", 55.0)
    audio_path = Path(audio_result["audio_path"])
    srt_path = Path(audio_result.get("srt_path", ""))
    log.info(f"  Audio: {duration:.1f}s, path: {audio_path}")

    # 3. Mythos chain (3-stage LLM)
    chain_result = run_mythos_chain(problem, duration, dry_run=dry_run)
    if dry_run or not chain_result.get("code"):
        return True

    # 4. Render with repair loop
    video_dir = OUTPUT_DIR / problem["id"]
    video_dir.mkdir(exist_ok=True)

    silent_path = render_with_repair(
        problem, duration, chain_result["code"], chain_result, video_dir
    )
    if not silent_path:
        log.error("Render failed — aborting")
        return False

    # 5. Validate frames (Gemini Vision — reuse V2 validator)
    log.info("Validating frames...")
    validator = VisualValidatorV2()
    valid, reason = validator.validate(silent_path)
    if not valid:
        log.warning(f"Frame validation failed: {reason} — continuing anyway")

    # 6. Assemble: silent.mp4 + audio + subtitles → final.mp4
    log.info("Assembling final video...")
    assembler = VideoAssemblerV2()
    final_path = assembler.assemble(
        video_path=silent_path,
        audio_path=audio_path,
        srt_path=srt_path if srt_path.exists() else None,
        output_path=video_dir / "final.mp4",
    )
    log.info(f"  Final: {final_path}")

    # 7. Upload
    if not no_upload:
        log.info("Uploading...")
        try:
            upload_multi_platform_batch(
                [{"problem": problem, "video_path": str(final_path), "channel": channel}]
            )
            log.info("  ✅ Upload complete")
        except Exception as e:
            log.error(f"  Upload failed: {e}")

    gc.collect()
    return True


def main():
    parser = argparse.ArgumentParser(description="Manim Shorts Pipeline V3 (Mythos chain)")
    parser.add_argument("--channel", default="math", choices=["math", "cs", "ai"],
                        help="Channel to generate for (default: math)")
    parser.add_argument("--no-upload", action="store_true", help="Skip upload")
    parser.add_argument("--dry-run", action="store_true",
                        help="Run stages 1-2 only, print dossier + shots, no render")
    args = parser.parse_args()

    success = run_pipeline(
        channel=args.channel,
        no_upload=args.no_upload,
        dry_run=args.dry_run,
    )
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
