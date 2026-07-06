"""
Visual Layout Validator - Uses Gemini Vision to validate animation layouts
Renders preview frames and analyzes them for overlap and readability issues
"""
import subprocess
import tempfile
import logging
from pathlib import Path
from typing import Dict, Tuple
import re

try:
    import google.generativeai as genai
    from PIL import Image
    VISION_AVAILABLE = True
except ImportError:
    VISION_AVAILABLE = False


class VisualLayoutValidator:
    """
    Validates animation layouts by rendering preview frames 
    and analyzing them with Gemini Vision
    """
    
    def __init__(self, google_api_key: str, logger: logging.Logger = None):
        """
        Initialize visual layout validator
        
        Args:
            google_api_key: Google API key for Gemini
            logger: Optional logger instance
        """
        if not VISION_AVAILABLE:
            raise ImportError("Visual validation requires: pip install google-generativeai Pillow")
        
        self.logger = logger or logging.getLogger(__name__)
        
        # Configure Gemini
        genai.configure(api_key=google_api_key)
        self.model = genai.GenerativeModel('gemini-3-flash-preview')
        
    def validate_layout(self, code: str, problem_id: str, audio_duration: float = None) -> Tuple[int, list]:
        """
        Validate layout AND timing by analyzing with Gemini Vision + code analysis
        
        Args:
            code: Manim code to validate
            problem_id: Problem ID for temp files
            audio_duration: Optional audio duration to validate timing
        
        Returns:
            Tuple of (score 0-15, feedback_list)
        """
        try:
            # Step 1: Render preview frame
            self.logger.info("  Rendering preview frame for visual analysis...")
            preview_path = self._render_preview_frame(code, problem_id)
            
            if not preview_path or not preview_path.exists():
                self.logger.warning("  Failed to render preview - skipping visual validation")
                return 0, ["Could not render preview for visual validation"]
            
            # Step 2: Analyze with Gemini Vision (+ timing if audio_duration provided)
            self.logger.info("  Analyzing layout with Gemini Vision...")
            vision_feedback = self._analyze_with_vision(preview_path, code, audio_duration)
            
            # Step 3: Parse feedback and score
            score, feedback = self._parse_vision_feedback(vision_feedback)
            
            # Cleanup
            try:
                preview_path.unlink()
            except:
                pass
            
            return score, feedback
            
        except Exception as e:
            self.logger.error(f"  Visual validation error: {e}")
            return 0, [f"Visual validation failed: {str(e)}"]
    
    def _render_preview_frame(self, code: str, problem_id: str) -> Path:
        """
        Render a preview frame from Manim code
        
        Args:
            code: Manim code
            problem_id: Problem ID for temp file naming
        
        Returns:
            Path to rendered preview image
        """
        # Create temp directory
        temp_dir = Path(tempfile.gettempdir()) / "manim_preview"
        temp_dir.mkdir(exist_ok=True)
        
        # Save code to temp file
        code_file = temp_dir / f"preview_{problem_id}.py"
        code_file.write_text(code, encoding='utf-8')
        
        # Extract class name from code
        class_match = re.search(r'class\s+(\w+)\s*\(Scene\)', code)
        if not class_match:
            self.logger.error("  Could not find Scene class in code")
            return None
        
        scene_class = class_match.group(1)
        
        # Render just the first frame as preview
        # Use -s flag for single frame render (last frame)
        try:
            cmd = [
                "manim",
                "-ql",  # Low quality for speed
                "--format=png",  # PNG output
                "-s",  # Save last frame only
                "--disable_caching",
                "--output_file", f"preview_{problem_id}",
                str(code_file),
                scene_class
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                cwd=str(temp_dir)
            )
            
            if result.returncode != 0:
                self.logger.warning(f"  Manim render failed: {result.stderr[:200]}")
                return None
            
            # Find the output image
            media_dir = temp_dir / "media" / "images" / f"preview_{problem_id}"
            if media_dir.exists():
                images = list(media_dir.glob("*.png"))
                if images:
                    return images[0]
            
            self.logger.warning("  Could not find rendered preview image")
            return None
            
        except subprocess.TimeoutExpired:
            self.logger.warning("  Preview render timed out")
            return None
        except Exception as e:
            self.logger.warning(f"  Preview render error: {e}")
            return None
    
    def _analyze_with_vision(self, image_path: Path, code: str = None, audio_duration: float = None) -> str:
        """
        Analyze layout and timing with Gemini Vision + code analysis
        
        Args:
            image_path: Path to preview image
            code: Optional Manim code for timing analysis
            audio_duration: Optional audio duration to validate against
        
        Returns:
            Vision model feedback text
        """
        # Base prompt for layout
        prompt = """Analyze this educational math animation frame for layout quality."""
        
        # Add timing analysis if code and audio duration provided
        if code and audio_duration:
            # Calculate animation timing from code
            anim_duration = self._calculate_code_timing(code)
            timing_diff = anim_duration - audio_duration
            
            prompt += f"""

TARGET AUDIO DURATION: {audio_duration:.1f} seconds
ANIMATION CODE TIMING: {anim_duration:.1f} seconds
TIMING DIFFERENCE: {timing_diff:+.1f} seconds

TIMING VALIDATION:
- Animation must match audio within ±2.0 seconds
- Current difference: {abs(timing_diff):.1f}s
- Status: {'✓ ACCEPTABLE' if abs(timing_diff) <= 2.0 else '✗ TOO ' + ('LONG' if timing_diff > 0 else 'SHORT')}
"""
        
        prompt += """

CRITICAL LAYOUT ISSUES TO CHECK:

1. TEXT OVERLAPS:
   - Are any text elements overlapping each other?
   - Is text stacked on top of text (unreadable)?
   - Count how many text elements appear to be at the exact same position

2. TEXT-SHAPE OVERLAPS:
   - Is text covering visual elements (shapes, diagrams, equations)?
   - Are shapes covering important text?
   - Are all visual elements clearly visible?

3. READABILITY:
   - Is all text clearly readable (not too small)?
   - Is there enough spacing between elements?
   - Are colors contrasting well (text vs background)?

4. CUT-OFF ELEMENTS:
   - Is any text cut off at edges of screen?
   - Are shapes partially off-screen?
   - Is everything within the safe viewing area?

5. POSITIONING:
   - Are elements well-distributed across the frame?
   - Is there good use of vertical space?
   - Or are many elements clustered in the center?

PROVIDE SPECIFIC FEEDBACK:

Format your response as:
SCORE: [0-15, where 15 is perfect, 0 is many overlaps OR timing off by >2s]

ISSUES:
"""
        
        # Add timing-specific instructions if applicable
        if code and audio_duration and abs(timing_diff) > 2.0:
            prompt += f"""- TIMING ISSUE: Animation is {abs(timing_diff):.1f}s too {'long' if timing_diff > 0 else 'short'}
- {'Reduce' if timing_diff > 0 else 'Increase'} wait times and animation durations by {abs(timing_diff):.1f}s total
- Suggest which sections to adjust (HOOK, PROBLEM, SOLUTION, or ANSWER)
"""
        
        prompt += """- [Layout issue 1 with exact location/color/element names if visible]
- [Layout issue 2]
- [Layout issue 3]

SCORING RULES:
- If timing is off by >2s: MAX SCORE is 7/15 (even if layout is perfect)
- If timing is acceptable AND layout perfect: Score 15
- If timing OK but layout has minor issues: Score 10-14
- If timing OK but layout has major issues: Score 5-9
- If both timing AND layout have issues: Score 0-4

Be specific with colors, positions, and timing adjustments needed!
"""
        
        try:
            image = Image.open(image_path)
            
            response = self.model.generate_content([prompt, image])
            
            return response.text
            
        except Exception as e:
            self.logger.error(f"  Gemini Vision analysis error: {e}")
            # Use same sentinel as render failure so supervisor falls back to code-based
            return f"SCORE: 0\n\nISSUES:\n- Could not render preview for visual validation (Gemini Vision error): {str(e)}"
    
    def _calculate_code_timing(self, code: str) -> float:
        """
        Calculate total animation duration by parsing Manim code
        
        Args:
            code: Manim code to analyze
        
        Returns:
            Total duration in seconds
        """
        total_duration = 0.0
        
        # Pattern 1: self.play(..., run_time=X)
        play_pattern = r'self\.play\([^)]+run_time\s*=\s*([\d.]+)'
        for match in re.finditer(play_pattern, code):
            duration = float(match.group(1))
            total_duration += duration
        
        # Pattern 2: self.play(...) without explicit run_time (default is 1.0)
        play_no_runtime = r'self\.play\((?![^)]*run_time)[^)]+\)'
        for _ in re.finditer(play_no_runtime, code):
            total_duration += 1.0  # Default run_time in Manim
        
        # Pattern 3: self.wait(X)
        wait_pattern = r'self\.wait\(([\d.]+)\)'
        for match in re.finditer(wait_pattern, code):
            duration = float(match.group(1))
            total_duration += duration
        
        return total_duration
    
    def _parse_vision_feedback(self, vision_text: str) -> Tuple[int, list]:
        """
        Parse Gemini Vision feedback into score and feedback list
        
        Args:
            vision_text: Raw text from Gemini Vision
        
        Returns:
            Tuple of (score, feedback_list)
        """
        # Extract score
        score_match = re.search(r'SCORE:\s*(\d+)', vision_text, re.IGNORECASE)
        if score_match:
            score = int(score_match.group(1))
            score = max(0, min(15, score))  # Clamp to 0-15
        else:
            # Default to 5 if no score found
            score = 5
            self.logger.warning("  Could not parse score from vision feedback, defaulting to 5")
        
        # Extract issues
        feedback = []
        
        # Look for ISSUES section
        issues_match = re.search(r'ISSUES?:(.+)', vision_text, re.IGNORECASE | re.DOTALL)
        if issues_match:
            issues_text = issues_match.group(1)
            
            # Split by bullet points or newlines
            lines = issues_text.split('\n')
            for line in lines:
                line = line.strip()
                # Remove bullet points
                line = re.sub(r'^[-*•]\s*', '', line)
                if line and len(line) > 10:  # Skip very short lines
                    feedback.append(f"[VISUAL] {line}")
        
        # If no issues found but low score, add generic feedback
        if not feedback and score < 10:
            feedback.append("[VISUAL] Layout has issues detected by vision analysis")
            feedback.append("[VISUAL] Review the generated frame for overlaps and spacing")
        
        # If high score, add positive feedback
        if score >= 13 and not feedback:
            feedback.append("[VISUAL] Layout looks good - elements are well-positioned")
        
        return score, feedback


