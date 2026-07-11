// ========== AI Chat Frontend JavaScript ==========

const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");

const API_URL = "http://localhost:8000";

// ===== 功能 4: 自动滚动到底部 =====
function scrollToBottom() {
    chatBox.scrollTop = chatBox.scrollHeight;
}

// ===== 功能 2: 聊天气泡 + Markdown 渲染 =====
function appendMessage(role, content) {
    const msgDiv = document.createElement("div");
    msgDiv.className = "message " + role;

    if (role === "user") {
        // 用户消息：纯文本，防止 XSS
        msgDiv.textContent = content;
    } else {
        // AI 消息：Markdown -> HTML（使用 marked.js）
        if (typeof marked !== "undefined") {
            msgDiv.innerHTML = marked.parse(content);
        } else {
            msgDiv.textContent = content;
        }
    }

    chatBox.appendChild(msgDiv);
    scrollToBottom();
    return msgDiv;
}

// ===== 功能 3: Loading 状态 =====
function showLoading() {
    const loadingDiv = document.createElement("div");
    loadingDiv.className = "message assistant loading";
    loadingDiv.textContent = "正在思考";
    chatBox.appendChild(loadingDiv);
    scrollToBottom();
    return loadingDiv;
}

// ===== 自动调整输入框高度 =====
function autoResizeTextarea() {
    userInput.style.height = "auto";
    userInput.style.height = Math.min(userInput.scrollHeight, 120) + "px";
}

// ===== 发送消息 =====
let isLoading = false;

async function sendMessage() {
    const message = userInput.value.trim();
    if (!message || isLoading) return;

    // 显示用户消息
    appendMessage("user", message);
    userInput.value = "";
    autoResizeTextarea();

    // 禁用按钮，显示 Loading
    isLoading = true;
    sendBtn.disabled = true;
    const loadingDiv = showLoading();

    try {
        const response = await fetch(API_URL + "/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: message })
        });

        if (!response.ok) {
            throw new Error("HTTP " + response.status);
        }

        const data = await response.json();
        loadingDiv.remove();
        appendMessage("assistant", data.answer);

    } catch (error) {
        loadingDiv.remove();
        appendMessage("assistant", "抱歉，请求失败了。请检查：\n1. 后端服务是否启动（`uvicorn backend.app:app --reload`）\n2. 网络连接是否正常\n3. 控制台 Network 标签查看具体错误");
        console.error("Fetch error:", error);
    } finally {
        isLoading = false;
        sendBtn.disabled = false;
        userInput.focus();
    }
}

// ===== 功能 1: Enter 发送 + 功能 5: Shift+Enter 换行 =====
userInput.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
    // Shift+Enter 不做处理，自然插入换行
});

// ===== 输入框自动调整高度 =====
userInput.addEventListener("input", autoResizeTextarea);

// ===== 发送按钮点击 =====
sendBtn.addEventListener("click", sendMessage);

// ===== 页面加载完成后聚焦输入框 =====
window.addEventListener("load", function () {
    userInput.focus();
});

// ===== Console 提示 =====
console.log("AI Chat Frontend loaded");
console.log("Tips: Enter=Send, Shift+Enter=New line");
