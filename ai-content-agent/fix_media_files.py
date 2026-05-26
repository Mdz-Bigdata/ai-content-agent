#!/usr/bin/env python3
"""Script to regenerate all media files with working ones."""

import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

import json
from tools.image_tool import generate_cover_image
from tools.video_tool import generate_video


def main():
    """Regenerate all media files."""
    print("=" * 60)
    print("Regenerating Media Files")
    print("=" * 60)
    
    # Load data from data.json if exists
    data_file = Path(__file__).parent / "output" / "data.json"
    data = []
    if data_file.exists():
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"Loaded {len(data)} items from data.json")
    else:
        # Create sample data
        data = [
            {"index": 1, "topic": "AI 内容生成", "script": "使用 AI 生成内容的简单介绍"},
            {"index": 2, "topic": "机器学习入门", "script": "机器学习基础概念讲解"},
            {"index": 3, "topic": "Python 编程技巧", "script": "提高 Python 编程效率的小技巧"},
            {"index": 4, "topic": "Web 开发基础", "script": "现代 Web 开发入门教程"},
            {"index": 5, "topic": "数据科学概览", "script": "数据科学领域介绍"},
        ]
        print(f"Created {len(data)} sample items")
    
    # Regenerate each item
    for item in data:
        idx = item.get("index", item.get("id", 1))
        topic = item.get("topic", "测试主题")
        script = item.get("script", "测试脚本内容")
        
        print(f"\nProcessing item {idx}...")
        
        # Generate image
        print(f"  - Generating cover image...")
        img_path = generate_cover_image(topic, idx)
        print(f"    ✓ {img_path}")
        
        # Generate video
        print(f"  - Generating video...")
        vid_path = generate_video(topic, script, idx)
        print(f"    ✓ {vid_path}")
    
    print("\n" + "=" * 60)
    print("✓ All media files regenerated!")
    print("=" * 60)
    print("\nFiles should now open correctly in your media player!")


if __name__ == "__main__":
    main()