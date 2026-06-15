"""
Daily Automation with RETRY-UNTIL-SUCCESS logic

Strategy:
- Keep trying until we have exactly 3 successful videos
- If a problem fails, pick another from the SAME category
- Maximum 10 total attempts to prevent infinite loops

Usage:
    python daily_3_retry.py
    python daily_3_retry.py --no-upload
"""

import json
import subprocess
import argparse
import shutil
from pathlib import Path
from datetime import datetime
from anthropic import Anthropic

# Initialize Anthropic client for YouTube metadata generation
try:
    anthropic_client = Anthropic()
    METADATA_ENABLED = True
except Exception as e:
    print(f"[WARNING] Anthropic client not available: {e}")
    METADATA_ENABLED = False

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
    with open(problems_file, encoding='utf-8') as f:
        all_problems = json.load(f)
    
    # Load used IDs
    used_ids = set()
    if used_file.exists():
        with open(used_file, encoding='utf-8') as f:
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

def generate_youtube_metadata(problem):
    """Generate YouTube-optimized title, description, and hashtags"""
    if not METADATA_ENABLED:
        return None
    
    prompt = f"""You are a YouTube Shorts expert specializing in viral math content.

Given this math problem, generate optimized YouTube metadata:

**Problem Details:**
- ID: {problem.get('id', 'unknown')}
- Title: {problem.get('title', 'Math Problem')}
- Category: {problem.get('category', 'mathematics')}
- Statement: {problem.get('problem_statement', 'A fascinating problem!')}
- Answer: {problem.get('answer', 'Watch to find out!')}
- Difficulty: {problem.get('difficulty', 'medium')}

**Generate:**

1. **YouTube Title** (40-60 chars, hook-first, use emoji):
   - Start with the hook/surprise
   - Use numbers, questions, or bold claims
   - 1-2 relevant emoji
   - Example: "This Pizza Trick Will Blow Your Mind 🍕🤯"

2. **Description** (150-300 chars):
   - First sentence: Hook question or bold statement
   - Second sentence: What viewers will learn
   - Third sentence: Call to action
   - Keep it punchy and engaging

3. **Hashtags** (8-12 tags):
   - Mix of trending (#mathshorts #fyp #mindblown)
   - Niche/specific (#{problem.get('category')} #specific-concept)
   - Broad discovery (#mathematics #education #science)
   - Format as array of strings WITHOUT # symbol

**Return ONLY valid JSON:**
{{
  "title": "Hook-first title 40-60 chars with emoji",
  "description": "150-300 char engaging description with CTA",
  "hashtags": ["tag1", "tag2", "tag3", ...]
}}
"""
    
    try:
        message = anthropic_client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = message.content[0].text.strip()
        metadata = json.loads(response_text)
        
        if all(k in metadata for k in ['title', 'description', 'hashtags']):
            log(f"   ✅ Generated YouTube metadata")
            log(f"      Title: {metadata['title']}")
            return metadata
        else:
            log(f"   ⚠️  Invalid metadata structure")
            return None
            
    except Exception as e:
        log(f"   ⚠️  Metadata generation failed: {e}")
        return None

def update_problem_metadata(problem_id, metadata):
    """Update problem in database with YouTube metadata"""
    problems_file = Path('data/problems.json')
    
    try:
        with open(problems_file, 'r', encoding='utf-8') as f:
            problems = json.load(f)
        
        # Find and update problem
        for p in problems:
            if p.get('id') == problem_id:
                p['youtube_metadata'] = metadata
                break
        
        # Save back
        with open(problems_file, 'w', encoding='utf-8') as f:
            json.dump(problems, f, indent=2, ensure_ascii=False)
        
        log(f"   ✅ Updated problem database with metadata")
        return True
        
    except Exception as e:
        log(f"   ⚠️  Failed to update database: {e}")
        return False

def mark_as_used(problem_id):
    """Mark a problem as used"""
    used_file = Path('data/used_problems.json')
    
    if used_file.exists():
        with open(used_file, encoding='utf-8') as f:
            used_data = json.load(f)
    else:
        used_data = {'used_ids': []}
    
    if problem_id not in used_data['used_ids']:
        used_data['used_ids'].append(problem_id)
    
    with open(used_file, 'w', encoding='utf-8') as f:
        json.dump(used_data, f, indent=2)

def video_exists(problem_id):
    """Check if video was successfully generated"""
    video_file = Path('output/videos') / f'{problem_id}_FINAL.mp4'
    return video_file.exists()

