import plotly.graph_objects as go
from plotly.subplots import make_subplots
from config import DIMENSION_LABELS, DIMENSIONS
from data.questions import QUESTIONS


def calculate_scores(answers: list[int]) -> dict:
    """将15个答案按五元维度分组，算每维均分(保留1位小数)"""
    scores = {dim: [] for dim in DIMENSIONS}
    for q, ans in zip(QUESTIONS, answers):
        scores[q["dimension"]].append(ans)
    return {dim: round(sum(vals) / len(vals), 1) for dim, vals in scores.items()}


def get_radar_chart(scores: dict) -> go.Figure:
    """画五行雷达图"""
    labels = [DIMENSION_LABELS[d] for d in DIMENSIONS]
    values = [scores[d] for d in DIMENSIONS]
    # 闭合雷达图
    labels_closed = labels + [labels[0]]
    values_closed = values + [values[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed,
        theta=labels_closed,
        fill="toself",
        fillcolor="rgba(99, 178, 171, 0.25)",
        line=dict(color="#63B2AB", width=2),
        name="当前评估",
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 5], tickvals=[1, 2, 3, 4, 5]),
        ),
        margin=dict(l=40, r=40, t=40, b=40),
        height=400,
    )
    return fig


def get_trend_chart(assessments: list[dict]) -> go.Figure:
    """画五维趋势折线图（时间从左到右）"""
    if len(assessments) < 2:
        fig = go.Figure()
        fig.add_annotation(
            text="至少需要两次评估才能看到趋势", showarrow=False,
            x=2.5, y=2.5, font=dict(size=14)
        )
        fig.update_layout(height=350)
        return fig

    # 时间轴正序
    records = list(reversed(assessments))
    dates = [r["created_at"][:10] for r in records]
    colors = {"wood": "#4CAF50", "fire": "#F44336", "earth": "#FF9800",
              "metal": "#9E9E9E", "water": "#2196F3"}

    fig = go.Figure()
    for dim in DIMENSIONS:
        vals = [r[f"{dim}_score"] for r in records]
        fig.add_trace(go.Scatter(
            x=dates, y=vals, mode="lines+markers",
            name=DIMENSION_LABELS[dim],
            line=dict(color=colors[dim], width=2),
        ))
    fig.update_layout(
        yaxis=dict(range=[0, 5], title="分数"),
        xaxis=dict(title="日期"),
        margin=dict(l=20, r=20, t=20, b=20),
        height=350,
        legend=dict(orientation="h", y=1.12),
    )
    return fig
