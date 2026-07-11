# Day5 —— AI Chat 企业版（Web 前端 + 流式聊天）

> **目标**：从纯后端 API 升级为有前端界面的 AI 聊天应用。以后 RAG、Agent、MCP 都会在这个网页上继续开发。
>
> **定位**：今天不是做网页，而是**理解 AI 产品前后端通信**。

---

## 今天结束后你的项目长这样

`
┌──────────────────────────────────────┐
│          AI Chat Assistant           │
├──────────────────────────────────────┤
│ 👤 你好                               │
│                                      │
│ 🤖 你好，很高兴帮助你......            │
│                                      │
│ 👤 Python是什么？                     │
│                                      │
│ 🤖 Python是一门......                 │
│                                      │
├──────────────────────────────────────┤
│ 输入框                     [发送]     │
└──────────────────────────────────────┘
`

---

## 第一部分（30分钟）：学习 HTTP 请求流程

昨天是 Postman / Swagger 调接口，今天是**浏览器里的 JavaScript 直接调你的 API**：

`
Browser
    ↓
fetch()
    ↓
FastAPI
    ↓
LLM
    ↓
JSON
    ↓
Browser
`

**核心：etch() 是前端调后端的唯一方式。** 以后 React、Vue，底层全是 etch()。

---

## 第二部分（40分钟）：学习 HTML

今天不要追求漂亮。页面只需要：

`
------------------------------------
          AI Chat
------------------------------------
  聊天内容区域
------------------------------------
  输入框         [Send]
------------------------------------
`

**今天不写 CSS。** 纯结构就够了。

---

## 第三部分（40分钟）：JavaScript 请求 FastAPI

今天真正学会：

`
点击 Send
    ↓
获取输入框内容
    ↓
fetch("POST /chat", { body: JSON })
    ↓
拿到 JSON 回复
    ↓
显示到网页
`

**今天最大的目标：浏览器成功显示 AI 回复。**

---

## 第四部分（重点）：理解 DOM

整个聊天页面就是一个不断 **append div** 的过程：

`html
<div id="chat-box"></div>
`

`javascript
// 每次收到消息就往里面加
chatBox.innerHTML += <div>用户/AI 消息</div>
`

以后整个聊天页面，就是不断新增 div。

---

## 第五部分（重点）：前后端分离

**不要这样：**

`
HTML → 直接调用 AI
`

**企业永远这样：**

`
HTML → fetch() → FastAPI → LLM → JSON → 回到 HTML
`

以后加数据库、登录、RAG，全是这个模式。

---

## 新增功能清单

### 功能一：Enter 发送
不用点按钮。直接：

`
回车 → 发送
`

AI 产品标配。

### 功能二：聊天气泡

`
用户消息 → 靠右
AI 回复   → 靠左
`

不用漂亮，但必须能区分说话的人。

### 功能三：Loading 状态
发送后立即显示：
`
🤖 正在思考……
`
AI 返回后替换为真实回复。用户不会觉得卡住。

### 功能四：自动滚动

聊天到 100 条时自动滚到底。自己查 JavaScript 实现。

### 功能五（企业挑战）：Shift + Enter 换行

`
Enter        → 发送
Shift+Enter  → 换行
`

这是 ChatGPT 等 AI 产品的标配设计。

---

## 今日企业级项目结构

`
AI-ChatBot/
│
├── backend/                    # 后端代码（从根目录迁移）
│   ├── app.py                  FastAPI 入口
│   ├── config.py               配置管理
│   ├── models/
│   │   └── request.py          Pydantic 模型
│   ├── services/
│   │   └── llm.py              AI 调用业务层
│   ├── routers/
│   │   └── chat.py             接口路由
│   └── prompts/
│       └── default.py          Prompt 库
│
├── frontend/                   # 前端代码（新增）
│   ├── index.html              主页面
│   ├── css/
│   │   └── style.css           样式（可选）
│   └── js/
│       └── app.js              前端逻辑
│
├── .env                        API 配置
├── requirements.txt            依赖
├── README.md                   GitHub 项目说明
└── chat_history/               对话历史（保留）
`

> 前后端分离。以后替换 Vue / React 只需要改 rontend/ 目录。

---

## Git 分支工作流
今天开始学习企业 Git 流程。不要一直用 main 分支：

`ash
# 1. 创建功能分支
git checkout -b feature/chat-ui

# 2. 开发完成，提交
git add .
git commit -m "feat: add web chat frontend"

# 3. 合并回 main
git checkout main
git merge feature/chat-ui
`

企业一定用分支开发。

---

## 浏览器开发者工具
今天第一次打开 Chrome F12。重点看：
- **Network 标签** — 查看前端发起的 HTTP 请求、响应状态码、返回数据
- **Console 标签** — JavaScript 日志输出，前端 Bug 全在这里找

以后所有前端 Bug 都在这里排查。

---

## 今天额外挑战（拉开差距）
如果所有内容都完成，继续实现：

### Markdown 渲染

现在 AI 返回：
`markdown
## Python

`python
print(\"Hello\")
`
网页是不是原样显示纯文本？企业不会。

学会**使用成熟第三方库**，不要自己写解析器：

1. 去 GitHub 搜索 "marked.js"（Markdown 转 HTML 的库）
2. 用 CDN 引入：<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js">
3. 一行代码搞定：chatBox.innerHTML = marked.parse(aiResponse)

这是企业开发非常重要的能力：**寻找成熟库、阅读文档、快速集成。**

---

## 今日作业清单

完成后你的项目应该是 **AI Chat V0.5**：

- [ ] 项目拆分为 ackend/ + rontend/ 结构
- [ ] FastAPI 后端启动正常
- [ ] index.html 有标题、聊天窗口、输入框、发送按钮
- [ ] 点击 Send 调通 etch() POST /chat 并显示回答
- [ ] 聊天气泡：用户靠右、AI 靠左
- [ ] Enter 发送消息
- [ ] Shift + Enter 换行
- [ ] Loading 状态（正在思考……）
- [ ] 自动滚动到底部
- [ ] 创建 eature/chat-ui 分支开发
- [ ] 打开 Chrome F12 看 Network 请求
- [ ] 上传 GitHub，写 README

### 额外挑战

- [ ] Markdown 渲染（marked.js）

---

## 今日 GitHub 任务

今天结束后，把你的项目上传 GitHub，写一个 README，至少包含：

`markdown
# AI Chat Assistant

## 项目介绍
一个基于 FastAPI + DeepSeek API 的 AI 聊天助手。

## 技术栈
- Python / FastAPI
- JavaScript / HTML / CSS

## 功能
- AI 智能对话
- 多角色切换
- FastAPI RESTful 接口
- Web 聊天界面
- 聊天气泡 / Enter 发送 / Loading

## 项目结构
......

## 如何运行
......
`

**为什么？** 因为找工作的时候，**GitHub 就是你的第二份简历**。

---

## 今晚 Code Review 清单

- 项目结构是否清晰（ackend/ vs rontend/）
- fetch() 是否调通，F12 Network 是否有 200
- 聊天气泡是否能区分用户和 AI
- Enter 发送 / Shift+Enter 换行是否正常
- Loading 状态是否正确显示和消失
- Git 分支是否规范
- GitHub README 是否完整

---

> **从今天开始，你写的不再是学习 Demo，而是一个可以写进简历、放进 GitHub 的 AI 产品。**  
> 以后 RAG、Agent、MCP 都会在这个网页上继续开发。
