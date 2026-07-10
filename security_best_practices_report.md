# AI ChatBot - 安全最佳实践报告

## 执行摘要

本报告对 AI ChatBot 项目（Python CLI 聊天机器人）进行了全面安全审查。项目使用 OpenAI SDK 调用 DeepSeek API，本地文件存储对话历史。共发现 **5 个安全问题**，其中 2 个高危、2 个中危、1 个低危。

---

## 高危问题

### SEC-001: 路径穿越绕过 - 可读取系统任意文件

**影响**: 攻击者可通过构造特殊文件名读取服务器上的任意文件（如 `/etc/passwd`、`.env` 等）。

**位置**: `chat.py` 第 268-274 行

**代码片段**:
```python
# chat.py 第 263-276 行
safe_filename = sanitize_filename(filename)
if safe_filename:
    filepath = os.path.join(history_dir, safe_filename)
    display_name = safe_filename
else:
    filepath = filename          # <-- 直接使用原始用户输入！
    display_name = filename

if not os.path.exists(filepath):
    filepath = filename          # <-- 再次绕过！
```

**问题说明**: 当 `sanitize_filename()` 返回 `None`（空输入）或文件不存在时，代码直接使用未经清理的原始用户输入作为文件路径，完全绕过了安全过滤。

---

### SEC-002: `load_history_from_md` 无路径验证

**影响**: 该函数接受任意文件路径，无任何目录限制，配合 SEC-001 可读取系统任意文件。

**位置**: `save_chat.py` 第 214 行

**代码片段**:
```python
# save_chat.py 第 211-215 行
try:
    messages = []
    with open(filepath, "r", encoding="utf-8") as f:  # <-- 无任何路径校验
        content = f.read()
```

**问题说明**: 函数不验证 `filepath` 是否在 `chat_history` 目录内，任何路径都会被打开读取。

---

## 中危问题

### SEC-003: API 密钥可能泄露到日志文件

**影响**: API 密钥可能通过异常堆栈被写入日志文件，增加密钥泄露风险。

**位置**: `chat.py` 第 78 行，`logger.py` 第 100 行

**代码片段**:
```python
# chat.py 第 78 行
log_error(error, f"API请求失败 (重试 {retry_count}/{max_retries})", logger=self.logger)

# logger.py 第 100 行
logger.error(f"{context}: {type(error).__name__}: {error}", exc_info=True)
#                                                              ^^^^^^^^^^^^^^
# exc_info=True 会输出完整堆栈，可能包含 API 密钥等敏感信息
```

**问题说明**: `exc_info=True` 输出完整异常堆栈，OpenAI SDK 的异常消息中可能包含 API 密钥或请求头信息，这些会被写入磁盘日志文件。

---

### SEC-004: 用户输入无长度限制

**影响**: 无限制的用户输入可能导致内存耗尽、API 调用费用激增，或触发 API 服务端拒绝。

**位置**: `chat.py` 第 138 行

**代码片段**:
```python
# chat.py 第 128-138 行
if not user_input or not user_input.strip():
    print("⚠️  输入内容不能为空！")
    print_divider()
    return ""

# 记录用户消息
log_message("user", user_input.strip(), logger=self.logger)

# 添加用户消息
self.messages.append({"role": "user", "content": user_input.strip()})
# <-- 无任何长度限制
```

**问题说明**: 用户可输入任意长度的文本，没有上限校验。极端情况下可导致内存问题或产生高额 API 调用费用。

---

## 低危问题

### SEC-005: `sanitize_filename` 可返回无意义文件名

**影响**: 当输入全为特殊字符时，清理结果可能仅为 `.md`，导致文件覆盖或混乱。

**位置**: `save_chat.py` 第 49-54 行

**代码片段**:
```python
# save_chat.py 第 49-54 行
sanitized = "".join(c for c in filename if c in allowed_chars)

# 确保有 .md 扩展名
if not sanitized.endswith(".md"):
    sanitized = sanitized + ".md"
# 当 sanitized 为空字符串时，结果为 ".md"
```

**问题说明**: 如果输入全是非法字符（如 `!!!`），`sanitized` 变为空字符串，最终返回 `.md`，这是一个隐藏文件且可能覆盖其他记录。

---

## 修复优先级

| 优先级 | 编号 | 问题 |
|--------|------|------|
| 高 | SEC-001 | 路径穿越绕过 |
| 高 | SEC-002 | 任意文件读取 |
| 中 | SEC-003 | API 密钥日志泄露 |
| 中 | SEC-004 | 输入长度无限制 |
| 低 | SEC-005 | 文件名清理缺陷 |

---

## 一般安全建议

1. **输入验证**: 对所有用户输入进行长度和格式校验，遵循"白名单"原则
2. **路径安全**: 文件操作必须验证最终路径在预期目录内（使用 `os.path.realpath` 解析符号链接）
3. **日志安全**: 避免在日志中输出完整异常堆栈，对敏感信息进行脱敏处理
4. **最小权限**: 文件操作限制在专用目录内，不信任任何外部输入的路径
