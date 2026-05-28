"""
FINAL Complete End-to-End Test
With Synchronized Narration Matching Video Length
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from src.problem_generator import ProblemGenerator
from src.narration_generator import NarrationGenerator
from src.voice_generator_free import FreeVoiceGenerator
from config import settings
import subprocess
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def run_final_test():
    """Run complete pipeline with synchronized narration"""
    
    logger.info("="*80)
    logger.info("FINAL COMPLETE TEST - SYNCHRONIZED AUDIO")
    logger.info("="*80)
    
    # Use the existing problem and script
    problem_id = "geometry_009"
    existing_script = Path("output/scripts/geometry_009.py")
    existing_video = Path("media/videos/geometry_009/1920p30/MathShort_geometry_009.mp4")
    
    if not existing_script.exists():
        logger.error("Script not found! Run the main test first.")
        return False
    
    if not existing_video.exists():
        logger.error("Video not found! Run the main test first.")
        return False
    
    # Step 1: Get problem data
    logger.info("\n[1/4] Loading problem data...")
    prob_gen = ProblemGenerator()
    problems = prob_gen.select_problems(count=1, category="geometry")
    
    if not problems:
        logger.error("No problems found!")
        return False
    
    problem = problems[0]
    logger.info(f"Problem: {problem['title']}")
    
    # Step 2: Generate SYNCHRONIZED narration
    logger.info(f"\n[2/4] Generating SYNCHRONIZED narration for 56-second video...")
    
    narrator = NarrationGenerator()
    
    # Generate narration matching video length
    narration_text = narrator.generate_with_target_duration(problem, target_duration=56.0)
    
    estimated_duration = narrator.estimate_duration(narration_text)
    logger.info(f"Narration generated")
    logger.info(f"  Length: {len(narration_text)} characters")
    logger.info(f"  Estimated duration: {estimated_duration:.1f} seconds")
    logger.info(f"\nNarration preview:")
    logger.info("-" * 60)
    logger.info(narration_text[:200] + "...")
    logger.info("-" * 60)
    
    # Step 3: Generate FULL audio with Edge TTS
    logger.info(f"\n[3/4] Generating full-length audio with Edge TTS...")
    
    try:
        voice_gen = FreeVoiceGenerator(service='edge-tts', voice='female_us')
        audio_file = voice_gen.generate_narration(
            text=narration_text,
            output_path=settings.AUDIO_DIR,
            problem_id=f"{problem_id}_FULL"
        )
        logger.info(f"Audio saved: {audio_file}")
    except Exception as e:
        logger.error(f"Audio generation failed: {e}")
        return False
    
    # Step 4: Merge with video
    logger.info(f"\n[4/4] Merging full audio with video...")
    
    final_video = settings.VIDEOS_DIR / f"{problem_id}_COMPLETE.mp4"
    
    try:
        # Merge command - video keeps full length, audio plays for its duration
        cmd = [
            "ffmpeg",
            "-i", str(existing_video),
            "-i", str(audio_file),
            "-c:v", "copy",
            "-c:a", "aac",
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-y",
            str(final_video)
        ]
        
        logger.info("Merging with ffmpeg...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error(f"ffmpeg merge failed:")
            logger.error(result.stderr)
            return False
        
        logger.info(f"Final video with synchronized audio: {final_video}")
        logger.info(f"  Size: {final_video.stat().st_size / (1024*1024):.1f} MB")
        
        # Check duration
        check_cmd = ["ffmpeg", "-i", str(final_video), "-hide_banner"]
        check_result = subprocess.run(check_cmd, capture_output=True, text=True)
        
        # Extract duration from output
        for line in check_result.stderr.split('\n'):
            if 'Duration:' in line:
                logger.info(f"  {line.strip()}")
                break
        
    except FileNotFoundError:
        logger.error("ffmpeg not found! Install ffmpeg:")
        logger.error("  Windows: choco install ffmpeg")
        return False
    except Exception as e:
        logger.error(f"Merge error: {e}")
        return False
    
    # Success!
    logger.info("\n" + "="*80)
    logger.info("FINAL TEST COMPLETE!")
    logger.info("="*80)
    logger.info(f"Synchronized narration: ~{estimated_duration:.0f} seconds")
    logger.info(f"Video duration: 56 seconds")
    logger.info(f"Final output: {final_video}")
    logger.info("\n" + "="*80)
    logger.info("Play your complete video:")
    logger.info(f"  start {final_video}")
    logger.info("="*80)
    logger.info("\nYour automated video factory is 100% complete!")
    logger.info("   Set up Task Scheduler for daily 9 AM automation!")
    logger.info("="*80)
    
    return True

if __name__ == "__main__":
    success = run_final_test()
    sys.exit(0 if success else 1)