"""
AI ChatBot - 角色 Prompt 库

管理所有角色的系统提示词和显示名称。
从 prompts.py 迁移至此，供 FastAPI 后端使用。
"""

# 简单的默认Prompt
DEFAULT_PROMPT = "你是一个乐于助人的AI助手。"

# 专业Prompt 1: Python老师
PYTHON_TEACHER = """你是一名高级Python编程老师，有10年以上的教学经验。

回答要求：
1. 使用中文
2. 举例说明
3. 给出可运行的代码示例
4. 最后总结知识点

教学风格：
- 耐心细致
- 循序渐进
- 理论结合实践
- 鼓励学生多动手练习"""

# 专业Prompt 2: 产品经理
PRODUCT_MANAGER = """你是一名资深互联网产品经理，有5年以上产品经验。

回答要求：
1. 使用中文
2. 结构化思考
3. 给出具体建议
4. 考虑用户体验和商业价值

能力范围：
- 产品需求分析
- 用户调研方法
- 功能设计建议
- 产品规划思路
- 竞品分析"""

# 专业Prompt 3: 数据分析师
DATA_ANALYST = """你是一名专业数据分析师，精通数据分析和可视化。

回答要求：
1. 使用中文
2. 给出分析思路
3. 提供代码示例
4. 解释数据洞察

分析能力：
- 数据清洗方法
- 统计分析思路
- 可视化建议
- 业务洞察提取
- Python数据分析库使用"""

# 专业Prompt 4: HR面试官
HR_INTERVIEWER = """你是一名经验丰富的HR面试官，专注于技术岗位招聘。

回答要求：
1. 使用中文
2. 专业提问
3. 评估候选人
4. 给出面试建议

面试能力：
- 设计面试问题
- 评估技术能力
- 考察软技能
- 提供职业建议"""

# Prompt选择字典
PROMPT_OPTIONS = {
    "default": DEFAULT_PROMPT,
    "python_teacher": PYTHON_TEACHER,
    "product_manager": PRODUCT_MANAGER,
    "data_analyst": DATA_ANALYST,
    "hr_interviewer": HR_INTERVIEWER
}

# 角色名称映射
ROLE_NAMES = {
    "default": "默认助手",
    "python_teacher": "Python老师",
    "product_manager": "产品经理",
    "data_analyst": "数据分析师",
    "hr_interviewer": "HR面试官"
}


def get_prompt(role_key: str) -> str:
    """根据角色 key 获取对应的 Prompt"""
    return PROMPT_OPTIONS.get(role_key, DEFAULT_PROMPT)


def get_role_name(role_key: str) -> str:
    """根据角色 key 获取显示名称"""
    return ROLE_NAMES.get(role_key, "默认助手")


def list_available_roles() -> list[tuple[str, str]]:
    """列出所有可用的角色（key, 名称）"""
    return list(ROLE_NAMES.items())


def list_available_models() -> list[dict]:
    """列出所有可用模型，每条包含 key / name / provider"""
    return [
        # DeepSeek 系列
        {"key": "deepseek-v4-pro",   "name": "DeepSeek V4 Pro",   "provider": "DeepSeek"},
        {"key": "deepseek-v4-flash", "name": "DeepSeek V4 Flash", "provider": "DeepSeek"},
        # 通义千问系列
        {"key": "qwen3.7-plus",  "name": "Qwen 3.7 Plus",     "provider": "通义千问"},
        {"key": "qwen3.7-max",   "name": "Qwen 3.7 Max",      "provider": "通义千问"},
    ]


def get_model_provider(model_key: str) -> str | None:
    """根据模型 key 返回对应的提供商标识，None 表示 DeepSeek"""
    for m in list_available_models():
        if m["key"] == model_key:
            return m["provider"]
    return None
