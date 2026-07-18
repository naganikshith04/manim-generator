"""
Mythos cinematography — visual grammar for Manim Shorts (9:16 portrait).

Adapted from HarleyCoops/Math-To-Manim (MIT) for vertical format.

Design language:
- HEADLINE  — big plain statement before any symbol appears
- ZOOM IN   — fly into the exact term being explained
- PULL BACK — restore context
- TERM TOUR — walk a formula term by term with captions
- SET PIECE — tilt into 3D for surfaces, fields, geometry

Portrait adaptations vs the original landscape version:
- Content lives in top 65% of frame (y > -2.5 reserved for subtitles/UI)
- Headlines anchored to top area, not screen center
- Camera zooms capped at 2.0x (portrait is already narrow)
- ThreeDScene with top-down start (phi=0); 3D tilts use phi 50-65 deg
- All move_camera() calls — never .animate on camera (CE 0.19 safe)
"""
from __future__ import annotations

import numpy as np
from manim import (
    BLACK, DEGREES, DOWN, UP, LEFT, RIGHT, ORIGIN,
    Create, Dot, FadeIn, FadeOut, MathTex, Mobject,
    ParametricFunction, SurroundingRectangle, Text,
    ThreeDScene, VGroup, Write, interpolate_color, rgb_to_color,
)

# ---------------------------------------------------------------------------
# Palette (dark stage, brand-adjacent)
# ---------------------------------------------------------------------------
INK    = "#0c0c0b"   # stage background
IVORY  = "#faf9f5"   # primary text
CORAL  = "#d97757"   # primary accent / matter
SKY    = "#6a9bcc"   # secondary accent / light
OLIVE  = "#788c5d"   # tertiary / structure
FOG    = "#b0aea5"   # secondary text
GOLD   = "#d4a27f"   # emphasis / interaction
EMBER  = "#bd5d3a"   # deep accent

TERM_COLORS = {
    "matter": CORAL,
    "light": SKY,
    "mass": OLIVE,
    "interaction": GOLD,
}

HEADLINE_FONT = "Poppins"
CAPTION_FONT  = "Lora"

# Portrait safe zone: content must stay above y = -2.5
SAFE_TOP = 6.5   # approx top of 9:16 frame in Manim units
SAFE_Y   = -2.5  # lower bound for content (subtitles live below)


# ---------------------------------------------------------------------------
# Stage init
# ---------------------------------------------------------------------------

def stage(scene: ThreeDScene, background: str = INK) -> None:
    """Initialize top-down 2D-looking stage in a ThreeDScene (portrait)."""
    scene.camera.background_color = background
    scene.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES, zoom=1.0)


# ---------------------------------------------------------------------------
# Headlines & captions (fixed in frame — the narration layer)
# ---------------------------------------------------------------------------

def headline(
    scene: ThreeDScene,
    text: str,
    sub: str | None = None,
    color: str = IVORY,
    accent: str = CORAL,
    hold: float = 1.6,
    font_size: int = 64,
) -> None:
    """Full-screen plain-language statement. The idea before the symbols.
    Portrait: anchored near top rather than dead-center."""
    title = Text(text, font=HEADLINE_FONT, font_size=font_size,
                 weight="BOLD", color=color)
    title.set(width=min(title.width, 7.5))  # narrower for portrait
    group = VGroup(title)
    if sub:
        subline = Text(sub, font=CAPTION_FONT, font_size=26,
                       slant="ITALIC", color=FOG)
        subline.set(width=min(subline.width, 7.0))
        subline.next_to(title, DOWN, buff=0.5)
        group.add(subline)
    rule = Text("—", font=HEADLINE_FONT, font_size=36, color=accent)
    rule.next_to(group, UP, buff=0.4)
    group.add(rule)
    # Portrait: push toward top, leave room for content below
    group.move_to(ORIGIN + UP * 2.5)
    scene.add_fixed_in_frame_mobjects(group)
    group.set_opacity(0)
    scene.play(group.animate.set_opacity(1).shift(UP * 0.1), run_time=0.9)
    scene.wait(hold)
    scene.play(FadeOut(group, shift=UP * 0.3), run_time=0.6)


def caption(
    scene: ThreeDScene,
    text: str,
    color: str = IVORY,
    hold: float = 0.0,
    font_size: int = 26,
) -> Text:
    """Lower-third caption. Fixed in frame, above subtitle zone."""
    new = Text(text, font=CAPTION_FONT, font_size=font_size,
               slant="ITALIC", color=color)
    new.set(width=min(new.width, 7.5))
    new.to_edge(DOWN, buff=2.8)  # above y=-2.5 safe zone
    scene.add_fixed_in_frame_mobjects(new)
    new.set_opacity(0)
    old = getattr(scene, "_mythos_caption", None)
    if old is not None:
        scene.play(FadeOut(old, run_time=0.3), new.animate.set_opacity(1), run_time=0.5)
    else:
        scene.play(new.animate.set_opacity(1), run_time=0.5)
    scene._mythos_caption = new
    if hold:
        scene.wait(hold)
    return new


def clear_caption(scene: ThreeDScene) -> None:
    old = getattr(scene, "_mythos_caption", None)
    if old is not None:
        scene.play(FadeOut(old), run_time=0.35)
        scene._mythos_caption = None


# ---------------------------------------------------------------------------
# Camera choreography (ThreeDScene-safe, CE 0.19)
# ---------------------------------------------------------------------------

def zoom_to(
    scene: ThreeDScene,
    target: Mobject,
    zoom: float = 1.8,   # capped lower for portrait narrow frame
    run_time: float = 1.4,
    added_anims: list | None = None,
) -> None:
    """Fly into a mobject or formula part."""
    scene.move_camera(
        frame_center=target.get_center(),
        zoom=zoom,
        run_time=run_time,
        added_anims=added_anims or [],
    )


