"""
Generate videos with Supervisor Quality Control - PARALLEL VERSION

Usage:
    python generate_supervised_parallel.py --count 5 --workers 3
    python generate_supervised_parallel.py --test  (generates 1 video)
"""
import logging
import sys
from pathlib import Path
import json
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from config import settings
from src.problem_generator import ProblemGenerator
from src.narration_generator import NarrationGenerator
from src.voice_generator_free import FreeVoiceGenerator
from src.ai_agents import ManimCodeGenerator
from src.supervisor_agent import SupervisorAgent
from src.manim_renderer import ManimRenderer

# Thread-safe logging
log_lock = threading.Lock()

# Setup logging with UTF-8 encoding for Windows
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(threadName)-10s] - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(settings.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
# Force UTF-8 encoding for console output on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
logger = logging.getLogger(__name__)


def thread_safe_log(level, message):
    """Thread-safe logging wrapper"""
    with log_lock:
        if level == 'info':
            logger.info(message)
        elif level == 'error':
            logger.error(message)
        elif level == 'warning':
            logger.warning(message)


def process_single_problem(problem, worker_id, total_count):
    """
    Process a single problem: generate narration, audio, and supervise script generation
    
    Args:
        problem: Problem dictionary
        worker_id: Worker thread ID for tracking
        total_count: Total number of problems for progress tracking
    
    Returns:
        Result dictionary with success status and details
    """
    problem_id = problem['id']
    result = {
        'problem_id': problem_id,
        'success': False,
        'stage': 'init',
        'quality_score': 0,
        'grade': 'F',
        'attempts': 0,
        'script_path': None,
        'audio_file': None,
        'error': None
    }
    
    try:
        thread_safe_log('info', f"🔧 Worker-{worker_id}: Starting {problem_id} - {problem['title']}")
        
        # Step 1: Generate narration
        result['stage'] = 'narration'
        narrator = NarrationGenerator()
        narration_text = narrator.generate_with_target_duration(problem, target_duration=56.0)
        
        # Step 2: Generate audio
        result['stage'] = 'audio'
        voice_gen = FreeVoiceGenerator(service='edge-tts', voice='female_us')
        audio_file = voice_gen.generate_narration(
            text=narration_text,
            output_path=settings.AUDIO_DIR,
            problem_id=problem_id
        )
        result['audio_file'] = audio_file
        thread_safe_log('info', f"🎵 Worker-{worker_id}: Audio generated for {problem_id}")
        
        # Step 3: Supervise script generation
        result['stage'] = 'supervision'
        code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
        supervisor = SupervisorAgent(
            code_generator=code_gen,
            max_attempts=3,
            min_code_score=70,
            logger=None  # Use thread-safe logging instead
        )
        
        # Custom logging for supervisor
        thread_safe_log('info', f"📝 Worker-{worker_id}: Supervising generation for {problem_id}")
        
        supervision_result = supervisor.supervise_generation(
            problem=problem,
            audio_file=audio_file,
            output_dir=settings.SCRIPTS_DIR,
            include_audio=False
        )
        
        result['attempts'] = supervision_result['attempts']
        
        if supervision_result['success']:
            result['success'] = True
            result['stage'] = 'completed'
            result['quality_score'] = supervision_result['quality_score']
            result['grade'] = supervision_result['grade']
            result['script_path'] = supervision_result['script_path']
            thread_safe_log('info', f"✅ Worker-{worker_id}: {problem_id} APPROVED ({result['quality_score']}/100, {result['attempts']} attempts)")
        else:
            result['stage'] = 'failed_supervision'
            result['error'] = f"Failed after {result['attempts']} attempts"
            thread_safe_log('error', f"❌ Worker-{worker_id}: {problem_id} FAILED after {result['attempts']} attempts")
            
    except Exception as e:
        result['error'] = str(e)
        thread_safe_log('error', f"💥 Worker-{worker_id}: Error processing {problem_id} at {result['stage']}: {e}")
    
    return result


def render_single_video(problem_id, script_path, audio_file, worker_id):
    """
    Render a single video and merge with audio
    
    Args:
        problem_id: Problem ID
        script_path: Path to approved script
        audio_file: Path to audio file
        worker_id: Worker thread ID
    
    Returns:
        Result dictionary
    """
    result = {
        'problem_id': problem_id,
        'success': False,
        'stage': 'render',
        'video_path': None,
        'final_video': None,
        'error': None
    }
    
    try:
        # Render video
        thread_safe_log('info', f"🎬 Worker-{worker_id}: Rendering {problem_id}...")
        renderer = ManimRenderer()
        video_path = renderer.render_script(
            script_file=script_path,
            problem_id=problem_id
        )
        
        if not video_path or not video_path.exists():
            result['error'] = 'Rendering failed'
            thread_safe_log('error', f"❌ Worker-{worker_id}: Rendering failed for {problem_id}")
            return result
        
        result['video_path'] = video_path
        thread_safe_log('info', f"✅ Worker-{worker_id}: Video rendered for {problem_id}")
        
        # Merge audio
        result['stage'] = 'merge'
        import subprocess
        final_video = settings.VIDEOS_DIR / f"{problem_id}_FINAL.mp4"
        final_video.parent.mkdir(parents=True, exist_ok=True)
        
        thread_safe_log('info', f"🎵 Worker-{worker_id}: Merging audio for {problem_id}...")
        cmd = [
            "ffmpeg", "-i", str(video_path), "-i", str(audio_file),
            "-c:v", "copy", "-c:a", "aac",
            "-map", "0:v:0", "-map", "1:a:0",
            "-y", str(final_video)
        ]
        
        try:
            subprocess_result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            result['error'] = 'FFmpeg merge timed out (>120s)'
            thread_safe_log('error', f"❌ Worker-{worker_id}: FFmpeg merge timed out for {problem_id}")
            return result
        
        if subprocess_result.returncode == 0:
            result['success'] = True
            result['final_video'] = final_video
            thread_safe_log('info', f"✅ Worker-{worker_id}: Final video ready: {final_video.name}")
        else:
            result['error'] = 'FFmpeg merge failed'
            thread_safe_log('error', f"❌ Worker-{worker_id}: FFmpeg merge failed for {problem_id}")
            
    except Exception as e:
        result['error'] = str(e)
        thread_safe_log('error', f"💥 Worker-{worker_id}: Error rendering {problem_id}: {e}")
    
    return result


def generate_supervised_batch_parallel(count: int = 1, render_videos: bool = True, 
                                       category: str = None, max_workers: int = 3,
                                       problem_source=None, render: bool = None):
    """
    Generate videos with quality supervision - PARALLEL VERSION
    
    Args:
        count: Number of videos to generate
        render_videos: Whether to actually render videos
        category: Optional category filter
        max_workers: Maximum number of parallel workers (default: 3)
        problem_source: Optional path to JSON file with pre-selected problems
        render: Alias for render_videos (for compatibility)
    """
    # Handle render alias
    if render is not None:
        render_videos = render
    thread_safe_log('info', "=" * 80)
    thread_safe_log('info', f"🎬 PARALLEL SUPERVISED VIDEO GENERATION")
    if category:
        thread_safe_log('info', f"Category Filter: {category}")
    thread_safe_log('info', f"Max Workers: {max_workers}")
    thread_safe_log('info', "=" * 80)
    thread_safe_log('info', f"Requested: {count} videos")
    thread_safe_log('info', f"Quality baseline: 70/100")
    thread_safe_log('info', f"Max retry attempts: 3")
    thread_safe_log('info', "=" * 80)
    
    start_time = datetime.now()
    
    # Results tracking
    results = {
        'timestamp': start_time.isoformat(),
        'requested_count': count,
        'max_workers': max_workers,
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
        thread_safe_log('info', "\n[1/3] Selecting problems...")
        
        if problem_source is not None:
            # Load pre-selected problems from file
            thread_safe_log('info', f"  Loading problems from: {problem_source}")
            with open(problem_source, 'r') as _f:
                problems = json.load(_f)
            thread_safe_log('info', f"  Loaded {len(problems)} pre-selected problems")
        else:
            if category:
                thread_safe_log('info', f"  Filtering by category: {category}")
            prob_gen = ProblemGenerator()
            problems = prob_gen.select_problems(count=count, category=category)
        
        results['problems_selected'] = len(problems)
        
        if not problems:
            thread_safe_log('error', "No problems available!")
            return results
        
        for problem in problems:
            thread_safe_log('info', f"  • {problem['id']}: {problem['title']}")
        
        # Step 2: Generate scripts with supervision (PARALLEL)
        thread_safe_log('info', f"\n[2/3] Generating scripts with {max_workers} parallel workers...")
        thread_safe_log('info', "⚡ Parallel processing started...")
        
        supervision_results = {}
        approved_scripts = {}
        audio_files = {}
        
        with ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="ScriptGen") as executor:
            # Submit all problems to worker pool
            future_to_problem = {
                executor.submit(process_single_problem, problem, i+1, len(problems)): problem 
                for i, problem in enumerate(problems)
            }
            
            # Collect results as they complete
            completed = 0
            for future in as_completed(future_to_problem):
                completed += 1
                problem = future_to_problem[future]
                try:
                    result = future.result()
                    supervision_results[result['problem_id']] = result
                    
                    # Track progress
                    thread_safe_log('info', f"📊 Progress: {completed}/{len(problems)} problems processed")
                    
                    # Collect successful results
                    if result['success']:
                        approved_scripts[result['problem_id']] = result['script_path']
                        audio_files[result['problem_id']] = result['audio_file']
                        results['scripts_approved'] += 1
                        results['supervision_stats'].append({
                            'problem_id': result['problem_id'],
                            'quality_score': result['quality_score'],
                            'grade': result['grade'],
                            'attempts': result['attempts'],
                            'success': True
                        })
                    else:
                        results['failed'].append({
                            'problem_id': result['problem_id'],
                            'stage': result['stage'],
                            'attempts': result['attempts'],
                            'error': result.get('error', 'Unknown error')
                        })
                        results['supervision_stats'].append({
                            'problem_id': result['problem_id'],
                            'quality_score': 0,
                            'grade': 'F',
                            'attempts': result['attempts'],
                            'success': False
                        })
                    
                    results['total_attempts'] += result['attempts']
                    
                except Exception as e:
                    thread_safe_log('error', f"💥 Error collecting result for {problem['id']}: {e}")
        
        thread_safe_log('info', f"✅ Script generation complete: {results['scripts_approved']}/{len(problems)} approved")
        
        # Step 3: Render approved scripts (PARALLEL)
        if render_videos and approved_scripts:
            thread_safe_log('info', f"\n[3/4] Rendering {len(approved_scripts)} approved videos with {max_workers} parallel workers...")
            
            with ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="Renderer") as executor:
                # Submit render jobs
                future_to_id = {
                    executor.submit(
                        render_single_video, 
                        problem_id, 
                        script_path, 
                        audio_files[problem_id],
                        i+1
                    ): problem_id 
                    for i, (problem_id, script_path) in enumerate(approved_scripts.items())
                }
                
                # Collect render results
                completed_renders = 0
                for future in as_completed(future_to_id):
                    completed_renders += 1
                    problem_id = future_to_id[future]
                    try:
                        result = future.result()
                        
                        thread_safe_log('info', f"📊 Render Progress: {completed_renders}/{len(approved_scripts)}")
                        
                        if result['success']:
                            results['videos_rendered'] += 1
                        else:
                            results['failed'].append({
                                'problem_id': problem_id,
                                'stage': result['stage'],
                                'error': result.get('error', 'Render/merge failed')
                            })
                            
                    except Exception as e:
                        thread_safe_log('error', f"💥 Error rendering {problem_id}: {e}")
                        results['failed'].append({
                            'problem_id': problem_id,
                            'stage': 'render',
                            'error': str(e)
                        })
            
            thread_safe_log('info', f"✅ Rendering complete: {results['videos_rendered']}/{len(approved_scripts)} videos rendered")
        else:
            thread_safe_log('info', "\n[3/4] Skipping video rendering (test mode or no approved scripts)")
        
    except Exception as e:
        thread_safe_log('error', f"💥 Critical error: {e}")
        import traceback
        traceback.print_exc()
    
    # Calculate duration
    end_time = datetime.now()
    results['duration_seconds'] = (end_time - start_time).total_seconds()
    
    # Log summary
    log_summary(results)
    
    # Save results
    save_results(results)
    
    return results


