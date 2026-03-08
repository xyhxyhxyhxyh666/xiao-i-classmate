import time

import streamlit as st
from agent.react_agent import ReactAgent
from agent.memory_manager import memory_manager
from agent.tools.agent_tools import get_user_id_direct, user_ids

# 标题
st.title("小i同学")
st.caption("你的智能助手")
st.divider()

if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()

if "message" not in st.session_state:
    st.session_state["message"] = []

# 在侧边栏添加用户ID选择器
st.sidebar.markdown("## 用户设置")
selected_user_id = st.sidebar.selectbox(
    "选择用户ID",
    user_ids,
    key="user_id_selector"
)

# 如果用户ID发生变化，更新会话状态并重新加载历史
if "user_id" not in st.session_state or st.session_state["user_id"] != selected_user_id:
    st.session_state["user_id"] = selected_user_id
    st.session_state["message"] = []  # 清空当前对话
    st.rerun()

# 加载历史对话记录
if len(st.session_state["message"]) == 0:
    history = memory_manager.load_history(st.session_state["user_id"])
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
    memory_manager.add_message(st.session_state["user_id"], "user", prompt)

    response_messages = []
    with st.spinner("智能客服思考中..."):
        # 传递用户ID以加载历史上下文（使用双层记忆架构）
        res_stream = st.session_state["agent"].execute_stream(
            [{"role": "user", "content": prompt}], 
            user_id=st.session_state["user_id"]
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
        memory_manager.add_message(st.session_state["user_id"], "assistant", assistant_response)
        
        st.session_state["message"].append({"role": "assistant", "content": assistant_response})
        st.rerun()

# 添加清空历史按钮
if st.sidebar.button("清空对话历史"):
    memory_manager.clear_memory(st.session_state["user_id"])
    st.session_state["message"] = []
    st.rerun()

# 显示当前用户ID和历史记录数量
st.sidebar.markdown(f"**当前用户ID**: {st.session_state.get('user_id', '未设置')}")
st.sidebar.markdown(f"**历史记录数**: {len(st.session_state.get('message', []))}")

# 显示双层记忆状态
memory = memory_manager.get_memory_for_llm(st.session_state.get('user_id', ''))
if memory["has_memory"]:
    st.sidebar.markdown("---")
    st.sidebar.markdown("**双层记忆状态**")
    if memory["long_term_summary"]:
        st.sidebar.markdown("✅ 长期摘要已生成")
    if memory["short_term_memory"]:
        short_term_turns = len(memory["short_term_memory"]) // 2
        st.sidebar.markdown(f"✅ 短期记忆: {short_term_turns} 轮")
