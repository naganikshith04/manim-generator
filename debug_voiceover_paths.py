"""Debug manim-voiceover path handling"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'src'))

from edge_tts_service import EdgeTTSService

# Test 1: With explicit cache_dir
print("Test 1: With cache_dir parameter")
print("="*70)
service1 = EdgeTTSService(voice='female_us', cache_dir='media/voiceovers')
print(f"service1.cache_dir = {service1.cache_dir}")

# Manually call generate_from_text to see what happens
result1 = service1.generate_from_text(
    text="Test audio",
    cache_dir=None,  # Let it use self.cache_dir
    path=None
)
print(f"Generated path: {result1['original_audio']}")
print()

# Test 2: Without cache_dir (use default)
print("Test 2: Without cache_dir (default)")
print("="*70)
service2 = EdgeTTSService(voice='female_us')
print(f"service2.cache_dir = {service2.cache_dir}")

result2 = service2.generate_from_text(
    text="Test audio",
    cache_dir=None,
    path=None
)
print(f"Generated path: {result2['original_audio']}")
