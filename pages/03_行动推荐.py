"""
行动推荐页面 — 基于五元评估最低维度推荐微行动
"""
import streamlit as st
from core.recommend import get_recommendations_for_user, ACTION_POOL
from config import DIMENSIONS, DIMENSION_LABELS

st.set_page_config(page_title="行动推荐", page_icon="🎯")
st.title("🎯 行动推荐")

# ── 用户验证 ──
if not st.session_state.get("user_id"):
    st.warning("👈 请先在主页输入你的名字")
    st.page_link("app.py", label="→ 回到主页")
    st.stop()

user_id = st.session_state.user_id
user_name = st.session_state.get("user_name", "")

st.markdown(f"**{user_name}**，这是基于你最近一次评估的行动建议。")

# ── 获取推荐 ──
rec = get_recommendations_for_user(user_id)

if not rec:
    st.warning("还没有评估记录，请先完成五元评估")
    st.page_link("pages/01_五元评估.py", label="→ 去做评估")
    st.stop()

# ── 主推荐 ──
st.markdown("---")
st.subheader(f"🔑 你最需要关注的维度：{rec['label']}")

score = rec["score"]
score_color = "red" if score < 3 else "orange"
st.markdown(f"当前得分：**:{score_color}[{score} / 5.0]**")
st.info(rec["summary"])

st.markdown("### 今日可以尝试的微行动")

# 初始化勾选状态
if "action_done" not in st.session_state:
    st.session_state.action_done = {}

for i, action in enumerate(rec["actions"]):
    key = f"action_{rec['dimension']}_{i}"
    checked = st.checkbox(action, key=key)
    if checked:
        st.session_state.action_done[key] = True

# 显示完成情况
done_count = sum(1 for k in st.session_state.action_done
                 if k.startswith(f"action_{rec['dimension']}_")
                 and st.session_state.action_done[k])
if done_count > 0:
    st.success(f"已完成 {done_count}/{len(rec['actions'])} 项行动")

# ── 其他维度概况 ──
with st.expander("📊 查看所有维度分数"):
    from db.sqlite_client import get_latest_assessment
    latest = get_latest_assessment(user_id)
    if latest:
        cols = st.columns(5)
        dim_map = {"wood": "木", "fire": "火", "earth": "土", "metal": "金", "water": "水"}
        for i, dim in enumerate(DIMENSIONS):
            val = latest.get(f"{dim}_score", 0)
            delta = None
            cols[i].metric(dim_map[dim], f"{val:.1f}", delta=delta)

# ── 行动库浏览 ──
with st.expander("📚 查看所有维度的行动建议"):
    for dim in DIMENSIONS:
        pool = ACTION_POOL.get(dim)
        if pool:
            st.markdown(f"**{pool['label']}**")
            for action in pool["actions"]:
                st.markdown(f"- {action}")
            st.markdown("")

st.markdown("---")
st.caption("每天完成1-2个微行动，比一次性做完所有更有价值。")
