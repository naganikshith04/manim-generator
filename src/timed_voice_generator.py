"""
Timed Voice Generator

Generates audio segments with target durations and concatenates them.
Uses speed adjustment to hit exact timing.
"""
import subprocess
from pathlib import Path
from typing import List, Dict
import logging
import json

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

import asyncio

logger = logging.getLogger(__name__)


class TimedVoiceGenerator:
    """Generate voice segments with precise timing"""
    
    VOICES = {
        'female_us': 'en-US-AriaNeural',
        'male_us': 'en-US-GuyNeural',
    }
    
    def __init__(self, voice='female_us'):
        """
        Args:
            voice: Voice identifier
        """
        if not EDGE_TTS_AVAILABLE:
            raise ImportError("Edge TTS required: pip install edge-tts")
        
        self.voice = self.VOICES.get(voice, self.VOICES['female_us'])
    
    def generate_timed_segments(self, 
                                segments: List[Dict], 
                                output_dir: Path,
                                problem_id: str) -> Dict:
        """
        Generate audio for each segment with target timing
        
        Args:
            segments: List of dicts with 'text', 'duration', 'start', 'end'
            output_dir: Where to save audio files
            problem_id: Problem identifier
        
        Returns:
            {
                'segments': [{'file': Path, 'duration': float, ...}],
                'final_audio': Path,
                'total_duration': float
            }
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"🎤 Generating {len(segments)} timed audio segments...")
        
        # Generate each segment
        segment_files = []
        
        for i, segment in enumerate(segments):
            section_name = segment.get('section', f'segment_{i}')
            text = segment['text']
            target_duration = segment['duration']
            
            logger.info(f"  [{i+1}/{len(segments)}] {section_name}: {target_duration:.1f}s")
            
            # Generate audio for this segment
            segment_file = output_dir / f"{problem_id}_{section_name.lower()}.mp3"
            
            actual_duration = self._generate_segment(
                text=text,
                target_duration=target_duration,
                output_file=segment_file
            )
            
            segment_files.append({
                'file': segment_file,
                'section': section_name,
                'target_duration': target_duration,
                'actual_duration': actual_duration,
                'text': text
            })
            
            logger.info(f"    ✓ Generated: {actual_duration:.1f}s (target: {target_duration:.1f}s)")
        
        # Concatenate segments
        logger.info(f"\n🔗 Concatenating {len(segment_files)} segments...")
        final_audio = output_dir / f"{problem_id}_narration.mp3"
        
        self._concatenate_segments(segment_files, final_audio)
        
        # Verify total duration
        total_duration = self._get_duration(final_audio)
        expected_duration = sum(s['target_duration'] for s in segments)
        
        logger.info(f"✓ Final audio: {total_duration:.1f}s (expected: {expected_duration:.1f}s)")
        
        return {
            'segments': segment_files,
            'final_audio': final_audio,
            'total_duration': total_duration,
            'timing_accuracy': abs(total_duration - expected_duration)
        }
    
    def _generate_segment(self, text: str, target_duration: float, output_file: Path) -> float:
        """
        Generate audio for one segment with target duration
        
        Returns:
            Actual duration in seconds
        """
        # Generate base audio with Edge TTS
        temp_file = output_file.with_suffix('.temp.mp3')
        
        asyncio.run(self._async_generate(text, temp_file))
        
        # Measure duration
        base_duration = self._get_duration(temp_file)
        
        # Calculate speed adjustment needed
        speed_ratio = base_duration / target_duration
        
        # If within 5% tolerance, use as-is
        if 0.95 <= speed_ratio <= 1.05:
            temp_file.rename(output_file)
            return base_duration
        
        # Otherwise, adjust speed with ffmpeg
        logger.info(f"    Adjusting speed: {speed_ratio:.2f}x")
        
        # Speed formula: atempo filter (0.5-2.0 range)
        if 0.5 <= speed_ratio <= 2.0:
            # Single atempo filter
            self._adjust_speed_ffmpeg(temp_file, output_file, speed_ratio)
        else:
            # Chain multiple atempo filters for extreme speeds
            self._adjust_speed_complex(temp_file, output_file, speed_ratio)
        
        # Clean up temp file
        temp_file.unlink()
        
        # Return actual duration
        return self._get_duration(output_file)
    
    async def _async_generate(self, text: str, output_file: Path):
        """Async generate with Edge TTS"""
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(str(output_file))
    
    def _adjust_speed_ffmpeg(self, input_file: Path, output_file: Path, speed: float):
        """Adjust audio speed using ffmpeg atempo filter"""
        cmd = [
            'ffmpeg',
            '-i', str(input_file),
            '-filter:a', f'atempo={speed:.3f}',
            '-vn',  # No video
            str(output_file),
            '-y'  # Overwrite
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            logger.error(f"ffmpeg speed adjustment failed: {e.stderr.decode()}")
            # Fallback: just copy the file
            import shutil
            shutil.copy(input_file, output_file)
    
    def _adjust_speed_complex(self, input_file: Path, output_file: Path, speed: float):
        """Adjust speed with chained atempo filters for extreme ratios"""
        # atempo must be in 0.5-2.0 range, so chain multiple
        filters = []
        remaining = speed
        
        while remaining > 2.0:
            filters.append('atempo=2.0')
            remaining /= 2.0
        
        while remaining < 0.5:
            filters.append('atempo=0.5')
            remaining /= 0.5
        
        if remaining != 1.0:
            filters.append(f'atempo={remaining:.3f}')
        
        filter_str = ','.join(filters)
        
        cmd = [
            'ffmpeg',
            '-i', str(input_file),
            '-filter:a', filter_str,
            '-vn',
            str(output_file),
            '-y'
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
    
    def _concatenate_segments(self, segment_files: List[Dict], output_file: Path):
        """Concatenate audio segments into one file"""
        # Create concat file list
        concat_file = output_file.parent / 'concat_list.txt'
        
        with open(concat_file, 'w') as f:
            for seg in segment_files:
                # FFmpeg concat format: file 'path'
                f.write(f"file '{seg['file'].name}'\n")
        
        # Concatenate with ffmpeg
        cmd = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', str(concat_file),
            '-c', 'copy',  # Copy codec (no re-encoding)
            str(output_file),
            '-y'
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            logger.error(f"Concatenation failed: {e.stderr.decode()}")
            raise
        finally:
            # Clean up concat list
            concat_file.unlink()
    
    def _get_duration(self, audio_file: Path) -> float:
        """Get audio duration in seconds using ffprobe"""
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            str(audio_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    
    def estimate_natural_duration(self, text: str) -> float:
        """
        Estimate natural speaking duration for text
        Used to check if target duration is realistic
        
        Returns:
            Estimated duration in seconds (~150 words/min)
        """
        word_count = len(text.split())
        # Average speaking: 150 words/minute = 2.5 words/second
        estimated = word_count / 2.5
        return estimated


# Example usage
if __name__ == "__main__":
    import sys
    from pathlib import Path
    
    # Test segments
    test_segments = [
        {
            'section': 'HOOK',
            'text': "Here's a fascinating geometry puzzle. Can you solve it before the timer runs out?",
            'duration': 7.5,
            'start': 0.0,
            'end': 7.5
        },
        {
            'section': 'PROBLEM',
            'text': "We need to find the area of a complex shape. Look carefully at the dimensions and think about how you might break it down into simpler pieces.",
            'duration': 13.8,
            'start': 7.5,
            'end': 21.3
        },
        {
            'section': 'SOLUTION',
            'text': "Let's solve this step by step. First, we identify the individual shapes that make up the complex figure. Then we calculate the area of each shape separately using the formulas we know. Finally, we add all the individual areas together to get the total area of the complex shape.",
            'duration': 30.2,
            'start': 21.3,
            'end': 51.5
        },
        {
            'section': 'ANSWER',
            'text': "The answer is 42 square units! Isn't math beautiful when everything comes together perfectly?",
            'duration': 8.5,
            'start': 51.5,
            'end': 60.0
        }
    ]
    
    # Test
    print("="*60)
    print("TESTING TIMED VOICE GENERATION")
    print("="*60)
    
    output_dir = Path("output/test_timed_audio")
    
    generator = TimedVoiceGenerator(voice='female_us')
    
    # Check estimated durations
    print("\nEstimating natural durations:")
    for seg in test_segments:
        natural = generator.estimate_natural_duration(seg['text'])
        target = seg['duration']
        ratio = natural / target
        
        print(f"  {seg['section']}: target={target:.1f}s, natural={natural:.1f}s, ratio={ratio:.2f}")
        
        if ratio < 0.7:
            print(f"    ⚠ Warning: Text too short for target duration")
        elif ratio > 1.4:
            print(f"    ⚠ Warning: Text too long for target duration")
    
    # Generate timed audio
    print("\nGenerating timed segments...")
    result = generator.generate_timed_segments(
        segments=test_segments,
        output_dir=output_dir,
        problem_id='test_001'
    )
    
    print(f"\n✓ Generated!")
    print(f"  Final audio: {result['final_audio']}")
    print(f"  Total duration: {result['total_duration']:.1f}s")
    print(f"  Timing accuracy: ±{result['timing_accuracy']:.2f}s")
    
    print("\nSegment accuracy:")
    for seg in result['segments']:
        diff = seg['actual_duration'] - seg['target_duration']
        status = '✓' if abs(diff) < 0.5 else '⚠'
        print(f"  {status} {seg['section']}: {seg['actual_duration']:.1f}s (target: {seg['target_duration']:.1f}s, Δ{diff:+.1f}s)")
