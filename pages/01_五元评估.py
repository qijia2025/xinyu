import streamlit as st
from data.questions import QUESTIONS, SCALE_LABELS
from core.assessment import calculate_scores, get_radar_chart, get_trend_chart
from db.sqlite_client import init_db, get_or_create_user, save_assessment, get_assessments, get_latest_assessment

st.set_page_config(page_title="五元评估", page_icon="📊")
st.title("📊 五元状态评估")

init_db()

# ── 用户名 ──
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "user_id" not in st.session_state:
    st.session_state.user_id = None

# 顶部：输入名字
name_col, _ = st.columns([1, 2])
with name_col:
    user_name = st.text_input("你的名字", value=st.session_state.user_name,
                              placeholder="输入名字后回车")
    if user_name and user_name != st.session_state.user_name:
        st.session_state.user_name = user_name
        st.session_state.user_id = get_or_create_user(user_name)
        # 切换用户时清除旧用户的评估结果
        st.session_state.pop("last_scores", None)
        st.session_state.pop("last_answers", None)

if not st.session_state.user_id:
    st.info("👆 请先输入你的名字，然后开始评估")
    st.stop()

# 从数据库恢复该用户最近一次评估（用于重启后或返回时显示雷达图）
if "last_scores" not in st.session_state:
    latest = get_latest_assessment(st.session_state.user_id)
    if latest:
        st.session_state.last_scores = {
            "wood": latest["wood_score"],
            "fire": latest["fire_score"],
            "earth": latest["earth_score"],
            "metal": latest["metal_score"],
            "water": latest["water_score"],
        }

st.markdown("---")

# ── 问卷部份 ──
st.subheader("请逐题作答（1=完全不符合 ～ 5=完全符合）")

answers = []
for q in QUESTIONS:
    ans = st.radio(
        f"{q['id']}. {q['text']}",
        options=[1, 2, 3, 4, 5],
        format_func=lambda x: f"{x} · {SCALE_LABELS[x-1]}",
        key=f"q_{q['id']}",
        horizontal=True,
        index=None,  # 无默认选择，防止误填
    )
    answers.append(ans)

# 提交按钮
if st.button("提交评估", type="primary", use_container_width=True):
    if None in answers:
        st.warning("还有题目没答完哦")
    else:
        scores = calculate_scores(answers)
        aid = save_assessment(st.session_state.user_id, scores, answers)

        # 保存到 state 以便图表在下一次渲染时显示
        st.session_state.last_scores = scores
        st.session_state.last_answers = answers
        st.rerun()

# ── 结果展示 ──
if "last_scores" in st.session_state:
    scores = st.session_state.last_scores

    st.markdown("---")
    st.subheader("你的五行雷达图")

    fig_radar = get_radar_chart(scores)
    st.plotly_chart(fig_radar, use_container_width=True)

    # 五维数字
    cols = st.columns(5)
    dim_map = {"wood": "木", "fire": "火", "earth": "土", "metal": "金", "water": "水"}
    for i, dim in enumerate(["wood", "fire", "earth", "metal", "water"]):
        cols[i].metric(dim_map[dim], f"{scores[dim]:.1f}")

    # ── 趋势图 ──
    records = get_assessments(st.session_state.user_id)
    if len(records) >= 2:
        st.markdown("---")
        st.subheader("历史趋势")
        fig_trend = get_trend_chart(records)
        st.plotly_chart(fig_trend, use_container_width=True)
