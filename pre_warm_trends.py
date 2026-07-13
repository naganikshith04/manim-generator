#!/usr/bin/env python3
"""
pre_warm_trends.py — Pre-warm trend cache for all 3 channels before nightly pipeline.
Runs at 9:45 PM SGT. By 10 PM (Math), 10:30 PM (CS), 11 PM (AI), cache is hot.

Takes ~90s total. Pipelines save ~30s each and start at full speed.
"""

import sys
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

from src.trend_scraper import get_trends

CHANNELS = ["math", "cs", "ai"]

def main():
    logger.info("🔥 Pre-warming trend cache for tonight's pipelines...")

    for ch in CHANNELS:
        logger.info(f"\n── {ch.upper()} ──────────────────────────────")
        td = get_trends(ch)
        status = "✅ cache hit" if td.get("fresh") else "🔍 scraped fresh"
        logger.info(f"  {status} | concept: {td['concept']}")
        logger.info(f"  concept titles ({len(td.get('concept_titles', []))}): "
                    f"{td.get('concept_titles', [])[:2]}")
        logger.info(f"  style titles   ({len(td.get('style_titles', []))}): "
                    f"{td.get('style_titles', [])[:2]}")

    logger.info("\n✅ Cache warm. Pipelines will run at full speed tonight.")

if __name__ == "__main__":
    main()
