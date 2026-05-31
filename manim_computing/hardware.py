"""
Hardware visualization components

Provides components for visualizing:
- SSD flash cells with write/erase/wear operations
- Hard disk platters with sectors and fragmentation
- Keyboard matrix scanning
- Hardware interrupt flow and signaling
"""

from manim import *
from typing import List, Optional, Tuple
import numpy as np


class SSDCell(VGroup):
    """
    SSD flash cell visualization with charge levels
    
    Visual: Grid of cells showing charge states
    - Empty (erased): White/Light gray
    - Written: Blue
    - Worn: Dark gray → Red
    
    Shows write amplification (multiple cells affected per write)
    """
    
    def __init__(
        self,
        rows: int = 4,
        cols: int = 8,
        cell_size: float = 0.4,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size
        self.cells = []
        self.wear_levels = [[0 for _ in range(cols)] for _ in range(rows)]
        
        # Create grid of cells
        for r in range(rows):
            row = []
            for c in range(cols):
                cell = Square(
                    side_length=cell_size,
                    color=WHITE,
                    fill_opacity=0.1,
                    stroke_width=1
                )
                
                # Position in grid
                cell.move_to(
                    np.array([
                        c * (cell_size + 0.05) - (cols * (cell_size + 0.05)) / 2,
                        -r * (cell_size + 0.05) + (rows * (cell_size + 0.05)) / 2,
                        0
                    ])
                )
                
                row.append(cell)
                self.add(cell)
            
            self.cells.append(row)
        
        # Label
        self.label = Text("SSD Block", font_size=16).next_to(self, UP, buff=0.3)
        self.add(self.label)
    
    def write_cell(self, row: int, col: int):
        """Write data to a cell (charge it)"""
        cell = self.cells[row][col]
        self.wear_levels[row][col] += 1
        
        return cell.animate.set_fill(BLUE, opacity=0.8).set_stroke(BLUE, width=2)
    
    def erase_block(self, block_rows: Optional[List[int]] = None):
        """
        Erase entire block (SSD erases in blocks, not individual cells)
        Shows write amplification: must erase whole block to write one cell
        """
        if block_rows is None:
            block_rows = list(range(self.rows))
        
        anims = []
        for r in block_rows:
            for c in range(self.cols):
                cell = self.cells[r][c]
                self.wear_levels[r][c] += 1
                anims.append(
                    cell.animate.set_fill(GRAY, opacity=0.2).set_stroke(WHITE, width=1)
                )
        
        return AnimationGroup(*anims, lag_ratio=0.02)
    
    def show_wear(self, row: int, col: int):
        """
        Visualize wear level of a cell
        High wear → darker → red (cell wearing out)
        """
        cell = self.cells[row][col]
        wear = self.wear_levels[row][col]
        
        # Color gradient: White → Gray → Red based on wear
        if wear < 5:
            color = BLUE
            opacity = 0.3
        elif wear < 10:
            color = ORANGE
            opacity = 0.6
        else:
            color = RED
            opacity = 0.9
        
        return cell.animate.set_fill(color, opacity=opacity).set_stroke(color, width=2)
    
    def highlight_write_amplification(self, target_row: int, target_col: int):
        """
        Show write amplification: writing 1 cell requires erasing entire block
        """
        # Highlight target cell
        target = self.cells[target_row][target_col]
        
        # Highlight entire block that must be erased
        block_anims = []
        for c in range(self.cols):
            if c != target_col:
                block_anims.append(
                    self.cells[target_row][c].animate.set_stroke(YELLOW, width=3)
                )
        
        return AnimationGroup(
            target.animate.set_stroke(GREEN, width=3),
            AnimationGroup(*block_anims),
            lag_ratio=0.3
        )


class DiskPlatter(VGroup):
    """
    Hard disk platter visualization with tracks and sectors
    
    Visual: Circular disk with concentric tracks divided into sectors
    Shows: Read/write head, seek time, fragmentation
    """
    
    def __init__(
        self,
        radius: float = 2.5,
        num_tracks: int = 6,
        sectors_per_track: int = 12,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.radius = radius
        self.num_tracks = num_tracks
        self.sectors_per_track = sectors_per_track
        self.sectors = []
        
        # Create concentric tracks divided into sectors
        for track in range(num_tracks):
            track_radius = radius * (track + 1) / num_tracks
            prev_radius = radius * track / num_tracks if track > 0 else 0
            
            track_sectors = []
            for sector in range(sectors_per_track):
                angle_start = sector * 2 * PI / sectors_per_track
                angle_end = (sector + 1) * 2 * PI / sectors_per_track
                
                # Create sector as annular sector
                sector_shape = AnnularSector(
                    inner_radius=prev_radius,
                    outer_radius=track_radius,
                    angle=angle_end - angle_start,
                    start_angle=angle_start,
                    color=BLUE,
                    fill_opacity=0.1,
                    stroke_width=0.5
                )
                
                track_sectors.append(sector_shape)
                self.add(sector_shape)
            
            self.sectors.append(track_sectors)
        
        # Read/write head (arm extending from center)
        self.head_arm = Line(
            ORIGIN,
            np.array([0, radius * 0.9, 0]),
            color=RED,
            stroke_width=3
        )
        
        self.head = Triangle(color=RED, fill_opacity=1).scale(0.15)
        self.head.rotate(-PI/2)
        self.head.move_to(self.head_arm.get_end())
        
        self.add(self.head_arm, self.head)
        
        # Label
        self.label = Text("Hard Disk", font_size=16).next_to(self, DOWN, buff=0.3)
        self.add(self.label)
    
    def seek_to_sector(self, track: int, sector: int):
        """
        Animate read/write head seeking to a specific sector
        Shows mechanical movement and seek time
        """
        target_radius = self.radius * (track + 0.5) / self.num_tracks
        angle = (sector + 0.5) * 2 * PI / self.sectors_per_track
        
        # New arm position
        new_arm = Line(
            ORIGIN,
            np.array([0, self.radius * 0.9, 0]),
            color=RED,
            stroke_width=3
        ).rotate(angle, about_point=ORIGIN)
        
        new_head = Triangle(color=RED, fill_opacity=1).scale(0.15)
        new_head.rotate(-PI/2 + angle)
        new_head.move_to(new_arm.get_end())
        
        return AnimationGroup(
            Transform(self.head_arm, new_arm),
            Transform(self.head, new_head),
            rate_func=smooth,
            run_time=1.0
        )
    
    def read_sector(self, track: int, sector: int):
        """Highlight and read a sector"""
        target_sector = self.sectors[track][sector]
        
        return Succession(
            target_sector.animate.set_fill(GREEN, opacity=0.6),
            Flash(target_sector, color=GREEN, line_length=0.3),
            target_sector.animate.set_fill(BLUE, opacity=0.1)
        )
    
    def show_fragmentation(self, file_sectors: List[Tuple[int, int]], color: str = YELLOW):
        """
        Highlight scattered sectors belonging to a fragmented file
        Shows why fragmentation slows down reads (multiple seeks required)
        """
        anims = []
        for track, sector in file_sectors:
            anims.append(
                self.sectors[track][sector].animate.set_fill(color, opacity=0.7)
            )
        
        return AnimationGroup(*anims, lag_ratio=0.2)
    
    def animate_defragmentation(
        self,
        scattered: List[Tuple[int, int]],
        contiguous: List[Tuple[int, int]]
    ):
        """
        Show moving fragmented sectors to contiguous locations
        """
        # First highlight scattered (red)
        scatter_anims = [
            self.sectors[t][s].animate.set_fill(RED, opacity=0.7)
            for t, s in scattered
        ]
        
        # Then move to contiguous (green)
        contig_anims = []
        for t, s in contiguous:
            contig_anims.append(
                self.sectors[t][s].animate.set_fill(GREEN, opacity=0.7)
            )
        
        return Succession(
            AnimationGroup(*scatter_anims, lag_ratio=0.1),
            Wait(0.5),
            AnimationGroup(*contig_anims, lag_ratio=0.1)
        )


class KeyboardMatrix(VGroup):
    """
    Keyboard key matrix scanning visualization
    
    Visual: Grid representing row/column matrix of keys
    Shows: Scanning process, keypress detection, interrupt generation
    """
    
    def __init__(
        self,
        rows: int = 5,
        cols: int = 5,
        cell_size: float = 0.5,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size
        self.keys = []
        
        # Create key matrix grid
        for r in range(rows):
            row = []
            for c in range(cols):
                # Key cell
                key = Square(
                    side_length=cell_size,
                    color=WHITE,
                    fill_opacity=0.1,
                    stroke_width=2
                )
                
                # Position
                key.move_to(
                    np.array([
                        c * (cell_size + 0.1) - (cols * (cell_size + 0.1)) / 2,
                        -r * (cell_size + 0.1) + (rows * (cell_size + 0.1)) / 2,
                        0
                    ])
                )
                
                # Optional: Add letter labels for realism
                letter = Text(
                    chr(65 + r * cols + c) if (r * cols + c) < 26 else str(r * cols + c),
                    font_size=14
                ).move_to(key.get_center())
                
                key_group = VGroup(key, letter)
                row.append(key_group)
                self.add(key_group)
            
            self.keys.append(row)
        
        # Row scan lines (left side)
        self.row_lines = VGroup()
        for r in range(rows):
            line = Line(
                self.keys[r][0].get_left() + LEFT * 0.3,
                self.keys[r][0].get_left(),
                color=BLUE,
                stroke_width=2
            )
            self.row_lines.add(line)
        self.add(self.row_lines)
        
        # Column sense lines (top)
        self.col_lines = VGroup()
        for c in range(cols):
            line = Line(
                self.keys[0][c].get_top() + UP * 0.3,
                self.keys[0][c].get_top(),
                color=GREEN,
                stroke_width=2
            )
            self.col_lines.add(line)
        self.add(self.col_lines)
        
        # Label
        self.label = Text("Keyboard Matrix", font_size=16).next_to(self, DOWN, buff=0.4)
        self.add(self.label)
    
    def scan_matrix(self):
        """
        Animate matrix scanning (row-by-row)
        Show scanning signal propagating through rows
        """
        anims = []
        for r in range(self.rows):
            row_line = self.row_lines[r]
            anims.append(
                Flash(row_line, color=YELLOW, line_length=0.2, run_time=0.3)
            )
        
        return Succession(*anims)
    
    def detect_keypress(self, row: int, col: int):
        """
        Show keypress detection:
        1. Highlight row scan
        2. Highlight column sense
        3. Highlight intersection (pressed key)
        """
        key = self.keys[row][col]
        row_line = self.row_lines[row]
        col_line = self.col_lines[col]
        
        return Succession(
            Flash(row_line, color=YELLOW, line_length=0.2),
            Flash(col_line, color=YELLOW, line_length=0.2),
            key.animate.set_fill(GREEN, opacity=0.8).scale(0.9),
            key.animate.scale(1/0.9).set_fill(WHITE, opacity=0.1)
        )
    
    def generate_interrupt(self, row: int, col: int):
        """
        Show interrupt generation after keypress:
        Key → Controller → Interrupt signal
        """
        key = self.keys[row][col]
        
        # Interrupt signal line (emanating from key)
        signal = Line(
            key.get_center(),
            key.get_center() + RIGHT * 2,
            color=RED,
            stroke_width=3
        )
        
        signal_label = Text("IRQ", font_size=14, color=RED).next_to(signal, UP, buff=0.1)
        
        return Succession(
            key.animate.set_fill(YELLOW, opacity=0.8),
            Create(signal),
            FadeIn(signal_label),
            Wait(0.5),
            FadeOut(signal, signal_label),
            key.animate.set_fill(WHITE, opacity=0.1)
        )


class HardwareInterrupt(VGroup):
    """
    Hardware interrupt flow visualization
    
    Visual: Hardware Device → Interrupt Controller → CPU
    Shows: IRQ line, interrupt vector, CPU pipeline pause
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Hardware device (left)
        self.device = Rectangle(
            width=1.5,
            height=1.0,
            color=BLUE,
            fill_opacity=0.3
        )
        device_label = Text("Hardware\nDevice", font_size=14).move_to(self.device.get_center())
        self.device_group = VGroup(self.device, device_label)
        
        # Interrupt controller (center)
        self.controller = Rectangle(
            width=1.5,
            height=1.0,
            color=YELLOW,
            fill_opacity=0.3
        ).shift(RIGHT * 2.5)
        controller_label = Text("Interrupt\nController", font_size=14).move_to(
            self.controller.get_center()
        )
        self.controller_group = VGroup(self.controller, controller_label)
        
        # CPU (right)
        self.cpu = Rectangle(
            width=1.5,
            height=1.0,
            color=GREEN,
            fill_opacity=0.3
        ).shift(RIGHT * 5)
        cpu_label = Text("CPU", font_size=16).move_to(self.cpu.get_center())
        self.cpu_group = VGroup(self.cpu, cpu_label)
        
        # IRQ line (device to controller)
        self.irq_line = Arrow(
            self.device.get_right(),
            self.controller.get_left(),
            color=WHITE,
            buff=0.1,
            stroke_width=2
        )
        
        # Interrupt signal line (controller to CPU)
        self.int_line = Arrow(
            self.controller.get_right(),
            self.cpu.get_left(),
            color=WHITE,
            buff=0.1,
            stroke_width=2
        )
        
        self.add(
            self.device_group,
            self.controller_group,
            self.cpu_group,
            self.irq_line,
            self.int_line
        )
        
        # IRQ number label
        self.irq_label = Text("IRQ #5", font_size=12, color=RED)
        self.irq_label.next_to(self.irq_line, UP, buff=0.1)
        
        # Vector table (below controller)
        self.vector_table = Rectangle(
            width=1.2,
            height=0.6,
            color=ORANGE,
            fill_opacity=0.2
        ).next_to(self.controller_group, DOWN, buff=0.5)
        vector_label = Text("Vector\nTable", font_size=10).move_to(
            self.vector_table.get_center()
        )
        self.vector_group = VGroup(self.vector_table, vector_label)
        self.add(self.vector_group)
    
    def raise_interrupt(self, irq_number: int = 5):
        """
        Animate interrupt signal propagation:
        Device raises IRQ → Controller → CPU
        """
        # Update IRQ label
        self.irq_label.become(
            Text(f"IRQ #{irq_number}", font_size=12, color=RED).move_to(
                self.irq_label.get_center()
            )
        )
        
        # Signal pulse animation
        signal_pulse = Circle(radius=0.1, color=RED, fill_opacity=0.8)
        signal_pulse.move_to(self.device.get_right())
        
        return Succession(
            # Device generates interrupt
            Flash(self.device, color=RED),
            FadeIn(self.irq_label),
            
            # Signal travels to controller
            MoveAlongPath(signal_pulse, self.irq_line),
            Flash(self.controller, color=YELLOW),
            
            # Controller looks up vector
            Indicate(self.vector_table, color=ORANGE),
            
            # Signal to CPU
            MoveAlongPath(signal_pulse.copy(), self.int_line),
            Flash(self.cpu, color=GREEN)
        )
    
    def acknowledge_interrupt(self):
        """
        CPU acknowledges interrupt (ACK signal back to controller)
        """
        ack_arrow = Arrow(
            self.cpu.get_left(),
            self.controller.get_right(),
            color=GREEN,
            buff=0.1,
            stroke_width=2
        ).shift(DOWN * 0.3)
        
        ack_label = Text("ACK", font_size=12, color=GREEN).next_to(ack_arrow, DOWN, buff=0.1)
        
        return Succession(
            Create(ack_arrow),
            FadeIn(ack_label),
            Wait(0.5),
            FadeOut(ack_arrow, ack_label, self.irq_label)
        )
    
    def show_cpu_pipeline_pause(self):
        """
        Visualize CPU pipeline pausing to handle interrupt
        Shows interrupt latency
        """
        # Pipeline stages inside CPU
        stages = VGroup()
        stage_names = ["Fetch", "Decode", "Execute"]
        
        for i, name in enumerate(stage_names):
            stage = Rectangle(width=0.4, height=0.2, color=BLUE, fill_opacity=0.5)
            stage.move_to(self.cpu.get_center() + UP * 0.3 + RIGHT * (i - 1) * 0.45)
            label = Text(name[0], font_size=8).move_to(stage.get_center())
            stages.add(VGroup(stage, label))
        
        return Succession(
            # Show pipeline running
            *[Indicate(s, color=GREEN) for s in stages],
            
            # Pause (turn red)
            AnimationGroup(*[s.animate.set_color(RED) for s in stages]),
            Wait(0.5),
            
            # Resume (back to blue)
            AnimationGroup(*[s.animate.set_color(BLUE) for s in stages])
        )
