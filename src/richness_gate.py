"""
Richness Gate — AST-based pre-render quality check.

Scans generated Manim code BEFORE rendering to catch bland "slideshow" scripts
(Text + FadeIn/FadeOut only) and reject them with a constructive, topic-specific
message so the generator has a specific escape route.

Design notes
------------
- Pure AST / regex — zero rendering cost, runs in <50ms per script.
- Two-tier rich API detection:
    Tier 1 (inline): rich API name appears inside self.play() — unambiguous.
    Tier 2 (indirect): APIs typically instantiated outside play() and animated
      by variable reference (Axes, Graph, ValueTracker, etc.).  Counted if the
      API name appears anywhere in the code AND play() bodies contain lowercase
      variable references (proxy for "a variable is being passed in").
- Beat-clearing FadeOut(*self.mobjects) excluded from bland count — it's
  structural hygiene from layout conventions, not a content choice.
- On final failure (all attempts exhausted) the pipeline keeps the best-scoring
  candidate rather than the last one.
"""
import ast
import re
from dataclasses import dataclass, field
from typing import List, Set, Tuple


# ── Rich API catalogue ────────────────────────────────────────────────────────

RICH_APIS: Set[str] = {
    # Transforms
    "TransformMatchingTex", "TransformMatchingShapes",
    "Transform", "ReplacementTransform", "ClockwiseTransform",
    "CounterclockwiseTransform", "CyclicReplace",
    # Emphasis
    "Circumscribe", "Indicate", "Flash", "FocusOn",
    "Wiggle", "ShowPassingFlash", "ShowCreationThenFadeOut",
    # Coordinate systems
    "Axes", "NumberPlane", "ThreeDAxes", "PolarPlane",
    "ComplexPlane",
    # Graphs / networks
    "Graph", "DiGraph",
    # Charts
    "BarChart", "PieChart",
    # Calculus
    "get_area", "get_riemann_rectangles", "ParametricFunction",
    "ImplicitFunction",
    # Dynamics
    "ValueTracker", "always_redraw", "add_updater",
    # 3-D mobjects & camera
    "ThreeDScene", "Surface", "Sphere", "Cylinder", "Cone",
    "Torus", "Prism", "Dot3D", "Arrow3D", "Line3D",
    "begin_ambient_camera_rotation", "move_camera", "set_camera_orientation",
    # Camera
    "MovingCameraScene", "ZoomedScene", "move_camera",
    # Paths
    "MoveAlongPath", "TracedPath",
    # Vector fields
    "ArrowVectorField", "StreamLines",
    # Layout helpers that indicate thoughtful structure
    "BraceBetweenPoints", "BraceLabel",
}

# APIs that are typically instantiated OUTSIDE self.play() and animated via a
# variable reference — Tier 2 indirect detection applies to these.
INDIRECT_APIS: Set[str] = {
    "Axes", "NumberPlane", "ThreeDAxes", "PolarPlane", "ComplexPlane",
    "Graph", "DiGraph", "BarChart", "PieChart",
    "Surface", "Sphere", "Cylinder", "Cone", "Torus",
    "Dot3D", "Arrow3D", "Line3D",
    "ValueTracker",
}

BLAND_APIS: Set[str] = {
    "FadeIn", "FadeOut", "Write", "Create", "Uncreate",
    "GrowFromCenter", "GrowFromEdge", "GrowArrow",
    "FadeInFromDown", "FadeOutToDown",
}

# ── Topic → must-have API hint (used in rejection messages) ──────────────────

