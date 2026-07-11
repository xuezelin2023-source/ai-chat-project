"""AI Chat Bot - FastAPI 应用入口

启动 AI 聊天后端服务。
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers.chat import router as chat_router

# 创建 FastAPI 实例
app = FastAPI(
    title="AI Chat Backend",
    description="基于 FastAPI 的 AI 聊天后端服务，支持多角色对话",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# 注册路由
app.include_router(chat_router)

# CORS 中间件：允许前端跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    """服务启动时的欢迎信息"""
    import warnings
    warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")

    print()
    print("=" * 50)
    print("  AI Chat Backend v1.0.0")
    print("  FastAPI + DeepSeek/Qwen")
    print("=" * 50)
    print()
    print("  接口文档:   http://localhost:8000/docs")
    print("  健康检查:   http://localhost:8000/health")
    print("  模型列表:   http://localhost:8000/models")
    print("  聊天接口:   POST http://localhost:8000/chat")
    print()
    print("=" * 50)
    print()
