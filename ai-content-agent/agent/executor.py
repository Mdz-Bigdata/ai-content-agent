"""Plan executor that calls tools and builds final content records."""

from __future__ import annotations

import logging

from agent.memory import Memory
from tools.ai_writer import generate_script
from tools.image_tool import generate_cover_image
from tools.video_tool import generate_video


logger = logging.getLogger(__name__)


def generate_topic(goal: str, index: int) -> str:
    """Generate a deterministic local topic for a content item."""
    templates = [
        "实用方法",
        "避坑指南",
        "新手入门",
        "高效流程",
        "案例拆解",
        "趋势观察",
        "清单总结",
        "对比评测",
        "常见误区",
        "快速上手",
    ]
    label = templates[(index - 1) % len(templates)]
    return f"短视频选题 {index}：{goal}的{label}"


def execute_plan(
    goal: str,
    count: int,
    plan: list[str],
    memory: Memory,
) -> list[dict[str, str]]:
    """Execute all planned steps for multiple content items."""
    results: list[dict[str, str]] = []

    for index in range(1, count + 1):
        context: dict[str, str] = {}
        logger.info("Starting content item | index=%s | plan=%s", index, plan)

        try:
            for step in plan:
                logger.info("Executing step | index=%s | step=%s", index, step)

                if step == "topic":
                    context["topic"] = generate_topic(goal, index)
                elif step == "script":
                    context["script"] = generate_script(context["topic"])
                elif step == "image":
                    context["image"] = generate_cover_image(context["topic"], index)
                elif step == "video":
                    context["video"] = generate_video(
                        topic=context["topic"],
                        script=context["script"],
                        index=index,
                    )
                else:
                    raise ValueError(f"Unknown plan step: {step}")

            memory.add(context)
            results.append(context)
            logger.info("Content item generated | index=%s | result=%s", index, context)

        except Exception:
            logger.exception("Content item failed | index=%s", index)
            raise

    logger.info("All content items generated | total=%s", len(results))
    return results
