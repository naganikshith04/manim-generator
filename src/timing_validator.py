"""
Timing Validator - Validates animation timing matches audio duration
"""
import re
from typing import Tuple, List


class TimingValidator:
    """
    Validates that Manim animation timing matches the target audio duration
    """
    
    def __init__(self, tolerance_seconds: float = 2.0):
        """
        Args:
            tolerance_seconds: Acceptable difference between animation and audio (default 2s)
        """
        self.tolerance = tolerance_seconds
    
    def validate_timing(self, code: str, target_duration: float) -> Tuple[bool, float, List[str]]:
        """
        Validate animation timing against target duration
        
        Args:
            code: Manim code to analyze
            target_duration: Target duration in seconds (from audio)
        
        Returns:
            (is_valid, actual_duration, feedback_list)
        """
        actual_duration = self._calculate_duration(code)
        difference = abs(actual_duration - target_duration)
        
        is_valid = difference <= self.tolerance
        
        feedback = []
        if not is_valid:
            if actual_duration > target_duration:
                feedback.append(f"Animation is {difference:.1f}s TOO LONG ({actual_duration:.1f}s vs {target_duration:.1f}s target)")
                feedback.append(f"Reduce wait times, animation durations, or remove unnecessary animations")
            else:
                feedback.append(f"Animation is {difference:.1f}s TOO SHORT ({actual_duration:.1f}s vs {target_duration:.1f}s target)")
                feedback.append(f"Add more wait times or extend animation durations")
            
            feedback.append(f"Tolerance: ±{self.tolerance}s, Current difference: {difference:.1f}s")
        
        return is_valid, actual_duration, feedback
    
    def _calculate_duration(self, code: str) -> float:
        """
        Calculate total animation duration by parsing Manim code
        
        Looks for:
        - self.play(..., run_time=X)
        - self.wait(X)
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
    
    def get_section_timings(self, code: str) -> dict:
        """
        Extract timing breakdown by sections (for debugging)
        
        Returns:
            {
                "section_name": duration,
                ...
                "total": total_duration
            }
        """
        sections = {}
        current_section = "unknown"
        section_duration = 0.0
        
        for line in code.split('\n'):
            # Detect section comments
            if "# SECTION" in line.upper():
                if section_duration > 0:
                    sections[current_section] = section_duration
                    section_duration = 0.0
                
                # Extract section name
                match = re.search(r'SECTION.*?:(.+?)(?:\(|$)', line)
                if match:
                    current_section = match.group(1).strip()
            
            # Count timing in this line
            # self.play with run_time
            play_match = re.search(r'self\.play\([^)]+run_time\s*=\s*([\d.]+)', line)
            if play_match:
                section_duration += float(play_match.group(1))
            # self.play without run_time
            elif re.search(r'self\.play\((?![^)]*run_time)', line):
                section_duration += 1.0
            
            # self.wait
            wait_match = re.search(r'self\.wait\(([\d.]+)\)', line)
            if wait_match:
                section_duration += float(wait_match.group(1))
        
        # Add final section
        if section_duration > 0:
            sections[current_section] = section_duration
        
        sections["total"] = sum(sections.values())
        return sections