TOPIC_HINTS: dict = {
    "geometry":         ("Axes / Circle / Polygon with transforms",
                         ["Axes", "Circumscribe", "TransformMatchingTex", "ParametricFunction"]),
    "algebra":          ("TransformMatchingTex for equation morphing + ValueTracker",
                         ["TransformMatchingTex", "ValueTracker", "ReplacementTransform"]),
    "probability":      ("BarChart / Axes with animated values",
                         ["BarChart", "Axes", "ValueTracker"]),
    "number_theory":    ("NumberPlane + ValueTracker for number patterns",
                         ["NumberPlane", "ValueTracker", "BarChart"]),
    "combinatorics":    ("Graph / DiGraph for structure",
                         ["Graph", "DiGraph", "BraceBetweenPoints"]),
    "logic_puzzles":    ("Graph / SurroundingRectangle + Flash",
                         ["Graph", "Flash", "Circumscribe"]),
    "calculus":         ("Axes + get_area / get_riemann_rectangles + ValueTracker",
                         ["Axes", "get_area", "get_riemann_rectangles", "ValueTracker"]),
    "dsa":              ("Graph / DiGraph with layout + SurroundingRectangle",
                         ["Graph", "DiGraph", "Circumscribe", "Flash"]),
    "physics":          ("ArrowVectorField / NumberPlane + ValueTracker + always_redraw",
                         ["ArrowVectorField", "NumberPlane", "ValueTracker", "always_redraw"]),
    "chemistry":        ("Axes / BarChart for molecular/reaction data",
                         ["Axes", "BarChart", "ValueTracker"]),
    "linear_algebra":   ("NumberPlane + Arrow + TransformMatchingTex for matrix ops",
                         ["NumberPlane", "TransformMatchingTex", "Axes"]),
    "ai":               ("ThreeDScene+ThreeDAxes+Dot3D for data viz OR BarChart/Graph/ArrowVectorField",
                         ["ThreeDAxes", "Dot3D", "BarChart", "Graph", "ArrowVectorField"]),
    "machine_learning": ("ThreeDScene+ThreeDAxes+Dot3D for data viz OR BarChart/Axes/Graph",
                         ["ThreeDAxes", "Dot3D", "BarChart", "Axes", "Graph"]),
    "physics":          ("ThreeDScene+Arrow3D+Surface OR ArrowVectorField+NumberPlane+ValueTracker",
                         ["Arrow3D", "Surface", "ArrowVectorField", "NumberPlane", "ValueTracker"]),
    "linear_algebra":   ("ThreeDScene+Arrow3D+ThreeDAxes for 3D transformations OR NumberPlane+Arrow+TransformMatchingTex",
                         ["Arrow3D", "ThreeDAxes", "NumberPlane", "TransformMatchingTex"]),
}


# ── Result dataclass ──────────────────────────────────────────────────────────

@dataclass
class RichnessResult:
    richness_pct: float          # % of animated calls that are rich
    bland_pct: float             # % of animated calls that are bland
    rich_apis_in_play: Set[str]  # rich APIs found inside self.play() or with updaters
    all_rich_apis: Set[str]      # rich APIs found anywhere (includes orphans)
    total_play_calls: int
    passed: bool
    reject_reason: str = ""      # constructive message when passed=False
    score: float = 0.0           # 0-100 composite score (higher = richer)


# ── Core scanner ─────────────────────────────────────────────────────────────

def _extract_play_contents(code: str) -> str:
    """
    Extract all text inside self.play(...) calls using a simple bracket matcher.
    Returns a concatenated string of all play-call bodies.
    """
    results = []
    for m in re.finditer(r'self\.play\s*\(', code):
        start = m.end()
        depth = 1
        i = start
        while i < len(code) and depth > 0:
            if code[i] == '(':
                depth += 1
            elif code[i] == ')':
                depth -= 1
            i += 1
        results.append(code[start:i - 1])
    return "\n".join(results)


def _find_updater_apis(code: str) -> Set[str]:
    """Find rich APIs that are passed to add_updater / always_redraw."""
    found: Set[str] = set()
    patterns = [r'always_redraw\s*\(', r'\.add_updater\s*\(']
    for pat in patterns:
        for m in re.finditer(pat, code):
            snippet = code[m.start(): m.start() + 200]
            for api in RICH_APIS:
                if api in snippet:
                    found.add(api)
    return found


