"""
Audio Sync Generator - Creates section-synchronized narration
Generates separate audio files per section with measured durations
"""
import asyncio
import json
from pathlib import Path
from typing import Dict, List
import subprocess

try:
    import edge_tts
    from pydub import AudioSegment
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False
    print("Missing: pip install edge-tts pydub")


class AudioSyncGenerator:
    """Generate synchronized section-based audio for Manim"""
    
    VOICE = 'en-US-AriaNeural'  # Professional female voice
    
    def __init__(self):
        if not AUDIO_AVAILABLE:
            raise ImportError("Install: pip install edge_tts pydub")
    
    def generate_sectioned_audio(self, narration_sections: Dict[str, str], 
                                 output_dir: Path, problem_id: str) -> Dict[str, Dict]:
        """
        Generate separate audio files for each narration section
        
        Args:
            narration_sections: Dict with keys like 'hook', 'problem', 'solution', 'answer'
            output_dir: Directory to save audio files
            problem_id: Unique problem identifier
            
        Returns:
            Dict mapping section names to {'file': Path, 'duration': float}
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        results = {}
        
        for section_name, text in narration_sections.items():
            if not text.strip():
                continue
                
            # Generate audio for this section
            audio_file = output_dir / f"{problem_id}_{section_name}.mp3"
            
            # Generate with Edge TTS
            asyncio.run(self._generate_tts(text, audio_file))
            
            # Measure actual duration
            duration = self._get_audio_duration(audio_file)
            
            results[section_name] = {
                'file': audio_file,
                'duration': duration,
                'text': text
            }
            
            print(f"✓ {section_name}: {duration:.2f}s - {audio_file.name}")
        
        # Save timing metadata
        timing_file = output_dir / f"{problem_id}_timing.json"
        timing_data = {
            section: {'duration': info['duration'], 'file': str(info['file'])}
            for section, info in results.items()
        }
        
        with open(timing_file, 'w') as f:
            json.dump(timing_data, f, indent=2)
        
        print(f"\n✓ Saved timing metadata: {timing_file}")
        
        return results
    
    async def _generate_tts(self, text: str, output_file: Path):
        """Generate TTS audio file"""
        communicate = edge_tts.Communicate(text, self.VOICE)
        await communicate.save(str(output_file))
    
    def _get_audio_duration(self, audio_file: Path) -> float:
        """Get actual audio duration in seconds using pydub"""
        try:
            audio = AudioSegment.from_mp3(str(audio_file))
            duration = len(audio) / 1000.0  # Convert ms to seconds
            return duration
        except Exception as e:
            print(f"Warning: Could not measure duration for {audio_file}: {e}")
            # Fallback: estimate from file size (rough approximation)
            file_size = audio_file.stat().st_size
            # MP3 at 128kbps ≈ 16KB/second
            return file_size / 16000.0
    
    def merge_sections(self, section_files: Dict[str, Path], 
                       output_file: Path, gap_ms: int = 500) -> Path:
        """
        Merge section audio files into one continuous file (optional)
        
        Args:
            section_files: Dict mapping section names to audio file paths
            output_file: Output path for merged file
            gap_ms: Gap between sections in milliseconds
            
        Returns:
            Path to merged audio file
        """
        segments = []
        gap = AudioSegment.silent(duration=gap_ms)
        
        # Load and merge in order
        section_order = ['hook', 'problem', 'solution', 'answer']
        for section in section_order:
            if section in section_files:
                audio = AudioSegment.from_mp3(str(section_files[section]))
                segments.append(audio)
                segments.append(gap)
        
        # Remove last gap
        if segments:
            segments = segments[:-1]
        
        # Merge all
        merged = sum(segments) if len(segments) > 1 else segments[0]
        
        # Export
        merged.export(str(output_file), format='mp3')
        print(f"✓ Merged audio: {output_file} ({len(merged)/1000:.1f}s)")
        
        return output_file
    
    def create_manim_audio_config(self, timing_data: Dict[str, Dict], 
                                   output_file: Path) -> Path:
        """
        Create Manim-compatible timing configuration
        
        Args:
            timing_data: Section timing data from generate_sectioned_audio
            output_file: Path to save config JSON
            
        Returns:
            Path to config file
        """
        # Calculate cumulative timestamps
        section_order = ['hook', 'problem', 'solution', 'answer']
        cumulative_time = 0.0
        manim_config = {}
        
        for section in section_order:
            if section in timing_data:
                duration = timing_data[section]['duration']
                manim_config[section] = {
                    'start_time': cumulative_time,
                    'duration': duration,
                    'end_time': cumulative_time + duration,
                    'audio_file': timing_data[section]['file']
                }
                cumulative_time += duration
        
        manim_config['total_duration'] = cumulative_time
        
        with open(output_file, 'w') as f:
            json.dump(manim_config, f, indent=2)
        
        print(f"✓ Manim timing config: {output_file}")
        print(f"  Total duration: {cumulative_time:.2f}s")
        
        return output_file


# Example usage and test
def test_audio_sync():
    """Test sectioned audio generation"""
    
    # Sample narration sections
    narration = {
        'hook': "Here's a fascinating geometry puzzle. The Wheel Radius Mystery. Can you solve it?",
        
        'problem': """The top of your bike wheel is moving faster than the bottom. 
                      Look at a moving bicycle wheel. Why do the top spokes look blurrier 
                      than the bottom spokes? Let's work through this step by step.""",
        
        'solution': """Let's solve this step by step. First, the wheel's center moves forward 
                       at constant velocity. Next, points on the wheel have two motions - 
                       rotation around the center and translation with the center. 
                       Then, at the top, both motions add up. At the bottom touching the ground, 
                       the rotational motion cancels the forward motion. 
                       And that gives us our answer.""",
        
        'answer': """And here's the answer: The top moves at twice the center's velocity, 
                     while the bottom is instantaneously at rest. 
                     Isn't mathematics fascinating? Thanks for solving this with me!"""
    }
    
    # Generate sectioned audio
    generator = AudioSyncGenerator()
    output_dir = Path("output/audio_sync")
    
    print("="*60)
    print("GENERATING SECTIONED AUDIO")
    print("="*60)
    
    timing_results = generator.generate_sectioned_audio(
        narration_sections=narration,
        output_dir=output_dir,
        problem_id="test_wheel_mystery"
    )
    
    print("\n" + "="*60)
    print("SECTION TIMINGS")
    print("="*60)
    
    for section, data in timing_results.items():
        print(f"{section:12} : {data['duration']:6.2f}s - {data['file'].name}")
    
    # Create Manim timing config
    print("\n" + "="*60)
    print("CREATING MANIM CONFIG")
    print("="*60)
    
    config_file = generator.create_manim_audio_config(
        timing_data=timing_results,
        output_file=output_dir / "test_wheel_mystery_manim_timing.json"
    )
    
    # Optional: merge into single file
    print("\n" + "="*60)
    print("MERGING AUDIO (OPTIONAL)")
    print("="*60)
    
    section_files = {k: v['file'] for k, v in timing_results.items()}
    merged_file = generator.merge_sections(
        section_files=section_files,
        output_file=output_dir / "test_wheel_mystery_merged.mp3",
        gap_ms=500
    )
    
    print("\n" + "="*60)
    print("✓ COMPLETE - Check output/audio_sync/ for files")
    print("="*60)


if __name__ == "__main__":
    test_audio_sync()
