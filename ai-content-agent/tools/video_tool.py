"""Local video generation tool."""

from __future__ import annotations

import logging
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import random

from config import VIDEO_DIR, ensure_project_dirs


logger = logging.getLogger(__name__)


def create_frame(topic: str, text: str, frame_index: int, total_frames: int, section: str = "intro", width: int = 720, height: int = 405, background_image: str = None) -> np.ndarray:
    """Create a single video frame as numpy array (divisible by 16 for video codecs)."""
    # 根据不同章节使用不同配色方案
    color_schemes = {
        "intro": [(236, 72, 153), (168, 85, 247), (99, 102, 241)],  # 亮粉色-紫色-蓝色
        "pain": [(59, 130, 246), (14, 165, 233), (6, 182, 212)],    # 蓝色-青绿色
        "highlights": [(16, 185, 129), (5, 150, 105), (16, 185, 129)], # 绿色
        "cta": [(251, 191, 36), (245, 158, 11), (249, 115, 22)]    # 橙黄色
    }
    
    colors = color_schemes.get(section, color_schemes["intro"])
    color_index = int((frame_index / total_frames) * len(colors) * 2) % len(colors)  # 更平滑的颜色过渡
    bg_color = colors[color_index]
    
    # 如果有背景图，使用背景图，否则使用纯色背景
    if background_image:
        try:
            img = Image.open(background_image).convert('RGB')
            img = img.resize((width, height), Image.Resampling.LANCZOS)
            # 添加渐变色半透明蒙层 - 随时间变化
            alpha = 120 + int(30 * np.sin(frame_index * 0.03))  # 蒙层透明度动画
            overlay = Image.new('RGBA', (width, height), bg_color + (alpha,))
            img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
        except Exception as e:
            logger.warning(f"Failed to use background image: {e}, using solid background")
            img = Image.new('RGB', (width, height), bg_color)
    else:
        img = Image.new('RGB', (width, height), bg_color)
    
    draw = ImageDraw.Draw(img)
    
    # 装饰性动画元素 - 更多更有趣的动画
    for i in range(20):
        base_x = (width / 20) * i + 18
        base_y = height / 2 + 60 * np.sin(i * 0.5)
        x = int(base_x + 35 * np.sin(frame_index * 0.05 + i * 0.6))
        y = int(base_y + 50 * np.cos(frame_index * 0.03 + i * 0.4))
        r = max(4, int(12 + 18 * np.sin(frame_index * 0.07 + i)))  # 确保半径始终为正
        
        # 随机选择颜色，更丰富多彩
        particle_colors = [(255, 255, 255), (255, 220, 100), (100, 255, 200), (200, 150, 255)]
        particle_color = particle_colors[i % len(particle_colors)]
        draw.ellipse([x-r, y-r, x+r, y+r], fill=particle_color, outline=(255, 255, 255, 150), width=2)
    
    # 添加字体
    try:
        font_title = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 44)
        font_subtitle = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
        font_text = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
        font_emphasis = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
    except:
        font_title = ImageFont.load_default()
        font_subtitle = ImageFont.load_default()
        font_text = ImageFont.load_default()
        font_emphasis = font_text
    
    text_color = (255, 255, 255)
    
    # 根据章节类型设置标题
    section_titles = {
        "intro": "🔥 开场爆点",
        "pain": "💥 痛点暴击",
        "highlights": "✨ 核心亮点",
        "cta": "🚀 立即行动"
    }
    
    # 绘制章节标题
    section_title = section_titles.get(section, "AI Content Agent")
    bbox = draw.textbbox((0, 0), section_title, font=font_subtitle)
    text_w = bbox[2] - bbox[0]
    draw.text(((width - text_w) / 2, 20), section_title, fill=(255, 255, 255), font=font_subtitle)
    
    # 绘制主题（简短版）
    topic_text = topic[:45] + ("..." if len(topic) > 45 else "")
    bbox = draw.textbbox((0, 0), topic_text, font=font_text)
    text_w = bbox[2] - bbox[0]
    draw.text(((width - text_w) / 2, 60), topic_text, fill=(255, 255, 255), font=font_text)
    
    # 智能文本分段显示
    max_line_length = 26  # 每行最多字符数
    words = list(text)  # 按字符处理中文
    lines = []
    current_line = ""
    
    for char in words:
        test_line = current_line + char
        if len(test_line) <= max_line_length:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = char
    if current_line:
        lines.append(current_line)
    
    # 绘制文本内容（居中，有更好的间距，添加动画效果）
    y_offset = 110
    line_spacing = 34
    max_lines = 6
    
    # 计算文字显示进度，实现逐个出现的动画效果
    progress = frame_index / total_frames
    num_lines = min(len(lines), max_lines)
    lines_to_show = min(num_lines, int(progress * num_lines + 0.5))
    
    for line_num, line in enumerate(lines[:max_lines]):
        # 关键词高亮（简单的关键词识别）
        highlight_keywords = ["第一", "第二", "第三", "第四", "停", "别", "！", "赶紧", "必须", "千万", "太", "超级", "绝了", "立刻", "马上", "现在"]
        is_highlight = any(keyword in line for keyword in highlight_keywords)
        current_font = font_emphasis if is_highlight else font_text
        
        # 文字淡入效果 - 只显示已经"出现"的行
        if line_num < lines_to_show:
            # 计算该行的淡入进度
            if num_lines > 0:
                line_progress = (progress - line_num / num_lines) * num_lines
                line_progress = max(0, min(1, line_progress))
                alpha = int(255 * line_progress)
                
                bbox = draw.textbbox((0, 0), line, font=current_font)
                text_w = bbox[2] - bbox[0]
                
                # 添加轻微的左右摇摆动画
                shake_x = int(5 * np.sin(frame_index * 0.1 + line_num)) if is_highlight else 0
                
                # 高亮关键词用金色
                if is_highlight:
                    text_color = (255, 230, 100, alpha)
                else:
                    text_color = (255, 255, 255, alpha)
                
                draw.text(((width - text_w) / 2 + shake_x, y_offset), line, fill=text_color[:3], font=current_font)
        
        y_offset += line_spacing
    
    # 进度指示器（更大更明显）
    progress = frame_index / total_frames
    bar_width = 400
    bar_height = 8
    bar_x = (width - bar_width) / 2
    bar_y = height - 55
    
    # 背景条
    draw.rectangle([bar_x, bar_y, bar_x + bar_width, bar_y + bar_height], fill=(200, 200, 200))
    # 进度条（渐变效果）
    draw.rectangle([bar_x, bar_y, bar_x + int(bar_width * progress), bar_y + bar_height], fill=(255, 255, 255))
    
    # 帧计数器
    progress_text = f"{int(progress * 100)}% 完成 | {frame_index + 1}/{total_frames}"
    bbox = draw.textbbox((0, 0), progress_text, font=font_text)
    text_w = bbox[2] - bbox[0]
    draw.text(((width - text_w) / 2, bar_y + 20), progress_text, fill=(220, 220, 220), font=font_text)
    
    return np.array(img)


