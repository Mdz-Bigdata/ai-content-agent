# ai-content-agent

`ai-content-agent` 是一个面向短视频内容生产流程的 AI Agent 示例项目。它将“选题、文案、封面、视频、结果归档、日志追踪”拆成清晰的任务链路，适合作为内容自动化系统、Agent 工程实践或 GitHub 开源项目模板。

项目默认使用本地模拟生成能力，不依赖外部 API 即可运行。你也可以通过环境变量开启 OpenAI 文案生成。

## 核心能力

- 任务拆解：Planner 将目标拆解为 `topic -> script -> image -> video`
- 批量生成：支持通过参数一次生成多条短视频内容
- 工具调用：Executor 统一调度文案、图片、视频工具
- 日志系统：完整记录每一步执行过程、生成结果和异常信息
- 本地产物：自动生成 `output/data.json`、封面图片和 mp4 视频文件

## 快速开始

```bash
pip install -r requirements.txt
python main.py
```

生成指定数量内容：

```bash
python main.py --count 10
```

指定生成目标：

```bash
python main.py --goal "为电商新品生成短视频内容" --count 3
```

## OpenAI 可选模式

默认情况下，项目使用本地字符串生成文案。若需要接入 OpenAI，可设置：

```bash
set USE_OPENAI=true
set OPENAI_API_KEY=your_api_key
python main.py --count 3
```

未配置 API Key 或调用失败时，系统会自动回退到本地生成逻辑，保证流程不中断。

## 示例输出

```text
AI Content Agent finished successfully.

Goal: 生成适合短视频平台的内容
Generated items: 5
JSON output: C:\path\to\ai-content-agent\output\data.json

Results:
[
  {
    "topic": "短视频选题 1：生成适合短视频平台的内容的实用方法",
    "script": "开场：你是否也在关注...",
    "image": "C:\path\to\output\images\cover_001.png",
    "video": "C:\path\to\output\videos\video_001.mp4"
  }
]
```

## 项目结构

```text
ai-content-agent/
├── main.py                  # 命令行入口，运行 Agent 并保存 JSON
├── config.py                # 路径、目录、OpenAI 开关配置
├── requirements.txt         # 项目依赖
├── README.md                # 项目说明
├── .gitignore               # Python 标准忽略规则
├── agent/
│   ├── brain.py             # Agent 总控入口
│   ├── planner.py           # 任务流程规划
│   ├── executor.py          # 批量执行任务
│   └── memory.py            # 简单历史记忆
├── tools/
│   ├── ai_writer.py         # 文案生成工具
│   ├── image_tool.py        # 封面图片生成工具
│   └── video_tool.py        # 视频生成工具
├── logs/
│   └── agent.log            # 执行日志
└── output/
    ├── data.json            # 结构化结果
    ├── images/              # 生成的封面文件
    └── videos/              # 生成的视频文件
```

## Demo 说明

运行 `python main.py` 后，项目会默认生成 5 条短视频内容，并在本地创建多个封面图片和视频文件：

- `output/images/cover_001.png`
- `output/images/cover_002.png`
- `output/videos/video_001.mp4`
- `output/videos/video_002.mp4`
- `output/data.json`

图片和视频文件默认使用模拟内容写入，便于在没有图像生成和视频合成服务的环境中演示完整 Agent 流程。

## 应用场景

- 自媒体：批量生成短视频选题、脚本和发布素材
- 电商内容：围绕商品卖点生成视频脚本和素材占位文件
- 自动化内容生产：作为内容流水线、Agent 调度系统或内部工具的基础模板

## 日志

执行日志写入：

```text
logs/agent.log
```

日志包含任务规划、每条内容生成过程、文件路径和错误信息，方便追踪 Agent 执行链路。
