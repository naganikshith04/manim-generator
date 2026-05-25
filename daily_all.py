"""
Master Daily Automation - All Subjects
Generates 30 videos per day (10 math + 10 physics + 10 chemistry)
"""
import subprocess
import sys
from datetime import datetime
import json
import os

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}", flush=True)

def run_script(script_name, subject):
    log(f"\n{'='*80}")
    log(f"Running {subject} generation...")
    log(f"{'='*80}")
    
    try:
        # Don't capture output - let it show live
        result = subprocess.run(
            [sys.executable, script_name],
            check=True
        )
        log(f"[OK] {subject} generation completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        log(f"[FAIL] {subject} generation failed")
        return False

def main():
    log("="*80)
    log("DAILY MULTI-DOMAIN VIDEO GENERATION STARTED")
    log("="*80)
    log(f"Target: 30 videos (10 math + 10 physics + 10 chemistry)")
    
    results = {}
    
    # Run each domain
    results['math'] = run_script('daily_math.py', 'Math')
    results['physics'] = run_script('daily_physics.py', 'Physics')
    
    # Chemistry (if you have chemistry problems)
    # results['chemistry'] = run_script('daily_chemistry.py', 'Chemistry')
    
    # Summary
    log("\n" + "="*80)
    log("DAILY GENERATION SUMMARY")
    log("="*80)
    
    total_success = sum(results.values())
    total_domains = len(results)
    
    for domain, success in results.items():
        status = "[OK]" if success else "[FAIL]"
        log(f"{status} {domain.capitalize()}: {'Success' if success else 'Failed'}")
    
    log(f"\nDomains completed: {total_success}/{total_domains}")
    log(f"Expected videos: {total_success * 10}")
    log("="*80)
    
    # Save results
    os.makedirs('logs', exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = f"logs/daily_run_{timestamp}.json"
    
    with open(results_file, 'w') as f:
        json.dump({
            'timestamp': timestamp,
            'results': results,
            'success_count': total_success,
            'total_domains': total_domains
        }, f, indent=2)
    
    log(f"\nResults saved to: {results_file}")
    
    return total_success >= (total_domains * 0.8)  # 80% success threshold

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
