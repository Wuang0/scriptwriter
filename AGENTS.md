# AGENTS.md

This file provides guidance to Codex (Codex.ai/code) when working with code in this repository.

## 项目概述

这是一个基于 LangGraph 和 FastAPI 的AI剧本杀创作助手（Scriptwriter MVP），结合了 React + Vite 前端和 Python 后端。项目采用人机协作模式，通过状态机驱动的流程来生成剧本杀的世界观、角色、线索、手法和完整剧本。

## 开发环境设置

### 后端设置

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 启动后端开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或者使用提供的脚本
bash uvicorn_run.sh
```

### 前端设置

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 代码检查
npm run lint

# 预览生产构建
npm run preview
```

## 核心架构

### 后端架构（Python + FastAPI）

- **app/main.py**: FastAPI 应用入口，配置 CORS 和生命周期管理
- **app/core/**: LangGraph 核心逻辑
  - `graph.py`: 状态机工作流定义，包含路由逻辑和节点连接
  - `state.py`: 脚本创作状态定义（ScriptState, StageData）
  - `agents.py`: AI 代理调用逻辑（Aether 世界观生成, Persona 角色生成）
- **app/api/**: REST API 路由
  - `projects.py`: 项目管理相关 API
- **app/db/**: 数据库层
  - `client.py`: MongoDB (Motor) 连接和 Beanie ODM 配置
- **app/models/**: 数据模型
  - `project.py`: 项目数据模型定义

### 前端架构（React + Vite）

- **main.jsx**: React 应用入口
- **App.jsx**: 路由配置和全局设置
- **components/**: React 组件
  - `Layout.jsx`: 应用布局组件
  - 各个创作阶段组件：`WorldviewStage.jsx`, `CharacterStage.jsx`, `ClueStage.jsx`, `TrickStage.jsx`, `ScriptStage.jsx`, `ReviewStage.jsx`
  - 编辑器组件：`MarkdownEditor.jsx`, `ScriptMarkdownRenderer.jsx`, `MarkdownTemplate.jsx`
- **pages/**: 页面组件
  - `DashboardPage.jsx`: 仪表板页面
  - `ProjectsPage.jsx`: 项目管理页面

### LangGraph 状态机

项目的核心是 `app/core/graph.py` 中定义的状态机：

- **状态**: `ScriptState` 包含整个创作流程的状态
- **节点**:
  - `aether_node`: 世界观生成
  - `persona_node`: 角色生成
  - `process_feedback_node`: 处理用户反馈
- **路由**:
  - `entry_router`: 决定初始流程
  - `after_feedback_router`: 处理反馈后的路由决策

### 数据流程

1. 用户输入初始创意 → 后端状态机开始执行
2. AI 生成各阶段内容 → 前端展示和编辑
3. 用户反馈 → 状态机根据反馈决定下一步
4. 重复直到完成所有创作阶段

## 技术栈

### 后端

- **FastAPI**: Web 框架
- **MongoDB + Motor + Beanie**: 数据库和 ODM
- **LangGraph**: 状态机和 AI 工作流
- **LangChain**: AI 模型集成
- **zhipuai**: 智谱AI模型提供商

### 前端

- **React 19**: UI 框架
- **Vite**: 构建工具
- **React Router**: 路由管理
- **Zustand**: 状态管理
- **TailwindCSS + DaisyUI**: CSS 框架
- **React Markdown**: Markdown 渲染
- **Axios**: HTTP 客户端

## 常用命令

### 开发命令

```bash
# 后端开发
uvicorn app.main:app --reload --port 8000

# 前端开发
cd frontend && npm run dev

# POC 测试（命令行版本）
python poc/main.py
```

### 测试

```bash
# Python 测试
pytest

# 前端代码检查
cd frontend && npm run lint
```

### 生产部署

```bash
# 构建前端
cd frontend && npm run build

# Docker 部署（如果有 Dockerfile）
docker build -t scriptwriter .
```

## 开发注意事项

1. **状态管理**: LangGraph 状态是核心，确保状态修改的正确性
2. **异步编程**: 后端大量使用 async/await，注意异步操作的正确处理
3. **CORS 配置**: 前后端分离开发时注意 CORS 设置
4. **AI 模型调用**: 需要配置正确的 API 密钥和模型参数
5. **错误处理**: 在状态机节点中添加适当的错误处理和状态回滚

## 环境变量配置

需要创建 `.env` 文件配置：

- MongoDB 连接字符串
- AI 模型 API 密钥
- 其他服务配置

## 项目结构特点

- `poc/` 目录包含概念验证代码，可用于快速测试 AI 代理逻辑
- `app/` 是生产级 FastAPI 应用
- `frontend/` 是独立的 React 前端应用
- 前后端通过 REST API 通信，使用标准的 JSON 数据格式


## 通用规则

**核心理念与原则**

> **简洁至上**：恪守KISS（Keep It Simple, Stupid）原则，崇尚简洁与可维护性，避免过度工程化与不必要的防御性设计。
> **深度分析**：立足于第一性原理（First Principles Thinking）剖析问题，并善用工具以提升效率。
> **事实为本**：以事实为最高准则。若有任何谬误，恳请坦率斧正，助我精进。

**开发工作流**

> **渐进式开发**：通过多轮对话迭代，明确并实现需求。在着手任何设计或编码工作前，必须完成前期调研并厘清所有疑点。
> **结构化流程**：严格遵循“构思方案 → 提请审核 → 分解为具体任务”的作业顺序。

**输出规范**

> **语言要求**：所有回复、思考过程及任务清单，均须使用中文。
> **固定指令**：`Implementation Plan, Task List and Thought in Chinese`


* **Use Simplified Chinese forever to reply**
* **The operating system is win11 and the shell environment is powershell(5).**
* **All front-end projects use npm for package management**
* **In case you need to search the web or are unsure about some code framework, use the exa mcp service to get the latest information.**
* **When requirements are encountered, use the sub-agent role for requirements analysis and disassembly, and use the sub-agent role for development, and finally merge the code into the main agent role.**
