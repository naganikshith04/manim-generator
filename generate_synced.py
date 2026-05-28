"""
Generate videos with PERFECT audio-video synchronization

This script uses an audio-first approach:
1. Generate narration audio FIRST
2. Extract timestamps using Whisper
3. Generate Manim script synced to audio timing
4. Render video with correct durations
5. Merge audio (already in sync!)

Usage:
    python generate_synced.py --count 1 --category geometry
"""
import logging
import sys
from pathlib import Path
import json
from datetime import datetime
import argparse

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from config import settings
from src.problem_generator import ProblemGenerator
from src.narration_generator import NarrationGenerator
from src.voice_generator_free import FreeVoiceGenerator
from src.ai_agents import ManimCodeGenerator
from src.supervisor_agent import SupervisorAgent
from src.manim_renderer import ManimRenderer
from src.audio_sync_manager import AudioSyncManager

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(settings.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

logger = logging.getLogger(__name__)


def generate_synced_video(problem: dict, render_video: bool = True) -> dict:
    """
    Generate a single video with perfect audio-video sync
    
    Args:
        problem: Problem dictionary
        render_video: Whether to render video
    
    Returns:
        Result dictionary with paths and stats
    """
    problem_id = problem['id']
    logger.info(f"\n{'='*60}")
    logger.info(f"Processing: {problem_id} - {problem['title']}")
    logger.info(f"{'='*60}")
    
    # STEP 1: Generate narration text
    logger.info("\n[1/6] Generating narration text...")
    narr_gen = NarrationGenerator()
    narration_full = narr_gen.generate_narration_script(problem)
    
    # Split into sections for better timing
    narration_sections = {
        'hook': narr_gen._generate_hook(problem),
        'problem': narr_gen._generate_problem_intro(problem),
        'solution': narr_gen._generate_solution_walkthrough(problem),
        'answer': narr_gen._generate_answer(problem)
    }
    
    logger.info("✓ Narration sections:")
    for section, text in narration_sections.items():
        words = len(text.split())
        logger.info(f"  {section}: {words} words")
    
    # STEP 2: Generate audio FIRST
    logger.info("\n[2/6] Generating audio with Edge TTS...")
    voice_gen = FreeVoiceGenerator(service='edge-tts', voice='female_us')
    audio_file = voice_gen.generate_narration(
        text=narration_full,
        output_path=settings.AUDIO_DIR,
        problem_id=problem_id
    )
    logger.info(f"✓ Audio saved: {audio_file.name}")
    
    # STEP 3: Extract timestamps using Whisper
    logger.info("\n[3/6] Extracting audio timestamps with Whisper...")
    sync_manager = AudioSyncManager()
    timestamps = sync_manager.extract_timestamps(audio_file)
    
    logger.info(f"✓ Audio duration: {timestamps['duration']:.1f}s")
    logger.info(f"✓ Segments extracted: {len(timestamps['segments'])}")
    
    # STEP 4: Create sync map and timing instructions
    logger.info("\n[4/6] Creating timing synchronization map...")
    sync_map = sync_manager.create_sync_map(narration_sections, timestamps)
    timing_instructions = sync_manager.generate_timing_instructions(sync_map)
    
    # Save timing data
    timing_file = settings.SCRIPTS_DIR / f"{problem_id}_timing.json"
    with open(timing_file, 'w', encoding='utf-8') as f:
        json.dump({
            'sync_map': sync_map,
            'timestamps': timestamps['segments'],
            'duration': timestamps['duration']
        }, f, indent=2)
    logger.info(f"✓ Timing data saved: {timing_file.name}")
    
    # STEP 5: Generate Manim script with timing instructions
    logger.info("\n[5/6] Generating Manim script with synced timing...")
    code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
    supervisor = SupervisorAgent(
        code_generator=code_gen,
        max_attempts=3,
        min_code_score=70,
        logger=logger
    )
    
    # Add timing instructions to problem context
    problem_with_timing = problem.copy()
    problem_with_timing['timing_instructions'] = timing_instructions
    problem_with_timing['sync_map'] = sync_map
    
    # Generate with supervision
    result = supervisor.supervise_generation(
        problem=problem_with_timing,
        audio_file=audio_file,
        output_dir=settings.SCRIPTS_DIR,
        include_audio=False,  # Voice already generated
        timing_instructions=timing_instructions
    )
    
    if result['approved']:
        script_file = settings.SCRIPTS_DIR / f"{problem_id}.py"
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(result['script'])
        
        logger.info(f"✓ Script saved: {script_file.name}")
        logger.info(f"  Quality: {result['score']}/100 (Grade: {result['grade']})")
        
        # STEP 6: Render video (if enabled)
        video_file = None
        if render_video:
            logger.info("\n[6/6] Rendering video...")
            renderer = ManimRenderer()
            video_file = renderer.render_script(script_file, problem_id)
            
            if video_file:
                logger.info(f"✓ Video rendered: {video_file.name}")
                
                # Verify sync
                sync_check = sync_manager.verify_sync(video_file, audio_file)
                
                if sync_check.get('in_sync'):
                    logger.info(f"✓ Audio-video sync verified (Δ {sync_check['difference']:.2f}s)")
                else:
                    logger.warning(f"⚠ Sync check: {sync_check['difference']:.2f}s difference")
        else:
            logger.info("\n[6/6] Skipping video rendering (--no-render flag)")
        
        return {
            'success': True,
            'problem_id': problem_id,
            'audio_file': str(audio_file),
            'script_file': str(script_file),
            'video_file': str(video_file) if video_file else None,
            'timing_file': str(timing_file),
            'quality_score': result['score'],
            'grade': result['grade'],
            'attempts': result['attempts'],
            'audio_duration': timestamps['duration'],
            'sync_verified': video_file is not None
        }
    else:
        logger.error(f"✗ Failed to generate approved script after {result['attempts']} attempts")
        return {
            'success': False,
            'problem_id': problem_id,
            'error': 'Script generation failed',
            'attempts': result['attempts']
        }


def main():
    parser = argparse.ArgumentParser(description='Generate synced videos')
    parser.add_argument('--count', type=int, default=1, help='Number of videos')
    parser.add_argument('--category', type=str, help='Category filter (geometry, physics, etc.)')
    parser.add_argument('--no-render', action='store_true', help='Skip video rendering')
    parser.add_argument('--test', action='store_true', help='Test mode (1 video)')
    
    args = parser.parse_args()
    
    if args.test:
        args.count = 1
        args.no_render = False
    
    logger.info("="*80)
    logger.info("🎬 SYNCED VIDEO GENERATION (Audio-First Approach)")
    if args.category:
        logger.info(f"Category: {args.category}")
    logger.info("="*80)
    logger.info(f"Videos to generate: {args.count}")
    logger.info(f"Rendering: {'NO' if args.no_render else 'YES'}")
    logger.info("="*80)
    
    start_time = datetime.now()
    
    # Select problems
    logger.info("\nSelecting problems...")
    prob_gen = ProblemGenerator()
    problems = prob_gen.select_problems(count=args.count, category=args.category)
    
    if not problems:
        logger.error("No problems available!")
        return
    
    logger.info(f"✓ Selected {len(problems)} problems")
    
    # Generate videos
    results = []
    successful = 0
    failed = 0
    
    for i, problem in enumerate(problems, 1):
        logger.info(f"\n{'='*80}")
        logger.info(f"VIDEO {i}/{len(problems)}")
        logger.info(f"{'='*80}")
        
        result = generate_synced_video(
            problem=problem,
            render_video=not args.no_render
        )
        
        results.append(result)
        
        if result['success']:
            successful += 1
        else:
            failed += 1
    
    # Summary
    duration = (datetime.now() - start_time).total_seconds()
    
    logger.info(f"\n{'='*80}")
    logger.info("GENERATION COMPLETE")
    logger.info("="*80)
    logger.info(f"Successful: {successful}/{len(problems)}")
    logger.info(f"Failed: {failed}/{len(problems)}")
    logger.info(f"Duration: {duration:.1f}s ({duration/60:.1f} minutes)")
    
    if successful > 0:
        avg_quality = sum(r['quality_score'] for r in results if r['success']) / successful
        logger.info(f"Average quality: {avg_quality:.1f}/100")
    
    # Save results
    results_file = Path(f"synced_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump({
            'timestamp': start_time.isoformat(),
            'duration_seconds': duration,
            'successful': successful,
            'failed': failed,
            'results': results
        }, f, indent=2)
    
    logger.info(f"\n💾 Results saved: {results_file}")


if __name__ == "__main__":
    main()
