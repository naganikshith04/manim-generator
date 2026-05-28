"""
Supervisor Agent - Oversees video generation with quality control
Implements retry logic with feedback for continuous improvement
"""
import logging
from pathlib import Path
from typing import Dict, Optional
import json
import sys

from src.quality_validator import CodeQualityValidator, VideoQualityValidator, QualityReport
from src.ai_agents import ManimCodeGenerator
from src.visual_layout_validator import VisualLayoutValidator
from src.timing_validator import TimingValidator

# Import settings for Google API key
sys.path.append(str(Path(__file__).parent.parent))
from config import settings


class SupervisorAgent:
    """
    Supervises the entire video generation process with quality control
    
    Workflow:
    1. Generate code with AI
    2. Validate code quality
    3. If approved, render video
    4. Validate video quality
    5. If rejected, provide feedback and retry
    """
    
    def __init__(self, 
                 code_generator: ManimCodeGenerator,
                 max_attempts: int = 3,
                 min_code_score: int = 70,
                 logger: Optional[logging.Logger] = None):
        """
        Initialize supervisor agent
        
        Args:
            code_generator: AI agent for generating Manim code
            max_attempts: Maximum retry attempts before giving up
            min_code_score: Minimum code quality score to approve (0-100)
            logger: Optional logger instance
        """
        self.code_generator = code_generator
        self.max_attempts = max_attempts
        self.min_code_score = min_code_score
        self.logger = logger or logging.getLogger(__name__)
        
        self.code_validator = CodeQualityValidator()
        self.video_validator = VideoQualityValidator()
        self.timing_validator = TimingValidator(tolerance_seconds=2.0)
        
        # Initialize visual validator if Google API key available
        try:
            if hasattr(settings, 'GOOGLE_API_KEY') and settings.GOOGLE_API_KEY:
                self.visual_validator = VisualLayoutValidator(
                    google_api_key=settings.GOOGLE_API_KEY,
                    logger=self.logger
                )
                self.logger.info("Visual layout validator initialized (Gemini Vision)")
            else:
                self.visual_validator = None
                self.logger.warning("Visual validation disabled - GOOGLE_API_KEY not found")
        except Exception as e:
            self.visual_validator = None
            self.logger.warning(f"Visual validator initialization failed: {e}")
    
    def supervise_generation(self, 
                           problem: Dict,
                           audio_file: Path,
                           output_dir: Path,
                           include_audio: bool = True,
                           timing_instructions: str = None) -> Dict:
        """
        Supervise the complete generation process with quality control
        
        Args:
            problem: Problem dictionary
            audio_file: Path to audio file
            output_dir: Directory for outputs
            include_audio: Whether to include audio
        
        Returns:
            {
                "success": bool,
                "code": str,
                "script_path": Path,
                "quality_score": int,
                "attempts": int,
                "validations": list,
                "final_feedback": list
            }
        """
        self.logger.info(f"🎬 Supervising generation for {problem['id']}")
        
        attempt = 0
        validations = []
        previous_feedback = []
        
        while attempt < self.max_attempts:
            attempt += 1
            self.logger.info(f"  Attempt {attempt}/{self.max_attempts}")
            
            try:
                # STEP 1: Generate code
                code = self._generate_code_with_feedback(
                    problem, 
                    audio_file, 
                    include_audio,
                    previous_feedback,
                    timing_instructions
                )
                
                if not code:
                    self.logger.error(f"  ✗ Code generation failed")
                    validations.append({"attempt": attempt, "stage": "generation", "error": "Failed to generate code"})
                    continue
                
                # STEP 2: Validate code quality
                self.logger.info(f"  Validating code quality...")
                code_validation = self.code_validator.validate(code)
                validations.append({
                    "attempt": attempt,
                    "stage": "code_validation",
                    "score": code_validation['score'],
                    "grade": code_validation['grade'],
                    "approved": code_validation['approved'],
                    "feedback": code_validation['feedback']
                })
                
                # Log validation results
                self.logger.info(f"  Code Score: {code_validation['score']}/100 (Grade: {code_validation['grade']})")
                
                # FIRST: Check basic approval (includes syntax, overall score)
                if not code_validation['approved']:
                    self.logger.warning(f"  ✗ Code rejected (score: {code_validation['score']}/{self.min_code_score})")
                    for feedback_item in code_validation['feedback']:
                        self.logger.warning(f"    • {feedback_item}")
                    
                    # Prepare feedback for next attempt
                    previous_feedback = code_validation['feedback']
                    continue
                
                # SECOND: Visual layout validation (if available)
                if self.visual_validator:
                    # Get audio duration if file exists
                    audio_duration_val = None
                    if audio_file.exists():
                        try:
                            import subprocess
                            result = subprocess.run(
                                ['ffprobe', '-v', 'error', '-show_entries', 
                                 'format=duration', '-of', 
                                 'default=noprint_wrappers=1:nokey=1', str(audio_file)],
                                capture_output=True,
                                text=True,
                                timeout=10
                            )
                            if result.returncode == 0:
                                audio_duration_val = float(result.stdout.strip())
                        except:
                            pass  # Continue without audio duration
                    
                    visual_score, visual_feedback = self.visual_validator.validate_layout(
                        code, 
                        problem['id'],
                        audio_duration=audio_duration_val
                    )
                    
                    self.logger.info(f"  Visual Layout Score: {visual_score}/15")
                    
                    # If visual validation failed (score 0 = render error), fall back to code-based
                    if visual_score == 0 and any("Could not render" in str(f) for f in visual_feedback):
                        self.logger.warning(f"  Visual validation failed, falling back to code-based")
                        # Fallback to code-based validation
                        layout_score = int(code_validation['details'].get('layout', '0/15').split('/')[0])
                        if layout_score < 5:
                            self.logger.warning(f"  ✗ Layout rejected (score: {layout_score}/15)")
                            for feedback_item in code_validation['feedback'][:10]:
                                self.logger.warning(f"    • {feedback_item}")
                            previous_feedback = code_validation['feedback']
                            continue
                        else:
                            self.logger.info(f"  ✓ Code-based layout passed (fallback)")
                    elif visual_score < 8:  # Require at least 8/15 (53%) for visual layout
                        self.logger.warning(f"  ✗ Visual layout rejected (score: {visual_score}/15)")
                        self.logger.warning(f"    Gemini Vision detected layout issues:")
                        for feedback_item in visual_feedback[:5]:  # Show top 5 issues
                            self.logger.warning(f"    • {feedback_item}")
                        
                        # Prepare visual feedback for next attempt
                        previous_feedback = visual_feedback
                        continue
                    else:
                        self.logger.info(f"  ✓ Visual layout approved")
                else:
                    # Fallback to code-based layout validation if visual not available
                    layout_score = int(code_validation['details'].get('layout', '0/15').split('/')[0])
                    if layout_score < 5:  # Require at least 5/15 (33%) on layout - more lenient
                        self.logger.warning(f"  ✗ Layout rejected (score: {layout_score}/15) - Major overlaps detected!")
                        self.logger.warning(f"    Code is valid but layout has too many overlaps")
                        for feedback_item in code_validation['feedback'][:10]:  # Show first 10 layout issues
                            self.logger.warning(f"    • {feedback_item}")
                        
                        # Prepare feedback for next attempt
                        previous_feedback = code_validation['feedback']
                        continue
                
                # NOTE: Timing validation is now handled by Gemini Vision above
                # Gemini analyzes both layout AND timing together, providing holistic feedback
                
                # STEP 3: All validations passed - save it
                self.logger.info(f"  ✓ Code approved (score: {code_validation['score']}/100)")
                
                # Ensure output directory exists
                output_dir.mkdir(parents=True, exist_ok=True)
                
                script_path = output_dir / f"{problem['id']}.py"
                script_path.write_text(code, encoding='utf-8')
                
                # Save quality report
                report = QualityReport.format_report(code_validation)
                report_path = output_dir / f"{problem['id']}_quality_report.txt"
                QualityReport.save_report(report, report_path)
                self.logger.info(f"  Quality report saved: {report_path.name}")
                
                # SUCCESS!
                return {
                    "success": True,
                    "code": code,
                    "script_path": script_path,
                    "quality_score": code_validation['score'],
                    "grade": code_validation['grade'],
                    "attempts": attempt,
                    "validations": validations,
                    "final_feedback": []
                }
                
            except Exception as e:
                self.logger.error(f"  ✗ Error in attempt {attempt}: {e}")
                validations.append({"attempt": attempt, "stage": "error", "error": str(e)})
                continue
        
        # Max attempts reached - FAILED
        self.logger.error(f"  ✗ Failed after {self.max_attempts} attempts")
        
        return {
            "success": False,
            "code": None,
            "script_path": None,
            "quality_score": 0,
            "grade": "F",
            "attempts": self.max_attempts,
            "validations": validations,
            "final_feedback": ["Max attempts reached without approval"]
        }
    
    def validate_rendered_video(self, video_path: Path) -> Dict:
        """
        Validate a rendered video
        
        Args:
            video_path: Path to rendered video
        
        Returns:
            Validation results dict
        """
        self.logger.info(f"  Validating rendered video...")
        validation = self.video_validator.validate(video_path)
        
        if validation['approved']:
            self.logger.info(f"  ✓ Video approved")
        else:
            self.logger.warning(f"  ✗ Video rejected")
            for feedback_item in validation['feedback']:
                self.logger.warning(f"    • {feedback_item}")
        
        return validation
    
    def _generate_code_with_feedback(self,
                                     problem: Dict,
                                     audio_file: Path,
                                     include_audio: bool,
                                     feedback: list,
                                     timing_instructions: str = None) -> Optional[str]:
        """
        Generate code, incorporating feedback from previous attempts
        
        Args:
            problem: Problem dictionary
            audio_file: Path to audio file
            include_audio: Whether to include audio
            feedback: List of feedback from previous validation
        
        Returns:
            Generated code or None
        """
        try:
            if feedback:
                # Augment problem with feedback
                self.logger.info(f"  Incorporating feedback from previous attempt:")
                for item in feedback[:3]:  # Show first 3 feedback items
                    self.logger.info(f"    • {item}")
                
                # Add feedback to problem description
                enhanced_problem = problem.copy()
                feedback_str = "\n".join([f"- {item}" for item in feedback])
                enhanced_problem['additional_requirements'] = f"""
IMPORTANT: Previous attempt had issues. Address these:
{feedback_str}

Ensure the new version fixes all these issues!
"""
                code = self.code_generator.generate_manim_script(
                    enhanced_problem, 
                    audio_file, 
                    include_audio,
                    timing_instructions
                )
            else:
                # First attempt - no feedback yet
                code = self.code_generator.generate_manim_script(
                    problem, 
                    audio_file, 
                    include_audio,
                    timing_instructions
                )
            
            return code
            
        except Exception as e:
            self.logger.error(f"  Code generation error: {e}")
            return None
    
    def generate_supervision_summary(self, results: list) -> Dict:
        """
        Generate summary statistics for a batch of supervised generations
        
        Args:
            results: List of supervision results
        
        Returns:
            Summary statistics
        """
        total = len(results)
        successful = sum(1 for r in results if r['success'])
        failed = total - successful
        
        total_attempts = sum(r['attempts'] for r in results)
        avg_attempts = total_attempts / total if total > 0 else 0
        
        # Score distribution
        scores = [r['quality_score'] for r in results if r['success']]
        avg_score = sum(scores) / len(scores) if scores else 0
        
        # Grade distribution
        grades = {}
        for r in results:
            if r['success']:
                grade = r['grade']
                grades[grade] = grades.get(grade, 0) + 1
        
        return {
            "total": total,
            "successful": successful,
            "failed": failed,
            "success_rate": f"{(successful/total*100):.1f}%" if total > 0 else "0%",
            "avg_attempts": f"{avg_attempts:.1f}",
            "avg_quality_score": f"{avg_score:.1f}",
            "grade_distribution": grades,
            "total_attempts": total_attempts
        }


