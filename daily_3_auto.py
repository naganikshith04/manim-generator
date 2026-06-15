"""
Daily Automation: Generate 3 Problems → 3 Videos → Upload
Full pipeline: AI problem generation → video generation → YouTube upload

Usage:
    python daily_3_auto.py
    python daily_3_auto.py --categories geometry algebra physics
    python daily_3_auto.py --no-upload
"""

import json
import logging
import argparse
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from problem_curator import ProblemGenerator, ProblemScorer
from generate_supervised_parallel import generate_supervised_batch_parallel as generate_batch_parallel
from upload_all_videos import upload_videos_batch

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DailyAutomation:
    """Complete daily automation pipeline"""
    
    def __init__(self):
        self.problem_generator = ProblemGenerator()
        self.problem_scorer = ProblemScorer()
        self.output_dir = Path('output')
        self.data_dir = Path('data')
        
    def generate_daily_problems(self, categories: List[str]) -> List[Dict]:
        """
        Generate 1 problem per category using AI
        
        Returns: List of approved problems
        """
        logger.info(f"🎲 Generating {len(categories)} new problems...")
        logger.info(f"   Categories: {', '.join(categories)}")
        
        approved_problems = []
        
        for category in categories:
            logger.info(f"\n📝 Category: {category}")
            
            # Generate 3 candidates, pick best
            candidates = self.problem_generator.generate_problems(
                count=3, 
                category=category
            )
            
            if not candidates:
                logger.error(f"   ❌ Failed to generate problems for {category}")
                continue
            
            # Score all candidates
            scored = []
            for problem in candidates:
                result = self.problem_scorer.score_problem(problem)
                problem['quality_score'] = result['total_score']
                problem['grade'] = result['grade']
                scored.append((result['total_score'], problem))
            
            # Pick best
            scored.sort(reverse=True, key=lambda x: x[0])
            best_score, best_problem = scored[0]
            
            logger.info(f"   ✓ Best candidate: {best_problem['title']}")
            logger.info(f"   ✓ Score: {best_score}/100 (Grade {best_problem['grade']})")
            
            if best_score >= 70:
                approved_problems.append(best_problem)
                logger.info(f"   ✅ APPROVED for video generation")
            else:
                logger.warning(f"   ⚠️  Score too low ({best_score}/100), skipping")
        
        return approved_problems
    
    def save_problems(self, problems: List[Dict]) -> Path:
        """Save generated problems to daily file"""
        timestamp = datetime.now().strftime('%Y%m%d')
        filename = self.data_dir / f'daily_problems_{timestamp}.json'
        
        with open(filename, 'w') as f:
            json.dump(problems, f, indent=2)
        
        logger.info(f"\n💾 Saved {len(problems)} problems to: {filename}")
        return filename
    
    def generate_videos(self, problems: List[Dict]) -> List[str]:
        """
        Generate videos for approved problems using parallel processing
        
        Returns: List of generated video IDs
        """
        if not problems:
            logger.error("No problems to generate videos for!")
            return []
        
        logger.info(f"\n🎬 Generating {len(problems)} videos in parallel...")
        
        # Write problems to temporary file for parallel generator
        temp_file = self.data_dir / 'temp_daily_problems.json'
        with open(temp_file, 'w') as f:
            json.dump(problems, f)
        
        try:
            # Use parallel generator
            results = generate_batch_parallel(
                count=len(problems),
                max_workers=min(3, len(problems)),
                problem_source=temp_file,
                render=True
            )
            
            # results is a dict; supervision_stats is the per-problem list
            stats = results.get('supervision_stats', []) if isinstance(results, dict) else results
            successful = [r['problem_id'] for r in stats if r.get('success')]
            logger.info(f"\n✅ Generated {len(successful)}/{len(problems)} videos successfully")
            
            return successful
            
        finally:
            # Cleanup temp file
            if temp_file.exists():
                temp_file.unlink()
    
    def upload_videos(self, video_ids: List[str], dry_run: bool = False) -> int:
        """
        Upload generated videos to YouTube
        
        Returns: Number of videos uploaded
        """
        if not video_ids:
            logger.warning("No videos to upload!")
            return 0
        
        logger.info(f"\n📤 Uploading {len(video_ids)} videos to YouTube...")
        
        if dry_run:
            logger.info("   (DRY RUN - no actual upload)")
            return len(video_ids)
        
        # Find video files
        video_files = []
        for vid_id in video_ids:
            video_path = self.output_dir / 'videos' / vid_id / f'{vid_id}_final.mp4'
            if video_path.exists():
                video_files.append(str(video_path))
            else:
                logger.warning(f"   ⚠️  Video not found: {video_path}")
        
        if not video_files:
            logger.error("No video files found to upload!")
            return 0
        
        # Upload batch
        uploaded = upload_videos_batch(
            video_files=video_files,
            privacy='public',
            category='28'  # Science & Technology
        )
        
        logger.info(f"\n✅ Uploaded {uploaded}/{len(video_files)} videos")
        return uploaded
    
    def run_daily_pipeline(
        self, 
        categories: List[str], 
        upload: bool = True,
        dry_run: bool = False
    ) -> Dict:
        """
        Complete daily pipeline:
        1. Generate problems
        2. Generate videos
        3. Upload to YouTube
        
        Returns: Summary dict
        """
        start_time = datetime.now()
        
        logger.info("="*60)
        logger.info("🚀 DAILY AUTOMATION PIPELINE")
        logger.info(f"   Date: {start_time.strftime('%Y-%m-%d')}")
        logger.info(f"   Categories: {', '.join(categories)}")
        logger.info(f"   Upload: {'Yes' if upload else 'No'}")
        logger.info("="*60)
        
        # Step 1: Generate problems
        problems = self.generate_daily_problems(categories)
        
        if not problems:
            logger.error("\n❌ FAILED: No approved problems generated")
            return {
                'success': False,
                'problems_generated': 0,
                'videos_generated': 0,
                'videos_uploaded': 0
            }
        
        # Save problems
        problem_file = self.save_problems(problems)
        
        # Step 2: Generate videos
        video_ids = self.generate_videos(problems)
        
        if not video_ids:
            logger.error("\n❌ FAILED: No videos generated")
            return {
                'success': False,
                'problems_generated': len(problems),
                'videos_generated': 0,
                'videos_uploaded': 0
            }
        
        # Step 3: Upload videos
        uploaded_count = 0
        if upload:
            uploaded_count = self.upload_videos(video_ids, dry_run=dry_run)
        else:
            logger.info("\n⏭️  Skipping upload (--no-upload flag)")
        
        # Summary
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds() / 60
        
        logger.info("\n" + "="*60)
        logger.info("✅ DAILY PIPELINE COMPLETE")
        logger.info(f"   Problems generated: {len(problems)}")
        logger.info(f"   Videos generated: {len(video_ids)}")
        logger.info(f"   Videos uploaded: {uploaded_count}")
        logger.info(f"   Duration: {duration:.1f} minutes")
        logger.info("="*60)
        
        return {
            'success': True,
            'problems_generated': len(problems),
            'videos_generated': len(video_ids),
            'videos_uploaded': uploaded_count,
            'duration_minutes': duration,
            'problem_file': str(problem_file),
            'video_ids': video_ids
        }


def main():
    parser = argparse.ArgumentParser(
        description='Daily automation: Generate problems → videos → upload'
    )
    parser.add_argument(
        '--categories',
        nargs='+',
        default=['geometry', 'algebra', 'probability'],
        help='Categories to generate (default: geometry algebra probability)'
    )
    parser.add_argument(
        '--no-upload',
        action='store_true',
        help='Skip YouTube upload step'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Dry run (no actual upload)'
    )
    
    args = parser.parse_args()
    
    automation = DailyAutomation()
    
    result = automation.run_daily_pipeline(
        categories=args.categories,
        upload=not args.no_upload,
        dry_run=args.dry_run
    )
    
    # Exit code based on success
    sys.exit(0 if result['success'] else 1)


if __name__ == '__main__':
    main()
