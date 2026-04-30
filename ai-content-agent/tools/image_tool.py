"""Local cover image generation tool."""

from __future__ import annotations

import logging

from config import IMAGE_DIR, ensure_project_dirs


logger = logging.getLogger(__name__)


def generate_cover_image(topic: str, index: int) -> str:
    """Create a local placeholder PNG file and return its path."""
    ensure_project_dirs()
    image_path = IMAGE_DIR / f"cover_{index:03d}.png"

    # This placeholder keeps the demo dependency-light while preserving file output.
    fake_png_content = (
        "AI Content Agent Placeholder Image\n"
        f"Topic: {topic}\n"
        "Replace this file with a real generated cover image in production.\n"
    )
    image_path.write_text(fake_png_content, encoding="utf-8")

    logger.info("Cover image generated | topic=%s | path=%s", topic, image_path)
    return str(image_path)
