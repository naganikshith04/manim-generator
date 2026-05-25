"""
Daily Math Video Generation - Automated Workflow
Generates 10 math videos per day
"""
import subprocess
import sys
from datetime import datetime

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Use ASCII characters for Windows compatibility
    print(f"[{timestamp}] {message}", flush=True)

def run_command(cmd, description):
    log(f"Starting: {description}")
    try:
        # Don't capture output - show live progress
        result = subprocess.run(
            cmd, 
            shell=True, 
            check=True
        )
        log(f"[OK] Success: {description}")
        return True
    except subprocess.CalledProcessError as e:
        log(f"[FAIL] Failed: {description}")
        return False

def main():
    log("="*80)
    log("DAILY MATH VIDEO GENERATION STARTED")
    log("="*80)
    
    # Step 1: Generate 10 math videos (mixed categories)
    categories = ['geometry', 'probability', 'number_theory', 'algebra', 'combinatorics']
    videos_per_category = 2
    
    total_success = 0
    
    for category in categories:
        log(f"\nGenerating {videos_per_category} {category} videos...")
        cmd = f'python generate_supervised.py --count {videos_per_category} --category {category} --no-render'
        if run_command(cmd, f"{category} videos"):
            total_success += videos_per_category
    
    # Summary
    log("\n" + "="*80)
    log(f"DAILY MATH GENERATION COMPLETE")
    log(f"Videos generated: {total_success}/10")
    log("="*80)
    
    return total_success

if __name__ == "__main__":
    success_count = main()
    sys.exit(0 if success_count >= 8 else 1)  # Allow 2 failures
