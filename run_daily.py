"""
Daily batch runner for Manim Shorts Generator
Use this script with Windows Task Scheduler or cron
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from src.orchestrator import Orchestrator
from config import settings


def main():
    """Run daily batch generation"""
    print(f"\n{'='*80}")
    print("MANIM SHORTS GENERATOR - Daily Batch")
    print(f"Time: {settings.SCHEDULE_TIME}")
    print(f"Target: {settings.DAILY_VIDEO_COUNT} videos")
    print(f"{'='*80}\n")
    
    # Initialize and run orchestrator
    orchestrator = Orchestrator(dry_run=False)
    results = orchestrator.generate_daily_batch()
    
    # Return success/failure
    return 0 if results['videos_uploaded'] > 0 else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
