# manim_computing

**Computing visualization library for Manim**

Reusable components for animating OS, hardware, networking, and memory concepts.

## Components Built

### ✅ Memory (`memory.py`)
- `MemoryCell` - Single memory cell with address + data
- `MemoryCellArray` - Array of memory cells
- `PasswordInRAM` - Password persistence visualization (for DSA #004)
- `CacheLine` - Cache line with hit/miss animations
- `MemoryHierarchy` - L1/L2/L3/RAM/Disk pyramid

### 🚧 CPU (`cpu.py`) - TODO
- CPUPipeline
- Register, RegisterFile
- BranchPredictor

### 🚧 Network (`network.py`) - TODO
- NetworkPacket, TCPHeader
- TCPHandshake
- PacketJourney

### 🚧 OS (`os_internals.py`) - TODO
- ProcessBox, ProcessTree
- InterruptSignal
- ContextSwitch, Scheduler

### 🚧 Hardware (`hardware.py`) - TODO
- SSDCell, DiskPlatter
- KeyboardMatrix
- HardwareInterrupt

## Usage

```python
from manim import *
from manim_computing.memory import PasswordInRAM

class MyScene(Scene):
    def construct(self):
        # Create password visualization
        pwd = PasswordInRAM(
            password="MySecret",
            start_address=0x1000
        )
        
        # Animate
        self.play(Create(pwd))
        self.play(pwd.animate_delete_pointer())
        self.play(pwd.show_data_still_exists())
```

## Prototype Scene

**`dsa_004_password_in_ram.py`** - Complete 75-second Short demonstrating:
1. Password stored in memory
2. Delete operation (pointer removed)
3. Data still in RAM
4. Proper overwrite deletion

## Testing (after deps installed)

```bash
# Render preview
manim -pql dsa_004_password_in_ram.py DSA004PasswordInRAM

# High quality (Shorts format: 1080x1920, 60fps)
manim -pqh --fps 60 --resolution 1080,1920 dsa_004_password_in_ram.py DSA004PasswordInRAM
```

## Next Steps

1. Install dependencies: `./SETUP_WSL.sh`
2. Test prototype: `manim -pql dsa_004_password_in_ram.py DSA004PasswordInRAM`
3. Build remaining components (CPU, network, OS, hardware)
4. Create more DSA scene templates
