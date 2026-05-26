"""Shared configuration and path helpers for ai-content-agent."""

from __future__ import annotations

import os
from pathlib import Path
from enum import Enum


BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
OUTPUT_DIR = BASE_DIR / "output"
IMAGE_DIR = OUTPUT_DIR / "images"
VIDEO_DIR = OUTPUT_DIR / "videos"
UPLOAD_DIR = OUTPUT_DIR / "uploads"
LOG_FILE = LOG_DIR / "agent.log"


class ModelProvider(Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    DASHSCOPE = "dashscope"  # 阿里云百炼
    LOCAL = "local"


# 模型配置
MODEL_PROVIDER = ModelProvider(os.getenv("MODEL_PROVIDER", "local"))

# OpenAI 配置
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.8"))

# Anthropic (Claude) 配置
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022")
ANTHROPIC_TEMPERATURE = float(os.getenv("ANTHROPIC_TEMPERATURE", "0.8"))

# Google (Gemini) 配置
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GOOGLE_MODEL = os.getenv("GOOGLE_MODEL", "gemini-2.0-flash-exp")
GOOGLE_TEMPERATURE = float(os.getenv("GOOGLE_TEMPERATURE", "0.8"))

# 阿里云百炼 配置
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
DASHSCOPE_MODEL = os.getenv("DASHSCOPE_MODEL", "qwen-plus")
DASHSCOPE_TEMPERATURE = float(os.getenv("DASHSCOPE_TEMPERATURE", "0.8"))


def ensure_project_dirs() -> None:
    """Create runtime directories required by the agent."""
    for directory in (LOG_DIR, OUTPUT_DIR, IMAGE_DIR, VIDEO_DIR, UPLOAD_DIR):
        directory.mkdir(parents=True, exist_ok=True)
