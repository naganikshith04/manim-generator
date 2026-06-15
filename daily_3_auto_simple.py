"""
Daily Automation: Simple wrapper around existing tools
Generate 3 problems → 3 videos → upload

Usage:
    python daily_3_auto_simple.py
    python daily_3_auto_simple.py --no-upload
"""

import os
import sys
import json
import subprocess
import argparse
from pathlib import Path
from datetime import datetime

def log(msg):
    """Simple logger"""
    timestamp = datetime.now().strftime('%H:%M:%S')
    print(f"[{timestamp}] {msg}")

def run_command(cmd, description):
    """Run shell command and return success status"""
    log(f"🚀 {description}")
    log(f"   Command: {' '.join(cmd)}")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        log(f"   ✅ Success")
        return True
    else:
        log(f"   ❌ Failed")
        log(f"   Error: {result.stderr[:200]}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Daily 3-video automation')
    parser.add_argument('--no-upload', action='store_true', help='Skip upload')
    parser.add_argument('--categories', nargs=3, 
                       default=['geometry', 'algebra', 'probability'],
                       help='Three categories')
    args = parser.parse_args()
    
    log("="*60)
    log("🎬 DAILY 3-VIDEO AUTOMATION")
    log(f"   Categories: {', '.join(args.categories)}")
    log("="*60)
    
    # Step 1: Generate 3 problems (1 per category)
    log("\n📝 STEP 1: Generate Problems")
    
    daily_file = Path('data') / f'daily_problems_{datetime.now().strftime("%Y%m%d")}.json'
    problems = []
    
    for category in args.categories:
        log(f"\n   Generating {category} problem...")
        
        # Use problem_curator to generate 3 candidates
        cmd = [
            'python', 'problem_curator.py',
            '--generate', '3',
            '--category', category
        ]
        
        # This creates data/generated_problems.json
        if run_command(cmd, f"Generate {category} candidates"):
            # Load generated problems
            gen_file = Path('data/generated_problems.json')
            if gen_file.exists():
                with open(gen_file) as f:
                    candidates = json.load(f)
                
                if candidates:
                    # Pick best (first one, already sorted by score)
                    best = candidates[0]
                    log(f"   ✓ Selected: {best.get('title', 'Untitled')}")
                    log(f"   ✓ Score: {best.get('quality_score', 'N/A')}")
                    problems.append(best)
                else:
                    log(f"   ⚠️  No candidates generated for {category}")
            else:
                log(f"   ⚠️  Generated file not found")
        else:
            log(f"   ⚠️  Failed to generate {category} problem")
    
    if not problems:
        log("\n❌ FAILED: No problems generated")
        sys.exit(1)
    
    # Save daily problems
    daily_file.parent.mkdir(exist_ok=True)
    with open(daily_file, 'w') as f:
        json.dump(problems, f, indent=2)
    
    log(f"\n💾 Saved {len(problems)} problems to: {daily_file}")
    
    # Step 2: Generate videos
    log("\n🎬 STEP 2: Generate Videos")
    
    # Add problems to main problems.json temporarily
    problems_file = Path('data/problems.json')
    existing = []
    if problems_file.exists():
        with open(problems_file) as f:
            existing = json.load(f)
    
    # Append new problems
    combined = existing + problems
    with open(problems_file, 'w') as f:
        json.dump(combined, f, indent=2)
    
    log(f"   Added {len(problems)} problems to database")
    
    # Run parallel generator
    cmd = [
        'python', 'generate_supervised_parallel.py',
        '--count', str(len(problems)),
        '--workers', '3'
    ]
    
    video_success = run_command(cmd, f"Generate {len(problems)} videos in parallel")
    
    if not video_success:
        log("\n⚠️  Video generation had issues, check logs")
    
    # Step 3: Upload (optional)
    if args.no_upload:
        log("\n⏭️  STEP 3: Skipping upload (--no-upload)")
    else:
        log("\n📤 STEP 3: Upload to YouTube")
        
        cmd = [
            'python', 'upload_all_videos.py',
            '--privacy', 'public'
        ]
        
        upload_success = run_command(cmd, "Upload videos to YouTube")
        
        if not upload_success:
            log("\n⚠️  Upload had issues, you can retry manually:")
            log("   python upload_all_videos.py")
    
    # Summary
    log("\n" + "="*60)
    log("✅ DAILY AUTOMATION COMPLETE")
    log(f"   Problems generated: {len(problems)}")
    log(f"   Videos requested: {len(problems)}")
    log("="*60)

if __name__ == '__main__':
    main()
