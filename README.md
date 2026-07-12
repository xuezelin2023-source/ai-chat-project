# AI 数据分析学习项目（15 天冲刺）

> **方向**: AI 数据分析（Python + FastAPI + LLM + ECharts）
> **计划**: [15day-plan.md](./15day-plan.md)（当前行动）| [30day-plan.md](./30day-plan.md）（长期规划）

本项目是 15 天学习计划的实践记录，包含三个逐步递进的技术项目，覆盖从基础 AI Chat 到 AI 数据分析助手的完整能力栈。

---

## 项目概览

### 已完成（Day1-5）

| 项目 | 天数 | 详细内容 | 技术栈 | 状态 |
|------|------|----------|--------|------|
| **CLI Chat** | Day1 | OpenAI SDK 调用大模型，CLI 单轮对话 | Python, OpenAI SDK | ✅ |
| **多轮对话** | Day2 | messages 上下文传递，system prompt 角色切换，.env 配置管理 | Python, .env | ✅ |
| **工程化改造** | Day3 | logging 日志系统，对话保存，流式输出(streaming)，Git 分支管理 | Python, logging, Git | ✅ |
| **FastAPI 后端** | Day4 | RESTful API（/chat, /health, /models），Router/Service/Model 分层架构，Pydantic 数据模型，Swagger 自动文档 | FastAPI, Pydantic, uvicorn | ✅ |
| **Web 前端** | Day5 | 聊天页面，fetch 调用 API，聊天气泡，Enter/Shift+Enter，Loading 状态，CORS 处理 | HTML, CSS, JavaScript | ✅ |

### 进行中（核心项目）

| 项目 | 天数 | 详细内容 | 技术栈 | 状态 |
|------|------|----------|--------|:----:|
| **AI 数据分析助手** | Day3-7 | 上传 Excel -> Pandas 清洗统计 -> LLM 结构化分析报告 -> ECharts 自动图表 -> Markdown/PDF 导出 | Pandas, FastAPI, LLM, ECharts |  |
| **AI SQL 查询助手** | Day8-10 | 自然语言 -> LLM 生成 SQL -> 数据库执行 -> 结果可视化 + 自然语言总结 | Text-to-SQL, SQLite, LLM, ECharts |  |

---

## 架构概览

```
┌─────────────────────────────────────────────────┐
│                  客户端 (Client)                  │
│  ┌──────────┐  ┌──────────┐  ┌───────────────┐  │
│  │ 浏览器    │  │ Postman  │  │ 小程序/APP    │  │
│  └────┬─────┘  └────┬─────┘  └───────┬───────┘  │
└───────┼──────────────┼────────────────┼──────────┘
        │              │                │
        └──────────────┼────────────────┘
                       │ HTTP / JSON
                       ▼
┌──────────────────────────────────────────────────┐
│            FastAPI 后端服务                       │
│  ┌──────────┐  ┌──────────┐  ┌───────────────┐  │
│  │  Router   │→│  Service  │→│   LLM API     │  │
│  │ (路由层)  │  │ (业务层)  │  │ (模型调用)    │  │
│  └──────────┘  └──────────┘  └───────┬───────┘  │
│                                       │          │
│  ┌──────────┐  ┌──────────┐          ▼          │
│  │  Pydantic │  │  Config  │  DeepSeek / Qwen   │
│  │ (数据验证)│  │ (配置管理)│                     │
│  └──────────┘  └──────────┘                      │
└──────────────────────────────────────────────────┘
```

**核心流程**：Client → HTTP → Router → Service → LLM API → JSON Response

这种分层架构是 AI 后端服务的标准模式，后续增加 RAG、Agent、数据库等能力时，只需在 Service 层扩展。

## 项目结构

```
AI-ChatBot/
│
├── backend/                    # 后端代码
│   ├── app.py                  FastAPI 入口，注册路由
│   ├── config.py               配置管理（单例模式）
│   ├── main.py                 CLI 聊天入口（Day1-3 保留）
│   ├── chat.py                 ChatBot 核心类
│   ├── save_chat.py            对话历史持久化
│   ├── logger.py               日志系统
│   ├── utils.py                工具函数
│   ├── models/
│   │   └── request.py          Pydantic 请求/响应模型
│   ├── services/
│   │   └── llm.py              AI 调用业务层
│   ├── routers/
│   │   └── chat.py             接口路由（/chat, /health, /models）
│   └── prompts/
│       └── default.py          角色 Prompt 库
│
├── frontend/                   # 前端代码
│   ├── index.html              主页面
│   ├── css/
│   │   └── style.css           样式
│   └── js/
│       └── app.js              前端逻辑（fetch 调用 API）
│
├── .env                        API 配置
├── requirements.txt            依赖
├── README.md                   项目说明
├── chat_history/               对话历史存储
└── logs/                       日志文件
```


## 设计思想

本项目按照**企业级分层架构**设计，每一层职责明确：

| 层级 | 目录 | 职责 |
|------|------|------|
| **路由层** | `routers/` | HTTP 接口定义、参数校验、错误处理 |
| **业务层** | `services/` | AI 调用逻辑、业务编排 |
| **数据层** | `models/` | 请求/响应数据模型（Pydantic） |
| **提示词层** | `prompts/` | 角色 Prompt 模板管理 |
| **配置层** | `config.py` | 全局配置（单例模式） |

**为什么分层？**
- 路由层不写业务逻辑，只做 HTTP 映射
- 业务层不关心 HTTP，只处理 LLM 调用
- 数据模型统一校验，避免脏数据
- 替换 AI 模型时只需改 Service 层
## 技术栈

- **Python 3.10+** — 编程语言
- **FastAPI** — Web 框架（替代 Flask，异步原生，自动生成 Swagger 文档）
- **OpenAI SDK** — 兼容 DeepSeek / Qwen API
- **Pydantic** — 数据模型验证
- **JavaScript / HTML / CSS** — 前端聊天界面
- **uvicorn** — ASGI 服务器

## 功能

- **AI 智能对话** — 调用 DeepSeek / Qwen 大模型
- **FastAPI RESTful 接口** — /chat、/health、/models
- **自动 Swagger 文档** — 访问 /docs 即可调试接口
- **Web 聊天界面** — HTML + JavaScript，前后端分离
- **聊天气泡** — 用户靠右、AI 靠左
- **Enter 发送 / Shift+Enter 换行**
- **Loading 状态** — 发送后显示"正在思考…"
- **多角色切换** — 内置 5 种角色
- **流式输出** — 逐字打印 AI 回复
- **对话历史管理** — Markdown 格式保存/加载
- **Token 统计** — 每次对话后显示预估用量
- **错误重试** — API 请求失败时自动重试（最多 3 次）
- **日志系统** — 按日期分文件存储，敏感信息自动脱敏

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/AI-ChatBot.git
cd AI-ChatBot
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

在项目根目录创建 .env 文件：

```env
API_KEY=your_api_key_here
BASE_URL=https://api.deepseek.com
MODEL=deepseek-chat
```

### 4. 启动后端服务

```bash
# 从 backend 目录
cd backend
uvicorn app:app --reload
```

或者：

```bash
# 从项目根目录
uvicorn backend.app:app --reload --app-dir backend
```

### 5. 访问接口

| 接口 | 方法 | 说明 |
|------|------|------|
| http://localhost:8000/docs | - | Swagger 自动生成接口文档 |
| http://localhost:8000/health | GET | 健康检查 |
| http://localhost:8000/models | GET | 获取可用模型列表 |
| http://localhost:8000/chat | POST | 发送聊天消息 |

### 6. 打开前端

直接用浏览器打开 rontend/index.html，或使用 VS Code Live Server。

### 7. CLI 模式（Day1-3 保留）

```bash
python -m backend.main
```

## API 示例

### POST /chat

请求：

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "你好"}'
```

响应：

```json
{
    "answer": "你好！有什么可以帮助你的？"
}
```



## 项目路线图

| 阶段 | 内容 | 状态 |
|------|------|------|
| **Day1-2** | AI Chat（FastAPI + OpenAI SDK + Web UI） | ✅ |
| **Day3-7** | AI 数据分析助手（Pandas + LLM + ECharts + 报告导出） |  |
| **Day8-10** | AI SQL 查询助手（Text-to-SQL + 数据库 + 自动可视化） |  |

> 详细每日规划见 [15day-plan.md](./15day-plan.md)

## 常见问题

遇到问题时先看 [problems.md](./problems.md)，记录了开发过程中的典型问题。

| 问题 | 快速解决 |
|------|---------|
| CORS 错误 | 检查 `app.py` 中 CORSMiddleware 配置 |
| 前端 404 | 直接打开 `frontend/index.html`，不要通过 localhost 访问 |
| API 401 | 检查 `.env` 中 `API_KEY` 是否正确 |
| 编码错误 | 确保所有文件保存为 UTF-8 |

---

## 许可

MIT License

---

*项目持续开发中，欢迎 Star & Fork*


