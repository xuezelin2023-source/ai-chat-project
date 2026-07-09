
# AI ChatBot

一个功能完善的AI聊天机器人，支持多种专业角色和流式输出。

## 项目结构

```
AI-ChatBot/
├── main.py          # 主程序入口
├── config.py        # 配置管理
├── chat.py          # 核心聊天逻辑
├── prompts.py       # Prompt管理（第四部分）
├── utils.py         # 工具函数库
├── .env             # 环境变量配置
├── requirements.txt # 依赖包列表
└── README.md        # 项目说明文档
```

## 功能特点

### 第四部分：Prompt 升级
- 支持多种专业角色：
  - Python老师（耐心教学，代码示例）
  - 产品经理（需求分析，产品设计）
  - 数据分析师（数据洞察，可视化）
  - HR面试官（面试评估，职业建议）
  - 默认助手（通用问答）

### 第五部分：项目结构升级
- 模块化代码设计
- 配置集中管理
- 流式输出支持
- 对话历史管理
- 角色切换功能

## 安装与使用

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置环境变量
在 `.env` 文件中配置你的API信息：
```
API_KEY=your_api_key_here
BASE_URL=https://api.deepseek.com
MODEL=deepseek-v4-pro
```

### 3. 运行程序
```bash
python main.py
```

## 使用说明

### 基本操作
- 直接输入问题进行对话
- 输入 `quit` 或 `exit` 退出程序
- 输入 `clear` 清空对话历史
- 输入 `switch` 切换角色

### 角色选择
程序启动时会让你选择使用的角色，不同角色有不同的回答风格和专业领域。

## 技术架构

### 主要模块
- **config.py**: 配置管理，单例模式
- **prompts.py**: 专业Prompt库
- **chat.py**: ChatBot类，核心逻辑
- **utils.py**: 工具函数
- **main.py**: 用户交互入口

### 设计模式
- 单一职责原则
- 模块化设计
- 配置与代码分离

## 扩展开发

### 添加新角色
在 `prompts.py` 中添加新的Prompt即可：
```python
NEW_ROLE = """你的专业Prompt描述..."""

PROMPT_OPTIONS["new_role"] = NEW_ROLE
ROLE_NAMES["new_role"] = "新角色名称"
```

## 学习路径

1. **第一天**: 基础API调用
2. **第二天**: 实现聊天功能
3. **第三天**: 流式输出与优化
4. **第四天 &amp; 第五天** (当前): Prompt升级 + 项目结构升级

## 许可证

MIT License

