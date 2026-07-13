"""
trend_scraper.py — Scrape viral YouTube Shorts titles for today's concept.

Flow:
  series_state_{channel}.json + curriculum_{channel}.json
    → today's concept + search_query
    → yt-dlp (known channels + concept search)
    → sorted by views
    → cached 24h in data/trends_cache.json
    → returns top 6 title strings for prompt injection
"""

import json
import subprocess
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Optional

logger = logging.getLogger(__name__)

_YT_DLP_PATHS = [
    "/home/nagan/.local/bin/yt-dlp",
    "/usr/local/bin/yt-dlp",
    "yt-dlp",
]

DATA_DIR  = Path(__file__).parent.parent / "data"
CACHE_FILE = DATA_DIR / "trends_cache.json"
CACHE_TTL  = 23  # hours — refresh just before the next daily run

# Confirmed Shorts-tab channels per pipeline channel (verified Jul 13 2026)
CHANNEL_URLS = {
    "math": [
        "https://www.youtube.com/@3blue1brown/shorts",
        "https://www.youtube.com/@MindYourDecisions/shorts",
        "https://www.youtube.com/@thinktwice2/shorts",
    ],
    "cs": [
        "https://www.youtube.com/@Fireship/shorts",
        "https://www.youtube.com/@ByteByteGo/shorts",
        "https://www.youtube.com/@NeetCode/shorts",
    ],
    "ai": [
        "https://www.youtube.com/@3blue1brown/shorts",
        "https://www.youtube.com/@TwoMinutePapers/shorts",
        "https://www.youtube.com/@statquest/shorts",
        "https://www.youtube.com/@IBMTechnology/shorts",
    ],
}

# Math phase → search queries (phase read from series_state.json)
MATH_PHASE_QUERIES = {
    "geometry":    ["geometry visual proof shorts viral", "circle theorem surprising proof shorts"],
    "algebra":     ["algebra trick mind blown shorts", "equation solving shortcut shorts"],
    "probability": ["probability paradox counterintuitive shorts", "statistics surprising result shorts"],
}


def _find_ytdlp() -> Optional[str]:
    for p in _YT_DLP_PATHS:
        try:
            result = subprocess.run([p, "--version"], capture_output=True, timeout=5)
            if result.returncode == 0:
                return p
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
    return None


def _run_ytdlp(ytdlp: str, args: List[str], timeout: int = 40) -> List[str]:
    """Run yt-dlp and return stdout lines."""
    try:
        result = subprocess.run(
            [ytdlp] + args,
            capture_output=True, text=True, timeout=timeout
        )
        return [l for l in result.stdout.strip().split("\n") if l.strip()]
    except subprocess.TimeoutExpired:
        logger.warning("yt-dlp timeout")
        return []
    except Exception as e:
        logger.warning(f"yt-dlp error: {e}")
        return []


def _parse_line(line: str, require_short: bool = True) -> Optional[dict]:
    """Parse a |||‑delimited yt-dlp print line."""
    parts = line.split("|||")
    if len(parts) < 3:
        return None
    title = parts[0].strip()
    if not title or title.startswith("ERROR"):
        return None
    try:
        views = int(parts[1]) if str(parts[1]).strip().isdigit() else 0
    except (ValueError, TypeError):
        views = 0
    raw_dur = str(parts[2]).strip()
    if raw_dur.isdigit():
        duration = int(raw_dur)
    else:
        duration = None  # NA = unknown, treat as within range for channel Shorts
    # For search results filter by duration; for channel Shorts (NA) trust the source
    if require_short and duration is not None and duration > 90:
        return None
    return {"title": title, "views": views, "duration": duration}


def _scrape_channel(ytdlp: str, url: str, limit: int = 30) -> List[dict]:
    """Harvest recent Shorts from a known channel /shorts page.
    Duration is often NA in flat-playlist — that's fine, it's a Shorts tab."""
    lines = _run_ytdlp(ytdlp, [
        url, "--flat-playlist",
        "--print", "%(title)s|||%(view_count)s|||%(duration)s",
        "--no-warnings", "--quiet",
        "--playlist-end", str(limit),
    ])
    results = []
    for line in lines:
        item = _parse_line(line, require_short=False)  # trust /shorts page
        if item:
            results.append(item)
    return results


def _search_query(ytdlp: str, query: str, limit: int = 15) -> List[dict]:
    """Search YouTube for a query, return Shorts-length results."""
    lines = _run_ytdlp(ytdlp, [
        f"ytsearch{limit}:{query}",
        "--flat-playlist",
        "--print", "%(title)s|||%(view_count)s|||%(duration)s",
        "--no-warnings", "--quiet",
    ])
    results = []
    for line in lines:
        item = _parse_line(line)
        if item and item["duration"] <= 90:
            results.append(item)
    return results


def _load_cache() -> dict:
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text())
        except Exception:
            pass
    return {}


