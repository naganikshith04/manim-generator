"""
Daily Automation: Fixed version - generates 3 unique problems
Generate 3 problems → 3 videos → upload

Usage:
    python daily_3_auto_fixed.py
    python daily_3_auto_fixed.py --no-upload
"""

import os
import sys
import json
import subprocess
import argparse
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

try:
    from problem_curator import ProblemGenerator, ProblemScorer
except ImportError:
    print("Warning: Could not import problem_curator modules")
    ProblemGenerator = None
    ProblemScorer = None

def log(msg):
    """Simple logger"""
    timestamp = datetime.now().strftime('%H:%M:%S')
    print(f"[{timestamp}] {msg}")

def generate_unique_problems(categories):
    """Generate 1 unique problem per category using AI"""
    if not ProblemGenerator or not ProblemScorer:
        log("❌ Problem generation not available - install dependencies")
        return []
    
    generator = ProblemGenerator()
    scorer = ProblemScorer()
    
    if not generator.available:
        log("❌ Gemini API not available - check GOOGLE_API_KEY")
        return []
    
    problems = []
    
    for category in categories:
        log(f"\n   📝 Generating {category} problem...")
        
        # Generate 3 candidates for this category
        candidates = generator.generate_problems(count=3, category=category)
        
        if not candidates:
            log(f"      ⚠️  No candidates generated for {category}")
            continue
        
        # Score all candidates
        scored = []
        for problem in candidates:
            result = scorer.score_problem(problem)
            problem['quality_score'] = result['total_score']
            problem['grade'] = result['grade']
            scored.append((result['total_score'], problem))
        
        # Pick best
        scored.sort(reverse=True, key=lambda x: x[0])
        best_score, best_problem = scored[0]
        
        log(f"      ✓ Best: {best_problem['title']}")
        log(f"      ✓ Score: {best_score}/100 (Grade {best_problem['grade']})")
        
        if best_score >= 70:
            problems.append(best_problem)
            log(f"      ✅ APPROVED")
        else:
            log(f"      ⚠️  Score too low ({best_score}/100), skipping")
    
    return problems

def run_video_generation(problems):
    """Generate videos using parallel generator"""
    if not problems:
        log("❌ No problems to generate videos for")
        return []
    
    # Save problems to temporary file
    temp_file = Path('data/temp_daily_problems.json')
    temp_file.parent.mkdir(exist_ok=True)
    
    with open(temp_file, 'w') as f:
        json.dump(problems, f, indent=2)
    
    log(f"\n   💾 Saved {len(problems)} problems to temp file")
    
    # Build command
    cmd = [
        'python', 'generate_supervised_parallel.py',
        '--count', str(len(problems)),
        '--workers', str(min(3, len(problems)))
    ]
    
    log(f"\n   🎬 Generating videos...")
    log(f"      Command: {' '.join(cmd)}")
    
    # Run video generation
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    # Parse output for success
    if result.returncode == 0:
        log(f"      ✅ Video generation completed")
        # Extract video IDs from output (they're the problem IDs)
        return [p['id'] for p in problems]
    else:
        log(f"      ❌ Video generation failed")
        if result.stderr:
            log(f"      Error: {result.stderr[:200]}")
        return []

def upload_videos(video_ids, dry_run=False):
    """Upload generated videos to YouTube"""
    if not video_ids:
        log("⚠️  No videos to upload")
        return 0
    
    log(f"\n   📤 Uploading {len(video_ids)} videos...")
    
    if dry_run:
        log("      (DRY RUN - no actual upload)")
        return len(video_ids)
    
    cmd = ['python', 'upload_all_videos.py', '--privacy', 'public']
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        log(f"      ✅ Upload completed")
        return len(video_ids)
    else:
        log(f"      ⚠️  Upload had issues")
        if result.stderr:
            log(f"      Error: {result.stderr[:200]}")
        return 0

def main():
    parser = argparse.ArgumentParser(description='Daily 3-video automation (fixed)')
    parser.add_argument('--no-upload', action='store_true', help='Skip upload')
    parser.add_argument('--categories', nargs='+', 
                       default=['geometry', 'algebra', 'probability'],
                       help='Categories to generate')
    parser.add_argument('--dry-run', action='store_true', help='Dry run (no upload)')
    
    args = parser.parse_args()
    
    start_time = datetime.now()
    
    log("="*60)
    log("🚀 DAILY 3-VIDEO AUTOMATION (FIXED)")
    log(f"   Date: {start_time.strftime('%Y-%m-%d')}")
    log(f"   Categories: {', '.join(args.categories)}")
    log("="*60)
    
    # Step 1: Generate problems
    log("\n📝 STEP 1: Generate Problems")
    problems = generate_unique_problems(args.categories)
    
    if not problems:
        log("\n❌ FAILED: No approved problems generated")
        return {
            'success': False,
            'problems': 0,
            'videos': 0,
            'uploaded': 0
        }
    
    # Save to daily file
    daily_file = Path('data') / f'daily_problems_{datetime.now().strftime("%Y%m%d")}.json'
    daily_file.parent.mkdir(exist_ok=True)
    
    with open(daily_file, 'w') as f:
        json.dump(problems, f, indent=2)
    
    log(f"\n💾 Saved {len(problems)} problems to: {daily_file}")
    
    # Step 2: Generate videos
    log("\n🎬 STEP 2: Generate Videos")
    video_ids = run_video_generation(problems)
    
    if not video_ids:
        log("\n❌ FAILED: No videos generated")
        return {
            'success': False,
            'problems': len(problems),
            'videos': 0,
            'uploaded': 0
        }
    
    # Step 3: Upload
    uploaded = 0
    if args.no_upload:
        log("\n⏭️  STEP 3: Skipping upload (--no-upload)")
    else:
        log("\n📤 STEP 3: Upload to YouTube")
        uploaded = upload_videos(video_ids, dry_run=args.dry_run)
    
    # Summary
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds() / 60
    
    log("\n" + "="*60)
    log("✅ AUTOMATION COMPLETE")
    log(f"   Problems generated: {len(problems)}")
    log(f"   Videos generated: {len(video_ids)}")
    log(f"   Videos uploaded: {uploaded}")
    log(f"   Duration: {duration:.1f} minutes")
    log("="*60)
    
    return {
        'success': True,
        'problems': len(problems),
        'videos': len(video_ids),
        'uploaded': uploaded,
        'duration': duration
    }

if __name__ == '__main__':
    result = main()
    sys.exit(0 if result.get('success') else 1)
