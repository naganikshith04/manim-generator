"""
Test script for Supervisor Agent
"""
import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from quality_validator import CodeQualityValidator, QualityReport
from supervisor_agent import SupervisorAgent
from ai_agents import ManimCodeGenerator
from problem_generator import ProblemGenerator
from config import settings

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_quality_validator():
    """Test the quality validator with sample code"""
    logger.info("=" * 60)
    logger.info("TEST 1: Quality Validator")
    logger.info("=" * 60)
    
    # Good quality code
    good_code = """
from manim import *

config.frame_width = 9
config.frame_height = 16

class MathShort_test_001(Scene):
    def construct(self):
        # HOOK
        title = Text("The Magic Number", font_size=50, width=6, color=YELLOW)
        circle = Circle(radius=1, color=BLUE)
        square = Square(side_length=1.5, color=GREEN)
        
        self.play(Create(circle), Write(title), run_time=2)
        self.play(Rotate(circle, PI/2))
        self.wait(2)
        self.play(FadeOut(title), FadeOut(circle))
        
        # PROBLEM
        problem_title = Text("The Problem", font_size=48, width=6, color=BLUE)
        problem_text = Text("Find the pattern in these numbers", font_size=36, width=6)
        
        self.play(FadeIn(problem_title))
        self.wait(1)
        self.play(Write(problem_text))
        self.wait(3)
        self.play(FadeOut(problem_title), FadeOut(problem_text))
        
        # SOLUTION
        solution_title = Text("The Solution", font_size=48, width=6, color=GREEN)
        step1 = Text("Step 1: Look at differences", font_size=36, width=6)
        arrow = Arrow(LEFT, RIGHT, color=YELLOW)
        
        self.play(FadeIn(solution_title))
        self.wait(1)
        self.play(Write(step1))
        self.play(Create(arrow))
        self.wait(3)
        self.play(FadeOut(solution_title), FadeOut(step1), FadeOut(arrow))
        
        # ANSWER
        answer_box = Rectangle(width=6, height=2, stroke_width=6, color=GREEN)
        answer = Text("42", font_size=60, color=GREEN)
        
        self.play(Create(answer_box))
        self.play(Write(answer))
        self.play(Flash(answer))
        self.wait(3)
    """
    
    validator = CodeQualityValidator()
    result = validator.validate(good_code)
    
    print("\n" + QualityReport.format_report(result))
    logger.info(f"\n✓ Test passed: Score {result['score']}/100, Approved: {result['approved']}")
    
    return result['approved']

def test_supervisor():
    """Test the supervisor agent"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 2: Supervisor Agent")
    logger.info("=" * 60)
    
    # Get a problem
    prob_gen = ProblemGenerator()
    problems = prob_gen.select_problems(count=1)
    
    if not problems:
        logger.error("No problems available")
        return False
    
    problem = problems[0]
    logger.info(f"\nSelected problem: {problem['title']}")
    logger.info(f"Category: {problem['category']}, Difficulty: {problem['difficulty']}")
    
    # Initialize components
    logger.info("\nInitializing AI agents...")
    code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
    supervisor = SupervisorAgent(
        code_generator=code_gen,
        max_attempts=2,  # Limit attempts for testing
        min_code_score=70,
        logger=logger
    )
    
    # Test supervision
    audio_file = settings.AUDIO_DIR / f"{problem['id']}_narration.mp3"
    output_dir = settings.SCRIPTS_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info("\nStarting supervised generation...")
    result = supervisor.supervise_generation(
        problem=problem,
        audio_file=audio_file,
        output_dir=output_dir,
        include_audio=False  # Voice disabled
    )
    
    # Show results
    logger.info("\n" + "=" * 60)
    logger.info("SUPERVISION RESULT")
    logger.info("=" * 60)
    logger.info(f"Success: {result['success']}")
    logger.info(f"Quality Score: {result['quality_score']}/100 (Grade: {result['grade']})")
    logger.info(f"Attempts: {result['attempts']}")
    
    if result['success']:
        logger.info(f"✓ Script saved: {result['script_path']}")
        logger.info(f"✓ Quality report saved")
        return True
    else:
        logger.error("✗ Generation failed after max attempts")
        if result['final_feedback']:
            logger.error(f"Final feedback: {result['final_feedback']}")
        return False

def main():
    """Run all tests"""
    logger.info("🧪 TESTING SUPERVISOR SYSTEM")
    logger.info("=" * 60)
    
    try:
        # Test 1: Quality Validator
        test1_pass = test_quality_validator()
        
        # Test 2: Supervisor Agent
        test2_pass = test_supervisor()
        
        # Summary
        logger.info("\n" + "=" * 60)
        logger.info("TEST SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Quality Validator: {'✓ PASSED' if test1_pass else '✗ FAILED'}")
        logger.info(f"Supervisor Agent: {'✓ PASSED' if test2_pass else '✗ FAILED'}")
        
        if test1_pass and test2_pass:
            logger.info("\n🎉 All tests passed! Supervisor system is ready!")
            return 0
        else:
            logger.error("\n⚠ Some tests failed. Review the output above.")
            return 1
            
    except Exception as e:
        logger.error(f"\n❌ Test failed with error: {e}", exc_info=True)
        return 1

if __name__ == "__main__":
    sys.exit(main())
