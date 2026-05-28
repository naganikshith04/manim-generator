"""
Viral Shorts Generator - Complete Pipeline

Generates TikTok/Instagram Reels/YouTube Shorts optimized videos:
- Fast hook (3s)
- Visual-first
- High energy
- Viral potential validation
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
from src.shorts_prompt_generator import ShortsPromptGenerator
from src.shorts_quality_validator import ShortsQualityValidator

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


class ViralShortsGenerator:
    """Generate viral short-form videos with quality validation"""
    
    def __init__(self):
        self.code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
        self.shorts_validator = ShortsQualityValidator()
        self.voice_gen = TimedVoiceGenerator(voice='female_us')
        self.renderer = ManimRenderer()
        self.max_attempts = 3
    
    def generate_viral_short(self, 
                            problem: dict,
                            target_duration: float = 60.0,
                            render_video: bool = True) -> dict:
        """
        Generate one viral short with quality validation
        
        Returns:
            Result dictionary with viral metrics
        """
        problem_id = problem['id']
        
        logger.info(f"\n{'='*80}")
        logger.info(f"🔥 VIRAL SHORT GENERATION")
        logger.info(f"Problem: {problem_id} - {problem['title']}")
        logger.info(f"{'='*80}")
        
        attempt = 0
        best_result = None
        best_score = 0
        
        while attempt < self.max_attempts:
            attempt += 1
            logger.info(f"\n[Attempt {attempt}/{self.max_attempts}]")
            
            try:
                # Generate with shorts-optimized prompt
                result = self._generate_single_attempt(
                    problem=problem,
                    target_duration=target_duration,
                    render_video=render_video,
                    attempt=attempt
                )
                
                if result['success']:
                    viral_score = result.get('viral_score', 0)
                    
                    if viral_score >= 70:
                        logger.info(f"✓ APPROVED: Viral score {viral_score}/100")
                        return result
                    elif viral_score > best_score:
                        best_score = viral_score
                        best_result = result
                        logger.info(f"⚠ Score {viral_score}/100 - trying again for better...")
                else:
                    logger.warning(f"✗ Attempt {attempt} failed: {result.get('error', 'Unknown')}")
            
            except Exception as e:
                logger.error(f"✗ Attempt {attempt} error: {e}")
        
        # Return best attempt if all failed to reach 70
        if best_result:
            logger.warning(f"⚠ Best score: {best_score}/100 (target: 70+)")
            best_result['warning'] = f"Viral score below target ({best_score}/70)"
            return best_result
        else:
            return {
                'success': False,
                'problem_id': problem_id,
                'error': f'All {self.max_attempts} attempts failed'
            }
    
    def _generate_single_attempt(self,
                                 problem: dict,
                                 target_duration: float,
                                 render_video: bool,
                                 attempt: int) -> dict:
        """Generate one attempt with viral validation"""
        
        problem_id = problem['id']
        
        # STEP 1: Generate script with shorts-optimized prompt
        logger.info("[1/5] Generating viral shorts script...")
        
        # Build shorts-optimized prompt
        shorts_prompt_gen = ShortsPromptGenerator()
        shorts_prompt = shorts_prompt_gen.build_shorts_prompt(problem, target_duration)
        
        # Generate script
        script = self.code_gen.agent.generate(
            prompt=shorts_prompt,
            max_tokens=6000,
            temperature=0.8  # Higher temp for more creative/viral content
        )
        
        if not script:
            return {'success': False, 'error': 'Script generation failed'}
        
        logger.info("✓ Script generated")
        
        # STEP 2: Validate viral potential
        logger.info("[2/5] Validating viral potential...")
        
        validation = self.shorts_validator.validate(script)
        
        logger.info(f"  Score: {validation['score']}/100")
        logger.info(f"  Grade: {validation['grade']}")
        logger.info(f"  Viral Potential: {validation['viral_potential']}")
        logger.info(f"  Breakdown: {validation['breakdown']}")
        
        if validation['feedback']:
            for feedback in validation['feedback']:
                logger.info(f"    • {feedback}")
        
        if not validation['approved']:
            logger.warning(f"  ✗ Rejected: {validation['feedback'][0]}")
            return {
                'success': False,
                'error': 'Viral score too low',
                'viral_score': validation['score'],
                'feedback': validation['feedback']
            }
        
        # Save script
        script_file = settings.SCRIPTS_DIR / f"{problem_id}_attempt{attempt}.py"
        script_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(script)
        
        logger.info(f"✓ Script saved: {script_file.name}")
        
        # STEP 3: Generate narration
        logger.info("[3/5] Generating narration...")
        
        # For now, use simple narration from problem
        # TODO: Generate synced narration with timestamps
        from src.narration_generator import NarrationGenerator
        narr_gen = NarrationGenerator()
        narration = narr_gen.generate_narration_script(problem)
        
        # Generate audio
        audio_file = settings.AUDIO_DIR / f"{problem_id}_narration.mp3"
        audio_file.parent.mkdir(parents=True, exist_ok=True)
        
        from src.voice_generator_free import FreeVoiceGenerator
        voice_gen = FreeVoiceGenerator(service='edge-tts', voice='female_us')
        voice_gen.generate_narration(
            text=narration,
            output_path=settings.AUDIO_DIR,
            problem_id=problem_id
        )
        
        logger.info(f"✓ Audio generated: {audio_file.name}")
        
        # STEP 4: Render video (if enabled)
        video_file = None
        
        if render_video:
            logger.info("[4/5] Rendering video...")
            
            video_file = self.renderer.render_script(
                script_file=script_file,
                problem_id=f"{problem_id}_attempt{attempt}"
            )
            
            if not video_file:
                return {'success': False, 'error': 'Video rendering failed'}
            
            logger.info(f"✓ Video rendered: {video_file.name}")
        else:
            logger.info("[4/5] Skipping rendering")
        
        # STEP 5: Merge audio + video
        final_video = None
        
        if video_file:
            logger.info("[5/5] Merging audio...")
            
            final_video = video_file.parent / f"{problem_id}_VIRAL.mp4"
            
            import subprocess
            cmd = [
                'ffmpeg',
                '-i', str(video_file),
                '-i', str(audio_file),
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-map', '0:v:0',
                '-map', '1:a:0',
                '-shortest',
                str(final_video),
                '-y'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"✓ Final video: {final_video.name}")
            else:
                logger.error(f"✗ Merge failed: {result.stderr}")
                final_video = None
        else:
            logger.info("[5/5] Skipping merge (no video)")
        
        # Return result
        return {
            'success': True,
            'problem_id': problem_id,
            'script_file': str(script_file),
            'audio_file': str(audio_file),
            'video_file': str(video_file) if video_file else None,
            'final_video': str(final_video) if final_video else None,
            'viral_score': validation['score'],
            'viral_potential': validation['viral_potential'],
            'grade': validation['grade'],
            'breakdown': validation['breakdown'],
            'attempt': attempt
        }


def main():
    parser = argparse.ArgumentParser(description='Generate viral shorts')
    parser.add_argument('--count', type=int, default=1, help='Number of videos')
    parser.add_argument('--category', type=str, help='Category filter')
    parser.add_argument('--duration', type=float, default=60.0, help='Target duration')
    parser.add_argument('--no-render', action='store_true', help='Skip rendering')
    parser.add_argument('--test', action='store_true', help='Test mode')
    
    args = parser.parse_args()
    
    if args.test:
        args.count = 1
    
    logger.info("="*80)
    logger.info("🔥 VIRAL SHORTS GENERATION")
    logger.info("="*80)
    logger.info(f"Target: {args.count} viral shorts")
    logger.info(f"Duration: {args.duration}s")
    logger.info(f"Category: {args.category or 'Any'}")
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
    generator = ViralShortsGenerator()
    results = []
    successful = 0
    failed = 0
    
    for i, problem in enumerate(problems, 1):
        logger.info(f"\n{'='*80}")
        logger.info(f"VIDEO {i}/{len(problems)}")
        logger.info(f"{'='*80}")
        
        result = generator.generate_viral_short(
            problem=problem,
            target_duration=args.duration,
            render_video=not args.no_render
        )
        
        results.append(result)
        
        if result['success']:
            successful += 1
            logger.info(f"\n✓ SUCCESS: {result['problem_id']}")
            logger.info(f"  Viral Score: {result['viral_score']}/100")
            logger.info(f"  Potential: {result['viral_potential']}")
        else:
            failed += 1
            logger.error(f"\n✗ FAILED: {result['problem_id']}")
    
    # Summary
    duration = (datetime.now() - start_time).total_seconds()
    
    logger.info(f"\n{'='*80}")
    logger.info("GENERATION COMPLETE")
    logger.info("="*80)
    logger.info(f"Successful: {successful}/{len(problems)}")
    logger.info(f"Failed: {failed}/{len(problems)}")
    logger.info(f"Duration: {duration:.1f}s ({duration/60:.1f} min)")
    
    if successful > 0:
        avg_viral_score = sum(
            r['viral_score'] for r in results if r['success']
        ) / successful
        logger.info(f"Average viral score: {avg_viral_score:.1f}/100")
    
    # Save results
    results_file = Path(f"viral_shorts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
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
    logger.info("🔥 VIRAL SHORTS READY!")
    logger.info("="*80)


if __name__ == "__main__":
    main()
