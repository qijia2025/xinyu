import os
from dotenv import load_dotenv

load_dotenv()

# DeepSeek API
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")

# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 数据库路径
DB_PATH = os.path.join(BASE_DIR, "xinyu.db")
CHROMA_PATH = os.path.join(BASE_DIR, "chroma_data")

# 五元维度
DIMENSIONS = ["wood", "fire", "earth", "metal", "water"]
DIMENSION_LABELS = {
    "wood": "木 · 成长",
    "fire": "火 · 热情",
    "earth": "土 · 安稳",
    "metal": "金 · 决断",
    "water": "水 · 内省",
}

# 三体角色
THREE_BODY_ROLES = ["king", "adviser", "general"]
ROLE_LABELS = {
    "king": "王者",
    "adviser": "军师",
    "general": "将军",
}

# 4种神兽
BEASTS = ["crane", "sloth", "dolphin", "owl"]
BEAST_LABELS = {
    "crane": "丹顶鹤 · 智者",
    "sloth": "树懒 · 温暖",
    "dolphin": "海豚 · 果敢",
    "owl": "白猫头鹰 · 沉静",
}
