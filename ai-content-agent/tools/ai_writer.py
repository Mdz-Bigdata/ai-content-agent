"""Script generation tool with local and optional OpenAI modes."""

from __future__ import annotations

import logging

from config import OPENAI_API_KEY, OPENAI_MODEL, USE_OPENAI


logger = logging.getLogger(__name__)


def _generate_local_script(topic: str) -> str:
    """Generate a short video script without external services."""
    return (
        f"开场：你是否也在关注「{topic}」？\n"
        "痛点：很多人知道方向，却不知道如何快速开始。\n"
        "内容：第一，先明确目标人群；第二，拆出三个最关键卖点；"
        "第三，用一个真实场景讲清楚价值。\n"
        "结尾：如果你想提升内容效率，可以从今天这一步开始执行。"
    )


def _generate_openai_script(topic: str) -> str | None:
    """Try generating a script with OpenAI, returning None on failure."""
    if not OPENAI_API_KEY:
        logger.warning("USE_OPENAI=true but OPENAI_API_KEY is empty; fallback to local writer")
        return None

    try:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "你是短视频内容策划专家，输出简洁、有节奏的中文短视频文案。",
                },
                {
                    "role": "user",
                    "content": f"请为这个选题生成一条60秒以内短视频文案：{topic}",
                },
            ],
            temperature=0.7,
        )
        content = response.choices[0].message.content
        return content.strip() if content else None
    except Exception:
        logger.exception("OpenAI script generation failed; fallback to local writer")
        return None


def generate_script(topic: str) -> str:
    """Generate a short video script for one topic."""
    logger.info("Generating script | topic=%s | use_openai=%s", topic, USE_OPENAI)

    if USE_OPENAI:
        script = _generate_openai_script(topic)
        if script:
            return script

    return _generate_local_script(topic)
