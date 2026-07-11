"""
Channel Router — maps problem categories to channel names.

Three channels:
  math  → geometry, algebra, probability, number_theory, combinatorics, logic_puzzles
  cs    → dsa, data_structures, algorithms, systems
  ai    → ai, machine_learning, neural_networks, transformers, llms

YouTube:  loads token_{channel}.pickle + client_secrets_{channel}.json
Instagram: loads INSTAGRAM_ACCESS_TOKEN_{CHANNEL} + INSTAGRAM_USER_ID_{CHANNEL}
"""

CATEGORY_TO_CHANNEL: dict[str, str] = {
    # ── Math ──────────────────────────────────────────────────────────────
    "geometry":       "math",
    "algebra":        "math",
    "probability":    "math",
    "number_theory":  "math",
    "combinatorics":  "math",
    "logic_puzzles":  "math",
    "calculus":       "math",
    "statistics":     "math",
    "linear_algebra": "math",

    # ── CS ────────────────────────────────────────────────────────────────
    "dsa":              "cs",
    "data_structures":  "cs",
    "algorithms":       "cs",
    "systems":          "cs",
    "os":               "cs",
    "networking":       "cs",
    "databases":        "cs",
    "computer_science": "cs",

    # ── AI ────────────────────────────────────────────────────────────────
    "ai":               "ai",
    "machine_learning": "ai",
    "neural_networks":  "ai",
    "deep_learning":    "ai",
    "transformers":     "ai",
    "llms":             "ai",
    "nlp":              "ai",
    "computer_vision":  "ai",
    "reinforcement_learning": "ai",
}

# Fallback channel when category is unknown
DEFAULT_CHANNEL = "math"

# Human-readable channel display names (for captions, metadata, etc.)
CHANNEL_DISPLAY: dict[str, dict] = {
    "math": {
        "name":     "Nphardmath",
        "tagline":  "Daily math shorts — geometry, algebra, probability & more.",
        "hashtags": ["#MathShorts", "#MathTok", "#LearnMath", "#MathPuzzle"],
    },
    "cs": {
        "name":     "Nphardcs",
        "tagline":  "CS concepts visualised — DSA, algorithms, systems.",
        "hashtags": ["#CSShorts", "#DSA", "#CodingTok", "#AlgorithmVisual", "#LearnToCode"],
    },
    "ai": {
        "name":     "Nphardai",
        "tagline":  "AI & ML explained visually — transformers, LLMs, neural nets.",
        "hashtags": ["#AIShorts", "#MachineLearning", "#DeepLearning", "#AITok", "#LearnAI"],
    },
}


def get_channel(category: str) -> str:
    """Return channel name for a given problem category."""
    return CATEGORY_TO_CHANNEL.get(category.lower().strip(), DEFAULT_CHANNEL)


def get_display(channel: str) -> dict:
    """Return display metadata for a channel."""
    return CHANNEL_DISPLAY.get(channel, CHANNEL_DISPLAY[DEFAULT_CHANNEL])


def channel_for_problem(problem: dict) -> str:
    """Convenience: extract category from problem dict and return channel."""
    category = problem.get("category", "").lower()
    return get_channel(category)
