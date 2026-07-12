"""Chat Router - AI 聊天接口路由层

定义所有与 AI 聊天相关的 HTTP 接口。
"""

from fastapi import APIRouter, HTTPException
from backend.models.request import ChatRequest, ChatResponse, ErrorResponse
from backend.services.llm import LLMService
from backend.prompts.default import list_available_roles, list_available_models
import sys

# 创建路由
router = APIRouter(tags=["Chat"])

# 全局 LLMService 实例（单例）
_llm_service = LLMService()


@router.post(
    "/chat",
    response_model=ChatResponse,
    responses={
        400: {"model": ErrorResponse, "description": "请求参数错误"},
        500: {"model": ErrorResponse, "description": "服务器内部错误"},
        502: {"model": ErrorResponse, "description": "AI 服务调用失败"},
    },
    summary="发送聊天消息",
    description="发送用户消息到 AI 模型并获取回复"
)
async def chat(request: ChatRequest):
    """
    聊天接口

    接收用户消息，调用 AI 模型，返回回复内容。
    支持可选的角色切换（预留功能）。
    """
    try:
        # 诊断日志：打印收到的请求和 Qwen 配置状态
        cfg = _llm_service.config
        print(f"[CHAT] model={request.model}, qwen_available={cfg.qwen_available}", file=sys.stderr)
        if request.model and "qwen" in request.model:
            print(f"[CHAT] QWEN_API_KEY loaded: {bool(cfg.QWEN_API_KEY)}", file=sys.stderr)
            print(f"[CHAT] QWEN_BASE_URL: {cfg.QWEN_BASE_URL}", file=sys.stderr)
            print(f"[CHAT] qwen_client is None: {_llm_service.qwen_client is None}", file=sys.stderr)

        answer = _llm_service.chat(
            message=request.message,
            role=request.role,
            model=request.model
        )
        return ChatResponse(answer=answer)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ConnectionError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except RuntimeError as e:
        print(f"[CHAT ERROR] {e}", file=sys.stderr)
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/health",
    summary="健康检查",
    description="检查服务是否正常运行（Kubernetes / Docker 部署必备）"
)
async def health():
    """健康检查接口"""
    return {"status": "ok"}


@router.get(
    "/models",
    summary="获取可用模型列表",
    description="返回当前可用的 AI 模型列表（为前端下拉框提供数据）"
)
async def models():
    """获取可用模型列表"""
    return list_available_models()


@router.get(
    "/roles",
    summary="获取可用角色列表",
    description="返回当前可用的角色列表"
)
async def roles():
    """获取可用角色列表"""
    return [
        {"key": key, "name": name}
        for key, name in list_available_roles()
    ]
