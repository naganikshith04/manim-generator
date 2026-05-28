"""
Generate videos with PERFECT audio-video synchronization

Audio-first approach:
1. Generate narration audio FIRST
2. Extract timestamps using Whisper
3. Generate Manim script synced to audio timing
4. Render video with correct durations
5. Audio is already perfectly synced!

Usage:
    python generate_synced_fixed.py --count 1 --category geometry --test
"""
import logging
import sys
from pathlib import Path
import json
from datetime import datetime
import argparse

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
    """Generate a single video with perfect audio-video sync"""
    problem_id = problem['id']
    logger.info(f"\n{'='*60}")
    logger.info(f"Processing: {problem_id} - {problem['title']}")
    logger.info(f"{'='*60}")
    
    # STEP 1: Generate narration text
    logger.info("\n[1/6] Generating narration text...")
    narr_gen = NarrationGenerator()
    narration_full = narr_gen.generate_narration_script(problem)
    
    narration_sections = {
        'hook': narr_gen._generate_hook(problem),
        'problem': narr_gen._generate_problem_intro(problem),
        'solution': narr_gen._generate_solution_walkthrough(problem),
        'answer': narr_gen._generate_answer(problem)
    }
    
    logger.info("✓ Narration sections created")
    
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
    logger.info("\n[3/6] Extracting audio timestamps...")
    sync_manager = AudioSyncManager()
    timestamps = sync_manager.extract_timestamps(audio_file)
    
    logger.info(f"✓ Audio duration: {timestamps['duration']:.1f}s")
    
    # STEP 4: Create sync map and timing instructions
    logger.info("\n[4/6] Creating timing map...")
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
    logger.info(f"✓ Timing data saved")
    
    # STEP 5: Generate Manim script with timing instructions
    logger.info("\n[5/6] Generating Manim script with synced timing...")
    code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
    supervisor = SupervisorAgent(
        code_generator=code_gen,
        max_attempts=3,
        min_code_score=70,
        logger=logger
    )
    
    result = supervisor.supervise_generation(
        problem=problem,
        audio_file=audio_file,
        output_dir=settings.SCRIPTS_DIR,
        include_audio=False,
        timing_instructions=timing_instructions
    )
    
    if result['success']:
        script_file = result['script_path']
        
        logger.info(f"✓ Script: {script_file.name}")
        logger.info(f"  Quality: {result['quality_score']}/100 ({result['grade']})")
        
        # STEP 6: Render video (if enabled)
        video_file = None
        if render_video:
            logger.info("\n[6/6] Rendering video...")
            renderer = ManimRenderer()
            video_file = renderer.render_script(script_file, problem_id)
            
            if video_file:
                logger.info(f"✓ Video: {video_file.name}")
                
                # Verify sync
                sync_check = sync_manager.verify_sync(video_file, audio_file)
                
                if sync_check.get('in_sync'):
                    logger.info(f"✓ Sync verified (Δ {sync_check['difference']:.2f}s)")
        else:
            logger.info("\n[6/6] Skipping rendering")
        
        return {
            'success': True,
            'problem_id': problem_id,
            'audio_file': str(audio_file),
            'script_file': str(script_file),
            'video_file': str(video_file) if video_file else None,
            'quality_score': result['quality_score'],
            'grade': result['grade'],
            'audio_duration': timestamps['duration']
        }
    else:
        logger.error(f"✗ Failed after {result['attempts']} attempts")
        return {
            'success': False,
            'problem_id': problem_id,
            'error': 'Script generation failed'
        }


def main():
    parser = argparse.ArgumentParser(description='Generate synced videos')
    parser.add_argument('--count', type=int, default=1)
    parser.add_argument('--category', type=str)
    parser.add_argument('--no-render', action='store_true')
    parser.add_argument('--test', action='store_true')
    
    args = parser.parse_args()
    
    if args.test:
        args.count = 1
    
    logger.info("="*80)
    logger.info("🎬 SYNCED VIDEO GENERATION (Audio-First)")
    logger.info("="*80)
    
    # Select problems
    prob_gen = ProblemGenerator()
    problems = prob_gen.select_problems(count=args.count, category=args.category)
    
    if not problems:
        logger.error("No problems available!")
        return
    
    results = []
    for i, problem in enumerate(problems, 1):
        logger.info(f"\n{'='*80}")
        logger.info(f"VIDEO {i}/{len(problems)}")
        logger.info(f"{'='*80}")
        
        result = generate_synced_video(
            problem=problem,
            render_video=not args.no_render
        )
        
        results.append(result)
    
    # Summary
    successful = sum(1 for r in results if r['success'])
    logger.info(f"\n{'='*80}")
    logger.info(f"COMPLETE: {successful}/{len(problems)} successful")
    logger.info("="*80)


if __name__ == "__main__":
    main()
