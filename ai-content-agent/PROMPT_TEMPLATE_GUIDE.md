# 提示词模版说明

## 🎯 功能概述

截图中的结构已作为内置提示词模版，而非固定的输出文案。系统会基于用户需求 + 提示词模版，使用大模型生成适合的文案。

## 🤖 支持的模型提供商

| 提供商 | 环境变量值 | 说明 |
|---------|-----------|------|
| **local** | `local` | 本地模式，不需要 API Key（默认） |
| **OpenAI** | `openai` | GPT-4o, GPT-4o-mini 等 |
| **Anthropic** | `anthropic` | Claude 3.5 Sonnet 等 |
| **Google** | `google` | Gemini 2.0 Flash 等 |
| **阿里云百炼** | `dashscope` | Qwen 通义千问系列 |

## 📝 提示词模版

```
你是短视频内容策划专家，需要为用户选题生成60秒以内的中文短视频文案。

请严格按照以下结构输出，每个部分都要有具体内容，不要留空：

开场：[用问句或钩子吸引用户注意，直接关联选题]
痛点：[分析目标用户的痛点和困扰]
内容：[第一，...；第二，...；第三，...；给出3个具体要点]
结尾：[给出行动号召，引导点赞、关注或执行]

现在请为这个选题生成文案：{topic}

请直接按上述4个部分输出，无需其他解释。
```

## 🔧 配置说明

### 快速开始

1. 复制配置示例文件：
```bash
cp .env.example .env
```

2. 编辑 `.env` 文件，填写你的配置

### 使用 OpenAI

```bash
# 设置模型提供商
export MODEL_PROVIDER=openai
export OPENAI_API_KEY=sk-xxxxxxxxxx
export OPENAI_MODEL=gpt-4o-mini  # 可选
export OPENAI_TEMPERATURE=0.8     # 可选
```

### 使用 Anthropic (Claude)

```bash
export MODEL_PROVIDER=anthropic
export ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxx
export ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
```

### 使用 Google (Gemini)

```bash
export MODEL_PROVIDER=google
export GOOGLE_API_KEY=xxxxxxxxxx
export GOOGLE_MODEL=gemini-2.0-flash-exp
```

### 使用阿里云百炼 (Qwen)

```bash
export MODEL_PROVIDER=dashscope
export DASHSCOPE_API_KEY=sk-xxxxxxxxxx
export DASHSCOPE_MODEL=qwen-plus
```

## 📁 相关文件

- `config.py` - 配置文件，包含所有模型提供商配置
- `tools/ai_writer.py` - 文案生成工具，包含提示词模版和多模型支持
- `test_prompt_template.py` - 测试脚本
- `.env.example` - 配置示例文件

## 🎬 输出示例

### 本地模式（无 API Key）
```
开场：你是否也在关注「如何制作美食探店」？
痛点：很多人知道方向，却不知道如何快速开始。
内容：第一，先明确目标人群；第二，拆出三个最关键卖点；第三，用一个真实场景讲清楚价值。
结尾：如果你想提升内容效率，可以从今天这一步开始执行。
```

### OpenAI/Gemini/Qwen 模式
将生成真正符合选题的个性化文案！

## 🔌 安装依赖

如需使用特定模型，请安装对应的 SDK：

```bash
pip install openai              # OpenAI
pip install anthropic           # Anthropic
pip install google-generativeai # Google
pip install dashscope           # 阿里云百炼
```

或者安装所有依赖：
```bash
pip install -r requirements.txt
```
