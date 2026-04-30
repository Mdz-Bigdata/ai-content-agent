"""Command line entry point for the AI content automation agent."""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from agent.brain import run_agent
from config import LOG_FILE, OUTPUT_DIR, ensure_project_dirs


def setup_logging() -> None:
    """Configure console and file logging for the whole application."""
    ensure_project_dirs()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def parse_args() -> argparse.Namespace:
    """Parse runtime arguments with safe defaults for a quick demo run."""
    parser = argparse.ArgumentParser(description="AI content automation agent")
    parser.add_argument(
        "--goal",
        default="生成适合短视频平台的内容",
        help="Content generation goal",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=5,
        help="Number of content items to generate",
    )
    return parser.parse_args()


def save_results(results: list[dict[str, str]]) -> Path:
    """Persist generation results to output/data.json."""
    ensure_project_dirs()
    output_file = OUTPUT_DIR / "data.json"
    output_file.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return output_file


def main() -> None:
    """Run the agent, print results, and save JSON output."""
    setup_logging()
    args = parse_args()

    if args.count <= 0:
        raise ValueError("--count must be greater than 0")

    logger = logging.getLogger(__name__)
    logger.info("Agent started | goal=%s | count=%s", args.goal, args.count)

    results = run_agent(goal=args.goal, count=args.count)
    output_file = save_results(results)

    print("\nAI Content Agent finished successfully.\n")
    print(f"Goal: {args.goal}")
    print(f"Generated items: {len(results)}")
    print(f"JSON output: {output_file}")
    print("\nResults:")
    print(json.dumps(results, ensure_ascii=False, indent=2))

    logger.info("Agent finished | output=%s | items=%s", output_file, len(results))


if __name__ == "__main__":
    main()
