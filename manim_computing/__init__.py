"""
manim_computing - Computing visualization components for Manim

Provides reusable components for visualizing:
- Memory (RAM, cache, memory hierarchy)
- CPU (pipelines, registers, execution)
- Networks (packets, protocols, routing)
- OS internals (processes, interrupts, scheduling)
- Hardware (SSD, disk, peripherals)
"""

from .memory import (
    MemoryCell,
    MemoryCellArray,
    MemoryHierarchy,
    CacheLine,
    PasswordInRAM,
)

from .cpu import (
    CPUPipeline,
    Register,
    RegisterFile,
    InstructionFetch,
    BranchPredictor,
)

from .network import (
    NetworkPacket,
    TCPHeader,
    TCPHandshake,
    RouterHop,
    PacketJourney,
)

from .os_internals import (
    ProcessBox,
    ProcessTree,
    InterruptSignal,
    ContextSwitch,
    Scheduler,
)

from .hardware import (
    SSDCell,
    DiskPlatter,
    KeyboardMatrix,
    HardwareInterrupt,
)

__all__ = [
    # Memory
    "MemoryCell",
    "MemoryCellArray",
    "MemoryHierarchy",
    "CacheLine",
    "PasswordInRAM",
    # CPU
    "CPUPipeline",
    "Register",
    "RegisterFile",
    "InstructionFetch",
    "BranchPredictor",
    # Network
    "NetworkPacket",
    "TCPHeader",
    "TCPHandshake",
    "RouterHop",
    "PacketJourney",
    # OS
    "ProcessBox",
    "ProcessTree",
    "InterruptSignal",
    "ContextSwitch",
    "Scheduler",
    # Hardware
    "SSDCell",
    "DiskPlatter",
    "KeyboardMatrix",
    "HardwareInterrupt",
]

__version__ = "0.1.0"
