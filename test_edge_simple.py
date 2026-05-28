"""Simple test of EdgeTTSService without unicode issues"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'src'))

from edge_tts_service import EdgeTTSService

print("Testing EdgeTTSService...")
print("="*70)

# Create service
service = EdgeTTSService(voice='female_us')
print("Service created successfully!")

# Test audio generation
result = service.generate_from_text(
    text="This is a test of Edge TTS with manim-voiceover.",
    cache_dir="output/test_audio"
)

print(f"Audio file: {result['original_audio']}")

# Measure duration
duration = service.get_duration(result['original_audio'])
print(f"Duration: {duration:.2f} seconds")

print("\nSuccess! EdgeTTSService is working.")
