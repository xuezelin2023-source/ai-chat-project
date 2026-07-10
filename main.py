
# -*- coding: utf-8 -*-
"""
AI ChatBot - 主程序入口
第四部分：Prompt 升级 &amp; 第五部分：项目结构升级
"""

from utils import print_welcome, print_role_menu, get_user_choice, print_divider
from prompts import list_available_roles
from chat import ChatBot
from logger import setup_logger, log_system_event

def main():
    """主函数"""
    # 初始化日志
    logger = setup_logger()
    log_system_event("程序启动", logger=logger)
    
    print_welcome()
    
    # 列出可用角色
    roles = list_available_roles()
    print_role_menu(roles)
    # 让用户选择角色
    choice = get_user_choice(len(roles))
    selected_role_key = roles[choice-1][0]
    # 创建聊天机器人
    bot = ChatBot(selected_role_key)
    # 说明使用方法
    print("使用说明:")
    print("  • 直接输入问题进行对话")
    print("  • 输入 'quit' 或 'exit' 退出程序")
    print("  • 输入 'clear' 清空对话历史")
    print("  • 输入 'switch' 切换角色")
    print("  • 输入 'save' 保存对话历史")
    print("  • 输入 'load' 加载对话历史")
    print()
    # 主对话循环
    while True:
        try:
            user_input = input("你: ").strip()
            
            # 处理空输入
            if not user_input:
                continue
                
            # 处理特殊命令
            if user_input.lower() in ['quit', 'exit', '退出']:
                print()
                print("感谢使用，再见！👋")
                break
            
            if user_input.lower() == 'clear':
                bot.clear_history()
                print_divider()
                continue
            
            if user_input.lower() == "switch":
                print()
                print_role_menu(roles)
                choice = get_user_choice(len(roles))
                selected_role_key = roles[choice-1][0]
                bot.switch_role(selected_role_key)
                continue
            
            if user_input.lower() == "save":
                print()
                filename = input("请输入保存文件名 (可选，默认使用时间戳): ").strip()
                if not filename:
                    filename = None
                bot.save_history(filename)
                print_divider()
                continue
            
            if user_input.lower() == "load":
                print()
                # 先列出可用的历史记录
                available_files = bot.list_available_history()
                print()
                if available_files:
                    print("输入文件名加载，或直接按回车加载最新记录")
                    print("输入数字选择列表中的文件")
                    filename_input = input("请输入: ").strip()
                    
                    if filename_input.isdigit():
                        # 用户输入了数字，从列表中选择
                        idx = int(filename_input) - 1
                        if 0 <= idx <len(available_files):
                            import os
                            filename = os.path.basename(available_files[idx])
                            bot.load_history(filename)
                        else:
                            print("无效的选择！")
                    elif filename_input:
                        # 用户输入了文件名
                        bot.load_history(filename_input)
                    else:
                        # 直接回车，加载最新
                        bot.load_history()
                else:
                    print("没有可用的历史记1录文件")
                print_divider()
                continue
            
            # 正常对话
            print()
            bot.chat(user_input)
            print()
            
        except KeyboardInterrupt:
            print()
            print()
            print("程序已中断，再见！👋")
            log_system_event("用户中断程序", logger=logger)
            break
        except Exception as e:
            print()
            print("❌ 发生错误: {}".format(e))
            from logger import log_error
            log_error(e, "主循环异常", logger=logger)
            print_divider()

if __name__ == "__main__":
    main()

