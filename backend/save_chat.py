
# -*- coding: utf-8 -*-
"""
历史记录保存和加载模块
功能：
1. 将对话历史保存为Markdown格式，以现实时间命名
2. 读取历史记录时，默认读取最近20条消息，减少token消耗
"""
import os
import glob
from datetime import datetime


# 获取 save_chat.py 所在目录的上级目录作为项目根目录
_PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_history_dir():
    """获取历史记录保存目录（基于脚本所在目录的绝对路径）"""
    history_dir = os.path.join(_PROJECT_DIR, "chat_history")
    if not os.path.exists(history_dir):
        os.makedirs(history_dir)
    return history_dir


def get_timestamp_filename():
    """生成基于当前时间的文件名"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{timestamp}.md"


def sanitize_filename(filename):
    """
    安全清理文件名，防止路径穿越攻击
    
    Args:
        filename: 原始文件名
    
    Returns:
        清理后的安全文件名，若清理后为空则返回 None
    """
    if not filename:
        return None
    
    # 移除路径分隔符，只保留文件名部分
    filename = os.path.basename(filename)
    
    # 只允许安全的字符
    allowed_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-. "
    sanitized = "".join(c for c in filename if c in allowed_chars).strip()
    
    # SEC-005 修复：清理后为空或仅为扩展名时返回 None
    if not sanitized or sanitized == ".md":
        return None
    
    # 确保有 .md 扩展名
    if not sanitized.endswith(".md"):
        sanitized = sanitized + ".md"
    
    return sanitized


def list_history_files():
    """列出所有历史记录文件，按时间倒序排列"""
    history_dir = get_history_dir()
    
    # 检查目录是否存在
    if not os.path.exists(history_dir):
        return []
    
    files = []
    # 只检索 chat_history 目录下的历史记录文件（支持 .md 和 .txt）
    try:
        for filename in os.listdir(history_dir):
            if filename.endswith('.md') or filename.endswith('.txt'):
                filepath = os.path.join(history_dir, filename)
                files.append(filepath)
        
        # 按修改时间倒序排列（最新的在前）
        files.sort(key=os.path.getmtime, reverse=True)
    except Exception as e:
        print(f"列出历史记录文件时出错: {e}")
        return []
    
    return files


def save_history_to_md(messages, filename=None):
    """
    将对话历史保存为Markdown格式文件
    
    Args:
        messages: 对话历史列表
        filename: 可选，指定文件名
    
    Returns:
        保存的文件路径
    """
    try:
        history_dir = get_history_dir()
        
        if not filename:
            filename = get_timestamp_filename()
        else:
            # 安全清理文件名
            filename = sanitize_filename(filename)
            if not filename:
                filename = get_timestamp_filename()
        
        filepath = os.path.join(history_dir, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            # 写入文件标题
            f.write("# 对话历史记录\n\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("---\n\n")
            
            # 写入每条消息
            for msg in messages:
                role = msg["role"]
                content = msg["content"]
                
                # 根据角色设置不同的标题
                if role == "system":
                    f.write("## 系统设置\n\n")
                elif role == "user":
                    f.write("## 用户\n\n")
                elif role == "assistant":
                    f.write("## 助手\n\n")
                else:
                    f.write(f"## {role}\n\n")
                
                f.write(f"{content}\n\n")
                f.write("---\n\n")
        
        return filepath
    except Exception as e:
        print(f"保存失败: {e}")
        return None


def _validate_filepath(filepath):
    """
    SEC-002 修复：验证文件路径是否在 chat_history 目录内
    
    Args:
        filepath: 待验证的文件路径
    
    Returns:
        True 如果路径合法，False 否则
    """
    history_dir = get_history_dir()
    real_history_dir = os.path.realpath(history_dir)
    real_filepath = os.path.realpath(filepath)
    return real_filepath.startswith(real_history_dir + os.sep) or real_filepath == real_history_dir


def load_history_from_txt(filepath, max_messages=20):
    """
    从旧的文本格式文件加载对话历史（向后兼容）
    
    Args:
        filepath: 文件路径
        max_messages: 最多加载的消息数量（默认20条）
    
    Returns:
        加载的消息列表
    """
    # SEC-002 修复：验证路径在 chat_history 目录内
    if not _validate_filepath(filepath):
        print(f"加载失败: 路径不在允许的目录内")
        return []
    try:
        messages = []
        
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        lines = content.split("\n")
        current_role = None
        current_content = []
        
        for line in lines:
            line = line.strip()
            if line.startswith("[") and line.endswith("]"):
                if current_role and current_content:
                    messages.append({
                        "role": current_role.lower(),
                        "content": "\n".join(current_content).strip()
                    })
                current_role = line[1:-1]
                current_content = []
            elif line:
                current_content.append(line)
        
        if current_role and current_content:
            messages.append({
                "role": current_role.lower(),
                "content": "\n".join(current_content).strip()
            })
        
        # 只保留最近的max_messages条消息
        if len(messages) > max_messages:
            if messages and messages[0]["role"] == "system":
                system_msg = messages[0]
                recent_messages = messages[-(max_messages - 1):]
                messages = [system_msg] + recent_messages
            else:
                messages = messages[-max_messages:]
        
        return messages
    except IOError:
        return []
    except Exception as e:
        print(f"加载 .txt 格式失败: {e}")
        return []


def load_history_from_md(filepath, max_messages=20):
    """
    从Markdown文件或旧的文本文件加载对话历史（自动检测格式）
    
    Args:
        filepath: 文件路径
        max_messages: 最多加载的消息数量（默认20条）
    
    Returns:
        加载的消息列表
    """
    # 根据文件扩展名选择加载方式
    if filepath.endswith('.txt'):
        return load_history_from_txt(filepath, max_messages)
    
    # SEC-002 修复：验证路径在 chat_history 目录内
    if not _validate_filepath(filepath):
        print(f"加载失败: 路径不在允许的目录内")
        return []
    
    # 默认尝试 Markdown 格式加载
    try:
        messages = []
        
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        # 先检查是否是旧格式（以 [ 开头）
        lines = content.split("\n")
        if lines and lines[0].startswith("["):
            # 看起来是旧格式
            return load_history_from_txt(filepath, max_messages)
        
        # 解析Markdown内容
        current_role = None
        current_content = []
        
        for line in lines:
            line = line.rstrip()
            
            # 检查是否是角色标题
            if line.startswith("## "):
                # 保存之前的消息
                if current_role and current_content:
                    messages.append({
                        "role": current_role,
                        "content": "\n".join(current_content).strip()
                    })
                
                # 解析新角色
                role_str = line[3:].strip()
                if role_str == "系统设置":
                    current_role = "system"
                elif role_str == "用户":
                    current_role = "user"
                elif role_str == "助手":
                    current_role = "assistant"
                else:
                    current_role = role_str.lower()
                
                current_content = []
            
            # 跳过分隔线和空行
            elif line.startswith("---") or line.startswith("# ") or not line:
                continue
            
            # 添加到当前内容
            else:
                current_content.append(line)
        
        # 保存最后一条消息
        if current_role and current_content:
            messages.append({
                "role": current_role,
                "content": "\n".join(current_content).strip()
            })
        
        # 只保留最近的max_messages条消息
        if len(messages) > max_messages:
            # 如果有system message，保留它，然后保留最近的对话
            if messages and messages[0]["role"] == "system":
                system_msg = messages[0]
                recent_messages = messages[-(max_messages - 1):]
                messages = [system_msg] + recent_messages
            else:
                messages = messages[-max_messages:]
        
        return messages
    except IOError:
        return []
    except Exception as e:
        print(f"加载失败: {e}")
        # 如果 Markdown 加载失败，尝试用旧格式
        return load_history_from_txt(filepath, max_messages)


def load_latest_history(max_messages=20):
    """
    加载最新的历史记录文件
    
    Args:
        max_messages: 最多加载的消息数量
    
    Returns:
        (加载的消息列表, 文件名) 或 (None, None)
    """
    files = list_history_files()
    if not files:
        return None, None
    latest_file = files[0]
    filename = os.path.basename(latest_file)
    messages = load_history_from_md(latest_file, max_messages)
    
    return messages, filename
