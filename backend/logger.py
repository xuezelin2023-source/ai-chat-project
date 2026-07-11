# -*- coding: utf-8 -*-
"""
日志系统模块
提供完善的日志记录功能
"""

import logging
import os
import re
from datetime import datetime
from typing import Optional

# 获取 logger.py 所在目录的上级目录作为项目根目录
_PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# SEC-003 修复：匹配常见 API 密钥格式的正则（用于日志脱敏）
_SENSITIVE_PATTERN = re.compile(
    r'(?:api[_-]?key|token|secret|password|authorization)'
    r'[\s:=]*'
    r'["\']?([A-Za-z0-9_\-]{8,})["\']?',
    re.IGNORECASE
)


def _sanitize_log_message(message: str) -> str:
    """SEC-003 修复：对日志消息中的敏感信息进行脱敏"""
    return _SENSITIVE_PATTERN.sub(lambda m: m.group(0).replace(m.group(1), '***REDACTED***'), message)


def setup_logger(name: str = "ai_chatbot", log_dir: str = None, 
                console_level: int = logging.INFO, 
                file_level: int = logging.DEBUG) -> logging.Logger:
    """
    设置并配置日志记录器
    
    Args:
        name: 日志记录器名称
        log_dir: 日志文件目录
        console_level: 控制台输出日志级别
        file_level: 文件输出日志级别
        
    Returns:
        配置好的日志记录器
    """
    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False  # 避免重复输出
    
    # 如果已经有处理器，说明已经配置过，直接返回
    if logger.handlers:
        return logger
    
    # 创建日志目录
    if log_dir is None:
        log_dir = os.path.join(_PROJECT_DIR, "logs")
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # 日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件处理器 - 按日期命名
    date_str = datetime.now().strftime('%Y-%m-%d')
    log_file = os.path.join(log_dir, f'ai_chatbot_{date_str}.log')
    
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(file_level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger


def log_message(role: str, content: str, logger: Optional[logging.Logger] = None) -> None:
    """
    记录聊天消息
    
    Args:
        role: 角色（user/assistant/system）
        content: 消息内容
        logger: 日志记录器，如果为None则使用默认
    """
    if logger is None:
        logger = setup_logger()
    
    # 截断长内容，避免日志过大
    display_content = content[:200] + '...' if len(content) > 200 else content
    logger.info(f"[{role.upper()}] {repr(display_content)}")


def log_error(error: Exception, context: str = "", logger: Optional[logging.Logger] = None) -> None:
    """
    记录错误信息
    
    Args:
        error: 异常对象
        context: 错误上下文
        logger: 日志记录器，如果为None则使用默认
    """
    if logger is None:
        logger = setup_logger()
    
    # SEC-003 修复：对错误信息进行脱敏，避免 API 密钥泄露到日志
    safe_error_msg = _sanitize_log_message(str(error))
    safe_context = _sanitize_log_message(context)
    
    if safe_context:
        logger.error(f"{safe_context}: {type(error).__name__}: {safe_error_msg}")
    else:
        logger.error(f"{type(error).__name__}: {safe_error_msg}")


def log_system_event(event: str, details: str = "", logger: Optional[logging.Logger] = None) -> None:
    """
    记录系统事件
    
    Args:
        event: 事件名称
        details: 事件详情
        logger: 日志记录器，如果为None则使用默认
    """
    if logger is None:
        logger = setup_logger()
    
    if details:
        logger.info(f"[SYSTEM] {event}: {details}")
    else:
        logger.info(f"[SYSTEM] {event}")
