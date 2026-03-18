"""
Quick script to render a Manim video by removing audio line
"""
import sys
from pathlib import Path

# Get script path from command line
if len(sys.argv) < 2:
    print("Usage: python render_script.py <script_name>")
    print("Example: python render_script.py logic_001")
    sys.exit(1)

script_name = sys.argv[1]
script_path = Path("output/scripts") / f"{script_name}.py"

if not script_path.exists():
    print(f"❌ Script not found: {script_path}")
    sys.exit(1)

# Read the script
with open(script_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Comment out the audio line
content = content.replace(
    'self.add_sound(',
    '# self.add_sound(  # Audio disabled - no voice file'
)

# Save modified script
temp_path = script_path.with_stem(f"{script_name}_no_audio")
with open(temp_path, 'w', encoding='utf-8') as f:
    f.write(content)

print(f"✅ Created: {temp_path}")
print(f"\n🎬 Now render with:")
print(f"cd output/scripts")
print(f"manim -pqh {temp_path.name} MathShort_{script_name}")
print(f"\n⏱️  This will take 5-10 minutes...")
