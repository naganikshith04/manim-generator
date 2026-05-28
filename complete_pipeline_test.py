"""
Complete End-to-End Pipeline Test
Generates: Narration → Audio → Video → Merged Final Video
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from src.problem_generator import ProblemGenerator
from src.ai_agents import ManimCodeGenerator
from src.supervisor_agent import SupervisorAgent
from src.voice_generator_free import FreeVoiceGenerator
from config import settings
import subprocess
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def run_complete_pipeline():
    """Run complete pipeline with audio"""
    
    logger.info("="*80)
    logger.info("🎬 COMPLETE END-TO-END PIPELINE TEST")
    logger.info("="*80)
    
    # Step 1: Select a problem
    logger.info("\n[1/6] Selecting problem...")
    prob_gen = ProblemGenerator()
    problems = prob_gen.select_problems(count=1, category="algebra")
    
    if not problems:
        logger.error("No problems found!")
        return False
    
    problem = problems[0]
    problem_id = problem['id']
    logger.info(f"✓ Selected: {problem['title']}")
    
    # Step 2: Generate narration script
    logger.info(f"\n[2/6] Generating narration script...")
    narration_text = f"""
{problem['title']}.

{problem.get('question', problem.get('description', 'An interesting mathematical problem.'))}

Let's solve this step by step.

The answer is {problem.get('answer', 'shown in the visualization')}.

Isn't that fascinating?
"""
    logger.info(f"✓ Narration text ready ({len(narration_text)} chars)")
    
    # Step 3: Generate audio with Edge TTS
    logger.info(f"\n[3/6] Generating audio with Edge TTS...")
    try:
        voice_gen = FreeVoiceGenerator(service='edge-tts', voice='female_us')
        audio_file = voice_gen.generate_narration(
            text=narration_text,
            output_path=settings.AUDIO_DIR,
            problem_id=problem_id
        )
        logger.info(f"✓ Audio saved: {audio_file}")
    except Exception as e:
        logger.error(f"✗ Audio generation failed: {e}")
        logger.info("Installing edge-tts...")
        subprocess.run([sys.executable, "-m", "pip", "install", "edge-tts"], check=True)
        voice_gen = FreeVoiceGenerator(service='edge-tts', voice='female_us')
        audio_file = voice_gen.generate_narration(
            text=narration_text,
            output_path=settings.AUDIO_DIR,
            problem_id=problem_id
        )
    
    # Step 4: Generate Manim script
    logger.info(f"\n[4/6] Generating Manim script with AI...")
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
        logger.error(f"✗ Script generation failed after {result['attempts']} attempts")
        return False
    
    script_file = result['script_path']
    logger.info(f"✓ Script generated: {script_file}")
    logger.info(f"  Quality: {result['quality_score']}/100 (Grade {result['grade']})")
    
    # Step 5: Render video with Manim
    logger.info(f"\n[5/6] Rendering video with Manim...")
    logger.info("This may take 5-10 minutes...")
    
    try:
        # Manim render command
        cmd = [
            "manim",
            "-qm",  # Medium quality for faster test
            "--format=mp4",
            "--fps=30",
            "--resolution=720,1280",  # Lower res for speed
            str(script_file)
        ]
        
        logger.info(f"Running: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        
        if result.returncode != 0:
            logger.error(f"✗ Manim rendering failed:")
            logger.error(result.stderr)
            return False
        
        # Find rendered video
        video_dir = settings.VIDEOS_DIR
        video_files = list(video_dir.rglob(f"*{problem_id}*.mp4"))
        
        if not video_files:
            # Try finding any recent mp4
            video_files = list(video_dir.rglob("*.mp4"))
            video_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        if not video_files:
            logger.error("✗ Could not find rendered video")
            return False
        
        video_file = video_files[0]
        logger.info(f"✓ Video rendered: {video_file}")
        
    except subprocess.TimeoutExpired:
        logger.error("✗ Rendering timed out (>10 minutes)")
        return False
    except Exception as e:
        logger.error(f"✗ Rendering error: {e}")
        return False
    
    # Step 6: Merge audio + video with ffmpeg
    logger.info(f"\n[6/6] Merging audio + video...")
    
    final_video = settings.VIDEOS_DIR / f"{problem_id}_final.mp4"
    
    try:
        # Check if ffmpeg is available
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        
        # Merge command
        cmd = [
            "ffmpeg",
            "-i", str(video_file),
            "-i", str(audio_file),
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            "-y",
            str(final_video)
        ]
        
        logger.info("Merging with ffmpeg...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error(f"✗ ffmpeg merge failed:")
            logger.error(result.stderr)
            return False
        
        logger.info(f"✓ Final video with audio: {final_video}")
        logger.info(f"  Size: {final_video.stat().st_size / (1024*1024):.1f} MB")
        
    except FileNotFoundError:
        logger.error("✗ ffmpeg not found! Install ffmpeg:")
        logger.error("  Windows: choco install ffmpeg")
        logger.error("  Or download from: https://ffmpeg.org/download.html")
        return False
    except Exception as e:
        logger.error(f"✗ Merge error: {e}")
        return False
    
    # Success!
    logger.info("\n" + "="*80)
    logger.info("🎉 COMPLETE PIPELINE SUCCESS!")
    logger.info("="*80)
    logger.info(f"✓ Audio: {audio_file}")
    logger.info(f"✓ Video: {video_file}")
    logger.info(f"✓ Final: {final_video}")
    logger.info("\nPlay the final video:")
    logger.info(f"  start {final_video}")
    logger.info("="*80)
    
    return True

if __name__ == "__main__":
    success = run_complete_pipeline()
    sys.exit(0 if success else 1)