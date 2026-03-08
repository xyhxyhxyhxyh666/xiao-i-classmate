

# 小 i 同学 (xiao-i-classmate)

基于大语言模型的智能对话代理系统，支持 RAG（检索增强生成）、双层记忆管理、多工具调用等高级功能。

## 项目简介

小 i 同学是一个基于 LangChain 框架开发的智能对话 Agent，能够理解用户意图、调用外部工具、检索知识库，并维护长期与短期相结合的双层记忆系统。

## 核心功能

### 🤖 Agent 核心
- **ReactAgent**: 基于 ReAct 模式的智能代理，支持流式输出
- **工具调用系统**: 集成多种工具（天气查询、用户信息获取、外部数据检索等）
- **动态提示词切换**: 根据场景动态调整提示词策略

### 🧠 记忆管理系统
- **双层记忆 (DualLayerMemoryManager)**:
  - 短期记忆：保留最近 3 轮完整对话，保证上下文连贯性
  - 长期记忆：通过 LLM 压缩历史对话，节省 Token
- **对话历史管理**: 支持历史记录的持久化存储、加载和清理

### 📚 RAG 检索增强
- **向量存储**: 基于 Chroma 的向量数据库
- **文档检索**: 支持 PDF、TXT 等格式文档的加载和向量化
- **智能摘要**: 根据查询检索相关内容并生成摘要

### 🛠️ 工具集
| 工具名称 | 功能描述 |
|---------|---------|
| `get_weather` | 获取指定城市天气 |
| `get_user_location` | 获取用户所在城市 |
| `get_user_id` | 获取用户 ID |
| `get_current_month` | 获取当前月份 |
| `fetch_external_data` | 获取用户在指定月份的数据记录 |
| `fill_context_for_report` | 为报告生成动态注入上下文 |
| `rag_summarize` | 从向量存储中检索参考资料 |
| `get_conversation_summary` | 获取精炼后的对话历史摘要 |
| `get_short_term_memory` | 获取短期记忆（最近3轮） |
| `get_long_term_memory` | 获取长期对话摘要 |

## 项目结构

```
.
├── agent/                      # Agent 核心模块
│   ├── conversation_history.py # 对话历史管理器
│   ├── memory_manager.py      # 双层记忆管理器
│   ├── react_agent.py         # React Agent 实现
│   └── tools/                 # 工具模块
│       ├── agent_tools.py     # 工具函数定义
│       └── middleware.py      # 中间件（监控、动态提示词）
├── config/                     # 配置文件
│   ├── agent.yml              # Agent 配置
│   ├── chroma.yml             # Chroma 向量库配置
│   ├── prompts.yml            # 提示词配置
│   └── rag.yml                # RAG 配置
├── model/                      # 模型工厂
│   └── factory.py              # 聊天模型和 Embeddings 工厂
├── prompts/                    # 提示词模板
├── rag/                        # RAG 服务
│   ├── rag_service.py         # RAG 检索服务
│   └── vector_store.py        # 向量存储服务
├── utils/                      # 工具函数
│   ├── config_handler.py      # 配置加载
│   ├── file_handler.py        # 文件处理
│   ├── logger_handler.py      # 日志处理
│   ├── path_tool.py           # 路径工具
│   └── prompt_loader.py       # 提示词加载
├── conversation_history/       # 对话历史存储目录
├── data/                      # 数据目录
├── logs/                      # 日志目录
└── app.py                     # 应用入口
```

## 快速开始

### 环境要求

- Python 3.8+
- LangChain
- Chroma
- OpenAI API（或其他兼容的 LLM API）

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置说明

在 `config/` 目录下配置相关参数：

- `agent.yml`: Agent 行为参数
- `chroma.yml`: 向量数据库配置
- `prompts.yml`: 提示词模板配置
- `rag.yml`: RAG 相关配置

### 运行应用

```bash
python app.py
```

## 使用示例

Agent 支持多种工具调用，以下是一些典型场景：

1. **天气查询**: "北京今天天气怎么样？"
2. **数据检索**: "帮我查一下我上个月的学习记录"
3. **知识问答**: 基于 RAG 检索私有知识库回答问题
4. **报告生成**: "帮我生成一份月度总结报告"

## 中间件功能

- **监控**: 记录工具调用日志
- **动态提示词**: 根据请求上下文动态切换提示词模板

## 日志

运行日志保存在 `logs/` 目录下，便于调试和问题追踪。

## 许可证

MIT License