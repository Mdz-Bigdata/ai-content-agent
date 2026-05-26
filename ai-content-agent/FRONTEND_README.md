# AI Content Agent - 前端界面

## 🚀 快速开始

### 方式一：一键启动（推荐）

**macOS/Linux:**
```bash
cd ai-content-agent/ai-content-agent
chmod +x start.sh
./start.sh
```

**Windows:**
```cmd
cd ai-content-agent\ai-content-agent
start.bat
```

### 方式二：手动启动（推荐给开发者）

#### 步骤 1：创建并激活虚拟环境
```bash
cd ai-content-agent/ai-content-agent

# 创建虚拟环境（仅第一次需要）
python3 -m venv venv

# 激活虚拟环境
# macOS/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate.bat
```

#### 步骤 2：安装 Python 依赖并启动后端
```bash
# 在虚拟环境中
pip install -r requirements.txt
python api.py
```
后端将运行在: http://localhost:8000

#### 步骤 3：启动前端服务（新终端）
```bash
cd ai-content-agent/ai-content-agent/frontend
npm install
npm run dev
```
前端将运行在: http://localhost:3000

## 📁 项目结构

```
ai-content-agent/
├── api.py                 # FastAPI 后端服务
├── main.py                # 原始命令行入口
├── requirements.txt       # Python 依赖
├── start.sh              # macOS/Linux 启动脚本
├── start.bat             # Windows 启动脚本
├── frontend/
│   ├── src/
│   │   ├── components/   # React 组件
│   │   ├── App.jsx       # 主应用
│   │   └── main.jsx      # 入口文件
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
├── agent/                # AI Agent 核心代码
├── tools/                # 工具模块
└── output/               # 生成内容目录
```

## 🎯 功能特性

- ✅ 智能内容生成（选题 → 文案 → 封面 → 视频）
- ✅ 现代化 React 界面
- ✅ 美观的 UI 设计
- ✅ 实时生成进度显示
- ✅ 生成结果展示
- ✅ 响应式设计

## 🔧 技术栈

**后端:**
- FastAPI - Web 框架
- Uvicorn - ASGI 服务器
- Python - 编程语言

**前端:**
- React 18 - UI 框架
- Vite - 构建工具
- Tailwind CSS - 样式框架

## 📡 API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/` | GET | API 信息 |
| `/api/generate` | POST | 生成内容 |
| `/api/results` | GET | 获取结果 |
| `/api/images/{filename}` | GET | 获取图片 |
| `/api/videos/{filename}` | GET | 获取视频 |

## 💡 使用说明

1. 在浏览器中打开 http://localhost:3000
2. 输入内容目标（如：为电商新品生成短视频内容）
3. 选择生成数量（1-20条）
4. 点击"开始生成"按钮
5. 等待生成完成，查看结果！
