"""Shared configuration and path helpers for ai-content-agent."""

from __future__ import annotations

import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
OUTPUT_DIR = BASE_DIR / "output"
IMAGE_DIR = OUTPUT_DIR / "images"
VIDEO_DIR = OUTPUT_DIR / "videos"
LOG_FILE = LOG_DIR / "agent.log"

# OpenAI support is optional. The default local mode keeps the demo runnable.
USE_OPENAI = os.getenv("USE_OPENAI", "false").lower() == "true"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def ensure_project_dirs() -> None:
    """Create runtime directories required by the agent."""
    for directory in (LOG_DIR, OUTPUT_DIR, IMAGE_DIR, VIDEO_DIR):
        directory.mkdir(parents=True, exist_ok=True)