def log_summary(results: dict):
    """Log detailed summary with quality statistics"""
    thread_safe_log('info', "\n" + "=" * 80)
    thread_safe_log('info', "PARALLEL SUPERVISED GENERATION SUMMARY")
    thread_safe_log('info', "=" * 80)
    thread_safe_log('info', f"Requested:         {results['requested_count']} videos")
    thread_safe_log('info', f"Max Workers:       {results['max_workers']}")
    thread_safe_log('info', f"Problems selected: {results['problems_selected']}")
    thread_safe_log('info', f"Scripts approved:  {results['scripts_approved']}")
    thread_safe_log('info', f"Videos rendered:   {results['videos_rendered']}")
    thread_safe_log('info', f"Failed:            {len(results['failed'])}")
    thread_safe_log('info', f"Total attempts:    {results['total_attempts']}")
    thread_safe_log('info', f"Duration:          {results['duration_seconds']:.1f} seconds")
    
    # Calculate speedup
    if results['problems_selected'] > 0:
        avg_time_per_video = results['duration_seconds'] / results['problems_selected']
        thread_safe_log('info', f"Avg time/video:    {avg_time_per_video:.1f} seconds")
    
    # Quality statistics
    if results['supervision_stats']:
        thread_safe_log('info', "\n📊 QUALITY STATISTICS")
        thread_safe_log('info', "-" * 80)
        
        successful = [s for s in results['supervision_stats'] if s['success']]
        if successful:
            avg_score = sum(s['quality_score'] for s in successful) / len(successful)
            avg_attempts = sum(s['attempts'] for s in successful) / len(successful)
            
            success_rate = len(successful)/len(results['supervision_stats'])*100
            thread_safe_log('info', f"Success rate:      {len(successful)}/{len(results['supervision_stats'])} ({success_rate:.1f}%)")
            thread_safe_log('info', f"Avg quality score: {avg_score:.1f}/100")
            thread_safe_log('info', f"Avg attempts:      {avg_attempts:.1f}")
            
            # Grade distribution
            grades = {}
            for s in successful:
                grade = s['grade']
                grades[grade] = grades.get(grade, 0) + 1
            
            thread_safe_log('info', f"Grade distribution:")
            for grade in ['A', 'B', 'C', 'D']:
                if grade in grades:
                    thread_safe_log('info', f"  {grade}: {grades[grade]} video(s)")
        
        # Individual results
        thread_safe_log('info', "\n📝 INDIVIDUAL RESULTS")
        thread_safe_log('info', "-" * 80)
        for stat in results['supervision_stats']:
            status = "✓" if stat['success'] else "✗"
            thread_safe_log('info', f"{status} {stat['problem_id']}: Score {stat['quality_score']}/100 (Grade: {stat['grade']}, {stat['attempts']} attempts)")
    
    if results['failed']:
        thread_safe_log('info', "\n⚠ FAILED ITEMS")
        thread_safe_log('info', "-" * 80)
        for item in results['failed']:
            thread_safe_log('info', f"  • {item['problem_id']} ({item['stage']})")
            if 'error' in item:
                thread_safe_log('info', f"    Error: {item['error']}")
    
    thread_safe_log('info', "\n" + "=" * 80)


