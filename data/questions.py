"""
五元评估问卷 — 15题 (木火土金水 各3题)
每题 1-5 分 Likert 量表：1=完全不符合  5=完全符合
"""

QUESTIONS = [
    # ── 木 (Wood): 成长、创造、方向 ──
    {"id": 1, "dimension": "wood",
     "text": "我清楚自己正在朝什么方向成长"},
    {"id": 2, "dimension": "wood",
     "text": "最近我有新的想法或创意在萌芽"},
    {"id": 3, "dimension": "wood",
     "text": "我对未来一段时间的个人发展有信心"},

    # ── 火 (Fire): 热情、社交、情绪 ──
    {"id": 4, "dimension": "fire",
     "text": "我容易对身边的人或事产生热情"},
    {"id": 5, "dimension": "fire",
     "text": "我愿意主动和朋友或家人交流分享"},
    {"id": 6, "dimension": "fire",
     "text": "我能够自然地表达自己的情绪"},

    # ── 土 (Earth): 安稳、接纳、归属 ──
    {"id": 7, "dimension": "earth",
     "text": "我感到生活有一个稳定的根基"},
    {"id": 8, "dimension": "earth",
     "text": "我能够接纳自己现在的样子"},
    {"id": 9, "dimension": "earth",
     "text": "在大多数时候，我感到安全和踏实"},

    # ── 金 (Metal): 秩序、边界、决断 ──
    {"id": 10, "dimension": "metal",
     "text": "我的生活有清晰的规律和节奏"},
    {"id": 11, "dimension": "metal",
     "text": "遇到事情时，我能够果断做出决定"},
    {"id": 12, "dimension": "metal",
     "text": "我善于对不合理的要求说'不'"},

    # ── 水 (Water): 内省、适应、平静 ──
    {"id": 13, "dimension": "water",
     "text": "我经常给自己留出安静反思的时间"},
    {"id": 14, "dimension": "water",
     "text": "面对变化，我能够灵活调整自己"},
    {"id": 15, "dimension": "water",
     "text": "在压力下，我仍能保持内心的平静"},
]

SCALE_LABELS = ["完全不符合", "不太符合", "一般", "比较符合", "完全符合"]
