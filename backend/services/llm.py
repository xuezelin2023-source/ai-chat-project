"""LLM Service - AI 调用业务层

封装所有与大模型交互的逻辑，复用 Day1-3 已有的代码组件。
被 routers/chat.py 调用，对外暴露 LLMService 类。
"""

from openai import OpenAI
from openai import APIError, APIConnectionError, RateLimitError

from backend.config import get_config
from backend.prompts.default import get_prompt, list_available_models


class LLMService:
    """大模型调用服务（无状态，每个请求独立调用）"""

    def __init__(self):
        self.config = get_config()
        self.client = OpenAI(
            api_key=self.config.API_KEY,
            base_url=self.config.BASE_URL
        )

    def chat(self, message: str, role: str | None = None) -> str:
        """
        发送消息到 AI 并获取回复

        Args:
            message: 用户输入的消息
            role: 角色 key（可选，默认使用 config 中的默认角色）

        Returns:
            AI 的回复文本

        Raises:
            ValueError: 输入验证失败
            ConnectionError: API 连接失败
            RuntimeError: API 调用失败
        """
        # 输入验证
        if not message or not message.strip():
            raise ValueError("消息内容不能为空")

        message = message.strip()
        if len(message) > 10000:
            message = message[:10000]

        # 构建消息列表
        system_prompt = get_prompt(role or self.config.DEFAULT_ROLE)
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message}
        ]

        # 调用 AI
        try:
            response = self.client.chat.completions.create(
                model=self.config.MODEL,
                messages=messages
            )
            return response.choices[0].message.content

        except APIConnectionError as e:
            raise ConnectionError(
                f"无法连接到 API 服务器: {e}"
            ) from e

        except RateLimitError as e:
            raise RuntimeError(
                "请求频率超限，请稍后再试"
            ) from e

        except APIError as e:
            raise RuntimeError(
                f"API 调用失败: {e}"
            ) from e
