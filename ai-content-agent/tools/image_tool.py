"""Local cover image generation tool."""

from __future__ import annotations

import logging
from PIL import Image, ImageDraw, ImageFont
import random

from config import IMAGE_DIR, ensure_project_dirs


logger = logging.getLogger(__name__)


def generate_cover_image(topic: str, index: int) -> str:
    """Create a real PNG cover image and return its path."""
    ensure_project_dirs()
    image_path = IMAGE_DIR / f"cover_{index:03d}.png"

    # Create a colorful background
    colors = [
        (66, 153, 225),    # Blue
        (118, 75, 162),    # Purple
        (237, 100, 99),    # Red
        (111, 207, 151),   # Green
        (255, 191, 105),   # Orange
    ]
    bg_color = colors[index % len(colors)]
    
    # Create image
    width, height = 1280, 720
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Add gradient-like effect (without alpha)
    for i in range(height):
        if i % 2 == 0:  # Skip every other line for performance
            continue
        brightness = int(255 * (i / height) * 0.3)
        draw.line([(0, i), (width, i)], fill=(
            min(255, bg_color[0] + brightness),
            min(255, bg_color[1] + brightness),
            min(255, bg_color[2] + brightness)
        ), width=1)
    
    # Draw decorative elements (without alpha)
    for _ in range(10):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(0, width)
        y2 = random.randint(0, height)
        draw.line([(x1, y1), (x2, y2)], fill=(255, 255, 255), width=1)
    
    # Draw circles (without alpha)
    for _ in range(5):
        x = random.randint(0, width)
        y = random.randint(0, height)
        r = random.randint(20, 80)
        draw.ellipse([x-r, y-r, x+r, y+r], outline=(255, 255, 255), width=2)
    
    # Add text
    try:
        # Try to use a system font
        font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 48)
        font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
    except:
        # Fallback to default font
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # Draw centered text
    text_color = (255, 255, 255)
    
    # Title
    title = "AI Content Agent"
    bbox = draw.textbbox((0, 0), title, font=font_large)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    draw.text(((width - text_w) // 2, height // 2 - 60), title, fill=text_color, font=font_large)
    
    # Topic (truncated if too long)
    topic_text = topic[:50] + ("..." if len(topic) > 50 else "")
    bbox = draw.textbbox((0, 0), topic_text, font=font_small)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    draw.text(((width - text_w) // 2, height // 2 + 20), topic_text, fill=text_color, font=font_small)
    
    # Subtitle
    subtitle = f"Content #{index:03d}"
    bbox = draw.textbbox((0, 0), subtitle, font=font_small)
    text_w = bbox[2] - bbox[0]
    draw.text(((width - text_w) // 2, height // 2 + 80), subtitle, fill=(200, 200, 200), font=font_small)
    
    # Save image
    img.save(image_path, 'PNG')

    logger.info("Cover image generated | topic=%s | path=%s", topic, image_path)
    return str(image_path)
