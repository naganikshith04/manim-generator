"""
COMPLETE END-TO-END TEST FROM SCRATCH
Everything: Problem → Narration → Audio → AI Script → Video → Merge
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from src.problem_generator import ProblemGenerator
from src.narration_generator import NarrationGenerator
from src.voice_generator_free import FreeVoiceGenerator
from src.ai_agents import ManimCodeGenerator
from src.supervisor_agent import SupervisorAgent
from config import settings
import subprocess
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def run_complete_end_to_end():
    """Complete pipeline from problem to final video with audio"""
    
    logger.info("="*80)
    logger.info("COMPLETE END-TO-END PIPELINE TEST")
    logger.info("="*80)
    
    # Step 1: Select Problem (exclude previously tested ones)
    logger.info("\n[1/6] Selecting NEW problem...")
    prob_gen = ProblemGenerator()
    
    # Temporarily mark geometry_009 and algebra_001 as used to avoid them
    prob_gen.used_problems.extend(['geometry_009', 'algebra_001'])
    
    problems = prob_gen.select_problems(count=1, category="algebra")
    
    if not problems:
        logger.error("No problems found!")
        return False
    
    problem = problems[0]
    problem_id = problem['id']
    logger.info(f"Selected: {problem['title']}")
    logger.info(f"Category: {problem['category']}")
    logger.info(f"Difficulty: {problem.get('difficulty', 'medium')}")
    
    # Step 2: Generate Synchronized Narration
    logger.info(f"\n[2/6] Generating synchronized narration...")
    
    narrator = NarrationGenerator()
    narration_text = narrator.generate_with_target_duration(problem, target_duration=56.0)
    
    estimated_duration = narrator.estimate_duration(narration_text)
    logger.info(f"Narration ready ({estimated_duration:.1f}s estimated)")
    logger.info(f"Preview: {narration_text[:150]}...")
    
    # Step 3: Generate Audio with Edge TTS
    logger.info(f"\n[3/6] Generating audio with Edge TTS...")
    
    try:
        voice_gen = FreeVoiceGenerator(service='edge-tts', voice='female_us')
        audio_file = voice_gen.generate_narration(
            text=narration_text,
            output_path=settings.AUDIO_DIR,
            problem_id=problem_id
        )
        logger.info(f"Audio saved: {audio_file.name}")
    except Exception as e:
        logger.error(f"Audio generation failed: {e}")
        return False
    
    # Step 4: Generate Manim Script with AI
    logger.info(f"\n[4/6] Generating Manim script with AI...")
    logger.info("This may take 30-60 seconds...")
    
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
        include_audio=False  # We'll merge separately
    )
    
    if not result['success']:
        logger.error(f"Script generation failed after {result['attempts']} attempts")
        return False
    
    script_file = result['script_path']
    logger.info(f"Script generated: {script_file.name}")
    logger.info(f"Quality: {result['quality_score']}/100 (Grade {result['grade']})")
    
    # Step 5: Render Video with Manim
    logger.info(f"\n[5/6] Rendering video with Manim...")
    logger.info("This will take 2-5 minutes...")
    
    try:
        cmd = [
            "manim",
            "-qm",  # Medium quality
            "--format=mp4",
            "--fps=30",
            "--resolution=1080,1920",  # Vertical format
            str(script_file),
            f"MathShort_{problem_id}"
        ]
        
        logger.info(f"Running Manim...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        
        if result.returncode != 0:
            logger.error(f"Manim rendering failed:")
            logger.error(result.stderr[:500])
            return False
        
        # Find rendered video
        video_file = Path(f"media/videos/{problem_id}/1920p30/MathShort_{problem_id}.mp4")
        
        if not video_file.exists():
            logger.error(f"Video not found at expected location: {video_file}")
            return False
        
        logger.info(f"Video rendered: {video_file}")
        
    except subprocess.TimeoutExpired:
        logger.error("Rendering timed out (>10 minutes)")
        return False
    except Exception as e:
        logger.error(f"Rendering error: {e}")
        return False
    
    # Step 6: Merge Audio + Video
    logger.info(f"\n[6/6] Merging audio + video...")
    
    final_video = settings.VIDEOS_DIR / f"{problem_id}_FINAL.mp4"
    final_video.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        cmd = [
            "ffmpeg",
            "-i", str(video_file),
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
            logger.error(f"FFmpeg merge failed:")
            logger.error(result.stderr[:500])
            return False
        
        logger.info(f"Final video: {final_video}")
        logger.info(f"Size: {final_video.stat().st_size / (1024*1024):.1f} MB")
        
    except FileNotFoundError:
        logger.error("ffmpeg not found! Install: choco install ffmpeg")
        return False
    except Exception as e:
        logger.error(f"Merge error: {e}")
        return False
    
    # SUCCESS!
    logger.info("\n" + "="*80)
    logger.info("COMPLETE END-TO-END SUCCESS!")
    logger.info("="*80)
    logger.info(f"Problem: {problem['title']}")
    logger.info(f"Script Quality: {result['quality_score']}/100")
    logger.info(f"Audio Duration: ~{estimated_duration:.0f}s")
    logger.info(f"Final Video: {final_video}")
    logger.info("\n" + "="*80)
    logger.info("Play your video:")
    logger.info(f"  start {final_video}")
    logger.info("="*80)
    logger.info("\nYour system is PRODUCTION READY!")
    logger.info("Set up Task Scheduler for daily automation at 9 AM!")
    logger.info("="*80)
    
    return True

if __name__ == "__main__":
    success = run_complete_end_to_end()
    sys.exit(0 if success else 1)