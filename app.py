import streamlit as st

st.set_page_config(page_title="心屿", page_icon="🏝️")

st.title("心屿")
st.write("Hello 心屿! 环境就绪。")

name = st.text_input("你叫什么名字？")
if name:
    st.success(f"你好 {name}，欢迎来到心屿。")
