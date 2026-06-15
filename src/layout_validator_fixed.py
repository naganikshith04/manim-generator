"""
Layout Validator (FIXED) - Tracks multi-line positioning
Checks for visual overlaps and layout issues across entire script
"""
import re
from typing import Dict, List, Tuple, Set
from dataclasses import dataclass


@dataclass
class VisualElement:
    """Represents a visual element in the scene"""
    name: str
    element_type: str  # 'text', 'shape', 'equation', 'image'
    position: str  # Final computed position
    line_number: int  # Creation line
    positioned_lines: List[int]  # All lines where positioning was applied


class LayoutValidatorFixed:
    """
    Validates visual layout to prevent overlaps
    
    FIXED: Now tracks positioning across multiple lines
    
    Checks for:
    - Text overlapping with text
    - Text overlapping with shapes
    - Elements at same position
    - Insufficient spacing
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
        self.shape_elements = ['Circle', 'Square', 'Rectangle', 'Triangle', 'Polygon', 'Line']
        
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
        
        # Extract all visual elements (with multi-line positioning tracking)
        elements = self._extract_visual_elements_multiline(code)
        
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
        
        approved = score >= 12  # 60% threshold for layout
        
        return {
            "score": max(0, score),
            "issues": issues,
            "warnings": warnings,
            "approved": approved,
            "element_count": len(elements)
        }
    
    def _extract_visual_elements_multiline(self, code: str) -> List[VisualElement]:
        """
        Extract all visual elements and track positioning across multiple lines
        
        FIXED: Now handles cases like:
            text = Text("Hello")  # Line 10
            text.shift(UP*2)       # Line 11 - now tracked!
        """
        lines = code.split('\n')
        
        # Step 1: Find all element creations
        element_map = {}  # var_name -> {type, creation_line, positions: [(line, position)]}
        
        for line_num, line in enumerate(lines, 1):
            # Skip comments
            if line.strip().startswith('#'):
                continue
            
            # Check for element creation
            var_match = re.match(r'\s*(\w+)\s*=\s*', line)
            if not var_match:
                continue
            
            var_name = var_match.group(1)
            
            # Check for text elements
            if 'Text(' in line or 'MathTex(' in line or 'Tex(' in line:
                element_map[var_name] = {
                    'type': 'text',
                    'creation_line': line_num,
                    'positions': []
                }
                # Check if positioned on same line
                pos = self._extract_position_from_line(line)
                if pos:
                    element_map[var_name]['positions'].append((line_num, pos))
            
            # Check for shape elements
            for shape in self.shape_elements:
                if f'{shape}(' in line:
                    element_map[var_name] = {
                        'type': 'shape',
                        'creation_line': line_num,
                        'positions': []
                    }
                    # Check if positioned on same line
                    pos = self._extract_position_from_line(line)
                    if pos:
                        element_map[var_name]['positions'].append((line_num, pos))
                    break
            
            # Check for images
            if 'ImageMobject(' in line or 'SVGMobject(' in line:
                element_map[var_name] = {
                    'type': 'image',
                    'creation_line': line_num,
                    'positions': []
                }
                pos = self._extract_position_from_line(line)
                if pos:
                    element_map[var_name]['positions'].append((line_num, pos))
        
        # Step 2: Track positioning operations on subsequent lines
        for line_num, line in enumerate(lines, 1):
            # Skip comments
            if line.strip().startswith('#'):
                continue
            
            # Look for positioning operations: var_name.shift(), var_name.move_to(), etc.
            for var_name in element_map.keys():
                # Check if this line modifies this variable's position
                pattern = rf'\b{var_name}\.(shift|move_to|to_edge|next_to)\('
                if re.search(pattern, line):
                    pos = self._extract_position_from_line(line)
                    if pos:
                        element_map[var_name]['positions'].append((line_num, pos))
        
        # Step 3: Convert to VisualElement objects
        elements = []
        for var_name, data in element_map.items():
            # Determine final position (last positioning operation wins)
            if data['positions']:
                final_pos = data['positions'][-1][1]
                positioned_lines = [line for line, _ in data['positions']]
            else:
                final_pos = 'ORIGIN'  # Default if never positioned
                positioned_lines = []
            
            elements.append(VisualElement(
                name=var_name,
                element_type=data['type'],
                position=final_pos,
                line_number=data['creation_line'],
                positioned_lines=positioned_lines
            ))
        
        return elements
    
    def _extract_position_from_line(self, line: str) -> str:
        """Extract positioning info from a line"""
        # Check for .move_to()
        if '.move_to(' in line:
            pos_match = re.search(r'\.move_to\(([^)]+)\)', line)
            if pos_match:
                return pos_match.group(1).strip()
        
        # Check for .shift()
        if '.shift(' in line:
            pos_match = re.search(r'\.shift\(([^)]+)\)', line)
            if pos_match:
                return f"shifted_{pos_match.group(1).strip()}"
        
        # Check for .to_edge()
        if '.to_edge(' in line:
            pos_match = re.search(r'\.to_edge\(([^)]+)\)', line)
            if pos_match:
                return pos_match.group(1).strip()
        
        # Check for .next_to()
        if '.next_to(' in line:
            pos_match = re.search(r'\.next_to\(([^)]+)\)', line)
            if pos_match:
                return f"next_to_{pos_match.group(1).strip()}"
        
        return None
    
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
            # Ignore relative positions (next_to, shifted) - these are unlikely to overlap
            if pos in ['relative', 'shifted']:
                continue
            
            if len(group) > 1:
                names = [e.name for e in group]
                lines = [e.line_number for e in group]
                issues.append(
                    f"⚠️ Text overlap: {len(group)} texts at {pos} "
                    f"({', '.join(names)}) - created on lines {lines}. "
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
            
            # Skip relative positions - less likely to overlap
            if text_pos in ['relative', 'shifted']:
                continue
            
            for shape in shapes:
                shape_pos = self._normalize_position(shape.position)
                
                # Skip if shape is also relative
                if shape_pos in ['relative', 'shifted']:
                    continue
                
                # Check if same zone
                if text_pos == shape_pos:
                    issues.append(
                        f"⚠️ Text '{text.name}' overlaps shape '{shape.name}' "
                        f"at {text_pos}. "
                        f"Move text with .next_to({shape.name}, UP) or similar"
                    )
        
        return issues
    
    def _check_position_conflicts(self, elements: List[VisualElement]) -> List[str]:
        """Check for multiple elements at exact same position"""
        issues = []
        
        # Group by exact position (excluding relative)
        exact_positions = {}
        for elem in elements:
            pos = elem.position
            norm_pos = self._normalize_position(pos)
            
            # Only check fixed positions (not next_to or shifted)
            if norm_pos not in ['relative', 'shifted']:
                if norm_pos not in exact_positions:
                    exact_positions[norm_pos] = []
                exact_positions[norm_pos].append(elem)
        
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
        
        if len(elements) > 20:
            warnings.append(
                f"⚠️ Too many elements ({len(elements)}). "
                f"Consider breaking into multiple scenes or using FadeOut"
            )
        elif len(elements) > 15:
            warnings.append(
                f"📊 Many elements ({len(elements)}). "
                f"Ensure good spacing and clear visual hierarchy"
            )
        
        return warnings
    
    def _normalize_position(self, position: str) -> str:
        """Normalize position string for comparison"""
        if not position:
            return 'ORIGIN'
        
        pos_upper = position.upper()
        
        # Handle next_to positions FIRST (most specific)
        if 'NEXT_TO' in pos_upper:
            return 'relative'
        
        if 'SHIFTED' in pos_upper or 'SHIFT' in pos_upper:
            return 'shifted'
        
        # Check against known zones
        for zone, aliases in self.position_zones.items():
            for alias in aliases:
                if alias in pos_upper:
                    return zone
        
        # Handle explicit coordinates like UP*2, DOWN*1.5
        if any(d in pos_upper for d in ['UP', 'DOWN', 'LEFT', 'RIGHT']):
            # Check if it's part of a multiplication (e.g., UP*2) - these are absolute positions
            if '*' in position or '/' in position:
                # Extract the direction
                for direction in ['UP', 'DOWN', 'LEFT', 'RIGHT']:
                    if direction in pos_upper:
                        return direction
        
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
        
        return feedback


# Helper functions
def validate_layout_quick(code: str) -> bool:
    """Quick layout validation - returns True if approved"""
    validator = LayoutValidatorFixed()
    result = validator.validate_layout(code)
    return result['approved']


def get_layout_score(code: str) -> int:
    """Get layout score (0-20)"""
    validator = LayoutValidatorFixed()
    result = validator.validate_layout(code)
    return result['score']
