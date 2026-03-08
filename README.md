# 小i同学 - 智能助手系统

## 项目介绍

小i同学是一个基于LLM和RAG技术的智能助手系统，具备双层记忆架构，能够提供连续、智能的对话体验。

## 核心功能

### 1. 双层记忆架构
- **短期记忆**：保留最近3轮完整对话，保证上下文连贯性
- **长期记忆**：自动将更早的对话压缩为结构化摘要，节省Token消耗
- **智能触发**：对话超过3轮自动触发摘要生成

### 2. RAG向量知识库
- 支持PDF和TXT文件的自动加载
- 基于Chroma向量数据库存储
- 智能检索相关知识，增强回答质量

### 3. Agent工具系统
- 天气查询工具
- 位置获取工具
- 对话历史管理工具
- 双层记忆访问工具
- 外部数据查询工具

### 4. Streamlit前端界面
- 友好的用户交互界面
- 支持用户ID选择，保持会话连续性
- 实时对话流展示
- 记忆状态可视化

## 项目结构

```
AgentProject/
├── agent/              # Agent核心模块
│   ├── tools/          # 工具函数
│   ├── conversation_history.py  # 对话历史管理
│   ├── memory_manager.py        # 双层记忆管理
│   └── react_agent.py           # Agent实现
├── config/             # 配置文件
├── conversation_history/  # 对话历史存储
├── data/               # 知识库数据
│   ├── external/       # 外部数据
│   ├── md5/            # MD5文件存储
│   └── *.pdf/*.txt     # 知识库文件
├── logs/               # 日志文件
├── model/              # 模型工厂
├── prompts/            # 提示词模板
├── rag/                # RAG相关模块
│   ├── rag_service.py  # RAG服务
│   └── vector_store.py # 向量存储
├── utils/              # 工具函数
├── app.py              # Streamlit应用
└── README.md           # 项目文档
```

## 环境要求

- Python 3.8+
- 依赖包：
  - streamlit
  - langchain_core
  - langchain_chroma
  - langchain_text_splitters
  - langchain_community
  - pypdf
  - hashlib
  - yaml

## 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd AgentProject
   ```

2. **创建虚拟环境**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

4. **配置文件**
   - 检查 `config/` 目录下的配置文件
   - 根据需要修改 `chroma.yml` 中的配置

5. **添加知识库文件**
   - 将PDF或TXT文件放入 `data/` 目录
   - 系统会自动加载这些文件到向量库

## 使用方法

### 1. 启动应用

```bash
streamlit run app.py
```

### 2. 界面操作

- **选择用户ID**：在侧边栏选择一个用户ID，保持会话连续性
- **输入问题**：在聊天输入框中输入您的问题
- **查看记忆状态**：侧边栏会显示当前的记忆状态
- **清空历史**：点击侧边栏的"清空对话历史"按钮

### 3. 示例对话

```
用户：你好，我想了解扫地机器人的保养方法
小i：您好！我可以帮您了解扫地机器人的保养。请问您是在哪个地区使用呢？不同环境保养方法会有所不同。
用户：我在深圳，这里比较潮湿
小i：深圳确实比较潮湿，这种情况下建议您：1. 每次使用后清空尘盒，避免湿气积聚；2. 定期擦拭机器人外壳，保持干燥；3. 充电座放置在通风干燥处；4. 避免长时间暴露在阳光直射下。您使用的是哪款扫地机器人呢？
用户：我的是科沃斯T10
小i：科沃斯T10是一款很不错的选择！针对T10在深圳潮湿环境下的保养，我还建议您：1. 每周清理一次边刷和主刷，防止毛发缠绕；2. 每月检查一次水箱密封性；3. 使用官方推荐的清洁剂。您还有其他问题吗？
用户：刚才说的清洁剂在哪里买
小i：您可以在科沃斯官方商城、京东、天猫旗舰店购买官方推荐的清洁剂。另外，一些大型超市和家电卖场也有售。建议使用官方推荐的清洁剂，避免使用腐蚀性强的化学品损坏机器。
```

## 技术特点

### 1. 双层记忆管理
- **Token优化**：长期记忆压缩率可达60-80%，降低API调用成本
- **上下文连贯**：短期记忆保证最近对话的完整性
- **智能理解**：LLM按"先读摘要，再看原文"顺序处理信息

### 2. RAG知识库
- **自动加载**：启动时自动扫描并加载data目录下的文件
- **去重处理**：使用MD5值避免重复加载
- **多格式支持**：支持PDF和TXT文件

### 3. Agent工具系统
- **模块化设计**：工具可独立调用和扩展
- **中间件支持**：监控和日志记录
- **智能路由**：根据问题自动选择合适的工具

## 配置说明

### 主要配置文件

- **config/chroma.yml**：向量库配置
  - `collection_name`：向量库集合名称
  - `data_path`：知识库文件路径
  - `allow_knowledge_file_type`：允许的文件类型
  - `md5_hex_store`：MD5存储路径

- **config/agent.yml**：Agent配置
  - `external_data_path`：外部数据路径

## 日志系统

- 日志文件存储在 `logs/` 目录
- 日志格式：`agent_YYYYMMDD.log`
- 包含工具调用、错误信息等

## 扩展指南

### 添加新工具

1. 在 `agent/tools/agent_tools.py` 中添加新的工具函数
2. 在 `react_agent.py` 的工具列表中添加新工具
3. 在 `prompts/main_prompt.txt` 中添加工具描述

### 添加新的知识库文件

- 将PDF或TXT文件放入 `data/` 目录
- 系统会在启动时自动加载
- 支持增量添加，已加载的文件不会重复处理

## 故障排查

### 常见问题

1. **PDF文件无法加载**
   - 检查 `data/` 目录权限
   - 确保PyPDF库已正确安装

2. **记忆功能不工作**
   - 检查 `conversation_history/` 目录权限
   - 确保用户ID选择正确

3. **向量库检索无结果**
   - 检查 `data/` 目录是否有文件
   - 查看日志文件了解加载情况

## 许可证

MIT License

## 联系方式

如有问题或建议，请联系项目维护者。