"""
CPU visualization components

Provides components for visualizing:
- CPU pipeline stages (Fetch-Decode-Execute)
- Branch prediction and speculative execution
- Registers and register files
- Instruction fetching
"""

from manim import *
from typing import List, Optional, Union


class CPUPipeline(VGroup):
    """
    CPU pipeline visualization showing Fetch-Decode-Execute stages
    
    Visual: Sequential rectangular stages with instruction flowing through
    Supports highlighting current stage and animating instruction flow
    """
    
    def __init__(
        self,
        stages: List[str] = None,
        stage_width: float = 1.8,
        stage_height: float = 0.8,
        spacing: float = 0.3,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        # Default 5-stage pipeline if not specified
        self.stage_names = stages or ["Fetch", "Decode", "Execute", "Memory", "WriteBack"]
        self.stage_width = stage_width
        self.stage_height = stage_height
        self.spacing = spacing
        
        self.stage_boxes = []
        self.stage_labels = []
        self.current_instruction = None
        
        # Create pipeline stages
        for i, name in enumerate(self.stage_names):
            # Stage box
            box = Rectangle(
                width=stage_width,
                height=stage_height,
                color=BLUE,
                stroke_width=2,
                fill_opacity=0.1
            )
            
            # Stage label
            label = Text(
                name,
                font_size=18,
                color=WHITE
            ).move_to(box.get_center())
            
            # Position stages horizontally (compact for vertical video)
            if i > 0:
                box.next_to(self.stage_boxes[-1], DOWN, buff=spacing)
                label.move_to(box.get_center())
            
            stage_group = VGroup(box, label)
            self.stage_boxes.append(box)
            self.stage_labels.append(label)
            self.add(stage_group)
        
        # Arrows between stages
        self.arrows = []
        for i in range(len(self.stage_boxes) - 1):
            arrow = Arrow(
                self.stage_boxes[i].get_bottom(),
                self.stage_boxes[i + 1].get_top(),
                color=GRAY,
                buff=0.05,
                stroke_width=2,
                max_tip_length_to_length_ratio=0.15
            )
            self.arrows.append(arrow)
            self.add(arrow)
    
    def fetch_instruction(self, instruction: str = "ADD R1, R2"):
        """
        Animate instruction entering the Fetch stage
        
        Args:
            instruction: Instruction text to display
        
        Returns:
            Animation showing instruction appearing in Fetch stage
        """
        self.current_instruction = Text(
            instruction,
            font_size=14,
            color=YELLOW,
            weight=BOLD
        ).move_to(self.stage_boxes[0].get_center())
        
        return FadeIn(self.current_instruction, shift=LEFT * 0.5)
    
    def decode(self):
        """
        Move instruction from Fetch to Decode stage
        
        Returns:
            Animation moving instruction to Decode stage
        """
        if not self.current_instruction:
            return None
        
        new_pos = self.stage_boxes[1].get_center()
        return self.current_instruction.animate.move_to(new_pos)
    
    def execute(self):
        """
        Move instruction from Decode to Execute stage
        
        Returns:
            Animation moving instruction to Execute stage
        """
        if not self.current_instruction:
            return None
        
        new_pos = self.stage_boxes[2].get_center()
        return self.current_instruction.animate.move_to(new_pos)
    
    def highlight_stage(self, stage_index: int, color: str = YELLOW):
        """
        Highlight a specific pipeline stage
        
        Args:
            stage_index: Index of stage to highlight (0-indexed)
            color: Highlight color
        
        Returns:
            Animation highlighting the stage
        """
        if 0 <= stage_index < len(self.stage_boxes):
            return Indicate(self.stage_boxes[stage_index], color=color, scale_factor=1.15)
        return None
    
    def flow_through(self, instruction: str = "ADD R1, R2"):
        """
        Animate instruction flowing through all stages sequentially
        
        Args:
            instruction: Instruction text
        
        Returns:
            Succession of animations showing full pipeline flow
        """
        anims = []
        
        # Fetch
        fetch_anim = self.fetch_instruction(instruction)
        anims.append(fetch_anim)
        anims.append(Wait(0.5))
        
        # Move through remaining stages
        for i in range(1, len(self.stage_boxes)):
            new_pos = self.stage_boxes[i].get_center()
            anims.append(self.current_instruction.animate.move_to(new_pos))
            anims.append(Wait(0.5))
        
        # Exit pipeline
        anims.append(FadeOut(self.current_instruction, shift=DOWN * 0.5))
        
        return Succession(*anims)


class BranchPredictor(VGroup):
    """
    Branch prediction visualization with decision tree/prediction table
    
    Shows:
    - Prediction state (taken/not taken)
    - Speculative execution paths
    - Pipeline flush on misprediction
    """
    
    def __init__(
        self,
        prediction_table_size: int = 4,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.table_size = prediction_table_size
        
        # Title
        title = Text(
            "Branch Predictor",
            font_size=20,
            color=BLUE,
            weight=BOLD
        )
        self.add(title)
        
        # Prediction table (simplified 2-bit saturating counter visualization)
        self.table_entries = []
        table_group = VGroup()
        
        for i in range(prediction_table_size):
            # Entry box
            box = Rectangle(
                width=1.2,
                height=0.5,
                color=WHITE,
                stroke_width=2
            )
            
            # State (00=SNT, 01=WNT, 10=WT, 11=ST)
            state_text = Text(
                "WT",  # Default: Weakly Taken
                font_size=16,
                color=GREEN
            ).move_to(box.get_center())
            
            entry = VGroup(box, state_text)
            
            if i > 0:
                entry.next_to(self.table_entries[-1], DOWN, buff=0.1)
            else:
                entry.next_to(title, DOWN, buff=0.4)
            
            self.table_entries.append(entry)
            table_group.add(entry)
        
        self.add(table_group)
        
        # Prediction outcome indicator
        self.prediction_indicator = None
        self.speculative_path = None
    
    def predict(self, taken: bool = True, entry_index: int = 0):
        """
        Show prediction being made
        
        Args:
            taken: Whether branch is predicted taken
            entry_index: Which table entry is used
        
        Returns:
            Animation showing prediction
        """
        # Highlight the table entry being used
        highlight_anim = Indicate(
            self.table_entries[entry_index],
            color=YELLOW,
            scale_factor=1.2
        )
        
        # Create prediction indicator
        pred_text = "TAKEN" if taken else "NOT TAKEN"
        pred_color = GREEN if taken else RED
        
        self.prediction_indicator = Text(
            f"Predict: {pred_text}",
            font_size=18,
            color=pred_color,
            weight=BOLD
        ).next_to(self.table_entries[-1], DOWN, buff=0.5)
        
        return AnimationGroup(
            highlight_anim,
            FadeIn(self.prediction_indicator, shift=UP * 0.3)
        )
    
    def correct_prediction(self):
        """
        Show correct prediction (green checkmark)
        
        Returns:
            Animation confirming correct prediction
        """
        if not self.prediction_indicator:
            return None
        
        checkmark = Text(
            "✓",
            font_size=32,
            color=GREEN,
            weight=BOLD
        ).next_to(self.prediction_indicator, RIGHT, buff=0.3)
        
        return AnimationGroup(
            FadeIn(checkmark, scale=0.5),
            self.prediction_indicator.animate.set_color(GREEN)
        )
    
    def mispredict(self):
        """
        Show misprediction and pipeline flush
        
        Returns:
            AnimationGroup showing misprediction effects
        """
        if not self.prediction_indicator:
            return None
        
        # X mark for misprediction
        cross = Text(
            "✗",
            font_size=32,
            color=RED,
            weight=BOLD
        ).next_to(self.prediction_indicator, RIGHT, buff=0.3)
        
        # Flush indicator
        flush_text = Text(
            "PIPELINE FLUSH!",
            font_size=20,
            color=RED,
            weight=BOLD
        ).next_to(cross, DOWN, buff=0.3)
        
        return AnimationGroup(
            FadeIn(cross, scale=0.5),
            self.prediction_indicator.animate.set_color(RED),
            FadeIn(flush_text, shift=DOWN * 0.2),
            lag_ratio=0.3
        )
    
    def show_speculative_path(self, direction: str = "right"):
        """
        Show speculative execution path
        
        Args:
            direction: "right" for taken, "left" for not taken
        
        Returns:
            Animation showing speculative path
        """
        shift_dir = RIGHT if direction == "right" else LEFT
        
        self.speculative_path = Arrow(
            self.get_bottom(),
            self.get_bottom() + DOWN * 0.8 + shift_dir * 0.5,
            color=YELLOW,
            stroke_width=3
        )
        
        path_label = Text(
            "Speculative",
            font_size=14,
            color=YELLOW
        ).next_to(self.speculative_path, DOWN, buff=0.1)
        
        return AnimationGroup(
            Create(self.speculative_path),
            FadeIn(path_label)
        )


class Register(VGroup):
    """
    Single CPU register visualization
    
    Visual: Named box with value (e.g., "RAX: 0x1234")
    Supports hex and decimal display
    """
    
    def __init__(
        self,
        name: str = "RAX",
        value: Union[int, str] = 0,
        display_hex: bool = True,
        width: float = 1.5,
        height: float = 0.5,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.name = name
        self.value = value
        self.display_hex = display_hex
        
        # Register box
        self.box = Rectangle(
            width=width,
            height=height,
            color=BLUE,
            stroke_width=2,
            fill_opacity=0.1
        )
        
        # Register name and value
        self._update_label()
        
        self.add(self.box, self.label)
    
    def _update_label(self):
        """Internal method to update the label text"""
        if isinstance(self.value, int):
            if self.display_hex:
                value_str = f"0x{self.value:X}"
            else:
                value_str = str(self.value)
        else:
            value_str = str(self.value)
        
        self.label = Text(
            f"{self.name}: {value_str}",
            font_size=16,
            color=WHITE
        ).move_to(self.box.get_center())
    
    def update_value(self, new_value: Union[int, str]):
        """
        Update register value
        
        Args:
            new_value: New value to store
        
        Returns:
            Animation transforming the value
        """
        old_label = self.label
        self.value = new_value
        self._update_label()
        
        new_label = self.label
        new_label.move_to(old_label.get_center())
        
        self.remove(old_label)
        self.add(new_label)
        
        return Transform(old_label, new_label)
    
    def highlight(self, color: str = YELLOW):
        """
        Highlight the register
        
        Args:
            color: Highlight color
        
        Returns:
            Animation highlighting the register
        """
        return Indicate(self, color=color, scale_factor=1.15)
    
    def flash_write(self):
        """
        Flash effect when writing to register
        
        Returns:
            Flash animation
        """
        return Flash(self.box, color=GREEN, line_length=0.2, flash_radius=0.3)


class RegisterFile(VGroup):
    """
    Multiple CPU registers arranged in a grid
    
    Displays common x86-64 registers: RAX, RBX, RCX, RDX, RSP, RBP, etc.
    """
    
    def __init__(
        self,
        registers: Optional[List[str]] = None,
        initial_values: Optional[dict] = None,
        columns: int = 2,
        spacing: float = 0.2,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        # Default x86-64 general-purpose registers
        self.register_names = registers or [
            "RAX", "RBX", "RCX", "RDX",
            "RSI", "RDI", "RSP", "RBP"
        ]
        
        self.initial_values = initial_values or {}
        self.registers = {}
        self.columns = columns
        
        # Create register grid
        for i, reg_name in enumerate(self.register_names):
            value = self.initial_values.get(reg_name, 0)
            
            reg = Register(
                name=reg_name,
                value=value,
                display_hex=True
            )
            
            # Position in grid
            row = i // columns
            col = i % columns
            
            if i == 0:
                # First register stays at origin (will center later)
                pass
            elif col == 0:
                # First in row, below previous row
                ref_reg = self.registers[self.register_names[i - columns]]
                reg.next_to(ref_reg, DOWN, buff=spacing)
            else:
                # Next in same row
                ref_reg = self.registers[self.register_names[i - 1]]
                reg.next_to(ref_reg, RIGHT, buff=spacing)
            
            self.registers[reg_name] = reg
            self.add(reg)
    
    def highlight_register(self, register_name: str, color: str = YELLOW):
        """
        Highlight a specific register
        
        Args:
            register_name: Name of register to highlight
            color: Highlight color
        
        Returns:
            Animation highlighting the register
        """
        if register_name in self.registers:
            return self.registers[register_name].highlight(color)
        return None
    
    def update_register(self, register_name: str, value: Union[int, str]):
        """
        Update a register's value
        
        Args:
            register_name: Name of register to update
            value: New value
        
        Returns:
            Animation updating the register
        """
        if register_name in self.registers:
            return self.registers[register_name].update_value(value)
        return None
    
    def flash_write_register(self, register_name: str):
        """
        Flash effect when writing to a register
        
        Args:
            register_name: Name of register
        
        Returns:
            Flash animation
        """
        if register_name in self.registers:
            return self.registers[register_name].flash_write()
        return None
    
    def get_register(self, register_name: str) -> Optional[Register]:
        """
        Get register object by name
        
        Args:
            register_name: Name of register
        
        Returns:
            Register object or None
        """
        return self.registers.get(register_name)


class InstructionFetch(VGroup):
    """
    Detailed instruction fetch stage visualization
    
    Shows: Program Counter → Memory → Instruction (opcode + operands)
    Visualizes the fetch-decode details
    """
    
    def __init__(
        self,
        initial_pc: int = 0x1000,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.pc_value = initial_pc
        
        # Program Counter (PC/RIP)
        pc_label = Text(
            "PC (RIP)",
            font_size=18,
            color=BLUE,
            weight=BOLD
        )
        
        self.pc_box = Rectangle(
            width=1.5,
            height=0.5,
            color=BLUE,
            stroke_width=2
        ).next_to(pc_label, DOWN, buff=0.2)
        
        self.pc_text = Text(
            f"0x{self.pc_value:X}",
            font_size=16,
            color=WHITE
        ).move_to(self.pc_box.get_center())
        
        pc_group = VGroup(pc_label, self.pc_box, self.pc_text)
        self.add(pc_group)
        
        # Arrow to memory
        self.fetch_arrow = Arrow(
            self.pc_box.get_bottom(),
            self.pc_box.get_bottom() + DOWN * 1.0,
            color=GREEN,
            stroke_width=3
        )
        self.add(self.fetch_arrow)
        
        # Memory location
        mem_label = Text(
            "Memory",
            font_size=16,
            color=GRAY
        ).next_to(self.fetch_arrow, DOWN, buff=0.1)
        
        self.mem_box = Rectangle(
            width=2.0,
            height=0.6,
            color=WHITE,
            stroke_width=2
        ).next_to(mem_label, DOWN, buff=0.2)
        
        self.instruction_text = None
        
        mem_group = VGroup(mem_label, self.mem_box)
        self.add(mem_group)
        
        # Instruction breakdown (opcode + operands)
        self.opcode_label = None
        self.operands_label = None
    
    def fetch_from_address(self, address: Optional[int] = None, instruction: str = "ADD RAX, RBX"):
        """
        Fetch instruction from memory address
        
        Args:
            address: Memory address (uses PC if None)
            instruction: Instruction to fetch
        
        Returns:
            Animation showing fetch operation
        """
        fetch_addr = address or self.pc_value
        
        # Update PC if needed
        if address:
            self.pc_value = address
            new_pc = Text(
                f"0x{self.pc_value:X}",
                font_size=16,
                color=WHITE
            ).move_to(self.pc_text.get_center())
            pc_anim = Transform(self.pc_text, new_pc)
        else:
            pc_anim = None
        
        # Show instruction appearing in memory
        self.instruction_text = Text(
            instruction,
            font_size=14,
            color=YELLOW,
            weight=BOLD
        ).move_to(self.mem_box.get_center())
        
        # Animate arrow glow
        arrow_glow = self.fetch_arrow.animate.set_color(YELLOW)
        
        anims = [
            FadeIn(self.instruction_text, shift=DOWN * 0.2),
            arrow_glow
        ]
        
        if pc_anim:
            anims.insert(0, pc_anim)
        
        return AnimationGroup(*anims, lag_ratio=0.2)
    
    def increment_pc(self, increment: int = 4):
        """
        Increment program counter
        
        Args:
            increment: Bytes to increment (default 4 for 32-bit instruction)
        
        Returns:
            Animation showing PC increment
        """
        self.pc_value += increment
        
        new_pc = Text(
            f"0x{self.pc_value:X}",
            font_size=16,
            color=WHITE
        ).move_to(self.pc_text.get_center())
        
        return AnimationGroup(
            Transform(self.pc_text, new_pc),
            Flash(self.pc_box, color=GREEN, line_length=0.15)
        )
    
    def show_opcode_operands(self, opcode: str = "ADD", operands: str = "RAX, RBX"):
        """
        Break down instruction into opcode and operands
        
        Args:
            opcode: Operation code
            operands: Operand string
        
        Returns:
            Animation showing instruction breakdown
        """
        # Opcode box
        opcode_box = Rectangle(
            width=0.8,
            height=0.4,
            color=BLUE,
            stroke_width=2
        ).next_to(self.mem_box, DOWN, buff=0.5).shift(LEFT * 0.6)
        
        self.opcode_label = Text(
            opcode,
            font_size=14,
            color=BLUE,
            weight=BOLD
        ).move_to(opcode_box.get_center())
        
        opcode_title = Text(
            "Opcode",
            font_size=12,
            color=GRAY
        ).next_to(opcode_box, UP, buff=0.1)
        
        # Operands box
        operands_box = Rectangle(
            width=1.4,
            height=0.4,
            color=GREEN,
            stroke_width=2
        ).next_to(opcode_box, RIGHT, buff=0.3)
        
        self.operands_label = Text(
            operands,
            font_size=14,
            color=GREEN,
            weight=BOLD
        ).move_to(operands_box.get_center())
        
        operands_title = Text(
            "Operands",
            font_size=12,
            color=GRAY
        ).next_to(operands_box, UP, buff=0.1)
        
        breakdown = VGroup(
            opcode_box, self.opcode_label, opcode_title,
            operands_box, self.operands_label, operands_title
        )
        
        self.add(breakdown)
        
        return FadeIn(breakdown, shift=DOWN * 0.3)
