# Day4：把命令行 AI ChatBot 升级成 AI 后端服务（FastAPI）

> **目标**：从 `input()` / `print()` 的 CLI 程序，升级为真正可以被前端、APP、小程序调用的 AI 后端服务。
>
> **技术栈切换说明**：原本计划学 Flask，但 2026 年 AI 应用开发岗位中 FastAPI 的需求明显高于 Flask。既然目标是 Python + AI 应用开发，直接学习企业最常用的技术栈。

---

## 学过的东西没有浪费

昨天：

```
用户输入 → input() → AI → print() → 终端显示
```

今天：

```
浏览器/Postman → POST → FastAPI → AI → JSON → 返回
```

**AI 聊天核心逻辑不变**，只是外面包了一层 HTTP。

---

## 一、今天的学习目标

完成本课后，你应该能实现：

```
         浏览器(Postman)
               │
               ▼
          POST /chat
               │
               ▼
            FastAPI
               │
               ▼
       调用 DeepSeek/Qwen
               │
               ▼
          返回 JSON
```

以后 Vue / React / 微信小程序 / Android / iOS 都可以调用你的 AI 服务。

---

## 二、今天需要理解的核心概念

### 1. HTTP 基础（必须理解）

**GET** — 获取数据

```
GET /users → 返回用户列表
```

**POST** — 发送数据

```
POST /chat → 发送消息，返回 AI 回复
```

AI 聊天全部使用 POST。

### 2. 什么是接口（API）

企业里天天说「写一个接口」，今天终于理解：

```
别人访问 → /chat → 你的函数执行 → 返回数据
```

以后 AI、数据库、登录，都是接口。

### 3. Request 与 Response

昨天接收的是 `input()` 字符串，今天接收的是 **JSON**：

用户发送：

```json
{
    "message": "你好"
}
```

你返回：

```json
{
    "answer": "你好！有什么可以帮你的？"
}
```

> JSON 是 AI 应用开发最重要的数据格式。

### 4. Pydantic（FastAPI 的灵魂）

FastAPI 不用 `input()` 而是用**数据模型**：

```python
class ChatRequest(BaseModel):
    message: str  # 自动检查是不是字符串
```

以后所有 AI 项目都会写这种模型。

### 5. 分层思想（企业最重要）

```
Router（路由层）
    ↓
Service（业务层）
    ↓
LLM（AI 调用）
```

Router 负责接请求，Service 负责处理逻辑，LLM 负责调 AI。各层职责清晰，以后加数据库、Agent、RAG 都在 Service 层扩展。

---

## 三、企业级项目结构

```
AI-ChatBot/
│
├── app.py                  # FastAPI 入口
├── routers/
│   └── chat.py             # 路由层：定义 POST /chat, GET /health, GET /models
│
├── services/
│   └── llm.py              # 业务层：调用 AI 的核心逻辑
│
├── models/
│   └── request.py          # Pydantic 请求/响应模型
│
├── prompts/
│   └── default.py          # 角色 Prompt 定义（从 prompts.py 迁移）
│
├── config.py               # 配置管理（已有，保持不变）
├── requirements.txt        # 依赖（新增 fastapi + uvicorn）
├── .env                    # 环境变量
└── README.md               # 更新说明
```

> 这不仅是 Day4 的结构，以后几乎所有 Python AI 项目都是这种结构。

---

## 四、一步步实现

### Step 1：安装新依赖

```bash
pip install fastapi uvicorn
```

更新 `requirements.txt` 添加 `fastapi>=0.110.0,<1.0.0` 和 `uvicorn>=0.27.0,<1.0.0`。

### Step 2：创建 `models/request.py`

定义请求和响应的数据模型：

- `ChatRequest` — 接收 `message: str`，可选 `role: str`（预留角色切换）
- `ChatResponse` — 返回 `answer: str`
- `ErrorResponse` — 错误时返回 `detail: str`

### Step 3：迁移 Prompt 到 `prompts/default.py`

把 `prompts.py` 中的 Prompt 字典和角色名称映射搬过来，保持接口一致。

### Step 4：创建 `services/llm.py`

封装 AI 调用逻辑：

- `LLMService` 类，复用 `chat.py` 中已有的 OpenAI 客户端初始化和 `chat()` 方法
- 不重写 AI 逻辑，直接调用 Day1-3 已完成的代码

### Step 5：创建 `routers/chat.py`

定义三个接口：

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/chat` | 接收用户消息，返回 AI 回复 |
| `GET` | `/health` | 返回服务状态 `{"status": "ok"}` |
| `GET` | `/models` | 返回可用模型列表 |

### Step 6：创建 `app.py`

FastAPI 入口：

- 创建 `FastAPI` 实例
- 注册 router
- 启动时打印欢迎信息和可用接口地址

### Step 7：启动与测试

```bash
uvicorn app:app --reload
```

访问：

- `http://localhost:8000/docs` — Swagger 自动生成接口文档
- `http://localhost:8000/health` — 检查服务状态
- `POST http://localhost:8000/chat` — 发送消息（用 Swagger 或 Postman）

---

## 五、新功能：企业标配接口

### `/health` — 健康检查

企业部署后，Kubernetes / Docker 都会先访问 `/health` 确认服务是否正常。这个接口几乎是所有后端项目的标配。

### `/models` — 模型列表

返回可用模型列表，为 Day5 的前端模型切换下拉框做准备：

```json
["deepseek-chat", "qwen-plus"]
```

---

## 六、今天结束后你能回答的问题

- 什么是 REST API？为什么 AI 服务都提供 HTTP 接口？
- 为什么 FastAPI 比 Flask 更适合 AI 应用？
- 什么是 JSON？为什么不是 Python dict？
- 为什么 Router 和 Service 要分开？
- 为什么要有 Request Model？

---

## 七、作业清单

完成 **AI Chat Backend v1**：

- [ ] FastAPI 项目启动成功
- [ ] `POST /chat` 接口可以调用 AI 并返回回复
- [ ] `GET /health` 接口返回 `{"status": "ok"}`
- [ ] `GET /models` 接口返回模型列表
- [ ] `/docs` Swagger 可以正常访问并测试接口
- [ ] 使用 Pydantic 定义请求/响应模型
- [ ] 代码按 Router / Service 分层
- [ ] 原有的 CLI 聊天功能不受影响（`main.py` 仍然可用）

---

## 八、你的成长轨迹

```
Day1-3：Python 脚本工程师（CLI）
Day4：   AI Backend Developer（后端 API）
```

这是很多 AI 应用岗位真正需要的能力。

---

## Day5 预告：AI Web Chat（企业版）

如果 Day4 完成，Day5 我们会实现一个有前端页面的完整聊天应用：

- HTML + JavaScript 前端页面（后续可升级 Vue）
- 调用 FastAPI `/chat` 接口
- 流式输出（SSE）
- Markdown 渲染 + 代码高亮
- 聊天历史保存
- 模型切换下拉框
- 暗黑主题

到 **Day7** 左右，你将拥有一个可以部署到服务器、放进 GitHub、写进简历的 AI Chat 产品。

---

> *准备好了就开始吧。每完成一步，你离一个真正的 AI 后端开发者就更近一步。*
