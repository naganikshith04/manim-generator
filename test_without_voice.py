"""
Test script to generate Manim code WITHOUT voice synthesis
This lets you test AI agents and Manim code generation
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from config import settings
from src.problem_generator import ProblemGenerator
from src.ai_agents import ManimCodeGenerator, NarrationScriptGenerator

print("=" * 80)
print("Testing Manim Shorts Generator (Without Voice)")
print("=" * 80)

# Step 1: Select a random problem
print("\n[1/3] Selecting problem...")
prob_gen = ProblemGenerator()
problems = prob_gen.select_problems(count=1)

if not problems:
    print("❌ No problems found!")
    sys.exit(1)

problem = problems[0]
print(f"✅ Selected: {problem['title']} ({problem['category']})")

# Step 2: Generate narration script with AI
print("\n[2/3] Generating narration script with Gemini...")
try:
    narration_gen = NarrationScriptGenerator(agent_type="gemini")
    narration = narration_gen.generate_narration(problem)
    print(f"✅ Generated narration ({len(narration)} characters)")
    print(f"\nNarration Preview:\n{narration[:200]}...")
except Exception as e:
    print(f"❌ Narration generation failed: {e}")
    sys.exit(1)

# Step 3: Generate Manim code with AI
print("\n[3/3] Generating Manim animation code with Claude Bedrock...")
try:
    # Create dummy audio path (won't be used since we're not generating audio)
    audio_file = settings.AUDIO_DIR / f"{problem['id']}_narration.mp3"
    
    code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
    manim_code = code_gen.generate_manim_script(problem, audio_file)
    print(f"✅ Generated Manim code ({len(manim_code)} characters)")
    
    # Save the script
    script_path = settings.SCRIPTS_DIR / f"{problem['id']}_manim.py"
    script_path.parent.mkdir(parents=True, exist_ok=True)
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(manim_code)
    print(f"✅ Saved to: {script_path}")
    
    # Show preview
    print(f"\nManim Code Preview:\n{manim_code[:500]}...")
    
except Exception as e:
    print(f"❌ Manim code generation failed: {e}")
    sys.exit(1)

print("\n" + "=" * 80)
print("✅ SUCCESS! All AI agents working perfectly!")
print("=" * 80)
print(f"\n📁 Generated files:")
print(f"   - Manim script: {script_path}")
print(f"\n💡 Next steps:")
print(f"   1. Review the generated Manim code")
print(f"   2. Get OpenAI API key for voice generation")
print(f"   3. Run full pipeline: python src\\orchestrator.py --test")
print("\n" + "=" * 80)
