"""Local video generation tool."""

from __future__ import annotations

import logging

from config import VIDEO_DIR, ensure_project_dirs


logger = logging.getLogger(__name__)


def generate_video(topic: str, script: str, index: int) -> str:
    """Create a local placeholder MP4 file and return its path."""
    ensure_project_dirs()
    video_path = VIDEO_DIR / f"video_{index:03d}.mp4"

    # The file is a simulated video artifact for demo and pipeline testing.
    fake_mp4_content = (
        "AI Content Agent Placeholder Video\n"
        f"Topic: {topic}\n"
        f"Script:\n{script}\n"
        "Replace this file with a real video renderer in production.\n"
    )
    video_path.write_text(fake_mp4_content, encoding="utf-8")

    logger.info("Video generated | topic=%s | path=%s", topic, video_path)
    return str(video_path)
