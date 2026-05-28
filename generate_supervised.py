"""
Generate videos with Supervisor Quality Control

Usage:
    python generate_supervised.py --count 5
    python generate_supervised.py --test  (generates 1 video)
"""
import logging
import sys
from pathlib import Path
import json
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from config import settings
from src.problem_generator import ProblemGenerator
from src.narration_generator import NarrationGenerator
from src.voice_generator_free import FreeVoiceGenerator
from src.ai_agents import ManimCodeGenerator
from src.supervisor_agent import SupervisorAgent
from src.manim_renderer import ManimRenderer

# Setup logging with UTF-8 encoding for Windows
import sys
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(settings.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
# Force UTF-8 encoding for console output on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
logger = logging.getLogger(__name__)


def generate_supervised_batch(count: int = 1, render_videos: bool = True, category: str = None):
    """
    Generate videos with quality supervision
    
    Args:
        count: Number of videos to generate
        render_videos: Whether to actually render videos (False for testing)
        category: Optional category filter (e.g., 'physics', 'chemistry')
    """
    logger.info("=" * 80)
    logger.info(f"🎬 SUPERVISED VIDEO GENERATION")
    if category:
        logger.info(f"Category Filter: {category}")
    logger.info("=" * 80)
    logger.info(f"Requested: {count} videos")
    logger.info(f"Quality baseline: 70/100")
    logger.info(f"Max retry attempts: 3")
    logger.info("=" * 80)
    
    start_time = datetime.now()
    
    # Results tracking
    results = {
        'timestamp': start_time.isoformat(),
        'requested_count': count,
        'problems_selected': 0,
        'scripts_approved': 0,
        'videos_rendered': 0,
        'failed': [],
        'supervision_stats': [],
        'total_attempts': 0,
        'duration_seconds': 0
    }
    
    try:
        # Step 1: Select problems
        logger.info("\n[1/3] Selecting problems...")
        if category:
            logger.info(f"  Filtering by category: {category}")
        prob_gen = ProblemGenerator()
        problems = prob_gen.select_problems(count=count, category=category)
        results['problems_selected'] = len(problems)
        
        if not problems:
            logger.error("No problems available!")
            return results
        
        for problem in problems:
            logger.info(f"  • {problem['id']}: {problem['title']}")
        
        # Step 2: Generate scripts with supervision
        logger.info("\n[2/3] Generating scripts with quality supervision...")
        
        # Initialize AI and supervisor
        code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
        supervisor = SupervisorAgent(
            code_generator=code_gen,
            max_attempts=3,
            min_code_score=70,
            logger=logger
        )
        
        approved_scripts = {}
        audio_files = {}  # Track generated audio files
        
        # Initialize narration and voice generators
        narrator = NarrationGenerator()
        voice_gen = FreeVoiceGenerator(service='edge-tts', voice='female_us')
        
        for problem in problems:
            problem_id = problem['id']
            logger.info(f"\n{'='*60}")
            logger.info(f"Processing: {problem_id} - {problem['title']}")
            logger.info(f"{'='*60}")
            
            # Generate synchronized narration
            logger.info(f"Generating synchronized narration...")
            narration_text = narrator.generate_with_target_duration(problem, target_duration=56.0)
            
            # Generate audio with Edge TTS
            logger.info(f"Generating audio with Edge TTS...")
            audio_file = voice_gen.generate_narration(
                text=narration_text,
                output_path=settings.AUDIO_DIR,
                problem_id=problem_id
            )
            audio_files[problem_id] = audio_file
            logger.info(f"Audio saved: {audio_file.name}")
            
            # Supervise generation
            result = supervisor.supervise_generation(
                problem=problem,
                audio_file=audio_file,
                output_dir=settings.SCRIPTS_DIR,
                include_audio=False  # Voice disabled
            )
            
            # Track results
            results['total_attempts'] += result['attempts']
            
            if result['success']:
                approved_scripts[problem_id] = result['script_path']
                results['scripts_approved'] += 1
                results['supervision_stats'].append({
                    'problem_id': problem_id,
                    'quality_score': result['quality_score'],
                    'grade': result['grade'],
                    'attempts': result['attempts'],
                    'success': True
                })
                logger.info(f"✓ {problem_id}: APPROVED ({result['quality_score']}/100, {result['attempts']} attempts)")
            else:
                results['failed'].append({
                    'problem_id': problem_id,
                    'stage': 'supervision',
                    'attempts': result['attempts'],
                    'feedback': result['final_feedback']
                })
                results['supervision_stats'].append({
                    'problem_id': problem_id,
                    'quality_score': 0,
                    'grade': 'F',
                    'attempts': result['attempts'],
                    'success': False
                })
                logger.error(f"✗ {problem_id}: FAILED after {result['attempts']} attempts")
        
        # Step 3: Render approved scripts and merge with audio
        if render_videos and approved_scripts:
            logger.info(f"\n[3/4] Rendering {len(approved_scripts)} approved videos...")
            renderer = ManimRenderer()
            rendered_videos = {}
            
            for problem_id, script_path in approved_scripts.items():
                try:
                    logger.info(f"\nRendering {problem_id}...")
                    video_path = renderer.render_script(
                        script_file=script_path,
                        problem_id=problem_id
                    )
                    
                    if video_path and video_path.exists():
                        rendered_videos[problem_id] = video_path
                        results['videos_rendered'] += 1
                        logger.info(f"✓ Video saved: {video_path.name}")
                    else:
                        results['failed'].append({
                            'problem_id': problem_id,
                            'stage': 'render',
                            'error': 'Rendering failed'
                        })
                        logger.error(f"✗ Rendering failed for {problem_id}")
                        
                except Exception as e:
                    results['failed'].append({
                        'problem_id': problem_id,
                        'stage': 'render',
                        'error': str(e)
                    })
                    logger.error(f"✗ Render error for {problem_id}: {e}")
            
            # Step 4: Merge audio with videos
            if rendered_videos and audio_files:
                import subprocess
                logger.info(f"\n[4/4] Merging audio with {len(rendered_videos)} videos...")
                
                for problem_id, video_path in rendered_videos.items():
                    if problem_id in audio_files:
                        try:
                            audio_file = audio_files[problem_id]
                            final_video = settings.VIDEOS_DIR / f"{problem_id}_FINAL.mp4"
                            final_video.parent.mkdir(parents=True, exist_ok=True)
                            
                            logger.info(f"Merging audio for {problem_id}...")
                            cmd = [
                                "ffmpeg", "-i", str(video_path), "-i", str(audio_file),
                                "-c:v", "copy", "-c:a", "aac",
                                "-map", "0:v:0", "-map", "1:a:0",
                                "-y", str(final_video)
                            ]
                            
                            result = subprocess.run(cmd, capture_output=True, text=True)
                            
                            if result.returncode == 0:
                                logger.info(f"✓ Final video: {final_video.name}")
                            else:
                                logger.error(f"✗ FFmpeg merge failed for {problem_id}")
                                results['failed'].append({
                                    'problem_id': problem_id,
                                    'stage': 'merge',
                                    'error': 'FFmpeg merge failed'
                                })
                        except Exception as e:
                            logger.error(f"✗ Merge error for {problem_id}: {e}")
                            results['failed'].append({
                                'problem_id': problem_id,
                                'stage': 'merge',
                                'error': str(e)
                            })
        else:
            logger.info("\n[3/4] Skipping video rendering (test mode or no approved scripts)")
        
    except Exception as e:
        logger.error(f"Critical error: {e}", exc_info=True)
    
    # Calculate duration
    end_time = datetime.now()
    results['duration_seconds'] = (end_time - start_time).total_seconds()
    
    # Log summary
    log_summary(results, supervisor)
    
    # Save results
    save_results(results)
    
    return results


def log_summary(results: dict, supervisor: SupervisorAgent):
    """Log detailed summary with quality statistics"""
    logger.info("\n" + "=" * 80)
    logger.info("SUPERVISED GENERATION SUMMARY")
    logger.info("=" * 80)
    logger.info(f"Requested:         {results['requested_count']} videos")
    logger.info(f"Problems selected: {results['problems_selected']}")
    logger.info(f"Scripts approved:  {results['scripts_approved']}")
    logger.info(f"Videos rendered:   {results['videos_rendered']}")
    logger.info(f"Failed:            {len(results['failed'])}")
    logger.info(f"Total attempts:    {results['total_attempts']}")
    logger.info(f"Duration:          {results['duration_seconds']:.1f} seconds")
    
    # Quality statistics
    if results['supervision_stats']:
        logger.info("\n📊 QUALITY STATISTICS")
        logger.info("-" * 80)
        
        successful = [s for s in results['supervision_stats'] if s['success']]
        if successful:
            avg_score = sum(s['quality_score'] for s in successful) / len(successful)
            avg_attempts = sum(s['attempts'] for s in successful) / len(successful)
            
            logger.info(f"Success rate:      {len(successful)}/{len(results['supervision_stats'])} ({len(successful)/len(results['supervision_stats'])*100:.1f}%)")
            logger.info(f"Avg quality score: {avg_score:.1f}/100")
            logger.info(f"Avg attempts:      {avg_attempts:.1f}")
            
            # Grade distribution
            grades = {}
            for s in successful:
                grade = s['grade']
                grades[grade] = grades.get(grade, 0) + 1
            
            logger.info(f"Grade distribution:")
            for grade in ['A', 'B', 'C', 'D']:
                if grade in grades:
                    logger.info(f"  {grade}: {grades[grade]} video(s)")
        
        # Individual results
        logger.info("\n📝 INDIVIDUAL RESULTS")
        logger.info("-" * 80)
        for stat in results['supervision_stats']:
            status = "✓" if stat['success'] else "✗"
            logger.info(f"{status} {stat['problem_id']}: Score {stat['quality_score']}/100 (Grade: {stat['grade']}, {stat['attempts']} attempts)")
    
    if results['failed']:
        logger.info("\n⚠ FAILED ITEMS")
        logger.info("-" * 80)
        for item in results['failed']:
            logger.info(f"  • {item['problem_id']} ({item['stage']})")
            if 'error' in item:
                logger.info(f"    Error: {item['error']}")
    
    logger.info("\n" + "=" * 80)


def save_results(results: dict):
    """Save results to JSON file"""
    results_file = settings.PROJECT_ROOT / "logs" / f"supervised_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    results_file.parent.mkdir(exist_ok=True)
    
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"\n💾 Results saved to: {results_file.name}")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate videos with quality supervision")
    parser.add_argument('--count', type=int, default=1,
                       help='Number of videos to generate (default: 1)')
    parser.add_argument('--test', action='store_true',
                       help='Test mode: generate 1 video, no rendering')
    parser.add_argument('--no-render', action='store_true',
                       help='Skip video rendering (script generation only)')
    parser.add_argument('--category', type=str, default=None,
                       help='Filter by category (e.g., physics, chemistry, math)')
    
    args = parser.parse_args()
    
    # Determine count and render flag
    count = 1 if args.test else args.count
    render = not (args.test or args.no_render)
    category = args.category
    
    # Run supervised generation
    results = generate_supervised_batch(count=count, render_videos=render, category=category)
    
    # Exit code
    if results['scripts_approved'] > 0:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
