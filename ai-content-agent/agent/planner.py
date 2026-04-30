"""Task planner for the AI content automation workflow."""

from __future__ import annotations

import logging


logger = logging.getLogger(__name__)


def create_plan(goal: str) -> list[str]:
    """Return the fixed task flow used by the content agent."""
    plan = ["topic", "script", "image", "video"]
    logger.info("Planner created workflow | goal=%s | plan=%s", goal, plan)
    return plan