def save_results(results: dict):
    """Save results to JSON file"""
    results_file = settings.PROJECT_ROOT / "logs" / f"supervised_parallel_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    results_file.parent.mkdir(exist_ok=True)
    
    # Convert Path objects to strings for JSON serialization
    results_copy = results.copy()
    
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(results_copy, f, indent=2, default=str)
    
    thread_safe_log('info', f"\n💾 Results saved to: {results_file.name}")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate videos with parallel quality supervision")
    parser.add_argument('--count', type=int, default=1,
                       help='Number of videos to generate (default: 1)')
    parser.add_argument('--workers', type=int, default=3,
                       help='Number of parallel workers (default: 3)')
    parser.add_argument('--test', action='store_true',
                       help='Test mode: generate 1 video, no rendering')
    parser.add_argument('--no-render', action='store_true',
                       help='Skip video rendering (script generation only)')
    parser.add_argument('--category', type=str, default=None,
                       help='Filter by category (e.g., physics, chemistry, math)')
    
    args = parser.parse_args()
    
    # Determine settings
    count = 1 if args.test else args.count
    render = not (args.test or args.no_render)
    workers = min(args.workers, count)  # Don't use more workers than videos
    category = args.category
    
    # Run parallel supervised generation
    results = generate_supervised_batch_parallel(
        count=count, 
        render_videos=render, 
        category=category,
        max_workers=workers
    )
    
    # Exit code
    if results['scripts_approved'] > 0:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
