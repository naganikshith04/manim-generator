#!/usr/bin/env python3
"""
Test file demonstrating CPU visualization components
(Requires manim to be installed: pip install manim)
"""

from manim import *
from manim_computing.cpu import (
    CPUPipeline,
    BranchPredictor,
    Register,
    RegisterFile,
    InstructionFetch
)


class TestCPUPipeline(Scene):
    """Test CPUPipeline component"""
    
    def construct(self):
        # Create 5-stage pipeline
        pipeline = CPUPipeline()
        self.play(Create(pipeline))
        self.wait()
        
        # Fetch instruction
        self.play(pipeline.fetch_instruction("ADD R1, R2"))
        self.wait()
        
        # Highlight fetch stage
        self.play(pipeline.highlight_stage(0))
        self.wait()
        
        # Move through decode
        self.play(pipeline.decode())
        self.play(pipeline.highlight_stage(1))
        self.wait()
        
        # Move through execute
        self.play(pipeline.execute())
        self.play(pipeline.highlight_stage(2))
        self.wait()
        
        # Alternative: flow through entire pipeline
        self.play(FadeOut(pipeline.current_instruction))
        self.wait()
        self.play(pipeline.flow_through("MUL R3, R4"))
        self.wait()


class TestBranchPredictor(Scene):
    """Test BranchPredictor component"""
    
    def construct(self):
        predictor = BranchPredictor(prediction_table_size=4)
        self.play(Create(predictor))
        self.wait()
        
        # Predict taken
        self.play(predictor.predict(taken=True, entry_index=0))
        self.wait()
        
        # Show speculative path
        self.play(predictor.show_speculative_path("right"))
        self.wait()
        
        # Correct prediction
        self.play(predictor.correct_prediction())
        self.wait(2)
        
        # New prediction
        self.play(FadeOut(predictor))
        predictor2 = BranchPredictor(prediction_table_size=4)
        self.play(Create(predictor2))
        self.play(predictor2.predict(taken=True, entry_index=1))
        self.wait()
        
        # Misprediction!
        self.play(predictor2.mispredict())
        self.wait(2)


class TestRegisters(Scene):
    """Test Register and RegisterFile components"""
    
    def construct(self):
        # Single register
        reg = Register("RAX", 0x1234, display_hex=True)
        reg.shift(UP * 2)
        self.play(Create(reg))
        self.wait()
        
        # Update value
        self.play(reg.update_value(0xABCD))
        self.wait()
        
        # Highlight
        self.play(reg.highlight(YELLOW))
        self.wait()
        
        # Flash write
        self.play(reg.flash_write())
        self.wait()
        
        self.play(FadeOut(reg))
        
        # Register file
        reg_file = RegisterFile(
            initial_values={
                "RAX": 0x1000,
                "RBX": 0x2000,
                "RCX": 0x0,
            }
        )
        self.play(Create(reg_file))
        self.wait()
        
        # Highlight specific register
        self.play(reg_file.highlight_register("RAX", YELLOW))
        self.wait()
        
        # Update register
        self.play(reg_file.update_register("RCX", 0x5555))
        self.wait()
        
        # Flash write
        self.play(reg_file.flash_write_register("RCX"))
        self.wait()


class TestInstructionFetch(Scene):
    """Test InstructionFetch component"""
    
    def construct(self):
        fetch = InstructionFetch(initial_pc=0x1000)
        self.play(Create(fetch))
        self.wait()
        
        # Fetch instruction
        self.play(fetch.fetch_from_address(instruction="ADD RAX, RBX"))
        self.wait()
        
        # Show opcode/operands breakdown
        self.play(fetch.show_opcode_operands("ADD", "RAX, RBX"))
        self.wait()
        
        # Increment PC
        self.play(fetch.increment_pc(4))
        self.wait()
        
        # Fetch next instruction
        self.play(fetch.fetch_from_address(instruction="SUB RCX, RDX"))
        self.wait()


class CompleteCPUDemo(Scene):
    """Complete demo combining multiple components"""
    
    def construct(self):
        # Title
        title = Text("CPU Visualization Demo", font_size=32)
        self.play(Write(title))
        self.wait()
        self.play(FadeOut(title))
        
        # Create components
        pipeline = CPUPipeline().scale(0.7).shift(UP * 1.5)
        reg_file = RegisterFile(columns=2).scale(0.6).shift(DOWN * 1.5)
        
        self.play(
            Create(pipeline),
            Create(reg_file)
        )
        self.wait()
        
        # Execute instruction sequence
        # 1. Fetch ADD
        self.play(pipeline.fetch_instruction("ADD RAX, RBX"))
        self.play(pipeline.highlight_stage(0))
        self.wait()
        
        # 2. Decode
        self.play(pipeline.decode())
        self.play(pipeline.highlight_stage(1))
        self.play(reg_file.highlight_register("RAX"))
        self.wait()
        
        # 3. Execute
        self.play(pipeline.execute())
        self.play(pipeline.highlight_stage(2))
        self.play(reg_file.update_register("RAX", 0x3000))
        self.wait()
        
        self.wait(2)


if __name__ == "__main__":
    # To render:
    # manim -pql test_cpu_components.py TestCPUPipeline
    # manim -pql test_cpu_components.py TestBranchPredictor
    # manim -pql test_cpu_components.py TestRegisters
    # manim -pql test_cpu_components.py TestInstructionFetch
    # manim -pql test_cpu_components.py CompleteCPUDemo
    pass
