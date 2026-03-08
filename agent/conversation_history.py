import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from utils.path_tool import get_abs_path
from utils.logger_handler import logger


class ConversationHistoryManager:
    """对话历史管理器 - 支持本地存储、总结和Token限制"""
    
    def __init__(self, max_turns: int = 20, storage_dir: str = "conversation_history"):
        self.max_turns = max_turns  # 最大保留对话轮数
        self.storage_dir = get_abs_path(storage_dir)
        self._ensure_storage_dir()
        
    def _ensure_storage_dir(self):
        """确保存储目录存在"""
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)
            logger.info(f"[ConversationHistory] 创建存储目录: {self.storage_dir}")
    
    def _get_user_file_path(self, user_id: str) -> str:
        """获取用户对话历史文件路径"""
        return os.path.join(self.storage_dir, f"{user_id}_history.json")
    
    def load_history(self, user_id: str) -> List[Dict[str, Any]]:
        """加载用户的对话历史"""
        file_path = self._get_user_file_path(user_id)
        
        if not os.path.exists(file_path):
            logger.info(f"[ConversationHistory] 用户 {user_id} 无历史记录")
            return []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                history = json.load(f)
            logger.info(f"[ConversationHistory] 加载用户 {user_id} 的历史记录，共 {len(history)} 条")
            return history
        except Exception as e:
            logger.error(f"[ConversationHistory] 加载历史记录失败: {e}")
            return []
    
    def save_history(self, user_id: str, messages: List[Dict[str, Any]]):
        """保存用户的对话历史"""
        file_path = self._get_user_file_path(user_id)
        
        # 只保留最近的 max_turns 轮对话
        trimmed_messages = self._trim_history(messages)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(trimmed_messages, f, ensure_ascii=False, indent=2)
            logger.info(f"[ConversationHistory] 保存用户 {user_id} 的历史记录，共 {len(trimmed_messages)} 条")
        except Exception as e:
            logger.error(f"[ConversationHistory] 保存历史记录失败: {e}")
    
    def _trim_history(self, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """修剪历史记录，只保留最近的 max_turns 轮对话"""
        # 计算对话轮数（每轮包含用户和助手各一条消息）
        total_turns = len(messages) // 2
        
        if total_turns <= self.max_turns:
            return messages
        
        # 只保留最近的 max_turns 轮
        keep_count = self.max_turns * 2
        trimmed = messages[-keep_count:]
        
        logger.info(f"[ConversationHistory] 历史记录从 {len(messages)} 条修剪为 {len(trimmed)} 条")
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
        self.save_history(user_id, history)
        
        return history
    
    def clear_history(self, user_id: str):
        """清空用户的对话历史"""
        file_path = self._get_user_file_path(user_id)
        
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info(f"[ConversationHistory] 清空用户 {user_id} 的历史记录")
            except Exception as e:
                logger.error(f"[ConversationHistory] 清空历史记录失败: {e}")
    
    def get_history_summary(self, user_id: str, max_length: int = 500) -> str:
        """获取对话历史的精炼总结"""
        history = self.load_history(user_id)
        
        if not history:
            return ""
        
        # 构建历史摘要
        summary_parts = []
        total_chars = 0
        
        for msg in reversed(history):
            role_prefix = "用户" if msg["role"] == "user" else "助手"
            content = msg.get("content", "")
            
            # 截断过长的内容
            if len(content) > 100:
                content = content[:100] + "..."
            
            entry = f"{role_prefix}: {content}"
            
            if total_chars + len(entry) > max_length:
                break
            
            summary_parts.insert(0, entry)
            total_chars += len(entry) + 1
        
        return "\n".join(summary_parts)
    
    def get_formatted_history(self, user_id: str) -> List[Dict[str, str]]:
        """获取格式化的对话历史（用于传递给Agent）"""
        history = self.load_history(user_id)
        
        # 只保留 role 和 content 字段
        formatted = [
            {"role": msg["role"], "content": msg["content"]}
            for msg in history
        ]
        
        return formatted


# 全局实例
conversation_manager = ConversationHistoryManager(max_turns=20)
