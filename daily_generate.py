#!/usr/bin/env python3
"""
Daily automated video generation
Generates N videos from problem database with smart selection
"""
import json
import random
import subprocess
from datetime import datetime
from pathlib import Path


def daily_batch_generation(videos_per_day=5, quality='ql'):
    """
    Generate daily batch of videos
    
    Strategy:
    - Mix of categories (variety)
    - Prioritize new/ungenerated problems
    - Track what's been generated
    
    Args:
        videos_per_day: Number of videos to generate
        quality: Quality level (ql/qm/qh)
    
    Returns:
        List of generated video info
    """
    
    # Load problems
    with open('data/problems.json') as f:
        problems = json.load(f)
    
    # Load generation history
    history_file = Path('data/generation_history.json')
    if history_file.exists():
        with open(history_file) as f:
            history = json.load(f)
    else:
        history = {'generated': [], 'last_run': None, 'runs': []}
    
    # Filter ungenerated problems
    generated_ids = set(history['generated'])
    available = [p for p in problems if p['id'] not in generated_ids]
    
    if not available:
        print("⚠️  All problems generated! Resetting history...")
        available = problems
        history['generated'] = []
    
    # Select diverse batch
    categories = {}
    for p in available:
        cat = p.get('category', 'other')
        categories.setdefault(cat, []).append(p)
    
    # Pick 1-2 from each category up to target count
    batch = []
    for cat, probs in categories.items():
        selection = random.sample(probs, min(2, len(probs)))
        batch.extend(selection)
        if len(batch) >= videos_per_day:
            break
    
    batch = batch[:videos_per_day]
    
    # Generate videos
    print(f"{'='*70}")
    print(f"🎬 DAILY VIDEO GENERATION")
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Target: {videos_per_day} videos")
    print(f"{'='*70}\n")
    
    generated_files = []
    
    for i, problem in enumerate(batch, 1):
        pid = problem['id']
        print(f"[{i}/{len(batch)}] {pid} - {problem['title']}")
        print(f"  Category: {problem['category']}")
        
        # Generate using category script
        result = subprocess.run(
            f"python generate_by_category.py --category {problem['category']} --count 1 --quality {quality}",
            shell=True,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Find generated file
            pid_clean = pid.replace('-', '_')
            video_path = Path(f"media/videos/generated_{pid}/1920p15/Video_{pid_clean}.mp4")
            
            if video_path.exists():
                generated_files.append({
                    'id': pid,
                    'path': str(video_path),
                    'title': problem['title'],
                    'category': problem['category'],
                    'hook': problem.get('hook', ''),
                    'tags': problem.get('tags', [])
                })
                print(f"  ✅ SUCCESS - {video_path.stat().st_size / 1024 / 1024:.1f} MB\n")
            else:
                print(f"  ⚠️  Video not found at {video_path}\n")
        else:
            print(f"  ❌ FAILED")
            print(f"  Error: {result.stderr[-200:]}\n")
    
    # Update history
    history['generated'].extend([p['id'] for p in batch])
    history['last_run'] = datetime.now().isoformat()
    history['runs'].append({
        'date': datetime.now().isoformat(),
        'count': len(generated_files),
        'attempted': len(batch),
        'videos': generated_files
    })
    
    with open(history_file, 'w') as f:
        json.dump(history, f, indent=2)
    
    # Create daily summary
    output_dir = Path('output')
    output_dir.mkdir(exist_ok=True)
    
    summary_file = output_dir / f"daily_summary_{datetime.now().strftime('%Y%m%d')}.json"
    with open(summary_file, 'w') as f:
        json.dump({
            'date': datetime.now().isoformat(),
            'videos': generated_files,
            'total': len(generated_files),
            'attempted': len(batch),
            'quality': quality
        }, f, indent=2)
    
    print(f"\n{'='*70}")
    print(f"✅ Generated {len(generated_files)}/{len(batch)} videos successfully")
    print(f"📄 Summary saved: {summary_file}")
    print(f"📊 Total problems in database: {len(problems)}")
    print(f"📊 Total generated so far: {len(history['generated'])}")
    print(f"📊 Remaining: {len(problems) - len(history['generated'])}")
    print(f"{'='*70}")
    
    return generated_files


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Daily automated video generation"
    )
    parser.add_argument('--count', type=int, default=5,
                       help='Videos per day (default: 5)')
    parser.add_argument('--quality', choices=['ql', 'qm', 'qh'], default='ql',
                       help='Render quality (default: ql)')
    
    args = parser.parse_args()
    
    daily_batch_generation(args.count, args.quality)
