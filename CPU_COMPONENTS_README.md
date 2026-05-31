# CPU Visualization Components

Complete implementation of CPU visualization classes for manim_computing library.

## File Location
`~/.openclaw/workspace/manim-generator/manim_computing/cpu.py`

## Components Implemented

### 1. CPUPipeline
**Purpose:** Visualize CPU pipeline stages (Fetch-Decode-Execute)

**Features:**
- Default 5-stage pipeline: Fetch, Decode, Execute, Memory, WriteBack
- Vertical layout (optimized for 1080x1920 format)
- Methods:
  - `fetch_instruction(instruction)` - Show instruction entering Fetch stage
  - `decode()` - Move instruction to Decode stage
  - `execute()` - Move instruction to Execute stage
  - `highlight_stage(stage_index, color)` - Highlight specific stage
  - `flow_through(instruction)` - Animate full pipeline flow

**Use Cases:**
- dsa_003: CPU branch prediction
- dsa_009: Compiler optimization
- dsa_025: JIT compilation

---

### 2. BranchPredictor
**Purpose:** Visualize branch prediction and speculative execution

**Features:**
- 2-bit saturating counter table visualization
- Prediction states (Strongly/Weakly Taken/Not Taken)
- Methods:
  - `predict(taken, entry_index)` - Show prediction being made
  - `correct_prediction()` - Show correct prediction (checkmark)
  - `mispredict()` - Show misprediction + pipeline flush
  - `show_speculative_path(direction)` - Visualize speculative execution

**Use Cases:**
- dsa_003: Branch prediction mechanics
- Pipeline stall visualization

---

### 3. Register
**Purpose:** Single CPU register visualization

**Features:**
- Named box with value (e.g., "RAX: 0x1234")
- Hex/decimal display toggle
- Methods:
  - `update_value(new_value)` - Animate value change
  - `highlight(color)` - Highlight register
  - `flash_write()` - Flash effect on write

**Use Cases:**
- Register operations in instruction execution
- Data flow visualization

---

### 4. RegisterFile
**Purpose:** Multiple registers arranged in grid

**Features:**
- Default x86-64 registers: RAX, RBX, RCX, RDX, RSI, RDI, RSP, RBP
- Grid layout (2 columns by default)
- Methods:
  - `highlight_register(register_name, color)` - Highlight specific register
  - `update_register(register_name, value)` - Update register value
  - `flash_write_register(register_name)` - Flash on write
  - `get_register(register_name)` - Access individual Register object

**Use Cases:**
- Full CPU state visualization
- Instruction operand highlighting
- Register allocation

---

### 5. InstructionFetch
**Purpose:** Detailed fetch stage visualization

**Features:**
- Program Counter (PC/RIP) → Memory → Instruction flow
- Opcode/operands breakdown
- Methods:
  - `fetch_from_address(address, instruction)` - Fetch from memory
  - `increment_pc(increment)` - Increment program counter
  - `show_opcode_operands(opcode, operands)` - Break down instruction

**Use Cases:**
- Instruction decode visualization
- PC increment demonstration
- Opcode explanation

---

## Code Statistics
- **Total lines:** 770
- **Classes:** 5
- **Methods:** 23 total
- **Complexity:** Similar to memory.py (~300-400 lines per major component)

## Design Patterns
- All classes inherit from `manim.VGroup`
- Consistent color scheme:
  - BLUE: Primary structures (boxes, labels)
  - GREEN: Success/correct operations
  - RED: Errors/mispredictions
  - YELLOW: Highlights/active elements
- Vertical layout prioritized for 1080x1920 format
- Methods return Animation objects for flexible composition

## Testing
Test file: `test_cpu_components.py`

Includes 5 test scenes:
1. `TestCPUPipeline` - Pipeline stage flow
2. `TestBranchPredictor` - Prediction scenarios
3. `TestRegisters` - Register operations
4. `TestInstructionFetch` - Fetch cycle
5. `CompleteCPUDemo` - Combined demo

**Run tests:**
```bash
manim -pql test_cpu_components.py TestCPUPipeline
manim -pql test_cpu_components.py CompleteCPUDemo
```

## Integration
Components follow the same patterns as `memory.py`:
- Clean docstrings
- Type hints
- Consistent parameter naming
- Animation-first design

Import example:
```python
from manim_computing.cpu import (
    CPUPipeline,
    BranchPredictor,
    Register,
    RegisterFile,
    InstructionFetch
)
```

## Topics Supported
- **dsa_003:** CPU branch prediction (score 8.3) ✓
- **dsa_009:** Compiler optimization ✓
- **dsa_025:** JIT compilation ✓

## Future Enhancements
Potential additions:
- Out-of-order execution visualization
- Superscalar pipeline (multiple instructions)
- Cache integration (combine with memory.py)
- SIMD/vector registers
- Exception/interrupt handling
