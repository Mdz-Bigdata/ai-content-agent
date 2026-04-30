"""Agent brain that coordinates planning and execution."""

from __future__ import annotations

import logging

from agent.executor import execute_plan
from agent.memory import Memory
from agent.planner import create_plan


logger = logging.getLogger(__name__)


def run_agent(goal: str, count: int) -> list[dict[str, str]]:
    """Run the complete AI content workflow for a goal and item count."""
    logger.info("Brain received goal | goal=%s | count=%s", goal, count)

    memory = Memory()
    plan = create_plan(goal)
    logger.info("Plan created | steps=%s", " -> ".join(plan))

    results = execute_plan(goal=goal, count=count, plan=plan, memory=memory)
    logger.info("Execution completed | generated=%s", len(results))

    return results
