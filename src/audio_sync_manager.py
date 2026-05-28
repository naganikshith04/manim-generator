"""
Audio-Video Synchronization Manager
Uses Whisper to extract timestamps and sync Manim animations
"""
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class AudioSyncManager:
    """Manage audio-video synchronization using Whisper timestamps"""
    
    def __init__(self):
        self.whisper_model = "base"  # base, small, medium, large
    
    def extract_timestamps(self, audio_file: Path) -> Dict:
        """
        Extract word-level timestamps from audio using Whisper
        
        Returns:
            {
                "segments": [
                    {"start": 0.0, "end": 2.5, "text": "Here's a problem"},
                    {"start": 2.5, "end": 5.3, "text": "about geometry"}
                ],
                "duration": 60.0
            }
        """
        logger.info(f"Extracting timestamps from {audio_file.name}...")
        
        try:
            # Run Whisper CLI with word-level timestamps
            cmd = [
                "whisper",
                str(audio_file),
                "--model", self.whisper_model,
                "--output_format", "json",
                "--word_timestamps", "True",
                "--output_dir", str(audio_file.parent)
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            # Load the generated JSON
            json_file = audio_file.with_suffix('.json')
            with open(json_file, 'r', encoding='utf-8') as f:
                whisper_data = json.load(f)
            
            # Extract segments with timestamps
            segments = []
            for segment in whisper_data.get('segments', []):
                segments.append({
                    'start': segment['start'],
                    'end': segment['end'],
                    'text': segment['text'].strip()
                })
            
            duration = segments[-1]['end'] if segments else 0
            
            logger.info(f"✓ Extracted {len(segments)} segments, duration: {duration:.1f}s")
            
            return {
                'segments': segments,
                'duration': duration,
                'words': self._extract_words(whisper_data)
            }
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Whisper extraction failed: {e.stderr}")
            return self._fallback_timestamps(audio_file)
        except FileNotFoundError:
            logger.warning("Whisper not installed. Install: pip install openai-whisper")
            return self._fallback_timestamps(audio_file)
    
    def _extract_words(self, whisper_data: Dict) -> List[Dict]:
        """Extract word-level timestamps from Whisper output"""
        words = []
        
        for segment in whisper_data.get('segments', []):
            if 'words' in segment:
                for word_data in segment['words']:
                    words.append({
                        'word': word_data.get('word', '').strip(),
                        'start': word_data.get('start', 0),
                        'end': word_data.get('end', 0)
                    })
        
        return words
    
    def _fallback_timestamps(self, audio_file: Path) -> Dict:
        """Fallback: get audio duration without timestamps"""
        try:
            # Use ffprobe to get audio duration
            cmd = [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(audio_file)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            duration = float(result.stdout.strip())
            
            logger.warning(f"Using fallback: audio duration {duration:.1f}s without timestamps")
            
            # Create simple segments by splitting duration into 4 parts
            return {
                'segments': [
                    {'start': 0, 'end': duration * 0.15, 'text': 'hook'},
                    {'start': duration * 0.15, 'end': duration * 0.40, 'text': 'problem'},
                    {'start': duration * 0.40, 'end': duration * 0.80, 'text': 'solution'},
                    {'start': duration * 0.80, 'end': duration, 'text': 'answer'}
                ],
                'duration': duration,
                'words': []
            }
        except Exception as e:
            logger.error(f"Fallback timestamp extraction failed: {e}")
            return {'segments': [], 'duration': 60.0, 'words': []}
    
    def create_sync_map(self, narration_sections: Dict, timestamps: Dict) -> Dict:
        """
        Map narration sections to actual audio timestamps
        
        Args:
            narration_sections: {
                'hook': "Here's a problem...",
                'problem': "We need to find...",
                'solution': "First step is...",
                'answer': "The answer is..."
            }
            timestamps: Output from extract_timestamps()
        
        Returns:
            {
                'hook': {'start': 0.0, 'end': 7.8, 'duration': 7.8},
                'problem': {'start': 7.8, 'end': 21.3, 'duration': 13.5},
                ...
            }
        """
        sections = ['hook', 'problem', 'solution', 'answer']
        sync_map = {}
        
        # Split segments into 4 sections based on text matching
        current_section = 0
        section_segments = {section: [] for section in sections}
        
        for segment in timestamps['segments']:
            if current_section < len(sections):
                section_segments[sections[current_section]].append(segment)
                
                # Move to next section if we've covered expected text
                section_text_lower = narration_sections.get(sections[current_section], '').lower()
                segment_text_lower = segment['text'].lower()
                
                # Heuristic: if segment contains key section words, it's part of that section
                if current_section < len(sections) - 1:
                    # Check if we should move to next section
                    next_section = sections[current_section + 1]
                    next_text_lower = narration_sections.get(next_section, '').lower()
                    
                    # Look for transition indicators
                    if any(word in segment_text_lower for word in ['now', 'next', 'let\'s solve', 'answer is']):
                        current_section += 1
        
        # Create timing map for each section
        for section in sections:
            segments = section_segments[section]
            if segments:
                sync_map[section] = {
                    'start': segments[0]['start'],
                    'end': segments[-1]['end'],
                    'duration': segments[-1]['end'] - segments[0]['start']
                }
            else:
                # Fallback: equal distribution
                total_duration = timestamps['duration']
                section_idx = sections.index(section)
                start = total_duration * (section_idx / 4)
                end = total_duration * ((section_idx + 1) / 4)
                sync_map[section] = {
                    'start': start,
                    'end': end,
                    'duration': end - start
                }
        
        logger.info("✓ Created sync map:")
        for section, timing in sync_map.items():
            logger.info(f"  {section}: {timing['duration']:.1f}s ({timing['start']:.1f} - {timing['end']:.1f})")
        
        return sync_map
    
    def generate_timing_instructions(self, sync_map: Dict) -> str:
        """
        Generate instructions for Claude to create synced Manim script
        
        Returns:
            Markdown instructions for Claude with exact timings
        """
        instructions = f"""
# Audio Synchronization Timing

The narration audio has been pre-generated. Adjust your Manim animation timing to EXACTLY match these durations:

## Section Timings (from audio analysis):

1. **HOOK** ({sync_map['hook']['start']:.1f}s - {sync_map['hook']['end']:.1f}s)
   - Duration: {sync_map['hook']['duration']:.1f} seconds
   - Use wait() calls to fill exactly {sync_map['hook']['duration']:.1f}s

2. **PROBLEM** ({sync_map['problem']['start']:.1f}s - {sync_map['problem']['end']:.1f}s)
   - Duration: {sync_map['problem']['duration']:.1f} seconds
   - Use wait() calls to fill exactly {sync_map['problem']['duration']:.1f}s

3. **SOLUTION** ({sync_map['solution']['start']:.1f}s - {sync_map['solution']['end']:.1f}s)
   - Duration: {sync_map['solution']['duration']:.1f} seconds
   - Use wait() calls to fill exactly {sync_map['solution']['duration']:.1f}s

4. **ANSWER** ({sync_map['answer']['start']:.1f}s - {sync_map['answer']['end']:.1f}s)
   - Duration: {sync_map['answer']['duration']:.1f} seconds
   - Use wait() calls to fill exactly {sync_map['answer']['duration']:.1f}s

## CRITICAL RULES:

1. **Total video duration must be: {sync_map['answer']['end']:.1f} seconds**
2. Each section must match the durations above EXACTLY
3. Use `self.wait(X)` to control timing precisely
4. Account for animation run_time in your total section time
5. Example: If section is 10s and you have 3s of animations, add wait(7) at the end

## Timing Formula:
```
section_duration = sum(animation.run_time) + sum(wait())
```

Make sure: section_duration == target_duration (from above)
"""
        
        return instructions
    
    def verify_sync(self, video_file: Path, audio_file: Path) -> Dict:
        """
        Verify that video and audio durations match
        
        Returns:
            {
                'video_duration': 60.5,
                'audio_duration': 60.2,
                'difference': 0.3,
                'in_sync': True
            }
        """
        try:
            # Get video duration
            video_duration = self._get_duration(video_file)
            audio_duration = self._get_duration(audio_file)
            
            difference = abs(video_duration - audio_duration)
            in_sync = difference < 1.0  # Within 1 second tolerance
            
            result = {
                'video_duration': video_duration,
                'audio_duration': audio_duration,
                'difference': difference,
                'in_sync': in_sync
            }
            
            if in_sync:
                logger.info(f"✓ Audio and video in sync (Δ {difference:.2f}s)")
            else:
                logger.warning(f"⚠ Audio and video out of sync (Δ {difference:.2f}s)")
            
            return result
            
        except Exception as e:
            logger.error(f"Sync verification failed: {e}")
            return {'error': str(e)}
    
    def _get_duration(self, media_file: Path) -> float:
        """Get duration of audio/video file using ffprobe"""
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(media_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())


# Example usage
if __name__ == "__main__":
    import sys
    from pathlib import Path
    
    # Test with an existing audio file
    test_audio = Path("output/audio/geometry_015_narration.mp3")
    
    if test_audio.exists():
        manager = AudioSyncManager()
        
        print("="*60)
        print("TESTING AUDIO SYNC MANAGER")
        print("="*60)
        
        # Extract timestamps
        timestamps = manager.extract_timestamps(test_audio)
        
        print(f"\n✓ Audio duration: {timestamps['duration']:.1f}s")
        print(f"✓ Segments: {len(timestamps['segments'])}")
        
        # Create sync map
        narration_sections = {
            'hook': "Can you change the shape of a triangle without changing its area?",
            'problem': "If you stretch the top point of a triangle horizontally, does the area change?",
            'solution': "Let's solve this step by step. First we examine the base...",
            'answer': "The answer is: the area stays the same! Thanks for solving this with me!"
        }
        
        sync_map = manager.create_sync_map(narration_sections, timestamps)
        
        # Generate instructions
        instructions = manager.generate_timing_instructions(sync_map)
        print("\n" + instructions)
    else:
        print(f"Test audio not found: {test_audio}")
        print("Generate a video first with: python generate_supervised.py --count 1")
