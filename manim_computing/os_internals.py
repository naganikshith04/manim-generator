"""
OS internals visualization components

Provides components for visualizing:
- Process states and lifecycle
- Process trees and fork operations
- Hardware interrupts and interrupt handling
- Context switches between processes
- OS scheduling algorithms
"""

from manim import *
from typing import List, Optional, Dict


class ProcessBox(VGroup):
    """
    Single process visualization with PID, name, and state
    
    Visual: Box with process info and color-coded state
    States: Running (GREEN), Ready (YELLOW), Blocked (RED), Zombie (GRAY)
    """
    
    # State colors
    STATE_COLORS = {
        "Running": GREEN,
        "Ready": YELLOW,
        "Blocked": RED,
        "Zombie": GRAY,
    }
    
    def __init__(
        self,
        pid: int,
        name: str = "process",
        state: str = "Ready",
        width: float = 2.0,
        height: float = 1.0,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.pid = pid
        self.name = name
        self.state = state
        self.width = width
        self.height = height
        
        # Main process box
        self.box = Rectangle(
            width=width,
            height=height,
            color=self.STATE_COLORS.get(state, WHITE),
            fill_opacity=0.2,
            stroke_width=3
        )
        
        # PID label (top)
        self.pid_text = Text(
            f"PID: {pid}",
            font_size=18,
            color=WHITE
        ).move_to(self.box.get_center() + UP * 0.25)
        
        # Process name (middle)
        self.name_text = Text(
            name,
            font_size=16,
            color=WHITE
        ).move_to(self.box.get_center())
        
        # State label (bottom)
        self.state_text = Text(
            state,
            font_size=14,
            color=self.STATE_COLORS.get(state, WHITE)
        ).move_to(self.box.get_center() + DOWN * 0.25)
        
        self.add(self.box, self.pid_text, self.name_text, self.state_text)
    
    def set_state(self, new_state: str, animate: bool = True):
        """Change process state with color update"""
        self.state = new_state
        new_color = self.STATE_COLORS.get(new_state, WHITE)
        
        new_box = self.box.copy()
        new_box.set_color(new_color)
        
        new_state_text = Text(
            new_state,
            font_size=14,
            color=new_color
        ).move_to(self.state_text.get_center())
        
        if animate:
            return AnimationGroup(
                Transform(self.box, new_box),
                Transform(self.state_text, new_state_text)
            )
        else:
            self.remove(self.box, self.state_text)
            self.box = new_box
            self.state_text = new_state_text
            self.add(self.box, self.state_text)
            return None
    
    def highlight(self, color: str = YELLOW, scale: float = 1.15):
        """Highlight the process box"""
        return Indicate(self, color=color, scale_factor=scale)
    
    def flash_running(self):
        """Flash effect when process starts running"""
        return Flash(self, color=GREEN, flash_radius=0.8)


class ProcessTree(VGroup):
    """
    Process hierarchy tree visualization
    
    Shows parent-child relationships with PIDs and names
    Supports fork operation animation
    """
    
    def __init__(
        self,
        root_pid: int = 1,
        root_name: str = "init",
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.processes: Dict[int, ProcessBox] = {}
        self.edges: Dict[int, List[Line]] = {}  # parent_pid -> [edges to children]
        
        # Create root process
        self.root = ProcessBox(
            pid=root_pid,
            name=root_name,
            state="Running",
            width=1.8,
            height=0.8
        )
        self.processes[root_pid] = self.root
        self.edges[root_pid] = []
        self.add(self.root)
    
    def add_child(
        self,
        parent_pid: int,
        child_pid: int,
        child_name: str = "child",
        child_state: str = "Ready",
        animate: bool = True
    ):
        """Add a child process to the tree"""
        if parent_pid not in self.processes:
            return None
        
        parent = self.processes[parent_pid]
        
        # Create child process
        child = ProcessBox(
            pid=child_pid,
            name=child_name,
            state=child_state,
            width=1.8,
            height=0.8
        )
        
        # Position child below parent
        num_siblings = len(self.edges.get(parent_pid, []))
        x_offset = (num_siblings - 0.5) * 2.2
        child.next_to(parent, DOWN, buff=1.2)
        child.shift(RIGHT * x_offset)
        
        # Create edge from parent to child
        edge = Line(
            parent.get_bottom(),
            child.get_top(),
            color=BLUE,
            stroke_width=2
        )
        
        self.processes[child_pid] = child
        if parent_pid not in self.edges:
            self.edges[parent_pid] = []
        self.edges[parent_pid].append(edge)
        
        if child_pid not in self.edges:
            self.edges[child_pid] = []
        
        self.add(edge, child)
        
        if animate:
            return AnimationGroup(
                Create(edge),
                FadeIn(child, shift=UP * 0.3)
            )
        return None
    
    def highlight_process(self, pid: int, color: str = YELLOW):
        """Highlight a specific process in the tree"""
        if pid in self.processes:
            return self.processes[pid].highlight(color)
        return None
    
    def animate_fork(self, parent_pid: int, child_pid: int, child_name: str = "fork"):
        """
        Animate fork operation: highlight parent, create child, show duplication
        """
        if parent_pid not in self.processes:
            return None
        
        parent = self.processes[parent_pid]
        
        # 1. Highlight parent
        highlight = parent.highlight(color=GREEN)
        
        # 2. Create child (copy of parent)
        child_creation = self.add_child(
            parent_pid=parent_pid,
            child_pid=child_pid,
            child_name=child_name,
            child_state="Ready",
            animate=True
        )
        
        return Succession(highlight, child_creation)


class InterruptSignal(VGroup):
    """
    Hardware interrupt visualization
    
    Shows interrupt signal from hardware to CPU with vector table
    """
    
    def __init__(
        self,
        interrupt_number: int = 0,
        interrupt_name: str = "Keyboard",
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.interrupt_number = interrupt_number
        self.interrupt_name = interrupt_name
        
        # Hardware source (left)
        self.hardware = Rectangle(
            width=1.5,
            height=1.0,
            color=ORANGE,
            fill_opacity=0.3
        )
        hw_label = Text(
            interrupt_name,
            font_size=16,
            color=ORANGE
        ).move_to(self.hardware.get_center())
        self.hardware_group = VGroup(self.hardware, hw_label)
        
        # CPU (right)
        self.cpu = Rectangle(
            width=1.5,
            height=1.5,
            color=BLUE,
            fill_opacity=0.3
        ).shift(RIGHT * 4)
        cpu_label = Text(
            "CPU",
            font_size=18,
            color=BLUE
        ).move_to(self.cpu.get_center())
        self.cpu_group = VGroup(self.cpu, cpu_label)
        
        # Interrupt vector table (inside CPU)
        self.ivt_text = Text(
            f"IVT[{interrupt_number}]",
            font_size=12,
            color=YELLOW
        ).next_to(cpu_label, DOWN, buff=0.2)
        
        self.add(self.hardware_group, self.cpu_group, self.ivt_text)
    
    def trigger_interrupt(self):
        """Animate interrupt signal from hardware to CPU"""
        # Lightning bolt / signal arrow
        signal = Arrow(
            self.hardware.get_right(),
            self.cpu.get_left(),
            color=RED,
            stroke_width=6,
            buff=0.1
        )
        
        # Signal label
        signal_label = Text(
            f"INT {self.interrupt_number}",
            font_size=14,
            color=RED
        ).next_to(signal, UP, buff=0.1)
        
        return AnimationGroup(
            GrowArrow(signal),
            FadeIn(signal_label, shift=RIGHT * 0.5),
            Flash(self.hardware, color=RED)
        )
    
    def handle_interrupt(self):
        """Animate CPU handling the interrupt (IVT lookup)"""
        return AnimationGroup(
            Indicate(self.ivt_text, color=YELLOW, scale_factor=1.3),
            Flash(self.cpu, color=YELLOW)
        )
    
    def save_context(self):
        """Show CPU context save operation"""
        context_box = Rectangle(
            width=1.2,
            height=0.4,
            color=GREEN,
            fill_opacity=0.5
        ).next_to(self.cpu, DOWN, buff=0.3)
        
        context_label = Text(
            "Context Saved",
            font_size=12,
            color=GREEN
        ).move_to(context_box.get_center())
        
        context = VGroup(context_box, context_label)
        
        return FadeIn(context, shift=DOWN * 0.2)


class ContextSwitch(VGroup):
    """
    Process context switch visualization
    
    Shows two processes side-by-side with register state, TLB, and cache
    Animates state save and restore
    """
    
    def __init__(
        self,
        process_a_pid: int = 100,
        process_b_pid: int = 200,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        # Process A (left)
        self.process_a = ProcessBox(
            pid=process_a_pid,
            name="Process A",
            state="Running",
            width=2.0,
            height=1.2
        ).shift(LEFT * 3)
        
        # Process B (right)
        self.process_b = ProcessBox(
            pid=process_b_pid,
            name="Process B",
            state="Ready",
            width=2.0,
            height=1.2
        ).shift(RIGHT * 3)
        
        # Register state for Process A
        self.registers_a = self._create_register_dump("A").next_to(
            self.process_a, DOWN, buff=0.5
        )
        
        # Register state for Process B
        self.registers_b = self._create_register_dump("B").next_to(
            self.process_b, DOWN, buff=0.5
        )
        
        # CPU in center
        self.cpu_box = Rectangle(
            width=1.5,
            height=1.5,
            color=BLUE,
            fill_opacity=0.3
        ).shift(UP * 0.5)
        cpu_label = Text("CPU", font_size=18, color=BLUE).move_to(
            self.cpu_box.get_center()
        )
        self.cpu = VGroup(self.cpu_box, cpu_label)
        
        # TLB/Cache indicators
        self.tlb_label = Text(
            "TLB: A",
            font_size=12,
            color=GREEN
        ).next_to(self.cpu, DOWN, buff=0.2)
        
        self.add(
            self.process_a,
            self.process_b,
            self.registers_a,
            self.registers_b,
            self.cpu,
            self.tlb_label
        )
    
    def _create_register_dump(self, label: str) -> VGroup:
        """Create a visual representation of CPU registers"""
        box = Rectangle(
            width=1.8,
            height=0.8,
            color=GRAY,
            fill_opacity=0.2
        )
        text = Text(
            f"Registers ({label})\nPC, SP, R0-R7",
            font_size=10,
            color=GRAY
        ).move_to(box.get_center())
        return VGroup(box, text)
    
    def save_context(self, process_pid: int):
        """Animate saving context from CPU to process"""
        if process_pid == self.process_a.pid:
            target = self.registers_a
            process = self.process_a
        else:
            target = self.registers_b
            process = self.process_b
        
        # Arrow from CPU to registers
        arrow = Arrow(
            self.cpu.get_bottom(),
            target.get_top(),
            color=YELLOW,
            buff=0.1
        )
        
        return AnimationGroup(
            GrowArrow(arrow),
            Indicate(target, color=YELLOW),
            FadeOut(arrow, run_time=0.5)
        )
    
    def restore_context(self, process_pid: int):
        """Animate restoring context from process to CPU"""
        if process_pid == self.process_a.pid:
            source = self.registers_a
            process = self.process_a
            tlb_text = "TLB: A"
        else:
            source = self.registers_b
            process = self.process_b
            tlb_text = "TLB: B"
        
        # Arrow from registers to CPU
        arrow = Arrow(
            source.get_top(),
            self.cpu.get_bottom(),
            color=GREEN,
            buff=0.1
        )
        
        # Update TLB
        new_tlb = Text(
            tlb_text,
            font_size=12,
            color=GREEN
        ).move_to(self.tlb_label.get_center())
        
        return AnimationGroup(
            GrowArrow(arrow),
            Indicate(source, color=GREEN),
            Transform(self.tlb_label, new_tlb),
            FadeOut(arrow, run_time=0.5)
        )
    
    def flush_tlb(self):
        """Animate TLB flush (cache invalidation)"""
        flash_box = Rectangle(
            width=1.8,
            height=0.4,
            color=RED,
            fill_opacity=0.3
        ).move_to(self.tlb_label.get_center())
        
        return AnimationGroup(
            Flash(self.tlb_label, color=RED),
            FadeIn(flash_box, run_time=0.3),
            FadeOut(flash_box, run_time=0.3)
        )
    
    def animate_switch(self, from_pid: int, to_pid: int):
        """
        Complete context switch animation:
        1. Save current context
        2. Flush TLB
        3. Restore new context
        4. Update process states
        """
        # Determine processes
        if from_pid == self.process_a.pid:
            from_proc = self.process_a
            to_proc = self.process_b
        else:
            from_proc = self.process_b
            to_proc = self.process_a
        
        return Succession(
            self.save_context(from_pid),
            self.flush_tlb(),
            from_proc.set_state("Ready"),
            self.restore_context(to_pid),
            to_proc.set_state("Running")
        )


class Scheduler(VGroup):
    """
    OS scheduler visualization with run queue
    
    Shows priority levels, ready queue, and running process
    Supports round-robin and priority scheduling animations
    """
    
    def __init__(
        self,
        time_slice_ms: int = 10,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.time_slice_ms = time_slice_ms
        self.ready_queue: List[ProcessBox] = []
        self.running_process: Optional[ProcessBox] = None
        
        # CPU box (top center)
        self.cpu_box = Rectangle(
            width=2.5,
            height=1.0,
            color=BLUE,
            fill_opacity=0.3
        ).shift(UP * 2)
        cpu_label = Text("CPU (Running)", font_size=16, color=BLUE).move_to(
            self.cpu_box.get_center()
        )
        self.cpu = VGroup(self.cpu_box, cpu_label)
        
        # Ready queue label
        self.queue_label = Text(
            "Ready Queue",
            font_size=18,
            color=YELLOW
        ).shift(UP * 0.5)
        
        # Time slice indicator
        self.time_slice_text = Text(
            f"Time Slice: {time_slice_ms}ms",
            font_size=14,
            color=GREEN
        ).next_to(self.cpu, RIGHT, buff=0.5)
        
        self.add(self.cpu, self.queue_label, self.time_slice_text)
    
    def enqueue_process(
        self,
        pid: int,
        name: str = "process",
        priority: int = 0,
        animate: bool = True
    ):
        """Add a process to the ready queue"""
        process = ProcessBox(
            pid=pid,
            name=name,
            state="Ready",
            width=1.8,
            height=0.7
        )
        
        # Position in queue
        if len(self.ready_queue) == 0:
            process.next_to(self.queue_label, DOWN, buff=0.5)
        else:
            process.next_to(self.ready_queue[-1], DOWN, buff=0.2)
        
        self.ready_queue.append(process)
        self.add(process)
        
        if animate:
            return FadeIn(process, shift=UP * 0.3)
        return None
    
    def schedule_next(self, algorithm: str = "round-robin"):
        """
        Schedule next process from queue
        
        algorithm: "round-robin" or "priority"
        """
        if len(self.ready_queue) == 0:
            return None
        
        # Get next process (always first in queue for now)
        next_process = self.ready_queue.pop(0)
        
        # Shift remaining queue up
        shift_anims = []
        for proc in self.ready_queue:
            shift_anims.append(proc.animate.shift(UP * 0.9))
        
        # Move process to CPU
        target_pos = self.cpu.get_center()
        move_to_cpu = next_process.animate.move_to(target_pos)
        
        # Update state
        state_change = next_process.set_state("Running")
        
        # Save as running process
        old_running = self.running_process
        self.running_process = next_process
        
        animations = [move_to_cpu]
        if state_change:
            animations.append(state_change)
        if shift_anims:
            animations.extend(shift_anims)
        
        return AnimationGroup(*animations)
    
    def preempt_running(self):
        """Preempt currently running process and return to queue"""
        if self.running_process is None:
            return None
        
        process = self.running_process
        
        # Update state to Ready
        state_change = process.set_state("Ready")
        
        # Move back to end of queue
        if len(self.ready_queue) == 0:
            target_pos = self.queue_label.get_center() + DOWN * 0.8
        else:
            target_pos = self.ready_queue[-1].get_center() + DOWN * 0.9
        
        move_to_queue = process.animate.move_to(target_pos)
        
        # Add back to queue
        self.ready_queue.append(process)
        self.running_process = None
        
        animations = [move_to_queue]
        if state_change:
            animations.append(state_change)
        
        return AnimationGroup(*animations)
    
    def show_time_slice_expire(self):
        """Animate time slice expiration"""
        return Flash(self.time_slice_text, color=RED)
    
    def animate_round_robin(self):
        """
        Animate one round-robin scheduling cycle:
        1. Time slice expires
        2. Preempt current process
        3. Schedule next process
        """
        return Succession(
            self.show_time_slice_expire(),
            self.preempt_running(),
            self.schedule_next("round-robin")
        )
