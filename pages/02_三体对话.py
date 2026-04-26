"""
三体对话页面 — 晨间王者-军师-将军 / 晚间复盘
"""
import streamlit as st
from config import BEASTS, BEAST_LABELS
from core.dialogue_agent import (
    init_dialogue_state, start_dialogue, process_user_message,
    is_done, get_current_role_label, get_progress,
)
from core.personas import get_beast_greeting

st.set_page_config(page_title="三体对话", page_icon="💬")
st.title("💬 三体对话")

# ── 用户验证 ──
if not st.session_state.get("user_id"):
    st.warning("👈 请先在主页输入你的名字")
    st.page_link("app.py", label="→ 回到主页")
    st.stop()

user_id = st.session_state.user_id
user_name = st.session_state.get("user_name", "")

# ── 对话状态初始化 ──
if "dialogue_state" not in st.session_state:
    st.session_state.dialogue_state = None
if "dialogue_started" not in st.session_state:
    st.session_state.dialogue_started = False

# ── 侧边栏：会话设置 ──
with st.sidebar:
    st.subheader("⚙️ 对话设置")

    beast = st.selectbox(
        "选择你的神兽伙伴",
        options=BEASTS,
        format_func=lambda x: BEAST_LABELS[x],
        key="selected_beast",
    )

    session_type = st.radio(
        "对话模式",
        options=["morning", "evening"],
        format_func=lambda x: "🌅 晨间对话" if x == "morning" else "🌙 晚间复盘",
        key="session_type",
    )

    st.markdown("---")

    # 开始新对话
    if st.button("开始对话", type="primary", use_container_width=True):
        state = init_dialogue_state(beast, session_type, user_name)
        greeting = start_dialogue(state)
        st.session_state.dialogue_state = state
        st.session_state.dialogue_started = True
        st.rerun()

    # 重置按钮
    if st.session_state.dialogue_started:
        if st.button("🔄 重新开始", use_container_width=True):
            st.session_state.dialogue_state = None
            st.session_state.dialogue_started = False
            st.rerun()

    # 显示角色说明
    st.markdown("---")
    st.caption("**晨间对话**：王者定方向 → 军师析障碍 → 将军定行动")
    st.caption("**晚间复盘**：回顾今日 → 梳理情绪 → 发现感恩 → 预览明日")

# ── 主区域 ──
state = st.session_state.dialogue_state

if not state or not st.session_state.dialogue_started:
    # 未开始——显示预览
    st.info("👈 在左侧选择神兽和模式，点击「开始对话」")
    with st.expander("预览开场白", expanded=True):
        preview_greeting = get_beast_greeting(beast, session_type)
        st.markdown(f"> {preview_greeting}")
else:
    # ── 进度条 ──
    current, total = get_progress(state)
    role_label = get_current_role_label(state)
    session_label = "🌅 晨间" if state["session_type"] == "morning" else "🌙 晚间"

    prog_col1, prog_col2 = st.columns([3, 1])
    with prog_col1:
        st.progress((current - 0.5) / total,
                    text=f"{session_label} · 第 {current}/{total} 步：{role_label}")
    with prog_col2:
        if is_done(state):
            st.success("✅ 完成")

    # ── 对话历史（先渲染） ──
    for msg in state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # ── 完成状态 ──
    if is_done(state):
        st.success("🎉 本次对话已完成！")
        col_a, col_b = st.columns(2)
        with col_a:
            st.page_link("pages/03_行动推荐.py", label="→ 查看行动建议")
        with col_b:
            st.page_link("pages/01_五元评估.py", label="→ 做五元评估")

    # ── 用户输入（放最后，内联渲染，不依赖 st.rerun） ──
    if not is_done(state):
        if prompt := st.chat_input("在这里输入..."):
            # 直接在下面内联渲染用户消息
            with st.chat_message("user"):
                st.markdown(prompt)
            # 处理消息（对话引擎负责修改 state）
            ai_reply = process_user_message(state, prompt, user_id)
            # 直接在下面内联渲染 AI 回复
            if ai_reply:
                with st.chat_message("assistant"):
                    st.markdown(ai_reply)
            # 只有对话结束时才 rerun 刷新状态
            if is_done(state):
                st.rerun()
