# Xiao-i Classmate

An intelligent conversational agent system based on large language models, supporting advanced features such as RAG (Retrieval-Augmented Generation), dual-layer memory management, and multi-tool invocation.

## Project Overview

Xiao-i Classmate is an intelligent conversational Agent developed on the LangChain framework, capable of understanding user intent, invoking external tools, retrieving knowledge bases, and maintaining a dual-layer memory system that combines short-term and long-term memory.

## Core Features

### 🤖 Agent Core
- **ReactAgent**: An intelligent agent based on the ReAct pattern, supporting streaming output
- **Tool Invocation System**: Integrated with multiple tools (weather query, user information retrieval, external data retrieval, etc.)
- **Dynamic Prompt Switching**: Dynamically adjusts prompt strategies based on context

### 🧠 Memory Management System
- **DualLayerMemoryManager**:
  - Short-term Memory: Retains the last 3 conversation turns to ensure contextual continuity
  - Long-term Memory: Compresses historical conversations via LLM to save tokens
- **Conversation History Management**: Supports persistent storage, loading, and cleanup of conversation history

### 📚 RAG Retrieval-Augmented Generation
- **Vector Storage**: Vector database based on Chroma
- **Document Retrieval**: Supports loading and vectorization of documents in formats such as PDF and TXT
- **Intelligent Summarization**: Retrieves relevant content based on queries and generates summaries

### 🛠️ Toolset
| Tool Name | Function Description |
|----------|----------------------|
| `get_weather` | Retrieves weather for a specified city |
| `get_user_location` | Retrieves the user's current city |
| `get_user_id` | Retrieves the user ID |
| `get_current_month` | Retrieves the current month |
| `fetch_external_data` | Retrieves user data records for a specified month |
| `fill_context_for_report` | Dynamically injects context for report generation |
| `rag_summarize` | Retrieves reference materials from the vector store |
| `get_conversation_summary` | Retrieves a condensed summary of conversation history |
| `get_short_term_memory` | Retrieves short-term memory (last 3 turns) |
| `get_long_term_memory` | Retrieves summarized long-term conversation history |

## Project Structure

```
.
├── agent/                      # Agent core module
│   ├── conversation_history.py # Conversation history manager
│   ├── memory_manager.py       # Dual-layer memory manager
│   ├── react_agent.py          # React Agent implementation
│   └── tools/                  # Tools module
│       ├── agent_tools.py      # Tool function definitions
│       └── middleware.py       # Middleware (monitoring, dynamic prompts)
├── config/                     # Configuration files
│   ├── agent.yml               # Agent configuration
│   ├── chroma.yml              # Chroma vector store configuration
│   ├── prompts.yml             # Prompt templates configuration
│   └── rag.yml                 # RAG configuration
├── model/                      # Model factory
│   └── factory.py              # Chat model and embeddings factory
├── prompts/                    # Prompt templates
├── rag/                        # RAG service
│   ├── rag_service.py          # RAG retrieval service
│   └── vector_store.py         # Vector storage service
├── utils/                      # Utility functions
│   ├── config_handler.py       # Configuration loader
│   ├── file_handler.py         # File handling
│   ├── logger_handler.py       # Logging handler
│   ├── path_tool.py            # Path utilities
│   └── prompt_loader.py        # Prompt loader
├── conversation_history/       # Conversation history storage directory
├── data/                       # Data directory
├── logs/                       # Log directory
└── app.py                      # Application entry point
```

## Quick Start

### Prerequisites

- Python 3.8+
- LangChain
- Chroma
- OpenAI API (or any compatible LLM API)

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configuration

Configure relevant parameters in the `config/` directory:

- `agent.yml`: Agent behavior parameters
- `chroma.yml`: Vector database configuration
- `prompts.yml`: Prompt template configuration
- `rag.yml`: RAG-related configuration

### Run the Application

```bash
python app.py
```

## Usage Examples

The Agent supports multiple tool invocations. Typical use cases include:

1. **Weather Query**: "What's the weather like in Beijing today?"
2. **Data Retrieval**: "Help me find my learning records from last month."
3. **Knowledge Q&A**: Answers questions based on RAG retrieval from private knowledge bases
4. **Report Generation**: "Generate a monthly summary report for me."

## Middleware Features

- **Monitoring**: Logs tool invocation activities
- **Dynamic Prompts**: Dynamically switches prompt templates based on request context

## Logging

Run logs are saved in the `logs/` directory for easy debugging and issue tracking.

## License

MIT License