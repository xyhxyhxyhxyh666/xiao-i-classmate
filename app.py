import time
import uuid

import streamlit as st
from agent.react_agent import ReactAgent
from agent.memory_manager import memory_manager

# 标题
st.title("小i同学")
st.caption("你的智能助手")
st.divider()

# 初始化会话状态
if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()

if "conversations" not in st.session_state:
    st.session_state["conversations"] = {}

if "current_conversation_id" not in st.session_state:
    # 创建第一个对话
    first_conversation_id = str(uuid.uuid4())
    st.session_state["conversations"][first_conversation_id] = {
        "name": "新对话 1",
        "messages": []
    }
    st.session_state["current_conversation_id"] = first_conversation_id

# 侧边栏
with st.sidebar:
    st.markdown("## 对话管理")
    
    # 创建新对话按钮
    if st.button("创建新对话"):
        new_conversation_id = str(uuid.uuid4())
        # 生成对话名称
        conversation_count = len(st.session_state["conversations"])
        new_conversation_name = f"新对话 {conversation_count + 1}"
        st.session_state["conversations"][new_conversation_id] = {
            "name": new_conversation_name,
            "messages": []
        }
        st.session_state["current_conversation_id"] = new_conversation_id
        st.rerun()
    
    st.markdown("\n## 对话列表")
    
    # 显示对话列表
    conversation_ids = list(st.session_state["conversations"].keys())
    conversation_names = [st.session_state["conversations"][cid]["name"] for cid in conversation_ids]
    
    # 对话选择器
    selected_index = conversation_ids.index(st.session_state["current_conversation_id"])
    selected_conversation = st.selectbox(
        "选择对话",
        conversation_names,
        index=selected_index,
        key="conversation_selector"
    )
    
    # 如果对话发生变化，更新当前对话ID
    if selected_conversation != st.session_state["conversations"][st.session_state["current_conversation_id"]]["name"]:
        # 找到对应的对话ID
        for cid, conv in st.session_state["conversations"].items():
            if conv["name"] == selected_conversation:
                st.session_state["current_conversation_id"] = cid
                st.rerun()
    
    # 删除对话按钮
    if st.button("🗑️ 删除当前对话"):
        if len(st.session_state["conversations"]) > 1:
            del st.session_state["conversations"][st.session_state["current_conversation_id"]]
            # 选择第一个对话作为当前对话
            st.session_state["current_conversation_id"] = list(st.session_state["conversations"].keys())[0]
            st.rerun()
        else:
            st.warning("至少需要保留一个对话")

# 获取当前对话的消息
current_conversation = st.session_state["conversations"][st.session_state["current_conversation_id"]]
st.session_state["message"] = current_conversation["messages"]

# 使用对话ID作为记忆管理的用户ID
user_id = st.session_state["current_conversation_id"]

# 加载历史对话记录
if len(st.session_state["message"]) == 0:
    history = memory_manager.load_history(user_id)
    if history:
        # 将历史记录转换为Streamlit格式
        for msg in history:
            st.session_state["message"].append({
                "role": msg["role"],
                "content": msg["content"]
            })
        st.success(f"已加载 {len(history)} 条历史对话记录")

for message in st.session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])

# 用户输入提示词
prompt = st.chat_input()

if prompt:
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({"role": "user", "content": prompt})
    
    # 保存用户消息到本地历史
    memory_manager.add_message(user_id, "user", prompt)

    response_messages = []
    with st.spinner("智能客服思考中..."):
        # 传递用户ID以加载历史上下文（使用双层记忆架构）
        res_stream = st.session_state["agent"].execute_stream(
            [{"role": "user", "content": prompt}], 
            user_id=user_id
        )

        def capture(generator, cache_list):

            for chunk in generator:
                cache_list.append(chunk)

                for char in chunk:
                    time.sleep(0.01)
                    yield char

        st.chat_message("assistant").write_stream(capture(res_stream, response_messages))
        
        # 保存助手回复到本地历史
        assistant_response = response_messages[-1] if response_messages else ""
        memory_manager.add_message(user_id, "assistant", assistant_response)
        
        st.session_state["message"].append({"role": "assistant", "content": assistant_response})
        # 保存消息到对话会话状态
        st.session_state["conversations"][st.session_state["current_conversation_id"]]["messages"] = st.session_state["message"]
        st.rerun()

# 添加清空历史按钮
if st.sidebar.button("清空对话历史"):
    memory_manager.clear_memory(user_id)
    st.session_state["message"] = []
    st.session_state["conversations"][st.session_state["current_conversation_id"]]["messages"] = []
    st.rerun()

# 显示当前对话ID和历史记录数量
st.sidebar.markdown(f"**当前对话ID**: {user_id[:8]}...")
st.sidebar.markdown(f"**历史记录数**: {len(st.session_state.get('message', []))}")

# 显示双层记忆状态
memory = memory_manager.get_memory_for_llm(user_id)
if memory["has_memory"]:
    st.sidebar.markdown("---")
    st.sidebar.markdown("**双层记忆状态**")
    if memory["long_term_summary"]:
        st.sidebar.markdown("✅ 长期摘要已生成")
    if memory["short_term_memory"]:
        short_term_turns = len(memory["short_term_memory"]) // 2
        st.sidebar.markdown(f"✅ 短期记忆: {short_term_turns} 轮")
