"""
Daily Automation - Generate Videos & Upload to YouTube
Runs at 9 AM daily via Windows Task Scheduler

This script:
1. Generates video scripts (math + physics)
2. Optionally renders videos with Manim
3. Uploads to YouTube
4. Logs everything
"""
import subprocess
import sys
import os
from datetime import datetime
import json
from pathlib import Path

def log(message, level="INFO"):
    """Log message with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] [{level}] {message}", flush=True)

def run_command(command, description):
    """Run a command and log output"""
    log(f"Starting: {description}")
    log(f"Command: {command}")
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        
        if result.stdout:
            log(f"Output:\n{result.stdout}")
        
        log(f"✓ {description} completed successfully", "SUCCESS")
        return True, result.stdout
        
    except subprocess.CalledProcessError as e:
        log(f"✗ {description} failed", "ERROR")
        log(f"Error output:\n{e.stderr}", "ERROR")
        return False, e.stderr

def main():
    """Main automation workflow"""
    start_time = datetime.now()
    log("="*80)
    log("DAILY VIDEO GENERATION & UPLOAD AUTOMATION")
    log("="*80)
    log(f"Started at: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    log(f"Working directory: {os.getcwd()}")
    
    results = {
        'start_time': start_time.isoformat(),
        'steps': {}
    }
    
    # Step 1: Generate video scripts
    log("\n" + "="*80)
    log("STEP 1: Generate Video Scripts")
    log("="*80)
    
    success, output = run_command(
        f"{sys.executable} daily_all.py",
        "Video script generation"
    )
    results['steps']['generation'] = {
        'success': success,
        'output': output
    }
    
    if not success:
        log("Generation failed - aborting upload", "ERROR")
        save_results(results)
        return 1
    
    # Step 2: Check if there are videos to upload
    log("\n" + "="*80)
    log("STEP 2: Check for Videos")
    log("="*80)
    
    videos_dir = Path("output/videos")
    if videos_dir.exists():
        video_files = list(videos_dir.glob("**/*.mp4"))
        log(f"Found {len(video_files)} video files")
        
        if len(video_files) == 0:
            log("No videos found - check if rendering is enabled", "WARNING")
            log("If you want to upload, remove --no-render from daily_*.py scripts")
            results['steps']['upload'] = {
                'success': True,
                'skipped': True,
                'reason': 'No videos to upload'
            }
            save_results(results)
            return 0
    else:
        log("No videos directory found", "WARNING")
        results['steps']['upload'] = {
            'success': True,
            'skipped': True,
            'reason': 'No videos directory'
        }
        save_results(results)
        return 0
    
    # Step 3: Upload to YouTube
    log("\n" + "="*80)
    log("STEP 3: Upload to YouTube")
    log("="*80)
    
    success, output = run_command(
        f"{sys.executable} upload_all_videos.py --privacy unlisted",
        "YouTube upload"
    )
    results['steps']['upload'] = {
        'success': success,
        'output': output
    }
    
    # Summary
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    log("\n" + "="*80)
    log("AUTOMATION SUMMARY")
    log("="*80)
    log(f"Start time: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    log(f"End time: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    log(f"Duration: {duration/60:.1f} minutes")
    log(f"Generation: {'✓ Success' if results['steps']['generation']['success'] else '✗ Failed'}")
    
    if 'upload' in results['steps']:
        if results['steps']['upload'].get('skipped'):
            log(f"Upload: ⊘ Skipped - {results['steps']['upload']['reason']}")
        else:
            log(f"Upload: {'✓ Success' if results['steps']['upload']['success'] else '✗ Failed'}")
    
    log("="*80)
    
    results['end_time'] = end_time.isoformat()
    results['duration_seconds'] = duration
    save_results(results)
    
    # Return 0 if all steps succeeded, 1 otherwise
    all_success = all(
        step.get('success', False) or step.get('skipped', False)
        for step in results['steps'].values()
    )
    
    return 0 if all_success else 1

def save_results(results):
    """Save results to log file"""
    os.makedirs('logs', exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"logs/automation_run_{timestamp}.json"
    
    try:
        with open(log_file, 'w') as f:
            json.dump(results, f, indent=2)
        log(f"Results saved to: {log_file}")
    except Exception as e:
        log(f"Failed to save results: {e}", "ERROR")

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        log(f"Fatal error: {e}", "ERROR")
        import traceback
        log(traceback.format_exc(), "ERROR")
        sys.exit(1)