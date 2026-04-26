import streamlit as st
from db.sqlite_client import init_db, get_or_create_user

# set_page_config 必须放在所有 st.xxx 调用之前
st.set_page_config(page_title="心屿", page_icon="🏝️")
init_db()  # 首次运行自动建表

# ── 头部 ──
st.title("🏝️ 心屿")
st.markdown("### 你的 AI 心理健康伴侣")

st.markdown("""
基于**五三学说**的生命管理助手——帮你看清五元状态、练习三体对话、获得行动指引。

---
""")

# ── 用户登录 ──
# 初始化 user_name，防止首次访问时 KeyError
if "user_name" not in st.session_state:
    st.session_state.user_name = ""

# text_input 返回值是临时变量，value 绑定到 session_state 持久化
name = st.text_input("👤 你叫什么名字？",
                     value=st.session_state.user_name,
                     placeholder="输入名字，开始你的心屿之旅")

# 用户输入了新名字 → 存入数据库 → 刷新页面显示欢迎语
if name and name != st.session_state.user_name:
    st.session_state.user_name = name
    st.session_state.user_id = get_or_create_user(name)
    # 切换用户时清除旧用户的页面缓存
    st.session_state.pop("last_scores", None)
    st.session_state.pop("last_answers", None)
    st.rerun()

# 只有已知用户才显示欢迎语（首次访问 user_name 为空，不显示）
if st.session_state.user_name:
    st.success(f"你好 **{st.session_state.user_name}**，欢迎回到心屿。")

st.markdown("---")

# ── 四大模块导航 ──
st.subheader("📍 今日可以去")

col1, col2 = st.columns(2)
with col1:
    st.page_link("pages/01_五元评估.py", label="📊 五元评估", help="15题问卷 + 雷达图 + 趋势")
    st.page_link("pages/02_三体对话.py", label="💬 三体对话", help="晨间王者-军师-将军 / 晚间复盘")
with col2:
    st.page_link("pages/03_行动推荐.py", label="🎯 行动推荐", help="基于最弱维度的微行动")
    st.page_link("pages/04_历史记录.py", label="📋 历史记录", help="查看对话与评估历史")

st.markdown("---")
st.caption("心屿 v0.1 · 3天冲刺小样 · 敬请期待完整版")
