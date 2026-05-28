"""
Layout Validator - Checks for visual overlaps and layout issues
Prevents text-text, text-image overlaps and positioning conflicts
"""
import re
import ast
from typing import Dict, List, Tuple, Set
from dataclasses import dataclass


@dataclass
class VisualElement:
    """Represents a visual element in the scene"""
    name: str
    element_type: str  # 'text', 'shape', 'equation', 'image'
    position: str  # 'UP', 'DOWN', 'LEFT', 'RIGHT', 'ORIGIN', etc.
    line_number: int


class LayoutValidator:
    """
    Validates visual layout to prevent overlaps
    
    Checks for:
    - Text overlapping with text
    - Text overlapping with shapes
    - Elements at same position
    - Insufficient spacing
    - Z-index conflicts
    """
    
    def __init__(self):
        # Position mapping for overlap detection
        self.position_zones = {
            'UP': ['UP', 'TOP'],
            'DOWN': ['DOWN', 'BOTTOM'],
            'LEFT': ['LEFT'],
            'RIGHT': ['RIGHT'],
            'ORIGIN': ['ORIGIN', 'CENTER'],
            'UL': ['UL', 'LEFT+UP'],
            'UR': ['UR', 'RIGHT+UP'],
            'DL': ['DL', 'LEFT+DOWN'],
            'DR': ['DR', 'RIGHT+DOWN'],
        }
        
        # Elements that take up more space
        self.large_elements = ['Text', 'MathTex', 'Tex', 'Paragraph', 'BulletedList']
        self.shape_elements = ['Circle', 'Square', 'Rectangle', 'Triangle', 'Polygon']
        
    def validate_layout(self, code: str) -> Dict:
        """
        Validate layout for overlaps and spacing issues
        
        Returns:
            {
                "score": int (0-20),
                "issues": list of overlap/spacing issues,
                "warnings": list of potential problems,
                "approved": bool
            }
        """
        score = 20  # Start with perfect score
        issues = []
        warnings = []
        
        # Extract all visual elements
        elements = self._extract_visual_elements(code)
        
        if not elements:
            return {
                "score": 20,
                "issues": [],
                "warnings": ["No visual elements found - video may be empty"],
                "approved": True
            }
        
        # Check 1: Text-Text overlaps
        text_overlaps = self._check_text_overlaps(elements)
        if text_overlaps:
            score -= 8
            issues.extend(text_overlaps)
        
        # Check 2: Text-Shape overlaps
        text_shape_overlaps = self._check_text_shape_overlaps(elements)
        if text_shape_overlaps:
            score -= 6
            issues.extend(text_shape_overlaps)
        
        # Check 3: Same position conflicts
        position_conflicts = self._check_position_conflicts(elements)
        if position_conflicts:
            score -= 4
            issues.extend(position_conflicts)
        
        # Check 4: Crowding (too many elements)
        crowding = self._check_crowding(elements)
        if crowding:
            score -= 2
            warnings.extend(crowding)
        
        # Check 5: Z-index issues (overlapping without proper layering)
        z_issues = self._check_z_index(code, elements)
        if z_issues:
            warnings.extend(z_issues)
        
        approved = score >= 12  # 60% threshold for layout
        
        return {
            "score": max(0, score),
            "issues": issues,
            "warnings": warnings,
            "approved": approved,
            "element_count": len(elements)
        }
    
    def _extract_visual_elements(self, code: str) -> List[VisualElement]:
        """Extract all visual elements with positions"""
        elements = []
        lines = code.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            # Skip comments
            if line.strip().startswith('#'):
                continue
            
            # Check for text elements
            if 'Text(' in line or 'MathTex(' in line or 'Tex(' in line:
                element = self._parse_element(line, 'text', line_num)
                if element:
                    elements.append(element)
            
            # Check for shape elements
            for shape in self.shape_elements:
                if f'{shape}(' in line:
                    element = self._parse_element(line, 'shape', line_num)
                    if element:
                        elements.append(element)
                    break
            
            # Check for images
            if 'ImageMobject(' in line or 'SVGMobject(' in line:
                element = self._parse_element(line, 'image', line_num)
                if element:
                    elements.append(element)
        
        return elements
    
    def _parse_element(self, line: str, element_type: str, line_num: int) -> VisualElement:
        """Parse a line to extract element info"""
        # Extract variable name
        var_match = re.match(r'\s*(\w+)\s*=', line)
        var_name = var_match.group(1) if var_match else f"element_{line_num}"
        
        # Extract position if specified
        position = 'ORIGIN'  # Default
        
        # Check for .move_to() or .shift()
        if '.move_to(' in line:
            pos_match = re.search(r'\.move_to\(([^)]+)\)', line)
            if pos_match:
                position = pos_match.group(1).strip()
        elif '.shift(' in line:
            pos_match = re.search(r'\.shift\(([^)]+)\)', line)
            if pos_match:
                position = f"shifted_{pos_match.group(1).strip()}"
        elif '.to_edge(' in line:
            pos_match = re.search(r'\.to_edge\(([^)]+)\)', line)
            if pos_match:
                position = pos_match.group(1).strip()
        elif '.next_to(' in line:
            pos_match = re.search(r'\.next_to\(([^)]+)\)', line)
            if pos_match:
                position = f"next_to_{pos_match.group(1).strip()}"
        
        return VisualElement(
            name=var_name,
            element_type=element_type,
            position=position,
            line_number=line_num
        )
    
    def _check_text_overlaps(self, elements: List[VisualElement]) -> List[str]:
        """Check for text elements overlapping"""
        issues = []
        text_elements = [e for e in elements if e.element_type == 'text']
        
        # Group by position
        position_groups = {}
        for elem in text_elements:
            pos_key = self._normalize_position(elem.position)
            if pos_key not in position_groups:
                position_groups[pos_key] = []
            position_groups[pos_key].append(elem)
        
        # Check each group
        for pos, group in position_groups.items():
            if len(group) > 1:
                names = [e.name for e in group]
                lines = [e.line_number for e in group]
                issues.append(
                    f"⚠️ Text overlap: {len(group)} texts at {pos} "
                    f"({', '.join(names)}) - lines {lines}. "
                    f"Use .next_to() or different positions"
                )
        
        return issues
    
    def _check_text_shape_overlaps(self, elements: List[VisualElement]) -> List[str]:
        """Check for text overlapping with shapes"""
        issues = []
        texts = [e for e in elements if e.element_type == 'text']
        shapes = [e for e in elements if e.element_type == 'shape']
        
        for text in texts:
            text_pos = self._normalize_position(text.position)
            
            for shape in shapes:
                shape_pos = self._normalize_position(shape.position)
                
                # Check if same or adjacent zones
                if text_pos == shape_pos:
                    issues.append(
                        f"⚠️ Text '{text.name}' overlaps shape '{shape.name}' "
                        f"at {text_pos} - lines {text.line_number}, {shape.line_number}. "
                        f"Move text with .next_to({shape.name}, UP) or similar"
                    )
        
        return issues
    
    def _check_position_conflicts(self, elements: List[VisualElement]) -> List[str]:
        """Check for multiple elements at exact same position"""
        issues = []
        
        # Group by exact position
        exact_positions = {}
        for elem in elements:
            pos = elem.position
            if 'next_to' not in pos and 'shifted' not in pos:  # Only check fixed positions
                if pos not in exact_positions:
                    exact_positions[pos] = []
                exact_positions[pos].append(elem)
        
        for pos, group in exact_positions.items():
            if len(group) > 2:  # More than 2 is definitely crowded
                issues.append(
                    f"⚠️ Position conflict: {len(group)} elements at {pos}. "
                    f"Use VGroup or spread elements with .arrange()"
                )
        
        return issues
    
    def _check_crowding(self, elements: List[VisualElement]) -> List[str]:
        """Check for too many elements on screen at once"""
        warnings = []
        
        if len(elements) > 15:
            warnings.append(
                f"⚠️ Too many elements ({len(elements)}). "
                f"Consider breaking into multiple scenes or using FadeOut"
            )
        elif len(elements) > 10:
            warnings.append(
                f"📊 Many elements ({len(elements)}). "
                f"Ensure good spacing and clear visual hierarchy"
            )
        
        return warnings
    
    def _check_z_index(self, code: str, elements: List[VisualElement]) -> List[str]:
        """Check for proper z-index usage when elements overlap"""
        warnings = []
        
        # Check if z_index is used when needed
        has_overlaps = len(elements) > 5
        has_z_index = 'z_index' in code or '.set_z_index' in code
        
        if has_overlaps and not has_z_index:
            warnings.append(
                "💡 Consider using z_index for layering: "
                "element.set_z_index(1) to control what's in front"
            )
        
        return warnings
    
    def _normalize_position(self, position: str) -> str:
        """Normalize position string for comparison"""
        pos_upper = position.upper()
        
        # Check against known zones
        for zone, aliases in self.position_zones.items():
            for alias in aliases:
                if alias in pos_upper:
                    return zone
        
        # Handle next_to positions
        if 'NEXT_TO' in pos_upper:
            return 'relative'
        
        if 'SHIFTED' in pos_upper:
            return 'shifted'
        
        return 'ORIGIN'
    
    def generate_feedback(self, validation: Dict) -> List[str]:
        """Generate actionable feedback from validation results"""
        feedback = []
        
        if validation['issues']:
            feedback.append("🎨 LAYOUT ISSUES DETECTED:")
            feedback.extend([f"  • {issue}" for issue in validation['issues']])
        
        if validation['warnings']:
            feedback.append("💡 LAYOUT SUGGESTIONS:")
            feedback.extend([f"  • {warning}" for warning in validation['warnings']])
        
        # Add best practices
        if validation['score'] < 15:
            feedback.append("\n📋 LAYOUT BEST PRACTICES:")
            feedback.append("  • Use .next_to() for relative positioning")
            feedback.append("  • Use .arrange() for groups of elements")
            feedback.append("  • Add spacing with buff=0.5 parameter")
            feedback.append("  • Use VGroup() to organize related elements")
            feedback.append("  • Set z_index for layering control")
        
        return feedback


# Helper functions for quick validation
def validate_layout_quick(code: str) -> bool:
    """Quick layout validation - returns True if approved"""
    validator = LayoutValidator()
    result = validator.validate_layout(code)
    return result['approved']


def get_layout_score(code: str) -> int:
    """Get layout score (0-20)"""
    validator = LayoutValidator()
    result = validator.validate_layout(code)
    return result['score']
