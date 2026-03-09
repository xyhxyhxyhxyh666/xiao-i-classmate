import json
import os
from datetime import datetime
from typing import List, Dict, Any, Tuple, Optional
from utils.path_tool import get_abs_path
from utils.logger_handler import logger
from utils.prompt_loader import load_memory_compress_prompts
from model.factory import chat_model
from langchain_core.messages import HumanMessage, SystemMessage


class DualLayerMemoryManager:
    """
    双层记忆管理器
    - 短期记忆：保留最近 N 轮完整对话，保证上下文连贯性
    - 中长期记忆：将更早的对话压缩成结构化摘要
    """
    
    def __init__(self, 
                 short_term_turns: int = 3,
                 max_history_turns: int = 20,
                 storage_dir: str = "conversation_history"):
        self.short_term_turns = short_term_turns  # 短期记忆轮数
        self.max_history_turns = max_history_turns  # 最大历史轮数
        self.storage_dir = get_abs_path(storage_dir)
        self._ensure_storage_dir()
        
    def _ensure_storage_dir(self):
        """确保存储目录存在"""
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)
            logger.info(f"[DualLayerMemory] 创建存储目录: {self.storage_dir}")
    
    def _get_user_file_path(self, user_id: str) -> str:
        """获取用户对话历史文件路径"""
        return os.path.join(self.storage_dir, f"{user_id}_history.json")
    
    def _get_summary_file_path(self, user_id: str) -> str:
        """获取用户摘要文件路径"""
        return os.path.join(self.storage_dir, f"{user_id}_summary.json")

    def load_history(self, user_id: str) -> List[Dict[str, Any]]:
        """加载用户的完整对话历史"""
        file_path = self._get_user_file_path(user_id)
        
        if not os.path.exists(file_path):
            return []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                history = json.load(f)
            return history
        except Exception as e:
            logger.error(f"[DualLayerMemory] 加载历史记录失败: {e}")
            return []

    # TODO：历史会话记录过大，后期采用数据库存储或者分片存储
    def load_summary(self, user_id: str) -> Dict[str, Any]:
        """加载用户的长期摘要"""
        file_path = self._get_summary_file_path(user_id)
        
        if not os.path.exists(file_path):
            return {"summary": "", "last_updated": "", "covered_turns": 0}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"[DualLayerMemory] 加载摘要失败: {e}")
            return {"summary": "", "last_updated": "", "covered_turns": 0}
    
    def save_history(self, user_id: str, messages: List[Dict[str, Any]]):
        """保存用户的对话历史"""
        file_path = self._get_user_file_path(user_id)
        
        # 只保留最近的 max_history_turns 轮对话
        trimmed_messages = self._trim_history(messages)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(trimmed_messages, f, ensure_ascii=False, indent=2)
            logger.info(f"[DualLayerMemory] 保存用户 {user_id} 的历史记录，共 {len(trimmed_messages)} 条")
        except Exception as e:
            logger.error(f"[DualLayerMemory] 保存历史记录失败: {e}")
    
    def save_summary(self, user_id: str, summary_data: Dict[str, Any]):
        """保存用户的长期摘要"""
        file_path = self._get_summary_file_path(user_id)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(summary_data, f, ensure_ascii=False, indent=2)
            logger.info(f"[DualLayerMemory] 保存用户 {user_id} 的摘要")
        except Exception as e:
            logger.error(f"[DualLayerMemory] 保存摘要失败: {e}")
    
    def _trim_history(self, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """修剪历史记录，只保留最近的 max_history_turns 轮对话"""
        total_turns = len(messages) // 2
        
        if total_turns <= self.max_history_turns:
            return messages
        
        # 只保留最近的 max_history_turns 轮
        keep_count = self.max_history_turns * 2
        trimmed = messages[-keep_count:]
        
        logger.info(f"[DualLayerMemory] 历史记录从 {len(messages)} 条修剪为 {len(trimmed)} 条")
        return trimmed
    
    def add_message(self, user_id: str, role: str, content: str) -> List[Dict[str, Any]]:
        """添加新消息到历史记录"""
        history = self.load_history(user_id)
        
        new_message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        
        history.append(new_message)
        
        # 检查是否需要更新长期摘要
        self._update_long_term_memory_if_needed(user_id, history)
        
        self.save_history(user_id, history)
        
        return history
    
    def _update_long_term_memory_if_needed(self, user_id: str, history: List[Dict[str, Any]]):
        """检查并更新长期记忆"""
        total_turns = len(history) // 2
        
        # 当历史超过短期记忆容量时，更新长期摘要
        if total_turns > self.short_term_turns:
            # 获取需要压缩的对话（除最近 short_term_turns 轮之外的对话）
            messages_to_compress = history[:-self.short_term_turns * 2]
            
            if messages_to_compress:
                # 调用 LLM 压缩成摘要
                summary = self._compress_with_llm(messages_to_compress)
                
                # 保存摘要
                summary_data = {
                    "summary": summary,
                    "last_updated": datetime.now().isoformat(),
                    "covered_turns": len(messages_to_compress) // 2
                }
                self.save_summary(user_id, summary_data)
                
                logger.info(f"[DualLayerMemory] 用户 {user_id} 长期摘要已更新，覆盖 {len(messages_to_compress)//2} 轮对话")
    
    def _compress_with_llm(self, messages: List[Dict[str, Any]]) -> str:
        """使用 LLM 将对话压缩成结构化摘要"""
        # 构建对话文本
        conversation_text = "\n".join([
            f"{'用户' if msg['role'] == 'user' else '助手'}: {msg['content']}"
            for msg in messages
        ])
        
        try:
            # 加载压缩提示词
            compress_prompt_template = load_memory_compress_prompts()
            # 替换模板中的对话文本
            compress_prompt = compress_prompt_template.format(conversation_text=conversation_text)
            
            # 调用 LLM 生成摘要
            response = chat_model.invoke([HumanMessage(content=compress_prompt)])
            summary = response.content.strip()
            
            logger.info(f"[DualLayerMemory] LLM 压缩摘要完成，长度: {len(summary)}")
            return summary
        except Exception as e:
            logger.error(f"[DualLayerMemory] LLM 压缩失败: {e}")
            # 如果 LLM 调用失败，使用简单的文本截断作为备选
            return self._fallback_summary(messages)
    
    def _fallback_summary(self, messages: List[Dict[str, Any]]) -> str:
        """备选摘要方法（当 LLM 调用失败时使用）"""
        summary_parts = []
        for msg in messages[-6:]:  # 只取最近3轮
            role = "用户" if msg["role"] == "user" else "助手"
            content = msg.get("content", "")[:100]
            summary_parts.append(f"{role}: {content}")
        
        return "\n".join(summary_parts)
    
    def get_memory_for_llm(self, user_id: str) -> Dict[str, Any]:
        """
        获取给 LLM 使用的记忆数据
        返回包含长期摘要和短期记忆的字典
        """
        history = self.load_history(user_id)
        summary_data = self.load_summary(user_id)
        
        if not history:
            return {
                "long_term_summary": "",
                "short_term_memory": [],
                "has_memory": False
            }
        
        total_turns = len(history) // 2
        
        # 短期记忆：最近 N 轮完整对话
        if total_turns <= self.short_term_turns:
            # 如果总轮数不超过短期记忆容量，全部作为短期记忆
            short_term = [
                {"role": msg["role"], "content": msg["content"]}
                for msg in history
            ]
            long_term = ""
        else:
            # 分割长期和短期记忆
            long_term = summary_data.get("summary", "")
            short_term_messages = history[-self.short_term_turns * 2:]
            short_term = [
                {"role": msg["role"], "content": msg["content"]}
                for msg in short_term_messages
            ]
        
        return {
            "long_term_summary": long_term,
            "short_term_memory": short_term,
            "has_memory": bool(long_term or short_term)
        }
    
    def get_formatted_history(self, user_id: str) -> List[Dict[str, str]]:
        """获取格式化的完整对话历史"""
        history = self.load_history(user_id)
        return [
            {"role": msg["role"], "content": msg["content"]}
            for msg in history
        ]
    
    def clear_memory(self, user_id: str):
        """清空用户的所有记忆"""
        history_file = self._get_user_file_path(user_id)
        summary_file = self._get_summary_file_path(user_id)
        
        for file_path in [history_file, summary_file]:
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as e:
                    logger.error(f"[DualLayerMemory] 删除文件失败: {e}")
        
        logger.info(f"[DualLayerMemory] 清空用户 {user_id} 的所有记忆")


# 全局实例
memory_manager = DualLayerMemoryManager(short_term_turns=3, max_history_turns=20)
