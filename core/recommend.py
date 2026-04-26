"""
行动推荐 — 基于五元评估最低维度推荐对应的微行动
纯规则匹配，不依赖 LLM
"""
from config import DIMENSIONS, DIMENSION_LABELS
from db.sqlite_client import get_latest_assessment

# ── 每维度的微行动建议 ──
ACTION_POOL = {
    "wood": {
        "label": "木 · 成长",
        "summary": "你的成长方向感可以更清晰一些",
        "actions": [
            "花10分钟写下：如果没有任何限制，我理想中三年后的自己是什么样子？",
            "今天读一篇与你发展方向相关的文章（10-15分钟即可）",
            "找一位你尊敬的人聊聊，听听他们对成长的看法",
            "画一条时间线，回顾过去一年你已经在成长的三个方面",
            "学一个新技能的基础——哪怕只是看一个15分钟的教程",
        ],
    },
    "fire": {
        "label": "火 · 热情",
        "summary": "你的热情和社交能量可以再点燃一下",
        "actions": [
            "今天主动给一个朋友发条消息，问候近况",
            "做一件纯粹因为'想做'而不是'该做'的小事",
            "戴上耳机听一首能带动你情绪的音乐，专注感受",
            "列出三件这周让你感到开心或温暖的小事",
            "给自己小小的仪式感——一杯喜欢的饮料、一段专属的放松时间",
        ],
    },
    "earth": {
        "label": "土 · 安稳",
        "summary": "你的内心根基可以更稳固一些",
        "actions": [
            "整理房间的一个角落（书桌、床头柜、一个抽屉）",
            "写下今天已经确定的三件事——不管多小，它们是你今天的锚点",
            "做一个2分钟的深呼吸练习：吸气4秒，吐气6秒",
            "减少一个今天的任务——对自己说'不需要每件事都今天做完'",
            "回忆一个让你感到安全和被接纳的场景，在纸上简单描述",
        ],
    },
    "metal": {
        "label": "金 · 决断",
        "summary": "你的秩序感和决断力可以加强",
        "actions": [
            "选一件你拖延了的小事，今天就把它处理掉（不管多小）",
            "对今天的一个请求练习说'不'——或者至少说'让我想想再回复你'",
            "花5分钟列出明天的三件优先事项，按重要程度排好",
            "清理手机里的无用通知和应用——减少信息噪音",
            "给今天设定一个'不被打扰的30分钟'——关掉通知，专注做一件事",
        ],
    },
    "water": {
        "label": "水 · 内省",
        "summary": "你的内心可以更平静一些",
        "actions": [
            "找一个安静的地方坐下，什么也不做，就感受呼吸——5分钟即可",
            "写'情绪日记'：今天最主要的情绪是什么？它在身体的哪个部位？",
            "今天洗澡或走路时，放慢节奏，专注感受水温、风声、脚下的路",
            "睡前问自己：今天有什么事让我感到平静？记录下来",
            "允许自己今天不做任何决定——把需要决定的事推到明天",
        ],
    },
}


def find_weakest_dimension(scores: dict) -> tuple[str, float]:
    """找到最低分维度，返回 (dim_key, score)"""
    if not scores:
        return ("earth", 3.0)  # 默认兜底
    weakest = min(scores.items(), key=lambda x: x[1])
    return weakest


def get_recommendations(scores: dict, n: int = 3) -> dict:
    """
    根据评估分数推荐行动。
    返回: {"dimension": "wood", "label": "...", "summary": "...",
            "actions": [...], "score": 3.0}
    """
    dim, score = find_weakest_dimension(scores)
    pool = ACTION_POOL.get(dim, ACTION_POOL["earth"])
    actions = pool["actions"][:n]
    return {
        "dimension": dim,
        "label": pool["label"],
        "summary": pool["summary"],
        "actions": actions,
        "score": score,
    }


def get_recommendations_for_user(user_id: int, n: int = 3) -> dict | None:
    """
    从数据库获取用户最新评估，返回行动推荐。
    如果没有评估记录，返回 None。
    """
    latest = get_latest_assessment(user_id)
    if not latest:
        return None
    scores = {
        "wood": latest["wood_score"],
        "fire": latest["fire_score"],
        "earth": latest["earth_score"],
        "metal": latest["metal_score"],
        "water": latest["water_score"],
    }
    return get_recommendations(scores, n=n)
