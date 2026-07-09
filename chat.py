
# -*- coding: utf-8 -*-
"""
第五部分：项目结构升级 - 核心聊天逻辑
独立的聊天功能模块
"""
import time
from openai import OpenAI
from openai import APIError, APIConnectionError, RateLimitError
from config import get_config
from prompts import get_prompt, get_role_name
from utils import trim_history, print_divider, save_chat_history, load_chat_history, count_tokens, format_token_count
from logger import setup_logger, log_message, log_error, log_system_event


class ChatBot:
    """聊天机器人核心类"""
    
    def __init__(self, role_key=None):
        # 初始化日志记录器
        self.logger = setup_logger()
        log_system_event("ChatBot初始化", logger=self.logger)
        
        # 获取配置
        self.config = get_config()
        
        # 创建OpenAI客户端
        self.client = OpenAI(
            api_key=self.config.API_KEY,
            base_url=self.config.BASE_URL
        )
        
        # 设置角色
        self.role_key = role_key or self.config.DEFAULT_ROLE
        self.system_message = {
            "role": "system",
            "content": get_prompt(self.role_key)
        }
        
        # 初始化对话历史
        self.messages = [self.system_message]
        
        # 显示当前角色
        self._show_current_role()
        log_system_event("角色设置", self.role_key, logger=self.logger)
    
    def _show_current_role(self):
        """显示当前使用的角色"""
        role_name = get_role_name(self.role_key)
        print(u"\U0001F3AD 当前角色: {}".format(role_name))
        print()
    
    def switch_role(self, new_role_key):
        """切换角色"""
        log_system_event("切换角色", f"从 {self.role_key} 到 {new_role_key}", logger=self.logger)
        self.role_key = new_role_key
        self.system_message = {
            "role": "system",
            "content": get_prompt(self.role_key)
        }
        # 重置对话历史
        self.messages = [self.system_message]
        self._show_current_role()
    
    def _handle_api_error(self, error, retry_count=0):
        """处理API错误，返回是否应该重试"""
        max_retries = 3
        log_error(error, f"API请求失败 (重试 {retry_count}/{max_retries})", logger=self.logger)
        
        if isinstance(error, APIConnectionError):
            print()
            print(u"\u274C 连接错误: 无法连接到API服务器")
            if retry_count < max_retries:
                print(u"\u23F3 正在重试... ({}/{})".format(retry_count + 1, max_retries))
                time.sleep(2)
                return True
            else:
                print(u"\u274C 重试失败，请检查网络连接或稍后再试")
                return False
                
        elif isinstance(error, RateLimitError):
            print()
            print(u"\u274C 请求频率超限")
            if retry_count < max_retries:
                wait_time = 2 * (retry_count + 1)
                print(u"\u23F3 等待 {} 秒后重试... ({}/{})".format(wait_time, retry_count + 1, max_retries))
                time.sleep(wait_time)
                return True
            else:
                print(u"\u274C 请求过于频繁，请稍后再试")
                return False
                
        elif isinstance(error, APIError):
            print()
            print(u"\u274C API错误: {}".format(error))
            if retry_count < max_retries:
                print(u"\u23F3 正在重试... ({}/{})".format(retry_count + 1, max_retries))
                time.sleep(1)
                return True
            else:
                return False
                
        else:
            print()
            print(u"\u274C 发生错误: {}".format(error))
            return False
    
    def chat(self, user_input):
        """
        发送消息并获取回复
        
        Args:
            user_input: 用户输入
            
        Returns:
            AI的完整回复
        """
        # 验证用户输入
        if not user_input or not user_input.strip():
            print(u"\u26A0\uFE0F 输入内容不能为空！")
            print_divider()
            return ""
            
        # 记录用户消息
        log_message("user", user_input.strip(), logger=self.logger)
            
        # 添加用户消息
        self.messages.append({"role": "user", "content": user_input.strip()})
        
        # 修剪历史记录
        self.messages = trim_history(
            self.messages, 
            self.system_message, 
            self.config.MAX_HISTORY_LENGTH
        )
        
        # 计算输入token
        full_input_text = "\n".join([msg["content"] for msg in self.messages])
        input_tokens = count_tokens(full_input_text)
        
        log_system_event("开始API请求", f"历史记录长度: {len(self.messages)}, 预估输入token: {input_tokens}", logger=self.logger)
        
        # 调用AI（带重试机制）
        retry_count = 0
        max_retries = 3
        
        while retry_count <= max_retries:
            try:
                if self.config.STREAM_OUTPUT:
                    return self._chat_stream(input_tokens)
                else:
                    return self._chat_normal(input_tokens)
            except Exception as e:
                # 从历史中移除用户消息（如果失败）
                if self.messages and self.messages[-1]["role"] == "user":
                    self.messages.pop()
                
                should_retry = self._handle_api_error(e, retry_count)
                if not should_retry:
                    print_divider()
                    return ""
                retry_count += 1
    
    def _chat_stream(self, input_tokens):
        """流式输出"""
        print("{}: ".format(get_role_name(self.role_key)), end="", flush=True)
        
        stream = self.client.chat.completions.create(
            model=self.config.MODEL,
            messages=self.messages,
            stream=True
        )
        
        ai_response = ""
        for chunk in stream:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end="", flush=True)
                ai_response += content
        
        # 计算输出token
        output_tokens = count_tokens(ai_response)
        
        # 添加AI回复到历史
        self.messages.append({"role": "assistant", "content": ai_response})
        
        # 记录AI回复
        log_message("assistant", ai_response, logger=self.logger)
        log_system_event("API请求完成", f"输出token: {output_tokens}", logger=self.logger)
        
        print()
        print_divider()
        # 显示token使用情况
        print(format_token_count(input_tokens, output_tokens))
        print(u"\U0001F4CA 当前历史记录: {}/{}".format(len(self.messages), self.config.MAX_HISTORY_LENGTH))
        
        return ai_response
    
    def _chat_normal(self, input_tokens):
        """普通输出（非流式）"""
        print(u"正在思考... \U0001F914")
        print()
        
        response = self.client.chat.completions.create(
            model=self.config.MODEL,
            messages=self.messages
        )
        
        ai_response = response.choices[0].message.content
        
        # 计算输出token
        output_tokens = count_tokens(ai_response)
        
        # 添加AI回复到历史
        self.messages.append({"role": "assistant", "content": ai_response})
        
        # 记录AI回复
        log_message("assistant", ai_response, logger=self.logger)
        log_system_event("API请求完成", f"输出token: {output_tokens}", logger=self.logger)
        
        print("{}: {}".format(get_role_name(self.role_key), ai_response))
        print_divider()
        # 显示token使用情况
        print(format_token_count(input_tokens, output_tokens))
        print(u"\U0001F4CA 当前历史记录: {}/{}".format(len(self.messages), self.config.MAX_HISTORY_LENGTH))
        
        return ai_response
    
    def clear_history(self):
        """清空对话历史"""
        log_system_event("清空对话历史", logger=self.logger)
        self.messages = [self.system_message]
        print(u"\u2705 对话历史已清空！")
    
    def save_history(self, filename="chat_history.txt"):
        """保存对话历史到文件"""
        log_system_event("保存对话历史", filename, logger=self.logger)
        success = save_chat_history(self.messages, filename)
        if success:
            print(u"\u2705 对话历史已保存到 {}！".format(filename))
        return success
    
    def load_history(self, filename="chat_history.txt"):
        """从文件加载对话历史"""
        log_system_event("加载对话历史", filename, logger=self.logger)
        loaded_messages = load_chat_history(filename)
        
        if not loaded_messages:
            print(u"\u26A0\uFE0F 未找到历史记录或加载失败")
            return False
        
        # 保留system message，然后合并加载的历史
        if loaded_messages[0]["role"] == "system":
            self.messages = loaded_messages
        else:
            self.messages = [self.system_message] + loaded_messages
        
        # 修剪历史记录
        self.messages = trim_history(
            self.messages, 
            self.system_message, 
            self.config.MAX_HISTORY_LENGTH
        )
        
        print(u"\u2705 已加载 {} 条历史记录！".format(len(self.messages)))
        return True

