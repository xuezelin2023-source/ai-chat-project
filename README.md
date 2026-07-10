# AI ChatBot

基于 OpenAI 兼容 API 的命令行聊天机器人，支持多角色切换、流式输出、对话历史持久化和 Token 用量统计。

## 功能概览

- **多角色对话** — 内置 5 种专业角色（默认助手、Python 老师、产品经理、数据分析师、HR 面试官），可随时切换
- **流式输出** — 逐字打印 AI 回复，实时可见
- **对话历史管理** — 以 Markdown 格式保存对话记录，按时间戳自动命名，支持加载最近 20 条消息以节省 Token
- **Token 统计** — 每次对话后显示预估的输入/输出 Token 用量
- **错误重试** — API 请求失败时自动重试（最多 3 次），支持连接错误、限流、通用 API 错误
- **日志系统** — 完整的日志记录，按日期分文件存储，敏感信息自动脱敏
- **安全加固** — 路径穿越防护、文件名白名单过滤、输入长度限制、API 密钥日志脱敏

## 工作流程

```
用户启动程序
    │
    ▼
┌─────────────────┐
│   main.py       │  程序入口，用户交互循环
│   选择角色       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────┐
│   chat.py       │────▶│  config.py   │  读取 API 配置
│   ChatBot 类    │     │  (单例模式)   │
│                 │     └──────────────┘
│  ┌───────────┐  │     ┌──────────────┐
│  │ prompts.py│◀─┤────▶│  OpenAI API  │  调用大模型
│  └───────────┘  │     └──────────────┘
│                 │
│  ┌───────────┐  │     ┌──────────────┐
│  │save_chat.py│◀─┤────▶│ chat_history/│  持久化对话记录
│  └───────────┘  │     │  (*.md)      │
│                 │     └──────────────┘
│  ┌───────────┐  │     ┌──────────────┐
│  │ logger.py │◀─┤────▶│   logs/      │  日志存储
│  └───────────┘  │     │  (*.log)     │
└─────────────────┘     └──────────────┘
```

**一次完整对话流程：**

1. 用户输入文本 → `main.py` 接收
2. `ChatBot.chat()` 验证输入长度（上限 10000 字符）
3. 将用户消息追加到 `self.messages`，修剪历史记录
4. 通过 OpenAI SDK 调用 API（流式/非流式）
5. 实时打印 AI 回复，追加到对话历史
6. 显示 Token 用量和当前历史记录数
7. 日志系统记录完整交互过程（敏感信息脱敏）

## 项目结构

```
AI-ChatBot/
├── main.py              # 主程序入口，用户交互循环和命令分发
├── chat.py              # ChatBot 核心类，对话逻辑和 API 调用
├── config.py            # 配置管理（单例模式），从 .env 加载
├── prompts.py           # 角色 Prompt 库和角色名称映射
├── save_chat.py         # 对话历史持久化（保存/加载 Markdown 文件）
├── logger.py            # 日志系统，按日期分文件，敏感信息脱敏
├── utils.py             # 工具函数（Token 估算、历史修剪、打印格式化）
├── requirements.txt     # Python 依赖
├── .env                 # 环境变量（API 密钥等，不提交到 Git）
├── .gitignore           # Git 忽略规则
├── chat_history/        # 对话历史存储目录（Markdown 格式）
└── logs/                # 日志文件目录（按日期命名）
```

## 安装与使用

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

在项目根目录创建 `.env` 文件：

```env
API_KEY=your_api_key_here
BASE_URL=https://api.deepseek.com
MODEL=deepseek-v4-pro
```

### 3. 运行程序

```bash
python main.py
```

## 命令参考

| 命令 | 功能 |
|------|------|
| 直接输入文本 | 与 AI 对话 |
| `quit` / `exit` / `退出` | 退出程序 |
| `clear` | 清空当前对话历史 |
| `switch` | 切换角色 |
| `save` | 保存对话历史到 `chat_history/` 目录（Markdown 格式，时间戳命名） |
| `load` | 查看并加载历史对话（默认读取最近 20 条，节省 Token） |

## 模块说明

### `main.py` — 程序入口

负责用户交互循环和命令分发。启动时引导用户选择角色，进入主对话循环后解析用户输入并分发到对应功能。

### `chat.py` — ChatBot 核心类

封装了完整的对话逻辑：
- `__init__()` — 初始化 OpenAI 客户端和角色配置
- `chat()` — 发送消息、调用 API、处理重试
- `switch_role()` — 切换角色并重置对话历史
- `save_history()` / `load_history()` — 对话历史持久化
- `_handle_api_error()` — 统一错误处理和重试策略

### `config.py` — 配置管理

使用单例模式集中管理所有配置项，从 `.env` 文件加载 API 密钥、基础 URL、模型名称等。使用绝对路径确保从任意工作目录运行均可正确加载配置。

### `prompts.py` — 角色 Prompt 库

管理所有角色的系统提示词和显示名称。提供 `get_prompt()`、`get_role_name()`、`list_available_roles()` 接口供 ChatBot 调用。

### `save_chat.py` — 对话历史持久化

核心功能：
- `save_history_to_md()` — 将对话保存为 Markdown 文件，按时间戳自动命名
- `load_history_from_md()` — 自动检测文件格式（Markdown / 旧 TXT 格式），加载最近 20 条消息
- `sanitize_filename()` — 文件名白名单过滤，防止路径穿越攻击
- `_validate_filepath()` — 验证文件路径必须在 `chat_history/` 目录内

### `logger.py` — 日志系统

按日期分文件存储日志（`logs/ai_chatbot_YYYY-MM-DD.log`），对 API 密钥等敏感信息自动脱敏，避免泄露到磁盘。

### `utils.py` — 工具函数

- `trim_history()` — 修剪对话历史，保留 system 消息和最近的对话
- `count_tokens()` — 基于字符数估算 Token 用量（中文 2 字符/token，英文 4 字符/token）
- `format_token_count()` — 格式化 Token 用量显示

## 扩展开发

### 添加新角色

在 `prompts.py` 中添加：

```python
NEW_ROLE = """你的专业 Prompt 描述..."""

PROMPT_OPTIONS["new_role_key"] = NEW_ROLE
ROLE_NAMES["new_role_key"] = "新角色名称"
```

无需修改其他文件，程序会自动识别新角色。

### 调整配置

在 `.env` 中可配置：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `API_KEY` | API 密钥 | 必填 |
| `BASE_URL` | API 基础 URL | `https://api.deepseek.com` |
| `MODEL` | 模型名称 | `deepseek-v4-pro` |

在 `config.py` 中可调整：

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `MAX_HISTORY_LENGTH` | 最大历史记录条数 | 20 |
| `STREAM_OUTPUT` | 是否启用流式输出 | True |

## 安全特性

- **路径穿越防护** — 文件名白名单过滤 + `os.path.realpath` 目录校验
- **输入长度限制** — 用户输入上限 10000 字符，超限自动截断
- **日志脱敏** — 自动检测并遮蔽 API 密钥等敏感信息
- **依赖版本锁定** — 使用兼容版本范围，防止供应链风险
- **敏感文件隔离** — `.env`、`chat_history/`、`logs/` 均不提交到 Git

## 许可证

MIT License
