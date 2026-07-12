"""
Day4：Pydantic 请求 / 响应模型

定义 AI Chat 后端所有的数据模型。
"""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """聊天请求模型"""
    message: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="用户发送的消息"
    )
    role: str | None = Field(
        default=None,
        description="角色 key（可选，预留角色切换功能）"
    )
    model: str | None = Field(
        default=None,
        description="模型名称（可选，从前端下拉框传入）"
    )


class ChatResponse(BaseModel):
    """聊天响应模型"""
    answer: str = Field(
        ...,
        description="AI 的回复内容"
    )


class ErrorResponse(BaseModel):
    """错误响应模型"""
    detail: str = Field(
        ...,
        description="错误描述"
    )
