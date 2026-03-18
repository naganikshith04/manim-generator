"""
Main orchestrator for the Manim Shorts Generator
Coordinates the entire workflow from problem selection to YouTube upload
"""
import logging
from pathlib import Path
from typing import List, Dict, Optional
import sys
import json
from datetime import datetime
sys.path.append(str(Path(__file__).parent.parent))

from config import settings
from src.problem_generator import ProblemGenerator
from src.voice_generator import VoiceGenerator
from src.script_builder import ScriptBuilder
from src.manim_renderer import ManimRenderer
from src.youtube_uploader import YouTubeUploader

# Import AI agents if enabled
if settings.USE_AI_GENERATION:
    try:
        from src.ai_agents import ManimCodeGenerator, NarrationScriptGenerator
        AI_AGENTS_AVAILABLE = True
    except ImportError as e:
        logging.warning(f"AI agents not available: {e}")
        AI_AGENTS_AVAILABLE = False
else:
    AI_AGENTS_AVAILABLE = False


class Orchestrator:
    """Main orchestrator for automated video generation and upload"""
    
    def __init__(self, dry_run: bool = False):
        """
        Initialize orchestrator
        
        Args:
            dry_run: If True, skip actual rendering and uploading
        """
        self.dry_run = dry_run
        self.setup_logging()
        
        self.problem_gen = ProblemGenerator()
        # Voice generation disabled - comment out until API keys available
        # self.voice_gen = VoiceGenerator()
        self.voice_gen = None
        self.script_builder = ScriptBuilder()
        self.renderer = ManimRenderer()
        
        # Initialize AI agents if enabled
        if settings.USE_AI_GENERATION and AI_AGENTS_AVAILABLE:
            try:
                self.manim_code_gen = ManimCodeGenerator(agent_type=settings.MANIM_CODE_AGENT)
                self.narration_gen = NarrationScriptGenerator(agent_type=settings.NARRATION_AGENT)
                self.logger.info(f"AI Agents initialized: Manim={settings.MANIM_CODE_AGENT}, Narration={settings.NARRATION_AGENT}")
            except Exception as e:
                self.logger.warning(f"Failed to initialize AI agents: {e}")
                self.manim_code_gen = None
                self.narration_gen = None
        else:
            self.manim_code_gen = None
            self.narration_gen = None
        
        if not dry_run:
            try:
                self.uploader = YouTubeUploader()
            except Exception as e:
                logging.warning(f"YouTube uploader not available: {e}")
                self.uploader = None
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=getattr(logging, settings.LOG_LEVEL),
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(settings.LOG_FILE),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def generate_daily_batch(self, count: int = None) -> Dict:
        """
        Generate and upload a batch of videos
        
        Args:
            count: Number of videos to generate (default from settings)
            
        Returns:
            Dictionary with results and statistics
        """
        count = count or settings.DAILY_VIDEO_COUNT
        
        self.logger.info("="*80)
        self.logger.info(f"Starting daily batch generation: {count} videos")
        self.logger.info(f"Dry run mode: {self.dry_run}")
        self.logger.info("="*80)
        
        start_time = datetime.now()
        
        results = {
            'timestamp': start_time.isoformat(),
            'requested_count': count,
            'problems_selected': 0,
            'audio_generated': 0,
            'scripts_generated': 0,
            'videos_rendered': 0,
            'videos_uploaded': 0,
            'failed': [],
            'successful': [],
            'duration_seconds': 0
        }
        
        try:
            # Step 1: Select problems
            self.logger.info("\n[1/5] Selecting problems...")
            problems = self.problem_gen.select_problems(count=count)
            results['problems_selected'] = len(problems)
            
            if not problems:
                self.logger.error("No problems selected. Aborting.")
                return results
            
            # Step 2: Generate audio narration (with optional AI narration generation)
            audio_files = {}
            
            if self.voice_gen:
                self.logger.info("\n[2/5] Generating voice narration...")
                for problem in problems:
                    try:
                        # Use AI to generate narration if enabled and no script exists
                        narration_text = problem.get('narration_script', '')
                        
                        if not narration_text and self.narration_gen:
                            self.logger.info(f"Generating narration script with AI for {problem['id']}")
                            narration_text = self.narration_gen.generate_narration(problem)
                            problem['narration_script'] = narration_text  # Update problem
                        
                        audio_path = self.voice_gen.generate_narration(
                            text=narration_text or problem['narration_script'],
                            output_path=settings.AUDIO_DIR,
                            problem_id=problem['id']
                        )
                        audio_files[problem['id']] = audio_path
                        results['audio_generated'] += 1
                    except Exception as e:
                        self.logger.error(f"Audio generation failed for {problem['id']}: {e}")
                        results['failed'].append({
                            'problem_id': problem['id'],
                            'stage': 'audio',
                            'error': str(e)
                        })
            else:
                self.logger.info("\n[2/5] Skipping voice narration (voice generation disabled)")
                # Create dummy silent audio files for script generation
                for problem in problems:
                    audio_path = settings.AUDIO_DIR / f"{problem['id']}_narration.mp3"
                    
                    # Create dummy audio file if it doesn't exist
                    if not audio_path.exists():
                        self.logger.info(f"Creating dummy audio file: {audio_path.name}")
                        try:
                            from pydub import AudioSegment
                            from pydub.generators import Sine
                            
                            # Create 60 seconds of near-silent audio
                            silent = Sine(20).to_audio_segment(duration=60000, volume=-60)
                            silent = silent.set_frame_rate(44100)
                            audio_path.parent.mkdir(parents=True, exist_ok=True)
                            silent.export(audio_path, format="mp3", bitrate="128k")
                            self.logger.info(f"✅ Created dummy audio: {audio_path.name}")
                        except Exception as e:
                            self.logger.warning(f"Could not create dummy audio (pydub not installed): {e}")
                    
                    audio_files[problem['id']] = audio_path
            
            # Step 3: Generate Manim scripts (with optional AI code generation)
            self.logger.info("\n[3/5] Generating Manim scripts...")
            script_files = {}
            
            for problem in problems:
                if problem['id'] not in audio_files:
                    continue
                
                try:
                    # Use AI to generate Manim code if enabled
                    if self.manim_code_gen:
                        self.logger.info(f"Generating Manim code with AI for {problem['id']}")
                        script_content = self.manim_code_gen.generate_manim_script(
                            problem=problem,
                            audio_file=audio_files[problem['id']],
                            include_audio=bool(self.voice_gen)  # Only include audio if voice is enabled
                        )
                    else:
                        # Fall back to template-based generation
                        script_content = self.script_builder.generate_script(
                            problem=problem,
                            audio_file=audio_files[problem['id']]
                        )
                    
                    script_path = self.script_builder.save_script(
                        script=script_content,
                        output_path=settings.SCRIPTS_DIR,
                        problem_id=problem['id']
                    )
                    
                    script_files[problem['id']] = script_path
                    results['scripts_generated'] += 1
                except Exception as e:
                    self.logger.error(f"Script generation failed for {problem['id']}: {e}")
                    results['failed'].append({
                        'problem_id': problem['id'],
                        'stage': 'script',
                        'error': str(e)
                    })
            
            # Step 4: Render videos
            if not self.dry_run:
                self.logger.info("\n[4/5] Rendering videos with Manim...")
                video_files = {}
                
                for problem in problems:
                    if problem['id'] not in script_files:
                        continue
                    
                    try:
                        video_path = self.renderer.render_script(
                            script_file=script_files[problem['id']],
                            problem_id=problem['id']
                        )
                        
                        if video_path:
                            video_files[problem['id']] = video_path
                            results['videos_rendered'] += 1
                        else:
                            results['failed'].append({
                                'problem_id': problem['id'],
                                'stage': 'render',
                                'error': 'Rendering failed'
                            })
                    except Exception as e:
                        self.logger.error(f"Rendering failed for {problem['id']}: {e}")
                        results['failed'].append({
                            'problem_id': problem['id'],
                            'stage': 'render',
                            'error': str(e)
                        })
            else:
                self.logger.info("\n[4/5] Skipping video rendering (dry run mode)")
                video_files = {}
            
            # Step 5: Upload to YouTube
            if not self.dry_run and self.uploader and video_files:
                self.logger.info("\n[5/5] Uploading to YouTube...")
                
                for problem in problems:
                    if problem['id'] not in video_files:
                        continue
                    
                    try:
                        video_id = self.uploader.upload_video(
                            video_path=video_files[problem['id']],
                            problem=problem
                        )
                        
                        if video_id:
                            results['videos_uploaded'] += 1
                            results['successful'].append({
                                'problem_id': problem['id'],
                                'video_id': video_id,
                                'url': f"https://youtube.com/shorts/{video_id}"
                            })
                        else:
                            results['failed'].append({
                                'problem_id': problem['id'],
                                'stage': 'upload',
                                'error': 'Upload failed'
                            })
                    except Exception as e:
                        self.logger.error(f"Upload failed for {problem['id']}: {e}")
                        results['failed'].append({
                            'problem_id': problem['id'],
                            'stage': 'upload',
                            'error': str(e)
                        })
            else:
                self.logger.info("\n[5/5] Skipping YouTube upload (dry run or no uploader)")
            
        except Exception as e:
            self.logger.error(f"Critical error in orchestrator: {e}", exc_info=True)
        
        # Calculate duration
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        results['duration_seconds'] = duration
        
        # Log summary
        self.log_summary(results)
        
        # Save results to file
        self.save_results(results)
        
        return results
    
    def log_summary(self, results: Dict):
        """Log execution summary"""
        self.logger.info("\n" + "="*80)
        self.logger.info("BATCH GENERATION SUMMARY")
        self.logger.info("="*80)
        self.logger.info(f"Requested:        {results['requested_count']} videos")
        self.logger.info(f"Problems selected: {results['problems_selected']}")
        self.logger.info(f"Audio generated:   {results['audio_generated']}")
        self.logger.info(f"Scripts generated: {results['scripts_generated']}")
        self.logger.info(f"Videos rendered:   {results['videos_rendered']}")
        self.logger.info(f"Videos uploaded:   {results['videos_uploaded']}")
        self.logger.info(f"Failed:           {len(results['failed'])}")
        self.logger.info(f"Duration:         {results['duration_seconds']:.1f} seconds")
        
        if results['successful']:
            self.logger.info("\n✓ Successfully uploaded videos:")
            for item in results['successful']:
                self.logger.info(f"  - {item['problem_id']}: {item['url']}")
        
        if results['failed']:
            self.logger.info("\n✗ Failed items:")
            for item in results['failed']:
                self.logger.info(f"  - {item['problem_id']} ({item['stage']}): {item['error']}")
        
        self.logger.info("="*80 + "\n")
    
    def save_results(self, results: Dict):
        """Save results to JSON file"""
        results_file = settings.PROJECT_ROOT / "logs" / f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        results_file.parent.mkdir(exist_ok=True)
        
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)
        
        self.logger.info(f"Results saved to: {results_file}")


# CLI interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Manim Shorts Generator Orchestrator")
    parser.add_argument('--count', type=int, default=None,
                       help='Number of videos to generate')
    parser.add_argument('--dry-run', action='store_true',
                       help='Run without rendering or uploading')
    parser.add_argument('--test', action='store_true',
                       help='Test mode: generate only 1 video')
    
    args = parser.parse_args()
    
    # Determine count
    if args.test:
        count = 1
    else:
        count = args.count
    
    # Run orchestrator
    orchestrator = Orchestrator(dry_run=args.dry_run)
    results = orchestrator.generate_daily_batch(count=count)
    
    # Exit code based on success
    if results['videos_uploaded'] > 0 or args.dry_run:
        sys.exit(0)
    else:
        sys.exit(1)