def pull_back(
    scene: ThreeDScene,
    zoom: float = 1.0,
    center=ORIGIN,
    run_time: float = 1.2,
    added_anims: list | None = None,
) -> None:
    """Restore context after a zoom."""
    scene.move_camera(
        frame_center=center,
        zoom=zoom,
        run_time=run_time,
        added_anims=added_anims or [],
    )


def tilt_to_3d(
    scene: ThreeDScene,
    phi: float = 60 * DEGREES,   # 50-65 for portrait (shallower than landscape)
    theta: float = -45 * DEGREES,
    zoom: float = 0.85,
    run_time: float = 1.8,
) -> None:
    """Enter a 3D set piece from the flat stage."""
    scene.move_camera(phi=phi, theta=theta, zoom=zoom, run_time=run_time)


def return_to_stage(scene: ThreeDScene, run_time: float = 1.6, zoom: float = 1.0) -> None:
    """Return to flat top-down stage."""
    scene.move_camera(
        phi=0 * DEGREES, theta=-90 * DEGREES,
        zoom=zoom, frame_center=ORIGIN, run_time=run_time,
    )


def orbit(scene: ThreeDScene, rate: float = 0.05, duration: float = 3.5) -> None:
    """Slow ambient orbit during a 3D set piece."""
    scene.begin_ambient_camera_rotation(rate=rate)
    scene.wait(duration)
    scene.stop_ambient_camera_rotation()


# ---------------------------------------------------------------------------
# Formula spotlighting
# ---------------------------------------------------------------------------

def spotlight(
    scene: ThreeDScene,
    formula: MathTex,
    part: Mobject,
    color: str = CORAL,
    dim: float = 0.25,
    run_time: float = 0.8,
):
    """Dim the formula, ignite one part."""
    others = [m for m in formula.family_members_with_points()
              if m not in part.family_members_with_points()]
    frame = SurroundingRectangle(part, color=color, buff=0.1, stroke_width=2.5)
    scene.play(
        *[m.animate.set_opacity(dim) for m in others],
        part.animate.set_color(color).set_opacity(1.0),
        Create(frame),
        run_time=run_time,
    )
    return frame


def unspotlight(scene: ThreeDScene, formula: MathTex, frame: Mobject,
                run_time: float = 0.6) -> None:
    scene.play(formula.animate.set_opacity(1.0), FadeOut(frame), run_time=run_time)


def term_tour(
    scene: ThreeDScene,
    formula: MathTex,
    stops: list[dict],
    zoom: float = 1.8,
    context_zoom: float = 1.0,
) -> None:
    """Walk a formula term by term with captions.

    Each stop: {"tex": str | None, "part": Mobject | None, "color": str,
                "caption": str, "hold": float}
    """
    for stop in stops:
        part = stop.get("part") or formula.get_part_by_tex(stop["tex"])
        color = stop.get("color", CORAL)
        frame = spotlight(scene, formula, part, color=color)
        zoom_to(scene, part, zoom=stop.get("zoom", zoom))
        caption(scene, stop["caption"], color=color, hold=stop.get("hold", 1.2))
        pull_back(scene, zoom=context_zoom)
        unspotlight(scene, formula, frame)


# ---------------------------------------------------------------------------
# Light helpers: glows, starfields
# ---------------------------------------------------------------------------

def glow(mobject: Mobject, color: str = CORAL, layers: int = 4,
         max_width: float = 14, opacity: float = 0.20) -> VGroup:
    """Halo from stroke layers behind a mobject."""
    halo = VGroup()
    for i in range(layers, 0, -1):
        layer = mobject.copy()
        layer.set_stroke(color, width=max_width * i / layers,
                         opacity=opacity * (1 - (i - 1) / layers) + 0.04)
        layer.set_fill(opacity=0)
        halo.add(layer)
    return halo


def glow_dot(point=ORIGIN, color: str = CORAL, radius: float = 0.07,
             layers: int = 5) -> VGroup:
    from manim import Dot, IVORY as _IVORY
    core = Dot(point=point, radius=radius, color=IVORY)
    halo = VGroup(*[
        Dot(point=point, radius=radius * (1 + 0.75 * i), color=color,
            fill_opacity=0.5 / (i + 1.2))
        for i in range(1, layers + 1)
    ])
    return VGroup(halo, core)


def starfield(n: int = 120, x: float = 5.0, y: float = 9.0, z: float = 3.0,
              seed: int = 7) -> VGroup:
    """Portrait starfield (taller than wide)."""
    rng = np.random.default_rng(seed)
    stars = VGroup()
    for _ in range(n):
        p = [rng.uniform(-x, x), rng.uniform(-y, y), rng.uniform(-z, z)]
        s = Dot(point=p, radius=float(rng.uniform(0.006, 0.025)),
                color=interpolate_color(
                    rgb_to_color([0.98, 0.97, 0.96]),
                    rgb_to_color([0.85, 0.6, 0.45]),
                    float(rng.random())))
        s.set_opacity(float(rng.uniform(0.2, 0.9)))
        stars.add(s)
    return stars


__all__ = [
    "INK", "IVORY", "CORAL", "SKY", "OLIVE", "FOG", "GOLD", "EMBER",
    "TERM_COLORS", "SAFE_Y",
    "stage", "headline", "caption", "clear_caption",
    "zoom_to", "pull_back", "tilt_to_3d", "return_to_stage", "orbit",
    "spotlight", "unspotlight", "term_tour",
    "glow", "glow_dot", "starfield",
]
