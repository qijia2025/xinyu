# 心屿 (Xinyu) — AI 心理健康助手智能体

## 项目概述

基于"五三学说"的AI生命管理伴侣。陪伴用户进行五元评估（身/心/色/实/虚）、三体对话（王者-军师-将军）、日常行动推荐，并在危机时刻提供安全网。

**甲方需求文档：** `../AAA心屿智能体.docx`
**开发模式：** 3天连续冲刺（每天8-10小时）
**最终产出：** 可用的Streamlit Web MVP小样

## MVP范围（3天完整闭环）

1. **模块1 — 五元状态评估：** 15题初筛问卷 + 雷达图 + 趋势分析
2. **模块2 — 三体对话训练：** 早间王者→军师→将军对话 + 晚间复盘，st.session_state手动状态机驱动
3. **模块5 — 危机干预：** 规则引擎检测自杀/自伤关键词 → 分级响应 + 热线号码
4. **模块3 — 最小行动推荐：** 基于最低维度推送可执行的微行动

## 技术栈

| 层 | 选型 | 原因 |
|----|------|------|
| LLM | **DeepSeek API** (deepseek-v4-flash) | OpenAI兼容，中文强，非思考模式 |
| UI | Streamlit 1.55 | 零前端，多页面 |
| Agent框架 | st.session_state手动状态机 | 三体对话（LangGraph在Streamlit中集成遇阻，已降级） |
| 结构化存储 | SQLite | Python内置，零配置 |
| 向量存储 | ChromaDB | 语义记忆检索 |
| 图表 | Plotly | 雷达图+趋势线 |

## 项目结构

```
xinyu/
├── .env                     # DEEPSEEK_API_KEY
├── config.py                # 全局配置
├── app.py                   # 主页入口
├── core/
│   ├── llm.py               # DeepSeek API封装
│   ├── assessment.py        # 评估计分+雷达图+趋势图
│   ├── dialogue_agent.py    # 三体对话状态机
│   ├── personas.py          # 4动物角色+三体角色提示词
│   ├── crisis.py            # 危机关键词检测+分级响应
│   ├── recommend.py         # 行动推荐
│   └── guardrails.py        # 安全护栏
├── db/
│   ├── sqlite_client.py     # SQLite建表+CRUD
│   └── chroma_client.py     # ChromaDB语义记忆
├── data/
│   ├── questions.py         # 15道五元评估题
│   └── crisis_keywords.py   # 三级危机关键词
└── pages/
    ├── 01_五元评估.py       # 问卷+雷达图+趋势
    ├── 02_三体对话.py       # 对话页面
    ├── 03_行动推荐.py       # 行动建议
    └── 04_历史记录.py       # 历史查看
```

## 关键架构决策

1. **DeepSeek API + st.session_state状态机** — 底层调用openai兼容客户端，对话状态用 st.session_state 字典 + if/elif 手动管理（LangGraph 在 Streamlit 中 checkpointer/interrupt 集成复杂，已降级）
2. **SQLite + ChromaDB双数据库** — 结构化数据用SQL，语义记忆用向量DB
3. **危机检测用规则引擎，不用LLM** — 确定性、零延迟、不会幻觉；LLM只用于共情回复
4. **4种动物人格（丹顶鹤/树懒/海豚/白猫头鹰）** — 同一套提示词模板切换
5. **所有提示词、UI、关键词库均为中文**
6. **Streamlit chat 模式** — 使用内联渲染（if 块内 st.chat_message），不依赖 st.rerun 刷新消息

## 三天计划

### DAY 1 ✅ 完成：地基 + 五元评估
- [x] .env / config.py / 目录结构
- [x] SQLite数据库层（4张表：users, assessments, dialogues, crisis_events）
- [x] DeepSeek API封装（15s超时 + 降级文案）
- [x] 15题问卷（木火土金水各3题）+ Plotly雷达图 + 趋势折线图
- [x] Streamlit评估页面（pages/01_五元评估.py）+ 主页导航（app.py）

### DAY 2 ✅ 完成：三体对话 + 记忆 + 行动建议
- [x] 4神兽角色 + 晨间三体/晚间复盘 系统提示词（core/personas.py）
- [x] ChromaDB语义记忆（db/chroma_client.py，2个集合：dialogue_memory / assessment_summary）
- [x] st.session_state手动状态机：king→adviser→general（晨间）/ review→emotion→gratitude→preview（晚间）
- [x] 对话页面（pages/02_三体对话.py）— 内联渲染模式，不依赖 st.rerun 刷新消息
- [x] 行动推荐引擎（core/recommend.py）— 基于最低维度规则匹配
- [x] 行动推荐页面（pages/03_行动推荐.py）— 展示建议 + 勾选完成

**已知问题：** ChromaDB ONNX嵌入模型（all-MiniLM-L6-v2, 79MB）尚未下载完，写入暂时注释。等模型下载后取消注释 `core/dialogue_agent.py` 中 ChromaDB 写入代码即可。

**Streamlit chat 关键经验：** `st.chat_input` 触发自动重跑后，在 if 块内再调 `st.rerun()` 会造成二次重跑导致消息不显示。正确做法是在 if 块内用 `st.chat_message()` 内联渲染，不调 `st.rerun()`。只有对话完成时才调 `st.rerun()` 刷新界面状态。

### DAY 3（待做）：危机干预 + 护栏 + 历史 + 打磨
- [ ] 三级危机关键词库 + 检测引擎（data/crisis_keywords.py, core/crisis.py）
- [ ] 安全护栏（core/guardrails.py）— 输入/输出安全检查
- [ ] 历史记录页面（pages/04_历史记录.py）— 对话/评估/危机历史
- [ ] 危机检测 + 护栏集成到对话流程
- [ ] ChromaDB 模型下载 + 写入恢复
- [ ] 全流程联调测试

## 4种神兽角色

| 神兽 | 风格 | 基调 |
|------|------|------|
| 丹顶鹤 | 智者型 | 引经据典、善于比喻 |
| 树懒 | 温暖型 | 共情优先、慢而稳 |
| 海豚 | 果敢型 | 直接了当、聚焦行动 |
| 白猫头鹰 | 沉静型 | 内省深邃、擅长留白 |

## 对话风格规则

- 用户有Python脚本基础，边做边学agent开发
- 写代码时简要解释每段在做什么
- 遇到错误一起分析调试
- 3天冲刺节奏快，追求"能跑"而非"完美"