def generate_video(problem):
    """Generate a single video with supervision"""
    venv_python = Path('venv/Scripts/python.exe')
    python_exe = str(venv_python) if venv_python.exists() else 'python'
    
    # Save problem to temp file that generate_supervised_parallel can read
    temp_file = Path('data/temp_single_problem.json')
    problems_file = Path('data/problems.json')
    backup_file = Path('data/problems_backup_safe.json')
    
    # Backup original (don't rely on script cleanup)
    shutil.copy(problems_file, backup_file)
    
    try:
        # Write single problem as the database
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump([problem], f, indent=2, ensure_ascii=False)
        shutil.copy(temp_file, problems_file)
        
        # Run generator
        cmd = [python_exe, 'generate_supervised_parallel.py', '--count', '1', '--workers', '1']
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=600)
        
        success = result.returncode == 0 and video_exists(problem['id'])
        return success
        
    except Exception as e:
        log(f"   Error during generation: {e}")
        return False
        
    finally:
        # ALWAYS restore original
        try:
            shutil.copy(backup_file, problems_file)
            if backup_file.exists():
                backup_file.unlink()
            if temp_file.exists():
                temp_file.unlink()
        except Exception as e:
            log(f"   Warning: Cleanup failed: {e}")

def main():
    parser = argparse.ArgumentParser(description='Daily 3 videos with retry-until-success')
    parser.add_argument('--no-upload', action='store_true', help='Skip YouTube upload')
    parser.add_argument('--categories', nargs='+', 
                       default=['geometry', 'probability', 'number_theory'],
                       help='Categories to pick from')
    args = parser.parse_args()
    
    start_time = datetime.now()
    log("="*60)
    log("DAILY AUTOMATION (RETRY-UNTIL-SUCCESS MODE)")
    log(f"Categories: {', '.join(args.categories)}")
    log("="*60)
    
    successful = {}  # category -> problem
    failed_ids = []  # All failed problem IDs
    total_attempts = 0
    max_attempts = 15  # Prevent infinite loops
    
    log("\n🎯 GOAL: Generate exactly 3 videos (one per category)")
    log(f"   Max attempts: {max_attempts}")
    
    # Keep trying until we have 3 successful videos
    while len(successful) < 3 and total_attempts < max_attempts:
        # Pick problems for missing categories
        no_problems_available = True
        
        for category in args.categories:
            if category not in successful:
                problem = pick_problem(category, exclude_ids=failed_ids)
                
                if not problem:
                    log(f"\n❌ No more {category} problems available!")
                    continue
                
                no_problems_available = False
                
                total_attempts += 1
                log(f"\n📝 Attempt {total_attempts}: {problem['title']} ({category})")
                log(f"   Problem ID: {problem['id']}")
                
                # Try to generate
                if generate_video(problem):
                    log(f"   ✅ SUCCESS - Video generated!")
                    
                    # Generate YouTube metadata
                    if METADATA_ENABLED:
                        log(f"   📝 Generating YouTube metadata...")
                        metadata = generate_youtube_metadata(problem)
                        if metadata:
                            update_problem_metadata(problem['id'], metadata)
                    
                    successful[category] = problem
                    mark_as_used(problem['id'])
                else:
                    log(f"   ❌ FAILED - Picking another {category} problem")
                    failed_ids.append(problem['id'])
                    mark_as_used(problem['id'])  # Mark as used even if failed
        
        # If no problems available in ANY category, break out
        if no_problems_available:
            log(f"\n⚠️  No more problems available in any category. Stopping.")
            break
    
    # Summary
    log("\n" + "="*60)
    log("✅ GENERATION COMPLETE")
    log(f"   Successful videos: {len(successful)}/3")
    log(f"   Total attempts: {total_attempts}")
    
    if successful:
        log("\n📹 Generated videos:")
        for cat, prob in successful.items():
            video_path = Path('output/videos') / f'{prob["id"]}_FINAL.mp4'
            size_mb = video_path.stat().st_size / (1024*1024) if video_path.exists() else 0
            log(f"   • {prob['title']} ({cat}) - {size_mb:.1f}MB")
    
    # Upload
    if args.no_upload:
        log("\n⏭️  Skipping upload (--no-upload)")
    else:
        log("\n📤 Uploading to YouTube...")
        venv_python = Path('venv/Scripts/python.exe')
        python_exe = str(venv_python) if venv_python.exists() else 'python'
        
        upload_cmd = [python_exe, 'upload_all_videos.py', '--privacy', 'public', '--auto-confirm']
        upload_result = subprocess.run(upload_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        
        if upload_result.returncode == 0:
            log("   ✅ Upload completed")
        else:
            log("   ⚠️  Upload had issues")
    
    duration = (datetime.now() - start_time).total_seconds() / 60
    log(f"\n⏱️  Total duration: {duration:.1f} minutes")
    log("="*60)

if __name__ == '__main__':
    main()
