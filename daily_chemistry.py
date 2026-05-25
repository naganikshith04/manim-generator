"""
Daily chemistry Video Generation - Automated Workflow
Generates 10 chemistry videos per day
"""
import subprocess
import sys
from datetime import datetime

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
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
    log("DAILY chemistry VIDEO GENERATION STARTED")
    log("="*80)
    
    # Generate 10 chemistry videos
    log(f"\nGenerating 10 chemistry videos...")
    cmd = 'python generate_supervised.py --count 10 --category chemistry'
    success = run_command(cmd, "chemistry videos")
    
    # Summary
    log("\n" + "="*80)
    log(f"DAILY chemistry GENERATION COMPLETE")
    log(f"Success: {'Yes' if success else 'No'}")
    log("="*80)
    
    return 10 if success else 0

if __name__ == "__main__":
    success_count = main()
    sys.exit(0 if success_count >= 8 else 1)
