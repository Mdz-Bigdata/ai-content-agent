"""Script generation tool with multiple LLM provider support using model_service."""

from __future__ import annotations
import logging
from models.model_service import model_service

logger = logging.getLogger(__name__)
# 提示词模板 - 优化版，更有趣更有创意
PROMPT_TEMPLATE = """你是顶级短视频内容策划大师，擅长创作爆款带货短视频文案！
请为以下选题创作一篇**有趣、有创意、不拘一格、定位清晰、亮点突出**的中文短视频文案。
### 核心要求：
✅ **开场**：必须像钩子一样，3秒内抓眼球！可以用夸张反问、制造悬念、直击痛点，或者用反差感开场，让用户忍不住想看完！
✅ **语言风格**：有趣！活泼！接地气！像朋友聊天一样！可以用网络热词、口语化表达，偶尔有点小夸张但不油腻！
✅ **内容**：亮点突出！卖点清晰！要有具体的场景和细节，让用户有画面感！给3-4个核心亮点，每个都要让人眼前一亮！
✅ **节奏**：紧凑有力，没有废话！每一句都要有信息量！
✅ **结尾**：有力的行动号召！引导点赞、关注、评论或下单！
### 输出结构（严格按这个格式）：
开场：[你的爆点开场]
痛点：[精准戳中用户痛点，用场景化表达]
亮点：[第一，...；第二，...；第三，...；给3-4个让人眼前一亮的核心亮点]
结尾：[行动号召，引导互动或转化]
现在，请为这个选题创作文案：{topic}
直接按上述4个部分输出，不要加其他解释。文案要足够长，适合30-60秒的视频时长！"""

def generate_script(topic: str) -> str:
    """Generate a short video script using the configured default model.
    Uses the prompt template + topic + configured text model to generate content.
    """
    logger.info("Generating script | topic=%s", topic)
    try:
        # 使用配置的默认模型生成文案
        result = model_service.generate_text(
            prompt=PROMPT_TEMPLATE.format(topic=topic)
        )
        if result["success"] and result["content"]:
            return result["content"]
        logger.warning("Model generation failed, using fallback")
    except Exception as e:
        logger.exception("Script generation failed: %s", str(e))
    # 如果生成失败，返回一个更有趣的备用文案
    return (
        f"开场：停！别划走！「{topic}」的秘密我只说一遍！\n"
        "痛点：是不是还在瞎忙活？踩了无数坑，花了冤枉钱，结果还是一团糟？\n"
        "亮点：第一，颠覆认知的新方法，简单到离谱；第二，亲测有效的实战技巧，看完就能用；第三，隐藏彩蛋，一般人我不告诉他！\n"
        "结尾：赶紧点赞收藏，关注我，下期带你解锁更多硬核干货！错过可就找不到啦！"
        )