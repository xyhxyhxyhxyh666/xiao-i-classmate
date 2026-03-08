from langchain.agents import create_agent
from model.factory import chat_model
from utils.prompt_loader import load_system_prompts
from agent.tools.agent_tools import (rag_summarize, get_weather, get_user_location, get_user_id,
                                     get_current_month, fetch_external_data, fill_context_for_report,
                                     get_conversation_summary, get_conversation_history,
                                     get_short_term_memory, get_long_term_memory, get_dual_layer_memory)
from agent.tools.middleware import monitor_tool, log_before_model, report_prompt_switch
from agent.memory_manager import memory_manager


class ReactAgent:
    def __init__(self):
        self.agent = create_agent(
            model=chat_model,
            system_prompt=load_system_prompts(),
            tools=[rag_summarize, get_weather, get_user_location, get_user_id,
                   get_current_month, fetch_external_data, fill_context_for_report,
                   get_conversation_summary, get_conversation_history,
                   get_short_term_memory, get_long_term_memory, get_dual_layer_memory],
            middleware=[monitor_tool, log_before_model, report_prompt_switch],
        )

    def execute_stream(self, messages, user_id: str = None):
        """
        执行流式对话，使用双层记忆架构
        
        Args:
            messages: 当前消息列表
            user_id: 用户ID，用于加载历史记录
        """
        # 构建给LLM的消息列表
        all_messages = []
        
        if user_id:
            # 使用双层记忆管理器获取记忆
            memory = memory_manager.get_memory_for_llm(user_id)
            
            if memory["has_memory"]:
                # 构建记忆提示词
                memory_prompt = self._build_memory_prompt(
                    memory["long_term_summary"],
                    memory["short_term_memory"]
                )
                
                # 将记忆作为系统消息添加
                if memory_prompt:
                    all_messages.append({
                        "role": "system",
                        "content": memory_prompt
                    })
        
        # 添加当前用户消息
        all_messages.extend(messages)
        
        input_dict = {
            "messages": all_messages,
        }

        # 第三个参数context就是上下文runtime中的信息，就是我们做提示词切换的标记
        for chunk in self.agent.stream(input_dict, stream_mode="values", context={"report": False}):
            latest_message = chunk["messages"][-1]
            if latest_message.content:
                yield latest_message.content.strip() + "\n"
    
    def _build_memory_prompt(self, long_term_summary: str, short_term_memory: list) -> str:
        """构建记忆提示词"""
        prompt_parts = []
        
        if long_term_summary:
            prompt_parts.append("【长期对话摘要】")
            prompt_parts.append(long_term_summary)
            prompt_parts.append("")
        
        if short_term_memory:
            prompt_parts.append("【近期对话原文（最近3轮）】")
            for msg in short_term_memory:
                role = "用户" if msg["role"] == "user" else "助手"
                prompt_parts.append(f"{role}: {msg['content']}")
            prompt_parts.append("")
        
        prompt_parts.append("【提示】请先阅读长期摘要了解整体上下文，再参考近期原文理解当前对话状态，然后回答用户的新问题。")
        
        return "\n".join(prompt_parts)


if __name__ == '__main__':
    agent = ReactAgent()

    for chunk in agent.execute_stream("扫地机器人在我所在地区的环境下如何保养？"):
        print(chunk, end="", flush=True)
