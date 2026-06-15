"""
Daily Automation with FIXED ROTATION

Categories rotate daily:
- Slot 1: Chemistry
- Slot 2: Geometry (or Math)
- Slot 3: Physics

If one fails, we retry the SAME category until success.

Usage:
    python daily_3_rotation.py
    python daily_3_rotation.py --no-upload
    python daily_3_rotation.py --rotation chemistry geometry physics
"""

import json
import subprocess
import argparse
import shutil
from pathlib import Path
from datetime import datetime

def log(msg):
    """Simple logger with Windows encoding fix"""
    timestamp = datetime.now().strftime('%H:%M:%S')
    try:
        print(f"[{timestamp}] {msg}")
    except UnicodeEncodeError:
        print(f"[{timestamp}] {msg.encode('ascii', 'replace').decode('ascii')}")

def pick_problem(category, exclude_ids=None):
    """Pick one unused problem from a specific category"""
    exclude_ids = exclude_ids or []
    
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
    
    # Filter: unused + correct category + not in exclude list
    candidates = [
        p for p in all_problems 
        if p.get('id') not in used_ids 
        and p.get('category') == category
        and p.get('id') not in exclude_ids
    ]
    
    if not candidates:
        return None
    
    # Pick first available
    return candidates[0]

def mark_as_used(problem_id):
    """Mark a problem as used"""
    used_file = Path('data/used_problems.json')
    
    if used_file.exists():
        with open(used_file) as f:
            used_data = json.load(f)
    else:
        used_data = {'used_ids': []}
    
    if problem_id not in used_data['used_ids']:
        used_data['used_ids'].append(problem_id)
    
    with open(used_file, 'w') as f:
        json.dump(used_data, f, indent=2)

def video_exists(problem_id):
    """Check if video was successfully generated"""
    video_file = Path('output/videos') / f'{problem_id}_FINAL.mp4'
    return video_file.exists()

def generate_video(problem):
    """Generate a single video with direct supervisor call (no DB modification)"""
    import sys
    sys.path.insert(0, 'src')
    
    try:
        from src.ai_agents import ManimCodeGenerator
        from src.supervisor_agent import SupervisorAgent
        from src.voice_generator_free import FreeVoiceGenerator
        from config import settings
        
        # Generate audio
        voice_gen = FreeVoiceGenerator(service='edge-tts', voice='female_us')
        narration = f"{problem.get('problem_statement', '')} {problem.get('solution_steps', [''])[0] if problem.get('solution_steps') else ''}"
        
        audio_file = voice_gen.generate_narration(
            text=narration[:500],  # Limit length
            output_path=Path('output/audio'),
            problem_id=problem['id']
        )
        
        # Generate and supervise script
        code_gen = ManimCodeGenerator(agent_type='claude_bedrock')
        supervisor = SupervisorAgent(
            code_generator=code_gen,
            max_attempts=3,
            min_code_score=65
        )
        
        result = supervisor.supervise_generation(
            problem=problem,
            audio_file=audio_file,
            output_dir=Path('output/scripts'),
            include_audio=False
        )
        
        if result['success']:
            log(f"   Quality: {result.get('quality_score', 0)}/100")
            return True
        else:
            log(f"   Failed after {result.get('attempts', 0)} attempts")
            return False
            
    except Exception as e:
        log(f"   Generation error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    parser = argparse.ArgumentParser(description='Daily 3 videos with fixed rotation')
    parser.add_argument('--no-upload', action='store_true', help='Skip YouTube upload')
    parser.add_argument('--rotation', nargs=3, 
                       default=['chemistry', 'geometry', 'physics'],
                       help='Category rotation (3 categories)')
    parser.add_argument('--max-retries', type=int, default=5,
                       help='Max retries per slot')
    args = parser.parse_args()
    
    start_time = datetime.now()
    log("="*60)
    log("DAILY AUTOMATION (FIXED ROTATION)")
    log(f"Slot 1: {args.rotation[0]}")
    log(f"Slot 2: {args.rotation[1]}")
    log(f"Slot 3: {args.rotation[2]}")
    log(f"Max retries per slot: {args.max_retries}")
    log("="*60)
    
    successful = []  # List of successful problems
    
    # Process each slot
    for slot_num, category in enumerate(args.rotation, 1):
        log(f"\n{'='*60}")
        log(f"SLOT {slot_num}: {category.upper()}")
        log(f"{'='*60}")
        
        failed_ids = []
        attempts = 0
        success = False
        
        # Keep trying this category until success or max retries
        while not success and attempts < args.max_retries:
            problem = pick_problem(category, exclude_ids=failed_ids)
            
            if not problem:
                log(f"\n❌ No more {category} problems available!")
                break
            
            attempts += 1
            log(f"\n📝 Attempt {attempts}/{args.max_retries}: {problem['title']}")
            log(f"   Problem ID: {problem['id']}")
            log(f"   Category: {category}")
            
            # Try to generate
            if generate_video(problem):
                log(f"   ✅ SUCCESS - Video generated!")
                successful.append(problem)
                mark_as_used(problem['id'])
                success = True
            else:
                log(f"   ❌ FAILED - Trying another {category} problem")
                failed_ids.append(problem['id'])
                mark_as_used(problem['id'])  # Mark as used even if failed
        
        if not success:
            log(f"\n⚠️  SLOT {slot_num} ({category}) failed after {attempts} attempts")
            log(f"   Continuing to next slot...")
    
    # Summary
    log("\n" + "="*60)
    log("✅ GENERATION COMPLETE")
    log(f"   Successful videos: {len(successful)}/3")
    
    if successful:
        log("\n📹 Generated videos:")
        for i, prob in enumerate(successful, 1):
            video_path = Path('output/videos') / f'{prob["id"]}_FINAL.mp4'
            size_mb = video_path.stat().st_size / (1024*1024) if video_path.exists() else 0
            log(f"   {i}. {prob['title']} ({prob['category']}) - {size_mb:.1f}MB")
    
    # Upload
    if args.no_upload:
        log("\n⏭️  Skipping upload (--no-upload)")
    elif len(successful) > 0:
        log("\n📤 Uploading to YouTube...")
        venv_python = Path('venv/Scripts/python.exe')
        python_exe = str(venv_python) if venv_python.exists() else 'python'
        
        upload_cmd = [python_exe, 'upload_all_videos.py', '--privacy', 'public']
        upload_result = subprocess.run(upload_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        
        if upload_result.returncode == 0:
            log("   ✅ Upload completed")
        else:
            log("   ⚠️  Upload had issues")
    else:
        log("\n⏭️  No videos to upload")
    
    duration = (datetime.now() - start_time).total_seconds() / 60
    log(f"\n⏱️  Total duration: {duration:.1f} minutes")
    log("="*60)

if __name__ == '__main__':
    main()
