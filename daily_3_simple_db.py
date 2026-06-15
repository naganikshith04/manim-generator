"""
Daily Automation: Simple version using existing problem database
Picks 3 unused problems → generates videos → uploads

No API keys needed for problem generation!

Usage:
    python daily_3_simple_db.py
    python daily_3_simple_db.py --no-upload
"""

import json
import subprocess
import argparse
import random
import shutil
from pathlib import Path
from datetime import datetime

def log(msg):
    """Simple logger with Windows encoding fix"""
    timestamp = datetime.now().strftime('%H:%M:%S')
    try:
        print(f"[{timestamp}] {msg}")
    except UnicodeEncodeError:
        # Fallback for Windows console encoding issues
        print(f"[{timestamp}] {msg.encode('ascii', 'replace').decode('ascii')}")

def pick_problems(count=3, categories=None):
    """Pick unused problems from database"""
    problems_file = Path('data/problems.json')
    used_file = Path('data/used_problems.json')
    
    # Load problems
    with open(problems_file) as f:
        all_problems = json.load(f)
    
    # Load used IDs
    used_ids = set()
    if used_file.exists():
        with open(used_file) as f:
            used_data = json.load(f)
            used_ids = set(used_data.get('used_ids', []))
    
    # Filter unused problems
    unused = [p for p in all_problems if p.get('id') not in used_ids]
    
    # Filter by categories if specified
    if categories:
        unused = [p for p in unused if p.get('category') in categories]
    
    if len(unused) < count:
        log(f"⚠️  Only {len(unused)} unused problems available (need {count})")
        log("   Consider resetting used_problems.json")
        return unused
    
    # Pick random problems
    selected = random.sample(unused, count)
    
    # Mark as used
    used_ids.update([p['id'] for p in selected])
    with open(used_file, 'w') as f:
        json.dump({'used_ids': list(used_ids)}, f, indent=2)
    
    return selected

def main():
    parser = argparse.ArgumentParser(description='Daily 3-video automation (database mode)')
    parser.add_argument('--no-upload', action='store_true', help='Skip upload')
    parser.add_argument('--categories', nargs='+',
                       default=['geometry', 'probability', 'number_theory'],
                       help='Categories to pick from')
    parser.add_argument('--count', type=int, default=3, help='Number of videos')
    
    args = parser.parse_args()
    
    start_time = datetime.now()
    
    log("="*60)
    log("🚀 DAILY AUTOMATION (DATABASE MODE)")
    log(f"   Count: {args.count}")
    log(f"   Categories: {', '.join(args.categories)}")
    log("="*60)
    
    # Step 1: Pick problems
    log("\n📝 STEP 1: Pick Problems from Database")
    problems = pick_problems(count=args.count, categories=args.categories)
    
    if not problems:
        log("\n❌ No unused problems available!")
        return {'success': False}
    
    for i, p in enumerate(problems, 1):
        log(f"   {i}. {p.get('title', 'Untitled')} ({p.get('category', 'unknown')})")
    
    # Save to daily file
    daily_file = Path('data') / f'daily_picked_{datetime.now().strftime("%Y%m%d")}.json'
    with open(daily_file, 'w') as f:
        json.dump(problems, f, indent=2)
    
    log(f"\n💾 Saved {len(problems)} problems to: {daily_file}")
    
    # Step 2: Generate videos
    log("\n🎬 STEP 2: Generate Videos")
    
    # Temporarily replace problems.json with our picked problems
    # This ensures video generator uses exact problems we selected
    problems_file = Path('data/problems.json')
    backup_file = Path('data/problems_backup_temp.json')
    
    # Backup original
    shutil.copy(problems_file, backup_file)
    
    # Replace with picked problems
    with open(problems_file, 'w') as f:
        json.dump(problems, f, indent=2)
    
    log(f"   Temporarily using {len(problems)} picked problems")
    
    try:
        # Use venv Python to ensure all dependencies available
        venv_python = Path('venv/Scripts/python.exe')
        python_exe = str(venv_python) if venv_python.exists() else 'python'
        
        cmd = [
            python_exe, 'generate_supervised_parallel.py',
            '--count', str(len(problems)),
            '--workers', str(min(3, len(problems)))
        ]
        
        log(f"   Running: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        
        videos_created = 0
        if result.returncode == 0:
            log(f"   ✅ Video generation completed")
            videos_created = len(problems)  # Assume success
        else:
            log(f"   ⚠️  Video generation had issues")
            if result.stderr:
                log(f"   Error: {result.stderr[:200]}")
    finally:
        # Restore original problems.json
        if backup_file.exists():
            shutil.copy(backup_file, problems_file)
            backup_file.unlink()  # Delete backup
            log(f"   Restored original problems database")
        else:
            log(f"   ⚠️ Backup file not found, skipping restore")
    
    # Step 3: Upload
    uploaded = 0
    if args.no_upload:
        log("\n⏭️  STEP 3: Skipping upload (--no-upload)")
    else:
        log("\n📤 STEP 3: Upload to YouTube")
        
        upload_cmd = [python_exe, 'upload_all_videos.py', '--privacy', 'public']
        upload_result = subprocess.run(upload_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        
        if upload_result.returncode == 0:
            log(f"   ✅ Upload completed")
            uploaded = videos_created
        else:
            log(f"   ⚠️  Upload had issues")
    
    # Summary
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds() / 60
    
    log("\n" + "="*60)
    log("✅ AUTOMATION COMPLETE")
    log(f"   Problems picked: {len(problems)}")
    log(f"   Videos generated: {videos_created}")
    log(f"   Videos uploaded: {uploaded}")
    log(f"   Duration: {duration:.1f} minutes")
    log("="*60)
    
    return {
        'success': True,
        'problems': len(problems),
        'videos': videos_created,
        'uploaded': uploaded
    }

if __name__ == '__main__':
    result = main()
    exit(0 if result.get('success') else 1)
