"""
Audio Sync Integration - Complete Audio-Manim Synchronization Pipeline

This script demonstrates the complete flow:
1. Generate section-based narration
2. Create separate audio files per section  
3. Measure actual audio durations
4. Output timing data for Manim scripts

Usage:
    python audio_sync_integration.py --problem-id geometry_018
"""
import json
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from narration_generator_v2 import NarrationGeneratorV2
from audio_sync_generator import AudioSyncGenerator


def generate_synced_audio_for_problem(problem: dict, problem_id: str, 
                                       output_base_dir: Path = None) -> dict:
    """
    Complete pipeline: narration → sectioned audio → timing data
    
    Args:
        problem: Problem dictionary
        problem_id: Unique identifier
        output_base_dir: Base directory for outputs
        
    Returns:
        Dict with audio files, timing data, and Manim config path
    """
    if output_base_dir is None:
        output_base_dir = Path("output/audio_sync")
    
    output_base_dir.mkdir(parents=True, exist_ok=True)
    
    print("="*70)
    print(f"AUDIO SYNC PIPELINE: {problem_id}")
    print("="*70)
    
    # Step 1: Generate section-based narration
    print("\n[1/3] Generating section-based narration...")
    narration_gen = NarrationGeneratorV2()
    narration_sections = narration_gen.generate_sections(problem)
    
    for section, text in narration_sections.items():
        word_count = len(text.split())
        print(f"  ✓ {section:12} : {word_count:3d} words")
    
    # Step 2: Generate sectioned audio files
    print("\n[2/3] Generating audio files per section...")
    audio_gen = AudioSyncGenerator()
    timing_results = audio_gen.generate_sectioned_audio(
        narration_sections=narration_sections,
        output_dir=output_base_dir,
        problem_id=problem_id
    )
    
    # Step 3: Create Manim timing configuration
    print("\n[3/3] Creating Manim timing configuration...")
    manim_config_path = audio_gen.create_manim_audio_config(
        timing_data=timing_results,
        output_file=output_base_dir / f"{problem_id}_manim_timing.json"
    )
    
    # Summary
    print("\n" + "="*70)
    print("TIMING SUMMARY")
    print("="*70)
    
    total_duration = sum(data['duration'] for data in timing_results.values())
    
    for section in ['hook', 'problem', 'solution', 'answer']:
        if section in timing_results:
            data = timing_results[section]
            print(f"  {section:12} : {data['duration']:6.2f}s")
    
    print(f"  {'TOTAL':12} : {total_duration:6.2f}s")
    
    # Output files summary
    print("\n" + "="*70)
    print("OUTPUT FILES")
    print("="*70)
    
    for section, data in timing_results.items():
        print(f"  {data['file'].name}")
    
    print(f"  {manim_config_path.name}")
    
    print("\n" + "="*70)
    print("✓ COMPLETE - Use timing data to sync Manim animations")
    print("="*70)
    
    return {
        'narration_sections': narration_sections,
        'timing_results': timing_results,
        'manim_config_path': manim_config_path,
        'total_duration': total_duration
    }


def show_manim_integration_example(timing_results: dict):
    """
    Show example Manim code using the timing data
    """
    print("\n" + "="*70)
    print("MANIM INTEGRATION EXAMPLE")
    print("="*70)
    
    print("""
# In your Manim script, load the timing configuration:

import json
from pathlib import Path

class MathShort_synced(Scene):
    def construct(self):
        # Load timing data
        with open('output/audio_sync/geometry_018_manim_timing.json') as f:
            timing = json.load(f)
        
        # SECTION 1: HOOK
        hook_duration = timing['hook']['duration']
        hook_text = Text("The Hook Title", font_size=48)
        
        self.play(Write(hook_text), run_time=2)
        self.wait(hook_duration - 2)  # Wait for remaining audio
        self.play(FadeOut(hook_text))
        
        # SECTION 2: PROBLEM
        problem_duration = timing['problem']['duration']
        problem_text = Text("Problem Statement", font_size=40)
        
        self.play(FadeIn(problem_text), run_time=1.5)
        self.wait(problem_duration - 1.5)  # Sync with audio
        self.play(FadeOut(problem_text))
        
        # ... and so on for solution and answer sections
        
        # Alternative: Use add_sound() for precise audio sync
        self.add_sound(str(timing['hook']['audio_file']), 
                      time_offset=timing['hook']['start_time'])
        self.add_sound(str(timing['problem']['audio_file']), 
                      time_offset=timing['problem']['start_time'])
""")
    
    print("="*70)


def main():
    """Run complete example"""
    
    # Example problem
    problem = {
        'title': 'The Wheel Radius Mystery',
        'category': 'physics',
        'problem_statement': """The top of your bike wheel is moving faster than the bottom. 
                               Look at a moving bicycle wheel. Why do the top spokes look blurrier 
                               than the bottom spokes?""",
        'solution_steps': [
            "The wheel's center moves forward at constant velocity v",
            "Points on the wheel have two motions: rotation around center and translation with center",
            "At the top, both motions add up: velocity = v + v = 2v",
            "At the bottom touching ground, rotational motion exactly cancels forward motion: v - v = 0",
            "This explains why the top appears blurry (fast) while bottom is sharp (stationary)"
        ],
        'answer': 'The top moves at 2v while the bottom is instantaneously at rest (0v)'
    }
    
    # Run pipeline
    results = generate_synced_audio_for_problem(
        problem=problem,
        problem_id="geometry_018",
        output_base_dir=Path("output/audio_sync")
    )
    
    # Show Manim integration example
    show_manim_integration_example(results['timing_results'])
    
    # Save complete metadata
    metadata_file = Path("output/audio_sync/geometry_018_complete_metadata.json")
    metadata = {
        'problem': problem,
        'narration_sections': results['narration_sections'],
        'timing': {
            section: {
                'duration': data['duration'],
                'file': str(data['file']),
                'text': data['text']
            }
            for section, data in results['timing_results'].items()
        },
        'total_duration': results['total_duration']
    }
    
    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n✓ Complete metadata saved: {metadata_file}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Audio Sync Integration Pipeline")
    parser.add_argument('--problem-id', default='geometry_018', 
                       help='Problem identifier')
    parser.add_argument('--test', action='store_true',
                       help='Run test example')
    
    args = parser.parse_args()
    
    if args.test or True:  # Always run test for now
        main()
    else:
        print("Specify --test to run example, or provide --problem-id with problem data")
