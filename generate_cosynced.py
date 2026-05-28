"""
Co-Synchronized Video Generation Pipeline

Generates Manim script and narration WITH TIMING in one step.
No post-processing, no Whisper needed - perfect sync by design!

How it works:
1. Claude generates BOTH script + narration with explicit timestamps
2. Audio generated for each segment with target durations
3. Manim renders (already has correct timing)
4. Merge - perfect sync guaranteed!

Usage:
    python generate_cosynced.py --count 1 --category geometry --test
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
from src.ai_agents import ManimCodeGenerator
from src.synchronized_generator import SynchronizedGenerator
from src.timed_voice_generator import TimedVoiceGenerator
from src.manim_renderer import ManimRenderer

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


def generate_cosynced_video(problem: dict, 
                            target_duration: float = 60.0,
                            render_video: bool = True) -> dict:
    """
    Generate a single video with co-synchronized script and audio
    
    Args:
        problem: Problem dictionary
        target_duration: Target video duration in seconds
        render_video: Whether to render the video
    
    Returns:
        Result dictionary
    """
    problem_id = problem['id']
    
    logger.info(f"\n{'='*80}")
    logger.info(f"🎬 CO-SYNCHRONIZED GENERATION")
    logger.info(f"Problem: {problem_id} - {problem['title']}")
    logger.info(f"Target Duration: {target_duration:.1f}s")
    logger.info(f"{'='*80}")
    
    try:
        # STEP 1: Generate synchronized script + narration
        logger.info("\n[1/4] Generating synchronized script and narration...")
        
        code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
        sync_gen = SynchronizedGenerator(code_gen)
        
        generated = sync_gen.generate_synchronized(
            problem=problem,
            target_duration=target_duration
        )
        
        logger.info(f"✓ Generated script with {len(generated['narration_segments'])} segments")
        logger.info(f"✓ Total duration: {generated['total_duration']:.1f}s")
        
        # Validate synchronization
        validation = sync_gen.validate_synchronization(generated)
        
        if not validation['valid']:
            logger.error("✗ Synchronization validation failed!")
            for error in validation['errors']:
                logger.error(f"  - {error}")
            return {'success': False, 'error': 'Synchronization validation failed'}
        
        if validation['warnings']:
            for warning in validation['warnings']:
                logger.warning(f"  ⚠ {warning}")
        
        # Save Manim script
        script_file = settings.SCRIPTS_DIR / f"{problem_id}.py"
        script_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(generated['manim_script'])
        
        logger.info(f"✓ Saved script: {script_file.name}")
        
        # Save timing data
        timing_file = settings.SCRIPTS_DIR / f"{problem_id}_timing.json"
        with open(timing_file, 'w', encoding='utf-8') as f:
            json.dump({
                'sections': generated['sections'],
                'segments': generated['narration_segments'],
                'total_duration': generated['total_duration']
            }, f, indent=2)
        
        logger.info(f"✓ Saved timing: {timing_file.name}")
        
        # STEP 2: Generate timed audio segments
        logger.info("\n[2/4] Generating timed audio...")
        
        voice_gen = TimedVoiceGenerator(voice='female_us')
        
        audio_result = voice_gen.generate_timed_segments(
            segments=generated['narration_segments'],
            output_dir=settings.AUDIO_DIR,
            problem_id=problem_id
        )
        
        logger.info(f"✓ Audio generated: {audio_result['total_duration']:.1f}s")
        logger.info(f"✓ Timing accuracy: ±{audio_result['timing_accuracy']:.2f}s")
        
        audio_file = audio_result['final_audio']
        
        # STEP 3: Render video (if enabled)
        video_file = None
        
        if render_video:
            logger.info("\n[3/4] Rendering Manim video...")
            
            renderer = ManimRenderer()
            video_file = renderer.render_script(
                script_file=script_file,
                problem_id=problem_id
            )
            
            if not video_file:
                logger.error("✗ Video rendering failed")
                return {'success': False, 'error': 'Video rendering failed'}
            
            logger.info(f"✓ Video rendered: {video_file.name}")
            
            # Verify video duration matches audio
            video_duration = renderer.get_video_info(video_file).get('duration', 0)
            audio_duration = audio_result['total_duration']
            
            duration_diff = abs(video_duration - audio_duration)
            
            logger.info(f"\n📊 Duration Check:")
            logger.info(f"  Video: {video_duration:.1f}s")
            logger.info(f"  Audio: {audio_duration:.1f}s")
            logger.info(f"  Difference: {duration_diff:.2f}s")
            
            if duration_diff < 1.0:
                logger.info(f"  ✓ PERFECT SYNC (Δ < 1s)")
            elif duration_diff < 3.0:
                logger.info(f"  ⚠ Good sync (Δ < 3s)")
            else:
                logger.warning(f"  ⚠ Sync issue (Δ >= 3s)")
        else:
            logger.info("\n[3/4] Skipping video rendering")
        
        # STEP 4: Merge audio with video (if video rendered)
        final_video = None
        
        if video_file:
            logger.info("\n[4/4] Merging audio with video...")
            
            final_video = video_file.parent / f"{problem_id}_FINAL.mp4"
            
            cmd = [
                'ffmpeg',
                '-i', str(video_file),
                '-i', str(audio_file),
                '-c:v', 'copy',  # Copy video stream
                '-c:a', 'aac',   # Re-encode audio to AAC
                '-map', '0:v:0',  # Take video from first input
                '-map', '1:a:0',  # Take audio from second input
                '-shortest',      # End when shortest stream ends
                str(final_video),
                '-y'
            ]
            
            import subprocess
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"✓ Final video: {final_video.name}")
            else:
                logger.error(f"✗ Merge failed: {result.stderr}")
                final_video = None
        else:
            logger.info("\n[4/4] Skipping audio merge (no video)")
        
        # Return results
        return {
            'success': True,
            'problem_id': problem_id,
            'script_file': str(script_file),
            'timing_file': str(timing_file),
            'audio_file': str(audio_file),
            'video_file': str(video_file) if video_file else None,
            'final_video': str(final_video) if final_video else None,
            'target_duration': target_duration,
            'actual_duration': audio_result['total_duration'],
            'timing_accuracy': audio_result['timing_accuracy'],
            'segments_count': len(generated['narration_segments'])
        }
    
    except Exception as e:
        logger.error(f"✗ Generation failed: {e}", exc_info=True)
        return {
            'success': False,
            'problem_id': problem_id,
            'error': str(e)
        }


def main():
    parser = argparse.ArgumentParser(description='Generate co-synced videos')
    parser.add_argument('--count', type=int, default=1, help='Number of videos')
    parser.add_argument('--category', type=str, help='Category filter')
    parser.add_argument('--duration', type=float, default=60.0, help='Target duration (seconds)')
    parser.add_argument('--no-render', action='store_true', help='Skip video rendering')
    parser.add_argument('--test', action='store_true', help='Test mode (1 video)')
    
    args = parser.parse_args()
    
    if args.test:
        args.count = 1
    
    logger.info("="*80)
    logger.info("🎬 CO-SYNCHRONIZED VIDEO GENERATION")
    logger.info("="*80)
    logger.info(f"Videos to generate: {args.count}")
    logger.info(f"Target duration: {args.duration:.1f}s")
    logger.info(f"Category filter: {args.category or 'None'}")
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
        
        result = generate_cosynced_video(
            problem=problem,
            target_duration=args.duration,
            render_video=not args.no_render
        )
        
        results.append(result)
        
        if result['success']:
            successful += 1
            logger.info(f"\n✓ SUCCESS: {result['problem_id']}")
            logger.info(f"  Timing accuracy: ±{result['timing_accuracy']:.2f}s")
        else:
            failed += 1
            logger.error(f"\n✗ FAILED: {result['problem_id']}")
            logger.error(f"  Error: {result.get('error', 'Unknown')}")
    
    # Summary
    duration = (datetime.now() - start_time).total_seconds()
    
    logger.info(f"\n{'='*80}")
    logger.info("GENERATION COMPLETE")
    logger.info("="*80)
    logger.info(f"Successful: {successful}/{len(problems)}")
    logger.info(f"Failed: {failed}/{len(problems)}")
    logger.info(f"Duration: {duration:.1f}s ({duration/60:.1f} minutes)")
    
    if successful > 0:
        avg_accuracy = sum(
            r['timing_accuracy'] for r in results if r['success']
        ) / successful
        logger.info(f"Average timing accuracy: ±{avg_accuracy:.2f}s")
    
    # Save results
    results_file = Path(f"cosynced_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump({
            'timestamp': start_time.isoformat(),
            'duration_seconds': duration,
            'successful': successful,
            'failed': failed,
            'results': results
        }, f, indent=2)
    
    logger.info(f"\n💾 Results saved: {results_file}")
    
    logger.info("\n" + "="*80)
    logger.info("✓ All done!")
    logger.info("="*80)


if __name__ == "__main__":
    main()
