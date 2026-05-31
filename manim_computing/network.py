"""
Network visualization components

Provides components for visualizing:
- Network packets (headers + payloads)
- TCP headers and protocol fields
- TCP 3-way handshake
- Router hops and packet forwarding
- Complete packet journeys across networks
"""

from manim import *
from typing import List, Optional, Dict, Tuple


class NetworkPacket(VGroup):
    """
    Network packet visualization
    
    Visual: Box with header + payload sections
    Shows: Source IP, Dest IP, Protocol, Size
    """
    
    # Protocol colors
    PROTOCOL_COLORS = {
        "TCP": BLUE,
        "UDP": GREEN,
        "ICMP": YELLOW,
        "HTTP": PURPLE,
        "DNS": ORANGE,
    }
    
    def __init__(
        self,
        src_ip: str = "192.168.1.1",
        dst_ip: str = "8.8.8.8",
        protocol: str = "TCP",
        size: int = 1500,
        payload: str = "Data",
        width: float = 2.5,
        height: float = 1.2,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.src_ip = src_ip
        self.dst_ip = dst_ip
        self.protocol = protocol
        self.size = size
        self.payload = payload
        
        protocol_color = self.PROTOCOL_COLORS.get(protocol, WHITE)
        
        # Header section (top 40%)
        header_height = height * 0.4
        self.header_box = Rectangle(
            width=width,
            height=header_height,
            color=protocol_color,
            fill_opacity=0.3,
            stroke_width=2
        )
        
        # Header fields text
        header_text = Text(
            f"{protocol} | {src_ip} → {dst_ip}",
            font_size=14,
            color=protocol_color
        ).move_to(self.header_box.get_center())
        
        self.header_group = VGroup(self.header_box, header_text)
        self.add(self.header_group)
        
        # Payload section (bottom 60%)
        payload_height = height * 0.6
        self.payload_box = Rectangle(
            width=width,
            height=payload_height,
            color=WHITE,
            fill_opacity=0.1,
            stroke_width=2
        )
        self.payload_box.next_to(self.header_box, DOWN, buff=0)
        
        # Payload text
        self.payload_text = Text(
            f"Payload: {payload[:20]}...",
            font_size=12,
            color=WHITE
        ).move_to(self.payload_box.get_center())
        
        # Size label (corner)
        self.size_label = Text(
            f"{size}B",
            font_size=10,
            color=GRAY
        ).next_to(self.payload_box, DR, buff=0.05).shift(LEFT * 0.2 + UP * 0.1)
        
        self.payload_group = VGroup(self.payload_box, self.payload_text, self.size_label)
        self.add(self.payload_group)
    
    def highlight_header(self, color: str = YELLOW):
        """Highlight the header section"""
        return Indicate(self.header_group, color=color, scale_factor=1.1)
    
    def highlight_payload(self, color: str = YELLOW):
        """Highlight the payload section"""
        return Indicate(self.payload_group, color=color, scale_factor=1.1)
    
    def get_protocol_color(self) -> str:
        """Get the color associated with this packet's protocol"""
        return self.PROTOCOL_COLORS.get(self.protocol, WHITE)


class TCPHeader(VGroup):
    """
    TCP header fields visualization
    
    Visual: Segmented box showing TCP fields
    Fields: SRC Port, DST Port, SEQ, ACK, Flags
    """
    
    def __init__(
        self,
        src_port: int = 443,
        dst_port: int = 52134,
        seq: int = 1000,
        ack: int = 2000,
        flags: List[str] = None,
        width: float = 3.0,
        height: float = 1.5,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.src_port = src_port
        self.dst_port = dst_port
        self.seq = seq
        self.ack = ack
        self.flags = flags or []
        
        # Create 5 field sections
        field_height = height / 5
        field_width = width
        
        self.fields = {}
        field_data = [
            ("src_port", f"SRC: {src_port}", BLUE),
            ("dst_port", f"DST: {dst_port}", BLUE),
            ("seq", f"SEQ: {seq}", GREEN),
            ("ack", f"ACK: {ack}", GREEN),
            ("flags", f"Flags: {' '.join(flags)}", YELLOW),
        ]
        
        for i, (name, label, color) in enumerate(field_data):
            box = Rectangle(
                width=field_width,
                height=field_height,
                color=color,
                fill_opacity=0.2,
                stroke_width=2
            )
            
            text = Text(label, font_size=14, color=color).move_to(box.get_center())
            
            field_group = VGroup(box, text)
            
            if i > 0:
                field_group.next_to(list(self.fields.values())[-1], DOWN, buff=0)
            
            self.fields[name] = field_group
            self.add(field_group)
    
    def highlight_field(self, field_name: str, color: str = YELLOW):
        """Highlight a specific field"""
        if field_name in self.fields:
            return Indicate(self.fields[field_name], color=color, scale_factor=1.15)
        return Wait(0.1)
    
    def show_flags(self):
        """Highlight the flags field"""
        return Flash(self.fields["flags"], color=YELLOW, line_length=0.3)


class TCPHandshake(VGroup):
    """
    TCP 3-way handshake visualization
    
    Visual: Client ↔ Server with SYN/SYN-ACK/ACK packets
    Shows state changes and packet journey
    """
    
    def __init__(
        self,
        client_name: str = "Client",
        server_name: str = "Server",
        spacing: float = 4.0,
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.spacing = spacing
        
        # Client box (left)
        self.client_box = Rectangle(
            width=1.2,
            height=0.8,
            color=BLUE,
            fill_opacity=0.3
        )
        self.client_label = Text(client_name, font_size=16).move_to(
            self.client_box.get_center()
        )
        self.client_state = Text(
            "CLOSED",
            font_size=12,
            color=GRAY
        ).next_to(self.client_box, DOWN, buff=0.2)
        
        self.client_group = VGroup(self.client_box, self.client_label, self.client_state)
        self.add(self.client_group)
        
        # Server box (right)
        self.server_box = Rectangle(
            width=1.2,
            height=0.8,
            color=GREEN,
            fill_opacity=0.3
        )
        self.server_box.shift(RIGHT * spacing)
        
        self.server_label = Text(server_name, font_size=16).move_to(
            self.server_box.get_center()
        )
        self.server_state = Text(
            "LISTEN",
            font_size=12,
            color=GRAY
        ).next_to(self.server_box, DOWN, buff=0.2)
        
        self.server_group = VGroup(self.server_box, self.server_label, self.server_state)
        self.add(self.server_group)
        
        # Packets (created on demand)
        self.current_packet = None
    
    def _update_state(self, target: str, new_state: str):
        """Update state label"""
        if target == "client":
            old_state = self.client_state
            new = Text(new_state, font_size=12, color=YELLOW).move_to(old_state.get_center())
            self.remove(old_state)
            self.client_state = new
            self.add(new)
            return Transform(old_state, new)
        else:
            old_state = self.server_state
            new = Text(new_state, font_size=12, color=YELLOW).move_to(old_state.get_center())
            self.remove(old_state)
            self.server_state = new
            self.add(new)
            return Transform(old_state, new)
    
    def send_syn(self) -> AnimationGroup:
        """Send SYN packet (step 1)"""
        # Create SYN packet
        syn_packet = Rectangle(
            width=0.6,
            height=0.4,
            color=BLUE,
            fill_opacity=0.5
        )
        syn_label = Text("SYN", font_size=12).move_to(syn_packet.get_center())
        packet = VGroup(syn_packet, syn_label)
        
        # Position at client
        packet.move_to(self.client_box.get_center())
        self.current_packet = packet
        self.add(packet)
        
        # Animate: client state change + packet travel
        return AnimationGroup(
            self._update_state("client", "SYN_SENT"),
            packet.animate.move_to(self.server_box.get_center()),
            lag_ratio=0.3
        )
    
    def send_syn_ack(self) -> AnimationGroup:
        """Send SYN-ACK packet (step 2)"""
        # Remove old packet
        if self.current_packet:
            self.remove(self.current_packet)
        
        # Create SYN-ACK packet
        syn_ack_packet = Rectangle(
            width=0.8,
            height=0.4,
            color=GREEN,
            fill_opacity=0.5
        )
        syn_ack_label = Text("SYN-ACK", font_size=10).move_to(syn_ack_packet.get_center())
        packet = VGroup(syn_ack_packet, syn_ack_label)
        
        # Position at server
        packet.move_to(self.server_box.get_center())
        self.current_packet = packet
        self.add(packet)
        
        # Animate: server state change + packet travel
        return AnimationGroup(
            self._update_state("server", "SYN_RECEIVED"),
            packet.animate.move_to(self.client_box.get_center()),
            lag_ratio=0.3
        )
    
    def send_ack(self) -> AnimationGroup:
        """Send ACK packet (step 3)"""
        # Remove old packet
        if self.current_packet:
            self.remove(self.current_packet)
        
        # Create ACK packet
        ack_packet = Rectangle(
            width=0.6,
            height=0.4,
            color=YELLOW,
            fill_opacity=0.5
        )
        ack_label = Text("ACK", font_size=12).move_to(ack_packet.get_center())
        packet = VGroup(ack_packet, ack_label)
        
        # Position at client
        packet.move_to(self.client_box.get_center())
        self.current_packet = packet
        self.add(packet)
        
        # Animate: both states to ESTABLISHED + packet travel
        return AnimationGroup(
            self._update_state("client", "ESTABLISHED"),
            packet.animate.move_to(self.server_box.get_center()),
            self._update_state("server", "ESTABLISHED"),
            lag_ratio=0.2
        )


class RouterHop(VGroup):
    """
    Single router in packet journey
    
    Visual: Router icon with input/output arrows
    Shows routing decision/table lookup
    """
    
    def __init__(
        self,
        router_name: str = "Router",
        router_ip: str = "10.0.0.1",
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.router_name = router_name
        self.router_ip = router_ip
        
        # Router box (hexagon-like for router icon)
        self.router_box = Circle(
            radius=0.5,
            color=ORANGE,
            fill_opacity=0.3,
            stroke_width=2
        )
        
        # Router label
        self.router_label = Text(
            router_name,
            font_size=14,
            color=ORANGE
        ).move_to(self.router_box.get_center())
        
        # IP address below
        self.ip_label = Text(
            router_ip,
            font_size=10,
            color=GRAY
        ).next_to(self.router_box, DOWN, buff=0.15)
        
        self.add(self.router_box, self.router_label, self.ip_label)
        
        # Arrows (created on demand)
        self.input_arrow = None
        self.output_arrow = None
    
    def receive_packet(self, packet: VGroup, from_direction: np.ndarray = LEFT) -> Animation:
        """Animate receiving a packet"""
        # Create input arrow
        arrow_start = self.router_box.get_center() + from_direction * 1.0
        self.input_arrow = Arrow(
            arrow_start,
            self.router_box.get_center(),
            color=BLUE,
            buff=0.5
        )
        
        return AnimationGroup(
            GrowArrow(self.input_arrow),
            packet.animate.move_to(self.router_box.get_center()),
            Indicate(self.router_box, color=YELLOW),
            lag_ratio=0.3
        )
    
    def forward_packet(self, packet: VGroup, to_direction: np.ndarray = RIGHT) -> Animation:
        """Animate forwarding a packet"""
        # Create output arrow
        arrow_end = self.router_box.get_center() + to_direction * 1.0
        self.output_arrow = Arrow(
            self.router_box.get_center(),
            arrow_end,
            color=GREEN,
            buff=0.5
        )
        
        target_pos = self.router_box.get_center() + to_direction * 1.5
        
        return AnimationGroup(
            GrowArrow(self.output_arrow),
            packet.animate.move_to(target_pos),
            lag_ratio=0.3
        )


class PacketJourney(VGroup):
    """
    Complete packet path visualization
    
    Visual: Source → Router1 → Router2 → ... → Dest
    Shows latency accumulation and current hop highlighting
    """
    
    def __init__(
        self,
        source: str = "Client",
        destination: str = "Server",
        hops: List[Tuple[str, str]] = None,  # [(name, ip), ...]
        **kwargs
    ):
        super().__init__(**kwargs)
        
        self.source = source
        self.destination = destination
        self.hops = hops or [("R1", "10.0.1.1"), ("R2", "10.0.2.1")]
        
        # Total nodes = source + routers + destination
        total_nodes = 2 + len(self.hops)
        spacing = 2.5
        total_width = (total_nodes - 1) * spacing
        start_x = -total_width / 2
        
        self.nodes = []
        self.arrows = []
        
        # Create source node
        source_box = Rectangle(width=1.0, height=0.6, color=BLUE, fill_opacity=0.3)
        source_label = Text(source, font_size=14).move_to(source_box.get_center())
        source_node = VGroup(source_box, source_label)
        source_node.shift(RIGHT * start_x)
        self.nodes.append(source_node)
        self.add(source_node)
        
        # Create router hops
        for i, (name, ip) in enumerate(self.hops):
            router = RouterHop(router_name=name, router_ip=ip)
            router.shift(RIGHT * (start_x + (i + 1) * spacing))
            self.nodes.append(router)
            self.add(router)
            
            # Arrow from previous node
            arrow = Arrow(
                self.nodes[-2].get_center(),
                router.get_center(),
                color=GRAY,
                buff=0.5
            )
            self.arrows.append(arrow)
            self.add(arrow)
        
        # Create destination node
        dest_box = Rectangle(width=1.0, height=0.6, color=GREEN, fill_opacity=0.3)
        dest_label = Text(destination, font_size=14).move_to(dest_box.get_center())
        dest_node = VGroup(dest_box, dest_label)
        dest_node.shift(RIGHT * (start_x + (total_nodes - 1) * spacing))
        self.nodes.append(dest_node)
        self.add(dest_node)
        
        # Final arrow
        final_arrow = Arrow(
            self.nodes[-2].get_center(),
            dest_node.get_center(),
            color=GRAY,
            buff=0.5
        )
        self.arrows.append(final_arrow)
        self.add(final_arrow)
        
        # Latency counter (top)
        self.latency = 0
        self.latency_label = Text(
            "Latency: 0ms",
            font_size=16,
            color=YELLOW
        ).next_to(self, UP, buff=0.5)
        self.add(self.latency_label)
        
        # Packet (created on demand)
        self.packet = None
    
    def add_hop(self, router_name: str, router_ip: str):
        """Add a router hop to the journey (for dynamic construction)"""
        # Insert before destination
        new_router = RouterHop(router_name=router_name, router_ip=router_ip)
        
        # Reposition all nodes
        total_nodes = len(self.nodes) + 1
        spacing = 2.5
        total_width = (total_nodes - 1) * spacing
        start_x = -total_width / 2
        
        for i, node in enumerate(self.nodes[:-1]):
            node.move_to(RIGHT * (start_x + i * spacing) + node.get_center()[1] * UP)
        
        new_router.shift(RIGHT * (start_x + (len(self.nodes) - 1) * spacing))
        self.nodes.insert(-1, new_router)
        self.add(new_router)
        
        # Destination
        self.nodes[-1].move_to(
            RIGHT * (start_x + (total_nodes - 1) * spacing) + self.nodes[-1].get_center()[1] * UP
        )
    
    def animate_journey(self, hop_latencies: List[int] = None) -> Succession:
        """Animate packet traveling through all hops"""
        if hop_latencies is None:
            hop_latencies = [10] * len(self.arrows)
        
        # Create packet
        packet_box = Rectangle(width=0.4, height=0.3, color=BLUE, fill_opacity=0.7)
        self.packet = packet_box
        self.packet.move_to(self.nodes[0].get_center())
        self.add(self.packet)
        
        animations = []
        
        for i, (arrow, latency) in enumerate(zip(self.arrows, hop_latencies)):
            # Move packet along arrow
            move_anim = self.packet.animate.move_to(self.nodes[i + 1].get_center())
            
            # Update latency
            self.latency += latency
            new_label = Text(
                f"Latency: {self.latency}ms",
                font_size=16,
                color=YELLOW
            ).move_to(self.latency_label.get_center())
            latency_anim = Transform(self.latency_label, new_label)
            
            # Highlight current hop
            hop_highlight = Indicate(self.nodes[i + 1], color=YELLOW, scale_factor=1.2)
            
            animations.append(
                AnimationGroup(move_anim, latency_anim, hop_highlight, lag_ratio=0.2)
            )
        
        return Succession(*animations)
    
    def highlight_hop(self, hop_index: int, color: str = YELLOW):
        """Highlight a specific hop in the journey"""
        if 0 <= hop_index < len(self.nodes):
            return Indicate(self.nodes[hop_index], color=color, scale_factor=1.2)
        return Wait(0.1)