def split_script_into_sections(script: str) -> dict:
    """将文案按章节分割，为视频生成不同的场景"""
    sections = {
        "intro": "",
        "pain": "",
        "highlights": "",
        "cta": ""
    }
    
    lines = script.split("\n")
    current_section = "intro"
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # 简单的章节识别
        if "开场" in line or "开头" in line:
            current_section = "intro"
            content = line.split("：", 1)[-1] if "：" in line else line
            if content:
                sections[current_section] = content
        elif "痛点" in line:
            current_section = "pain"
            content = line.split("：", 1)[-1] if "：" in line else line
            if content:
                sections[current_section] = content
        elif "内容" in line or "亮点" in line:
            current_section = "highlights"
            content = line.split("：", 1)[-1] if "：" in line else line
            if content:
                sections[current_section] = content
        elif "结尾" in line or "行动" in line or "号召" in line:
            current_section = "cta"
            content = line.split("：", 1)[-1] if "：" in line else line
            if content:
                sections[current_section] = content
        else:
            # 追加到当前章节
            if sections[current_section]:
                sections[current_section] += " " + line
            else:
                sections[current_section] = line
    
    # 如果没有识别到章节，则按长度平均分配
    total_chars = sum(len(s) for s in sections.values())
    if total_chars < 20:
        mid1 = len(script) // 4
        mid2 = len(script) // 2
        mid3 = len(script) * 3 // 4
        sections["intro"] = script[:mid1]
        sections["pain"] = script[mid1:mid2]
        sections["highlights"] = script[mid2:mid3]
        sections["cta"] = script[mid3:]
    
    return sections


def generate_video(topic: str, script: str, index: int, duration: float = 45.0, fps: int = 15, background_images: list = None) -> str:
    """Create a longer, more engaging MP4 video file and return its path using imageio.
    
    Default duration is 45 seconds to break through 5s/10s/15s limitations!
    """
    ensure_project_dirs()
    video_path = VIDEO_DIR / f"video_{index:03d}.mp4"
    
    import imageio
    
    # 将文案按章节分割
    sections = split_script_into_sections(script)
    
    # 为每个章节分配时长
    section_durations = {
        "intro": duration * 0.20,    # 开场 20%
        "pain": duration * 0.25,    # 痛点 25%
        "highlights": duration * 0.35,  # 亮点 35%
        "cta": duration * 0.20      # 行动号召 20%
    }
    
    frames = []
    
    # 为每个章节生成帧
    section_names = list(sections.keys())
    for idx, (section_name, section_text) in enumerate(sections.items()):
        if not section_text:
            section_text = f"{section_name}内容精彩呈现！"
            
        section_duration = section_durations[section_name]
        section_frames = int(section_duration * fps)
        
        # 为当前章节选择背景图（循环使用）
        bg_image = None
        if background_images and len(background_images) > 0:
            bg_image = background_images[idx % len(background_images)]
        
        for i in range(section_frames):
            frame = create_frame(
                topic, 
                section_text, 
                i, 
                section_frames, 
                section=section_name,
                background_image=bg_image
            )
            frames.append(frame)
    
    # 使用更高质量的编码设置
    writer = imageio.get_writer(
        str(video_path), 
        fps=fps, 
        codec='libx264', 
        quality=9,
        macro_block_size=16
    )
    
    for frame in frames:
        writer.append_data(frame)
    writer.close()
    
    logger.info("Video generated | topic=%s | path=%s | duration=%.1fs | frames=%d", 
                topic, video_path, duration, len(frames))
    return str(video_path)


def generate_video_with_images(topic: str, script: str, index: int, background_images: list, duration: float = 45.0, fps: int = 15) -> str:
    """Create a video using uploaded background images.
    
    This is a convenience wrapper for generate_video with background_images.
    """
    return generate_video(topic, script, index, duration, fps, background_images)
