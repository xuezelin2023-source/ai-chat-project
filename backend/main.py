
# -*- coding: utf-8 -*-
"""
AI ChatBot - 涓荤▼搴忓叆鍙?绗洓閮ㄥ垎锛歅rompt 鍗囩骇 &amp; 绗簲閮ㄥ垎锛氶」鐩粨鏋勫崌绾?"""

from backend.utils import print_welcome, print_role_menu, get_user_choice, print_divider
from backend.prompts.default import list_available_roles
from backend.chat import ChatBot
from backend.logger import setup_logger, log_system_event

def main():
    """涓诲嚱鏁?""
    # 鍒濆鍖栨棩蹇?    logger = setup_logger()
    log_system_event("绋嬪簭鍚姩", logger=logger)
    
    print_welcome()
    
    # 鍒楀嚭鍙敤瑙掕壊
    roles = list_available_roles()
    print_role_menu(roles)
    # 璁╃敤鎴烽€夋嫨瑙掕壊
    choice = get_user_choice(len(roles))
    selected_role_key = roles[choice-1][0]
    # 鍒涘缓鑱婂ぉ鏈哄櫒浜?    bot = ChatBot(selected_role_key)
    # 璇存槑浣跨敤鏂规硶
    print("浣跨敤璇存槑:")
    print("  鈥?鐩存帴杈撳叆闂杩涜瀵硅瘽")
    print("  鈥?杈撳叆 'quit' 鎴?'exit' 閫€鍑虹▼搴?)
    print("  鈥?杈撳叆 'clear' 娓呯┖瀵硅瘽鍘嗗彶")
    print("  鈥?杈撳叆 'switch' 鍒囨崲瑙掕壊")
    print("  鈥?杈撳叆 'save' 淇濆瓨瀵硅瘽鍘嗗彶")
    print("  鈥?杈撳叆 'load' 鍔犺浇瀵硅瘽鍘嗗彶")
    print()
    # 涓诲璇濆惊鐜?    while True:
        try:
            user_input = input("浣? ").strip()
            
            # 澶勭悊绌鸿緭鍏?            if not user_input:
                continue
                
            # 澶勭悊鐗规畩鍛戒护
            if user_input.lower() in ['quit', 'exit', '閫€鍑?]:
                print()
                print("鎰熻阿浣跨敤锛屽啀瑙侊紒馃憢")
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
                filename = input("璇疯緭鍏ヤ繚瀛樻枃浠跺悕 (鍙€夛紝榛樿浣跨敤鏃堕棿鎴?: ").strip()
                if not filename:
                    filename = None
                bot.save_history(filename)
                print_divider()
                continue
            
            if user_input.lower() == "load":
                print()
                # 鍏堝垪鍑哄彲鐢ㄧ殑鍘嗗彶璁板綍
                available_files = bot.list_available_history()
                print()
                if available_files:
                    print("杈撳叆鏂囦欢鍚嶅姞杞斤紝鎴栫洿鎺ユ寜鍥炶溅鍔犺浇鏈€鏂拌褰?)
                    print("杈撳叆鏁板瓧閫夋嫨鍒楄〃涓殑鏂囦欢")
                    filename_input = input("璇疯緭鍏? ").strip()
                    
                    if filename_input.isdigit():
                        # 鐢ㄦ埛杈撳叆浜嗘暟瀛楋紝浠庡垪琛ㄤ腑閫夋嫨
                        idx = int(filename_input) - 1
                        if 0 <= idx <len(available_files):
                            import os
                            filename = os.path.basename(available_files[idx])
                            bot.load_history(filename)
                        else:
                            print("鏃犳晥鐨勯€夋嫨锛?)
                    elif filename_input:
                        # 鐢ㄦ埛杈撳叆浜嗘枃浠跺悕
                        bot.load_history(filename_input)
                    else:
                        # 鐩存帴鍥炶溅锛屽姞杞芥渶鏂?                        bot.load_history()
                else:
                    print("娌℃湁鍙敤鐨勫巻鍙茶1褰曟枃浠?)
                print_divider()
                continue
            
            # 姝ｅ父瀵硅瘽
            print()
            bot.chat(user_input)
            print()
            
        except KeyboardInterrupt:
            print()
            print()
            print("绋嬪簭宸蹭腑鏂紝鍐嶈锛侌煈?)
            log_system_event("鐢ㄦ埛涓柇绋嬪簭", logger=logger)
            break
        except Exception as e:
            print()
            print("鉂?鍙戠敓閿欒: {}".format(e))
            from backend.logger import log_error
            log_error(e, "涓诲惊鐜紓甯?, logger=logger)
            print_divider()

if __name__ == "__main__":
    main()