# Example usage
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).parent.parent))
    
    from problem_generator import ProblemGenerator
    from config import settings
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)
    
    # Test supervisor
    logger.info("Testing Supervisor Agent")
    logger.info("=" * 60)
    
    # Get a problem
    prob_gen = ProblemGenerator()
    problems = prob_gen.select_problems(count=1)
    
    if not problems:
        logger.error("No problems available")
        sys.exit(1)
    
    problem = problems[0]
    logger.info(f"Selected problem: {problem['title']}")
    
    # Initialize components
    code_gen = ManimCodeGenerator(agent_type="claude_bedrock")
    supervisor = SupervisorAgent(
        code_generator=code_gen,
        max_attempts=3,
        min_code_score=70,
        logger=logger
    )
    
    # Test supervision
    audio_file = settings.AUDIO_DIR / f"{problem['id']}_narration.mp3"
    output_dir = settings.SCRIPTS_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    
    result = supervisor.supervise_generation(
        problem=problem,
        audio_file=audio_file,
        output_dir=output_dir,
        include_audio=False  # Voice disabled for testing
    )
    
    # Show results
    logger.info("\n" + "=" * 60)
    logger.info("SUPERVISION RESULT")
    logger.info("=" * 60)
    logger.info(f"Success: {result['success']}")
    logger.info(f"Quality Score: {result['quality_score']}/100 (Grade: {result['grade']})")
    logger.info(f"Attempts: {result['attempts']}")
    
    if result['success']:
        logger.info(f"Script saved: {result['script_path']}")
    else:
        logger.error("Generation failed after max attempts")
        logger.error(f"Final feedback: {result['final_feedback']}")