def _save_cache(cache: dict):
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(json.dumps(cache, indent=2))


def _is_fresh(cache: dict, key: str) -> bool:
    entry = cache.get(key, {})
    ts = entry.get("fetched_at")
    if not ts:
        return False
    age = datetime.now() - datetime.fromisoformat(ts)
    return age < timedelta(hours=CACHE_TTL)


def _get_series_info(channel: str) -> dict:
    """Read series state + curriculum to get today's concept and search queries."""
    if channel == "math":
        state_path = DATA_DIR / "series_state.json"
        if state_path.exists():
            state = json.loads(state_path.read_text())
            phase = state.get("phase", "geometry")
            return {
                "concept": f"{phase.capitalize()} (phase)",
                "search_queries": MATH_PHASE_QUERIES.get(phase, MATH_PHASE_QUERIES["geometry"]),
            }
        return {"concept": "geometry", "search_queries": MATH_PHASE_QUERIES["geometry"]}

    # CS / AI — read curriculum for today's concept
    state_file   = DATA_DIR / f"series_state_{channel}.json"
    curriculum_f = DATA_DIR / f"curriculum_{channel}.json"

    concept      = channel.upper()
    search_queries = [f"{channel} concept explained visually shorts"]

    if state_file.exists() and curriculum_f.exists():
        state      = json.loads(state_file.read_text())
        curriculum = json.loads(curriculum_f.read_text())
        day        = state.get("day", 1)
        day_data   = next((d for d in curriculum["days"] if d["day"] == day), None)
        if day_data:
            concept        = day_data["concept"]
            search_queries = [
                day_data["search_query"],
                f"{concept} explained visually shorts",
            ]

    return {"concept": concept, "search_queries": search_queries}


def get_trends(channel: str, top_n: int = 6) -> dict:
    """
    Main entry point. Returns:
    {
        "concept":  "Recursion",
        "titles":   ["Binary tree recursion explained...", ...],
        "fresh":    True/False,
    }
    """
    ytdlp = _find_ytdlp()
    if not ytdlp:
        logger.warning("yt-dlp not found — trend scraping disabled")
        return {"concept": "", "titles": [], "fresh": False}

    series_info    = _get_series_info(channel)
    concept        = series_info["concept"]
    search_queries = series_info["search_queries"]

    cache_key = f"{channel}_{concept.replace(' ', '_').lower()}"
    cache     = _load_cache()

    if _is_fresh(cache, cache_key):
        logger.info(f"Trend cache hit: {cache_key}")
        titles = cache[cache_key].get("titles", [])
        return {"concept": concept, "titles": titles[:top_n], "fresh": True}

    logger.info(f"Scraping trends for [{channel}] concept: {concept}")
    channel_items = []
    search_items  = []

    # 1. Harvest known viral channels (style examples — hook patterns)
    for url in CHANNEL_URLS.get(channel, [])[:2]:
        logger.info(f"  Channel harvest: {url}")
        results = _scrape_channel(ytdlp, url, limit=20)
        channel_items.extend(results)
        logger.info(f"    → {len(results)} items")

    # 2. Concept-specific search (topic-aligned titles)
    for query in search_queries[:2]:
        logger.info(f"  Search: {query}")
        results = _search_query(ytdlp, query, limit=15)
        search_items.extend(results)
        logger.info(f"    → {len(results)} items")

    def _dedup(items):
        seen, out = set(), []
        for item in items:
            t = item["title"].lower().strip()
            if t not in seen:
                seen.add(t)
                out.append(item)
        return out

    # Search results sorted by views (have real view counts)
    search_sorted  = sorted(_dedup(search_items), key=lambda x: x["views"] or 0, reverse=True)
    # Channel results: keep as-is (from proven channels, no view count in flat-playlist)
    channel_deduped = _dedup(channel_items)

    # Top titles: concept-specific search first, then style examples from channels
    concept_titles = [i["title"] for i in search_sorted[:5]]
    style_titles   = [i["title"] for i in channel_deduped[:8]]
    all_titles     = concept_titles + style_titles

    # Update cache
    cache[cache_key] = {
        "fetched_at":      datetime.now().isoformat(),
        "concept":         concept,
        "titles":          all_titles[:20],
        "concept_titles":  concept_titles,
        "style_titles":    style_titles,
    }
    _save_cache(cache)

    logger.info(f"  Cached {len(concept_titles)} concept + {len(style_titles)} style titles for {cache_key}")
    return {
        "concept":         concept,
        "titles":          all_titles[:top_n],
        "concept_titles":  concept_titles,
        "style_titles":    style_titles,
        "fresh":           False,
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for ch in ["math", "cs", "ai"]:
        print(f"\n{'='*50}")
        result = get_trends(ch)
        print(f"Channel: {ch} | Concept: {result['concept']}")
        print("Top titles:")
        for t in result["titles"]:
            print(f"  - {t}")