def scan(code: str, category: str = "") -> RichnessResult:
    """
    Scan a Manim script and return a RichnessResult.

    Parameters
    ----------
    code     : full Python source of the generated script
    category : problem category (used for constructive rejection messages)
    """
    play_body = _extract_play_contents(code)
    updater_apis = _find_updater_apis(code)

    # Tier 2 eligibility: play() bodies contain lowercase variable references
    # (proxy for "a rich object instantiated above is being passed in").
    has_variable_refs = bool(re.search(r'\b[a-z][a-z_0-9]{1,}\b', play_body))

    # Tier 1: API name directly inside self.play()
    # Tier 2: API in INDIRECT_APIS, appears anywhere in code, and play() has variable refs
    animated_rich: Set[str] = set()
    for api in RICH_APIS:
        if api in play_body or api in updater_apis:
            animated_rich.add(api)
        elif api in INDIRECT_APIS and api in code and has_variable_refs:
            animated_rich.add(api)

    # Exclude beat-clearing FadeOut(*self.mobjects) from bland count — it's
    # structural hygiene from the layout conventions, not a content choice.
    # Counting it would inflate blandness artificially and drift the baseline.
    play_body_no_clear = re.sub(r'FadeOut\s*\(\s*\*\s*self\.mobjects\s*\)', '', play_body)

    animated_bland_count = sum(
        len(re.findall(rf'\b{re.escape(api)}\b', play_body_no_clear))
        for api in BLAND_APIS
    )
    # Inline rich: count occurrences in play_body (excludes indirect)
    # Indirect rich: count each indirect API once (conservative)
    animated_rich_count = (
        sum(len(re.findall(rf'\b{re.escape(api)}\b', play_body))
            for api in (animated_rich - INDIRECT_APIS))
        + sum(1 for api in animated_rich if api in INDIRECT_APIS)
        + len(updater_apis)
    )

    total_animated = animated_rich_count + animated_bland_count
    richness_pct = (animated_rich_count / total_animated * 100) if total_animated else 0.0
    bland_pct    = (animated_bland_count / total_animated * 100) if total_animated else 100.0

    # Also collect all rich APIs mentioned anywhere (for diff tracking)
    all_rich: Set[str] = set()
    for api in RICH_APIS:
        if api in code:
            all_rich.add(api)

    # Count self.play() calls
    play_count = len(re.findall(r'self\.play\s*\(', code))

    # Composite score: richness weighted by variety
    variety_bonus = min(len(animated_rich) * 5, 25)
    score = min(richness_pct + variety_bonus, 100.0)

    # Gate thresholds
    MIN_RICHNESS = 15.0
    MIN_RICH_APIS = 1

    # ── 3D safety check (before richness gate) ─────────────────────────
    # If code uses 3D mobjects but the class inherits from plain Scene,
    # it will crash at render time.  Flag it early with a clear message.
    THREE_D_MARKERS = ('ThreeDAxes', 'Dot3D', 'Arrow3D', 'Surface',
                       'ParametricSurface')
    uses_3d = any(m in code for m in THREE_D_MARKERS)
    uses_threedscene = 'ThreeDScene' in code
    if uses_3d and not uses_threedscene:
        return RichnessResult(
            richness_pct=richness_pct,
            bland_pct=bland_pct,
            rich_apis_in_play=animated_rich,
            all_rich_apis=all_rich,
            total_play_calls=play_count,
            passed=False,
            reject_reason=(
                "3D mobjects detected (ThreeDAxes / Dot3D / Arrow3D) but class "
                "inherits from Scene, not ThreeDScene. "
                "Change `class Foo(Scene)` to `class Foo(ThreeDScene)`. "
                "Also replace any LaggedStartMap(Anim, vgroup) with "
                "LaggedStart(*[Anim(d) for d in vgroup], lag_ratio=0.05). "
                "Do NOT remove the 3D elements — fix the class declaration instead."
            ),
            score=score,
        )

    passed = richness_pct >= MIN_RICHNESS and len(animated_rich) >= MIN_RICH_APIS

    reject_reason = ""
    if not passed:
        hint_label, hint_apis = TOPIC_HINTS.get(
            category.lower(),
            ("Graph / Axes / TransformMatchingTex / BarChart / ValueTracker",
             ["Graph", "Axes", "TransformMatchingTex"])
        )
        unused_hints = [a for a in hint_apis if a not in all_rich][:3]
        reject_reason = (
            f"Richness {richness_pct:.0f}% (threshold {MIN_RICHNESS:.0f}%) — "
            f"script uses only {', '.join(BLAND_APIS & set(re.findall(r'\b\w+\b', play_body))) or 'bland defaults'}. "
            f"Topic is '{category}' — you must use {hint_label}. "
            f"Specifically, incorporate: {', '.join(unused_hints) if unused_hints else hint_apis[0]}. "
            f"Do NOT replace these with Text(). If the element is hard to implement, "
            f"fix the element — removing it and adding text is prohibited."
        )

    return RichnessResult(
        richness_pct=richness_pct,
        bland_pct=bland_pct,
        rich_apis_in_play=animated_rich,
        all_rich_apis=all_rich,
        total_play_calls=play_count,
        passed=passed,
        reject_reason=reject_reason,
        score=score,
    )


def diff_rich_apis(before: Set[str], after: Set[str]) -> Tuple[Set[str], Set[str]]:
    """
    Compare rich API sets before and after a retry.
    Returns (dropped, added).
    A non-empty `dropped` set means the retry simplified the code — reject it.
    """
    dropped = before - after
    added   = after  - before
    return dropped, added


def best_candidate(candidates: List[Tuple[str, RichnessResult]]) -> Tuple[str, RichnessResult]:
    """
    Given a list of (code, result) pairs, return the one with the highest score.
    Used when all attempts fail the gate — pick the least-bad option.
    """
    return max(candidates, key=lambda x: x[1].score)


# ── Quick CLI test ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else None
    if path:
        code = open(path).read()
        cat  = sys.argv[2] if len(sys.argv) > 2 else "geometry"
        r = scan(code, cat)
        print(f"Richness : {r.richness_pct:.1f}%")
        print(f"Bland    : {r.bland_pct:.1f}%")
        print(f"Score    : {r.score:.1f}")
        print(f"Passed   : {r.passed}")
        print(f"Rich APIs: {r.rich_apis_in_play}")
        if not r.passed:
            print(f"\nReject reason:\n{r.reject_reason}")
