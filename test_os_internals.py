"""
Test/Example usage of os_internals components

Demonstrates all 5 OS visualization classes for computing education shorts
"""

from manim import *
from manim_computing.os_internals import (
    ProcessBox,
    ProcessTree,
    InterruptSignal,
    ContextSwitch,
    Scheduler,
)


class TestProcessBox(Scene):
    """Test ProcessBox state transitions"""
    def construct(self):
        # Create process
        process = ProcessBox(pid=1234, name="myapp", state="Ready")
        self.play(FadeIn(process))
        self.wait()
        
        # State transitions
        self.play(process.set_state("Running"))
        self.wait()
        self.play(process.highlight())
        self.wait()
        self.play(process.set_state("Blocked"))
        self.wait()


class TestProcessTree(Scene):
    """Test ProcessTree with fork operation"""
    def construct(self):
        # Create tree with init
        tree = ProcessTree(root_pid=1, root_name="init")
        self.play(FadeIn(tree))
        self.wait()
        
        # Add children
        self.play(tree.add_child(parent_pid=1, child_pid=100, child_name="bash"))
        self.wait()
        self.play(tree.add_child(parent_pid=1, child_pid=200, child_name="sshd"))
        self.wait()
        
        # Fork operation
        self.play(tree.animate_fork(parent_pid=100, child_pid=101, child_name="ls"))
        self.wait()


class TestInterruptSignal(Scene):
    """Test hardware interrupt handling"""
    def construct(self):
        # Create interrupt visualization
        interrupt = InterruptSignal(interrupt_number=0, interrupt_name="Keyboard")
        self.play(FadeIn(interrupt))
        self.wait()
        
        # Trigger interrupt
        self.play(interrupt.trigger_interrupt())
        self.wait()
        
        # Handle interrupt
        self.play(interrupt.handle_interrupt())
        self.wait()
        
        # Save context
        self.play(interrupt.save_context())
        self.wait()


class TestContextSwitch(Scene):
    """Test context switch between processes"""
    def construct(self):
        # Create context switch visualization
        ctx_switch = ContextSwitch(process_a_pid=100, process_b_pid=200)
        self.play(FadeIn(ctx_switch))
        self.wait()
        
        # Perform context switch
        self.play(ctx_switch.animate_switch(from_pid=100, to_pid=200))
        self.wait()
        
        # Switch back
        self.play(ctx_switch.animate_switch(from_pid=200, to_pid=100))
        self.wait()


class TestScheduler(Scene):
    """Test OS scheduler with round-robin"""
    def construct(self):
        # Create scheduler
        scheduler = Scheduler(time_slice_ms=10)
        self.play(FadeIn(scheduler))
        self.wait()
        
        # Add processes to queue
        self.play(scheduler.enqueue_process(pid=101, name="process1"))
        self.wait(0.5)
        self.play(scheduler.enqueue_process(pid=102, name="process2"))
        self.wait(0.5)
        self.play(scheduler.enqueue_process(pid=103, name="process3"))
        self.wait()
        
        # Schedule first process
        self.play(scheduler.schedule_next())
        self.wait()
        
        # Round-robin cycle
        self.play(scheduler.animate_round_robin())
        self.wait()
        self.play(scheduler.animate_round_robin())
        self.wait()


# Combined demonstration
class OSInternalsDemo(Scene):
    """Combined demonstration of OS concepts"""
    def construct(self):
        title = Text("OS Internals Visualization", font_size=36)
        self.play(Write(title))
        self.wait()
        self.play(FadeOut(title))
        
        # Demo 1: Process states
        subtitle = Text("Process States", font_size=24).to_edge(UP)
        self.play(FadeIn(subtitle))
        
        processes = VGroup(
            ProcessBox(101, "app1", "Running"),
            ProcessBox(102, "app2", "Ready"),
            ProcessBox(103, "app3", "Blocked"),
        ).arrange(RIGHT, buff=0.5)
        
        self.play(FadeIn(processes))
        self.wait(2)
        self.play(FadeOut(processes), FadeOut(subtitle))
        
        # Demo 2: Interrupt
        subtitle = Text("Hardware Interrupt", font_size=24).to_edge(UP)
        self.play(FadeIn(subtitle))
        
        interrupt = InterruptSignal(interrupt_number=1, interrupt_name="Keyboard")
        self.play(FadeIn(interrupt))
        self.play(interrupt.trigger_interrupt())
        self.play(interrupt.handle_interrupt())
        self.wait()
        self.play(FadeOut(interrupt), FadeOut(subtitle))
        
        # Demo 3: Context switch
        subtitle = Text("Context Switch", font_size=24).to_edge(UP)
        self.play(FadeIn(subtitle))
        
        ctx = ContextSwitch(100, 200)
        ctx.scale(0.6)
        self.play(FadeIn(ctx))
        self.play(ctx.animate_switch(100, 200))
        self.wait()
        self.play(FadeOut(ctx), FadeOut(subtitle))
        
        # End
        end_text = Text("OS Internals Complete!", font_size=28)
        self.play(Write(end_text))
        self.wait(2)