# Test function
if __name__ == "__main__":
    import sys
    sys.path.append(str(Path(__file__).parent.parent))
    from config import settings
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Test with sample code
    test_code = """
from manim import *

config.frame_width = 9
config.frame_height = 16
config.pixel_width = 1080
config.pixel_height = 1920

class TestScene(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a1a"
        
        # Good layout example
        title = Text("Math Problem", font_size=48, color=YELLOW, width=6)
        title.to_edge(UP, buff=0.8)
        
        problem = Text("What is 2 + 2?", font_size=40, color=WHITE, width=6)
        problem.next_to(title, DOWN, buff=0.6)
        
        circle = Circle(radius=1.5, color=BLUE).shift(DOWN*1.5)
        
        self.add(title, problem, circle)
        self.wait(1)
"""
    
    logger.info("Testing Visual Layout Validator")
    logger.info("=" * 60)
    
    try:
        validator = VisualLayoutValidator(
            google_api_key=settings.GOOGLE_API_KEY,
            logger=logger
        )
        
        score, feedback = validator.validate_layout(test_code, "test_001")
        
        logger.info(f"\nScore: {score}/15")
        logger.info("Feedback:")
        for item in feedback:
            logger.info(f"  - {item}")
            
    except Exception as e:
        logger.error(f"Test failed: {e}")
