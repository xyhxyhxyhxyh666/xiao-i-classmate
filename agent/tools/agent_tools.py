import os
from utils.logger_handler import logger
from langchain_core.tools import tool
from rag.rag_service import RagSummarizeService
import random
from utils.config_handler import agent_conf
from utils.path_tool import get_abs_path
# from agent.conversation_history import conversation_manager
from agent.memory_manager import memory_manager

rag = RagSummarizeService()

user_ids = ["1001", "1002", "1003", "1004", "1005", "1006", "1007", "1008", "1009", "1010",]
month_arr = ["2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06",
             "2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12", ]

external_data = {}


@tool(description="从向量存储中检索参考资料")
def rag_summarize(query: str) -> str:
    return rag.rag_summarize(query)


@tool(description="获取指定城市的天气，以消息字符串的形式返回")
def get_weather(city: str) -> str:
    return f"城市{city}天气为晴天，气温26摄氏度，空气湿度50%，南风1级，AQI21，最近6小时降雨概率极低"


@tool(description="获取用户所在城市的名称，以纯字符串形式返回")
def get_user_location() -> str:
    return random.choice(["深圳", "合肥", "杭州"])


@tool(description="获取用户的ID，以纯字符串形式返回")
def get_user_id() -> str:
    return _get_user_id()


def _get_user_id() -> str:
    """内部使用的获取用户ID函数"""
    return random.choice(user_ids)


def get_user_id_direct() -> str:
    """直接获取用户ID（非工具函数，用于应用初始化）"""
    return _get_user_id()


@tool(description="获取当前月份，以纯字符串形式返回")
def get_current_month() -> str:
    return random.choice(month_arr)


def generate_external_data():
    if not external_data:
        external_data_path = get_abs_path(agent_conf["external_data_path"])

        if not os.path.exists(external_data_path):
            raise FileNotFoundError(f"外部数据文件{external_data_path}不存在")

        with open(external_data_path, "r", encoding="utf-8") as f:
            for line in f.readlines()[1:]:
                arr: list[str] = line.strip().split(",")

                user_id: str = arr[0].replace('"', "")
                feature: str = arr[1].replace('"', "")
                efficiency: str = arr[2].replace('"', "")
                consumables: str = arr[3].replace('"', "")
                comparison: str = arr[4].replace('"', "")
                time: str = arr[5].replace('"', "")

                if user_id not in external_data:
                    external_data[user_id] = {}

                external_data[user_id][time] = {
                    "特征": feature,
                    "效率": efficiency,
                    "耗材": consumables,
                    "对比": comparison,
                }


@tool(description="从外部系统中获取指定用户在指定月份的数据记录，以纯字符串形式返回，如果未检索到返回空字符串")
def fetch_external_data(user_id: str, month: str) -> str:
    generate_external_data()

    try:
        return external_data[user_id][month]
    except KeyError:
        logger.warning(f"[fetch_external_data]未能检索到用户：{user_id}在{month}的使用记录数据")
        return ""


@tool(description="无入参，无返回值，调用后触发中间件自动为报告生成的场景动态注入上下文信息，为后续提示词切换提供上下文信息")
def fill_context_for_report():
    return "fill_context_for_report已调用"


@tool(description="读取当前用户的对话历史并精炼总结，返回精炼后的历史摘要字符串，用于理解上下文")
def get_conversation_summary() -> str:
    """获取当前会话的历史总结"""
    # 获取当前用户ID
    user_id = _get_user_id()
    
    # 获取历史摘要
    memory = memory_manager.get_memory_for_llm(user_id)
    summary = memory.get("long_term_summary", "")
    
    # 如果没有长期摘要，使用短期记忆
    if not summary:
        short_term = memory.get("short_term_memory", [])
        if short_term:
            summary = "\n".join([f"{'用户' if msg['role'] == 'user' else '助手'}: {msg['content']}" for msg in short_term])
        else:
            return "当前无历史对话记录"
    
    # 精炼总结
    refined_summary = f"【历史对话摘要】\n{summary}\n【摘要结束】"
    
    logger.info(f"[get_conversation_summary] 用户 {user_id} 获取历史摘要，长度: {len(refined_summary)}")
    return refined_summary


@tool(description="获取当前用户的完整对话历史，返回格式化的对话列表字符串")
def get_conversation_history() -> str:
    """获取当前用户的完整对话历史"""
    user_id = _get_user_id()
    history = memory_manager.load_history(user_id)
    
    if not history:
        return "当前无历史对话记录"
    
    # 格式化输出
    formatted_history = []
    for i, msg in enumerate(history, 1):
        role = "用户" if msg["role"] == "user" else "助手"
        content = msg.get("content", "")
        timestamp = msg.get("timestamp", "")
        formatted_history.append(f"[{i}] {role} ({timestamp}): {content}")
    
    result = "【完整对话历史】\n" + "\n".join(formatted_history) + "\n【历史结束】"
    
    logger.info(f"[get_conversation_history] 用户 {user_id} 获取完整历史，共 {len(history)} 条")
    return result


@tool(description="获取短期记忆中的最近3轮完整对话，保证上下文连贯性")
def get_short_term_memory() -> str:
    """获取短期记忆"""
    user_id = _get_user_id()
    memory = memory_manager.get_memory_for_llm(user_id)
    
    if not memory["short_term_memory"]:
        return "当前无短期记忆"
    
    # 格式化输出
    formatted = []
    for msg in memory["short_term_memory"]:
        role = "用户" if msg["role"] == "user" else "助手"
        formatted.append(f"{role}: {msg['content']}")
    
    result = "【短期记忆（最近3轮）】\n" + "\n".join(formatted)
    logger.info(f"[get_short_term_memory] 用户 {user_id} 获取短期记忆，共 {len(memory['short_term_memory'])} 条")
    return result


@tool(description="获取经过LLM压缩的长期对话摘要，节省Token")
def get_long_term_memory() -> str:
    """获取长期记忆摘要"""
    user_id = _get_user_id()
    memory = memory_manager.get_memory_for_llm(user_id)
    
    if not memory["long_term_summary"]:
        return "当前无长期记忆摘要"
    
    result = "【长期记忆摘要】\n" + memory["long_term_summary"]
    logger.info(f"[get_long_term_memory] 用户 {user_id} 获取长期记忆摘要")
    return result


@tool(description="同时获取长期摘要和短期记忆，供综合使用")
def get_dual_layer_memory() -> str:
    """获取完整的双层记忆"""
    user_id = _get_user_id()
    memory = memory_manager.get_memory_for_llm(user_id)
    
    parts = []
    if memory["long_term_summary"]:
        parts.append("【长期记忆摘要】")
        parts.append(memory["long_term_summary"])
        parts.append("")
    
    if memory["short_term_memory"]:
        parts.append("【短期记忆（最近3轮）】")
        for msg in memory["short_term_memory"]:
            role = "用户" if msg["role"] == "user" else "助手"
            parts.append(f"{role}: {msg['content']}")
        parts.append("")
    
    if not parts:
        return "当前无记忆数据"
    
    parts.append("【提示】请先阅读长期摘要了解整体上下文，再参考短期记忆理解当前状态")
    result = "\n".join(parts)
    logger.info(f"[get_dual_layer_memory] 用户 {user_id} 获取双层记忆")
    return result
