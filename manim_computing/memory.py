"""
Memory visualization components

Provides components for visualizing:
- RAM cells and memory addresses
- Cache lines and hierarchy (L1/L2/L3/RAM)
- Memory allocation and free operations
- Password/data persistence in RAM
"""

from manim import *
from typing import List, Optional, Union


class MemoryCell(VGroup):
    """
    A single memory cell with address and data
    
    Visual: [Address] [Data]
    Example: [0x1000] [0x41] or [0x1000] ['A']
    """
    
    def __init__(
        self,
        address: str,
        data: Union[str, int] = "",
        width: float = 1.5,
        height: float = 0.6,
        show_address: bool = True,
        address_color: str = BLUE,
        data_color: str = WHITE,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.address = address
        self.data = data
        self.width = width
        self.height = height
        
        # Address box (left side)
        if show_address:
            addr_box = Rectangle(
                width=width * 0.5,
                height=height,
                color=address_color,
                stroke_width=2
            )
            addr_text = Text(
                str(address),
                font_size=16,
                color=address_color
            ).move_to(addr_box.get_center())
            
            self.address_group = VGroup(addr_box, addr_text)
            self.add(self.address_group)
        else:
            self.address_group = None
        
        # Data box (right side)
        data_box = Rectangle(
            width=width * (0.5 if show_address else 1.0),
            height=height,
            color=WHITE,
            stroke_width=2
        )
        
        if show_address:
            data_box.next_to(self.address_group, RIGHT, buff=0)
        
        self.data_text = Text(
            str(data),
            font_size=20,
            color=data_color
        ).move_to(data_box.get_center())
        
        self.data_group = VGroup(data_box, self.data_text)
        self.add(self.data_group)
    
    def update_data(self, new_data: Union[str, int], animate: bool = True):
        """Update the data value in the cell"""
        self.data = new_data
        new_text = Text(str(new_data), font_size=20).move_to(
            self.data_text.get_center()
        )
        
        if animate:
            return Transform(self.data_text, new_text)
        else:
            self.remove(self.data_text)
            self.data_text = new_text
            self.add(new_text)
            return None
    
    def highlight(self, color: str = YELLOW, scale: float = 1.1):
        """Highlight the cell"""
        return Indicate(self, color=color, scale_factor=scale)
    
    def flash_delete(self):
        """Show deletion effect (address cleared, data remains)"""
        if self.address_group:
            return FadeOut(self.address_group, shift=DOWN * 0.2)
        return None


class MemoryCellArray(VGroup):
    """
    Array of memory cells arranged vertically or horizontally
    
    Similar to manim-dsa's MArray but specialized for memory addresses
    """
    
    def __init__(
        self,
        addresses: List[str],
        data: Optional[List[Union[str, int]]] = None,
        direction: np.ndarray = DOWN,
        spacing: float = 0.1,
        show_addresses: bool = True,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.addresses = addresses
        self.data = data or [""] * len(addresses)
        self.cells = []
        
        for i, (addr, val) in enumerate(zip(addresses, self.data)):
            cell = MemoryCell(
                address=addr,
                data=val,
                show_address=show_addresses
            )
            
            if i > 0:
                cell.next_to(self.cells[-1], direction, buff=spacing)
            
            self.cells.append(cell)
            self.add(cell)
    
    def get_cell(self, index: int) -> MemoryCell:
        """Get cell by index"""
        return self.cells[index]
    
    def highlight_cells(self, indices: List[int], color: str = YELLOW):
        """Highlight multiple cells"""
        anims = [self.cells[i].highlight(color) for i in indices]
        return AnimationGroup(*anims)
    
    def write_data(self, index: int, data: Union[str, int]):
        """Write data to a cell"""
        return self.cells[index].update_data(data)


class PasswordInRAM(VGroup):
    """
    Specialized visualization for "Password in RAM" concept
    
    Shows:
    1. Password string in memory cells
    2. Pointer/reference being deleted
    3. Data still present in RAM
    4. Optional: overwrite operation
    """
    
    def __init__(
        self,
        password: str = "MyPassword123",
        start_address: int = 0x1000,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.password = password
        self.start_address = start_address
        
        # Create memory cells for each character
        addresses = [
            f"0x{start_address + i:04X}"
            for i in range(len(password))
        ]
        data = list(password)
        
        self.memory_array = MemoryCellArray(
            addresses=addresses,
            data=data,
            direction=RIGHT,
            spacing=0.05,
            show_addresses=True
        )
        self.add(self.memory_array)
        
        # Pointer label (above memory)
        self.pointer = Text(
            "password_ptr",
            font_size=20,
            color=GREEN
        ).next_to(self.memory_array, UP, buff=0.5)
        
        # Arrow from pointer to first cell
        self.arrow = Arrow(
            self.pointer.get_bottom(),
            self.memory_array.cells[0].get_top(),
            color=GREEN,
            buff=0.1
        )
        
        self.add(self.pointer, self.arrow)
    
    def animate_delete_pointer(self):
        """Simulate deleting the pointer (address forgotten)"""
        return AnimationGroup(
            FadeOut(self.pointer, shift=UP * 0.3),
            FadeOut(self.arrow, shift=UP * 0.3)
        )
    
    def show_data_still_exists(self):
        """Highlight that data is still in memory"""
        return self.memory_array.highlight_cells(
            range(len(self.password)),
            color=RED
        )
    
    def animate_overwrite(self, new_data: str = "X"):
        """Animate overwriting the memory"""
        anims = []
        for i in range(len(self.password)):
            anim = self.memory_array.write_data(i, new_data)
            if anim:
                anims.append(anim)
        return AnimationGroup(*anims, lag_ratio=0.1)


class CacheLine(VGroup):
    """
    Cache line visualization
    
    Shows: [Tag | Index | Offset | Data block]
    """
    
    def __init__(
        self,
        tag: str,
        index: int,
        size: int = 64,  # bytes
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.tag = tag
        self.index = index
        self.size = size
        
        # Cache line box
        box = Rectangle(width=3, height=0.5, color=BLUE)
        
        # Label
        label = Text(
            f"Line {index}: {tag}",
            font_size=16
        ).move_to(box.get_center())
        
        self.add(box, label)
    
    def hit(self):
        """Animate cache hit"""
        return Flash(self, color=GREEN, line_length=0.2)
    
    def miss(self):
        """Animate cache miss"""
        return Flash(self, color=RED, line_length=0.2)


class MemoryHierarchy(VGroup):
    """
    Memory hierarchy pyramid (L1 → L2 → L3 → RAM → Disk)
    
    Visual pyramid with size labels and access times
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        levels = [
            {"name": "L1 Cache", "size": "32KB", "time": "1ns", "color": BLUE},
            {"name": "L2 Cache", "size": "256KB", "time": "4ns", "color": GREEN},
            {"name": "L3 Cache", "size": "8MB", "time": "20ns", "color": YELLOW},
            {"name": "RAM", "size": "16GB", "time": "100ns", "color": ORANGE},
            {"name": "SSD", "size": "1TB", "time": "100μs", "color": RED},
        ]
        
        self.levels = []
        
        for i, level in enumerate(levels):
            width = 1 + i * 0.8
            height = 0.6
            
            box = Rectangle(
                width=width,
                height=height,
                color=level["color"],
                fill_opacity=0.2
            )
            
            name = Text(level["name"], font_size=18).move_to(box.get_center())
            size = Text(
                level["size"],
                font_size=14,
                color=GRAY
            ).next_to(name, DOWN, buff=0.1)
            
            level_group = VGroup(box, name, size)
            
            if i > 0:
                level_group.next_to(self.levels[-1], DOWN, buff=0.1)
            
            self.levels.append(level_group)
            self.add(level_group)
    
    def highlight_path(self, level_indices: List[int]):
        """Highlight access path through hierarchy"""
        anims = [
            Indicate(self.levels[i], color=YELLOW)
            for i in level_indices
        ]
        return Succession(*anims)
