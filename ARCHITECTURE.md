# 心屿 架构图（DAY 1）

## 文件调用关系总览

```
┌─────────────────────────────────────────────────────────────────┐
│                       Streamlit 页面层                           │
│                                                                  │
│   app.py                         pages/01_五元评估.py            │
│   ┌──────────────────┐           ┌──────────────────────────┐   │
│   │ st.title("心屿")  │           │ st.radio(15道题)          │   │
│   │ 用户输入名字       │           │ st.button("提交评估")     │   │
│   │ 4个模块导航链接    │           │ st.plotly_chart(雷达图)   │   │
│   └──────┬───────────┘           │ st.plotly_chart(趋势图)   │   │
│          │                       └────────────┬─────────────┘   │
│          │ import:                            │ import:          │
│          │ db.sqlite_client                   │ data.questions   │
│          │                                    │ core.assessment  │
│          │                                    │ db.sqlite_client │
└──────────┼────────────────────────────────────┼─────────────────┘
           │                                    │
           ▼                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                       核心逻辑层 (core/)                          │
│                                                                  │
│   core/assessment.py              core/llm.py                    │
│   ┌──────────────────────────┐   ┌──────────────────────────┐   │
│   │ calculate_scores()       │   │ chat(messages)            │   │
│   │  → 15答案分组求均分       │   │  → DeepSeek API 调用      │   │
│   │                          │   │  (DAY 2 才被调用)         │   │
│   │ get_radar_chart()        │   └────────────┬─────────────┘   │
│   │  → Plotly 雷达图         │                │                 │
│   │                          │                │ import:         │
│   │ get_trend_chart()        │                │ config          │
│   │  → Plotly 折线趋势图     │                │                 │
│   └────────────┬─────────────┘                                 │
│                │                                                │
│                │ import:                                        │
│                │ config, data.questions                         │
└────────────────┼────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                       数据层 (data/ + db/)                       │
│                                                                  │
│   data/questions.py              db/sqlite_client.py             │
│   ┌──────────────────────────┐   ┌──────────────────────────┐   │
│   │ QUESTIONS = [            │   │ init_db()    建4张表      │   │
│   │   {id, dimension, text}  │   │ get_or_create_user()     │   │
│   │   ...共15条               │   │ save_assessment()        │   │
│   │ ]                        │   │ get_assessments()        │   │
│   │                          │   │ get_latest_assessment()  │   │
│   │ SCALE_LABELS = [...]     │   │ (dialogue/crisis CRUD    │   │
│   └──────────────────────────┘   │  已在DAY1写好,DAY2/3用)  │   │
│                                  └────────────┬─────────────┘   │
│                                               │                 │
│                                               │ import:         │
│                                               │ config          │
└───────────────────────────────────────────────┼─────────────────┘
                                                │
                                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                       配置层                                      │
│                                                                  │
│   config.py                                                      │
│   ┌──────────────────────────────────────────────────────────┐   │
│   │ load_dotenv()   ← 读取 .env                               │   │
│   │                                                          │   │
│   │ DEEPSEEK_API_KEY / BASE_URL / LLM_MODEL                  │   │
│   │ DB_PATH = "./xinyu.db"                                   │   │
│   │ DIMENSIONS = ["wood","fire","earth","metal","water"]     │   │
│   │ DIMENSION_LABELS / BEAST_LABELS / ROLE_LABELS ...       │   │
│   └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│   .env (用户填写)                                                 │
│   ┌──────────────────────────────────────────────────────────┐   │
│   │ DEEPSEEK_API_KEY=sk-xxx                                  │   │
│   │ DEEPSEEK_BASE_URL=https://api.deepseek.com/v1            │   │
│   └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## 一次完整的"五元评估"调用链（用户点击提交按钮后）

```
用户点 "提交评估"
        │
        ▼
01_五元评估.py ─────────────────────────────────────────────────┐
  │                                                              │
  ├─①─→ core.assessment.calculate_scores(answers)                │
  │         │                                                    │
  │         └── 读取 data.questions.QUESTIONS (维度映射)          │
  │              → 返回 {wood:3.3, fire:4.0, earth:2.7, ...}    │
  │                                                              │
  ├─②─→ db.sqlite_client.save_assessment(user_id, scores)        │
  │         │                                                    │
  │         └── 写入 SQLite assessments 表                        │
  │              → 返回 assessment_id                            │
  │                                                              │
  ├─③─→ core.assessment.get_radar_chart(scores)                  │
  │         │                                                    │
  │         └── 用 Plotly 画五维雷达图 → st.plotly_chart() 渲染   │
  │                                                              │
  └─④─→ db.sqlite_client.get_assessments(user_id)                │
            │                                                    │
            └── 如果记录>=2条                                     │
                 → core.assessment.get_trend_chart(records)      │
                 → st.plotly_chart() 渲染趋势折线图              │
```

## 分层职责

| 层级 | 目录 | 职责 | 依赖方向 |
|------|------|------|----------|
| **页面层** | `app.py` / `pages/` | UI 渲染、用户交互 | → 调用核心层 + 数据层 |
| **核心层** | `core/` | 业务逻辑（计分、画图、LLM 调用） | → 只依赖配置层 + 数据定义 |
| **数据层** | `data/` / `db/` | 数据存取（SQLite、题目库） | → 只依赖配置层 |
| **配置层** | `config.py` / `.env` | 全局常量、环境变量 | → 不依赖任何项目内模块 |

## 各文件具体依赖

### app.py
```
import: db.sqlite_client (init_db, get_or_create_user)
作用: 主页入口，用户登录 + 4模块导航
```

### pages/01_五元评估.py
```
import: data.questions (QUESTIONS, SCALE_LABELS)
import: core.assessment (calculate_scores, get_radar_chart, get_trend_chart)
import: db.sqlite_client (init_db, get_or_create_user, save_assessment, get_assessments)
作用: 15题问卷 → 计分 → 雷达图 → 趋势图 → 数据入库
```

### core/assessment.py
```
import: config (DIMENSION_LABELS, DIMENSIONS)
import: data.questions (QUESTIONS)
import: plotly (go, make_subplots)
作用: 提供 calculate_scores / get_radar_chart / get_trend_chart 三个函数
```

### core/llm.py
```
import: config (DEEPSEEK_API_KEY, BASE_URL, LLM_MODEL)
import: openai (OpenAI 客户端)
作用: 封装 DeepSeek API 调用 → chat() 函数
状态: DAY 1 未被调用，DAY 2 对话模块启用
```

### db/sqlite_client.py
```
import: config (DB_PATH)
import: sqlite3, json
作用: 建表 + users/assessments/dialogues/crisis_events 全套 CRUD
```

### data/questions.py
```
import: 无
作用: 纯数据文件，15道题目 + 5级量表标签
```

### config.py
```
import: os, dotenv
作用: 读取 .env，定义全局常量
```
