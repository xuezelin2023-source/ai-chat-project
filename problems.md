# Problem Log — 开发中遇到的问题与解决

> 记录 AI ChatBot 开发过程中遇到的关键问题，便于回顾和复习。

---

## 2026-07-11

### 1. CORS / 405 错误

**现象**：浏览器访问 `/chat` 时报 `OPTIONS /chat HTTP/1.1 405 Method Not Allowed`

**原因**：浏览器跨域请求前会先发一个 OPTIONS 预检请求，后端没有处理。

**解决**：添加 FastAPI CORS 中间件：
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**教训**：前后端分离的项目必须配 CORS，否则浏览器会拦截。

---

### 2. 前端 404 错误

**现象**：访问 `http://localhost:8000/frontend/index.html` 返回 404

**原因**：FastAPI 默认不提供静态文件服务，只处理注册的路由。

**解决**：两种方式
1. **前后端分离**（推荐）— 直接用浏览器打开 `frontend/index.html` 文件
2. **挂载静态文件** — `app.mount("/", StaticFiles(directory="frontend", html=True))`

**教训**：FastAPI 是纯后端框架，静态文件需要显式挂载或分开部署。

---

### 3. 前后端分离 vs 静态挂载

**问题**：两种架构方式有什么区别，该选哪个？

| 方式 | 原理 | 企业使用 |
|------|------|----------|
| 前后端分离 | 后端只提供 API，前端独立部署 | 主流架构 |
| 静态挂载 | FastAPI 同时提供 API 和前端文件 | 小项目/原型 |

**结论**：推荐前后端分离，更接近企业生产环境。

---

### 4. Swagger 页面布局

**问题**：`/docs` 页面上左右两侧各是什么？

**布局**：
- **左侧**：接口列表 — 按 Router 分组显示所有接口（/chat, /health, /models, /roles）
- **右侧**：选中接口的详情 — 请求参数、响应格式、"Try it out" 测试按钮

**优势**：FastAPI 自动生成，无需手写文档，接口变动自动同步。

---

### 5. Markdown 渲染

**问题**：为什么 AI 返回的 `**加粗**` 和代码块在页面上原样显示？

**原因**：AI 返回的是 Markdown 文本，浏览器的 `textContent` 不会解析格式符号。

**解决**：使用 marked.js 库把 Markdown 转为 HTML：
```javascript
msgDiv.innerHTML = marked.parse(content);
```

| 原文 | 渲染后效果 |
|------|-----------|
| `**加粗**` | **加粗** |
| `# 标题` | 大号标题 |
| `` `code` `` | 等宽代码样式 |
| ` ```python ... ``` ` | 带背景的代码块 |

**教训**：第三方库 > 自己写解析器。学会搜索、评估、集成成熟库是企业开发核心能力。

---

## 2026-07-10

### 6. 文件编码错误

**现象**：运行代码时提示编码错误，中文显示为乱码。

**原因**：Python 文件默认 ASCII/UTF-8 without BOM，中文字符未正确编码。

**解决**：所有 `.py` 文件保存为 UTF-8（含中文时加 `# -*- coding: utf-8 -*-` 头），确保编辑器 UTF-8 保存。

---

### 7. API 认证失败

**现象**：调用 DeepSeek API 返回 401 Unauthorized。

**原因**：`.env` 文件中 API_KEY 配置错误或未生效。

**解决**：
1. 检查 `.env` 文件格式：`API_KEY=sk-xxx`（没有引号）
2. 确认 `python-dotenv` 已安装
3. 重启服务使 .env 重新加载

---

## 2026-07-09

### 8. pip 安装依赖失败

**现象**：`pip install -r requirements.txt` 报错。

**原因**：Python 版本不匹配或网络问题。

**解决**：
- 使用国内镜像源：`pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`
- Python 版本要求：3.10+

---

### 9. CLI 模式消息历史不保存

**现象**：退出 CLI 程序后再次进入，之前的对话消失。

**原因**：历史存储在内存中（Python 变量），未持久化到文件。

**解决**：增加 `save_chat.py` 模块，每次对话结束后将历史写入 `chat_history/` 目录的 Markdown 文件。

---

### 10. 流式输出乱序

**现象**：AI 回复逐字打印时，偶尔出现字符顺序错乱。

**原因**：多个 `print()` 调用在不同流式块之间没有 flush。

**解决**：`print(chunk, end="", flush=True)` 强制立即输出。

---
