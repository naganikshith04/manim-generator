"""
Test Full Pipeline - Generate + Render Videos
Quick test with 2 videos to demonstrate full workflow
"""
import subprocess
import sys
from datetime import datetime

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}", flush=True)

def main():
    log("="*80)
    log("TESTING FULL PIPELINE (Generate + Render)")
    log("="*80)
    log("This will generate 2 video scripts and render them")
    log("Estimated time: 10-15 minutes")
    log("="*80)
    
    # Generate and render 2 geometry videos
    log("\nStep 1: Generate 2 geometry videos WITH RENDERING...")
    
    try:
        result = subprocess.run(
            "python generate_supervised.py --count 2 --category geometry",
            shell=True,
            check=True
        )
        
        log("\n" + "="*80)
        log("TEST COMPLETE!")
        log("="*80)
        log("Check output/videos/ for rendered MP4 files")
        log("="*80)
        
        return 0
        
    except subprocess.CalledProcessError as e:
        log("\n" + "="*80)
        log("TEST FAILED")
        log("="*80)
        return 1

if __name__ == "__main__":
    sys.exit(main())