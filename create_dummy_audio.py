"""
Create dummy silent audio files for Manim scripts
This allows rendering without actual voice synthesis
"""
from pathlib import Path
from pydub import AudioSegment
from pydub.generators import Sine

# Audio settings
DURATION_MS = 60000  # 60 seconds
SAMPLE_RATE = 44100

# Output directory
audio_dir = Path("output/audio")
audio_dir.mkdir(parents=True, exist_ok=True)

print("Creating dummy silent audio files...")
print(f"Duration: {DURATION_MS/1000} seconds")
print(f"Output: {audio_dir}")
print()

# Create silent audio (very quiet sine wave)
silent = Sine(20).to_audio_segment(duration=DURATION_MS, volume=-60)  # Very quiet
silent = silent.set_frame_rate(SAMPLE_RATE)

# Problem IDs that might need audio files
problem_ids = [
    "prob_001", "prob_002", "prob_003", "prob_004", "prob_005",
    "prob_006", "prob_007", "prob_008", "prob_009", "prob_010",
    "num_001", "num_002", "num_003",
    "geo_001", "geo_002", "geo_003",
    "logic_001", "logic_002", "logic_003",
    "alg_001", "alg_002", "alg_003"
]

created = 0
for problem_id in problem_ids:
    audio_file = audio_dir / f"{problem_id}_narration.mp3"
    
    if not audio_file.exists():
        silent.export(audio_file, format="mp3", bitrate="128k")
        print(f"✅ Created: {audio_file.name}")
        created += 1
    else:
        print(f"⏭️  Exists: {audio_file.name}")

print()
print(f"✅ Done! Created {created} dummy audio files")
print(f"📁 Location: {audio_dir.absolute()}")
print()
print("Now you can render videos:")
print("  cd output/scripts")
print("  manim -pqh prob_001.py MathShort_prob_001")
