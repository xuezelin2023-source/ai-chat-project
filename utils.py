# -*- coding: utf-8 -*-
"""
第五部分：项目结构升级 - 工具函数
通用工具函数库
"""


def print_welcome():
    """打印欢迎信息"""
    print("=" * 60)
    print("欢迎来到 AI Chat! 🌟")
    print("=" * 60)
    print()


def print_divider():
    """打印分隔线"""
    print()
    print("-" * 60)
    print()


def print_role_menu(roles):
    """打印角色选择菜单"""
    print("可用角色:")
    for idx, (key, name) in enumerate(roles, start=1):
        print("  %d. %s (%s)" % (idx, name, key))
    print()


def get_user_choice(max_option):
    """获取用户选择"""
    while True:
        try:
            choice = input("请选择角色编号: ").strip()
        except (EOFError, KeyboardInterrupt):
            # 用户按Ctrl+C / Ctrl+D 中断时默认返回1
            choice = "1"

        if not choice:
            return 1

        try:
            choice_num = int(choice)
            # 校验数字范围
            if 1 <= choice_num <= max_option:
                return choice_num
            else:
                print("请输入1到%d之间的数字！" % max_option)
        except ValueError:
            print("请输入有效的数字！")


def trim_history(messages, system_message, max_length):
    """
    修剪对话历史
    保留系统消息和最近的对话
    """
    if len(messages) <= max_length:
        return messages

    trimmed = [system_message]
    keep_count = max_length - 1
    recent_messages = messages[-keep_count:]
    trimmed.extend(recent_messages)
    return trimmed


def save_chat_history(messages, filename="chat_history.txt"):
    """保存对话历史到文件"""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            for msg in messages:
                f.write("[%s]\n%s\n\n" % (msg["role"].upper(), msg["content"]))
        return True
    except Exception as e:
        print("保存失败: %s" % e)
        return False


def load_chat_history(filename="chat_history.txt"):
    """从文件加载对话历史"""
    try:
        messages = []
        with open(filename, "r", encoding="utf-8") as f:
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

        return messages
    except IOError:
        return []
    except Exception as e:
        print("加载失败: %s" % e)
        return []


def count_tokens(text):
    """
    简单估算token数量
    基于字符数估算，英文约4字符=1token，中文约2字符=1token
    """
    if not text:
        return 0
    
    # 统计中文字符
    chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    # 其他字符
    other_chars = len(text) - chinese_chars
    
    # 估算：中文2字符=1token，英文4字符=1token
    estimated_tokens = (chinese_chars // 2) + (other_chars // 4)
    return max(estimated_tokens, 1)


def format_token_count(input_tokens, output_tokens):
    """格式化token显示"""
    total = input_tokens + output_tokens
    return (f"📊 Token使用: 输入 {input_tokens} | 输出 {output_tokens} | 总计 {total}")