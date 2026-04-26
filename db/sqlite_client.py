import sqlite3
import os
from config import DB_PATH


def get_conn():
    """获取数据库连接，自动启用外键"""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """建表，首次运行时调用"""
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            wood_score REAL NOT NULL,
            fire_score REAL NOT NULL,
            earth_score REAL NOT NULL,
            metal_score REAL NOT NULL,
            water_score REAL NOT NULL,
            answers_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS dialogues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            session_id TEXT NOT NULL,
            session_type TEXT NOT NULL,
            persona TEXT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            crisis_flagged INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS crisis_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            dialogue_id INTEGER,
            risk_level TEXT NOT NULL,
            keywords_matched TEXT,
            snippet TEXT,
            action_taken TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (dialogue_id) REFERENCES dialogues(id)
        );
    """)
    conn.commit()
    conn.close()


# ─── 用户操作 ───

def get_or_create_user(name: str) -> int:
    """根据名字获取用户ID，不存在则创建"""
    conn = get_conn()
    row = conn.execute("SELECT id FROM users WHERE name = ?", (name,)).fetchone()
    if row:
        conn.close()
        return row["id"]
    cur = conn.execute("INSERT INTO users (name) VALUES (?)", (name,))
    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    return user_id


# ─── 评估操作 ───

def save_assessment(user_id: int, scores: dict, answers: list) -> int:
    """保存一次评估，返回评估ID"""
    conn = get_conn()
    import json
    cur = conn.execute("""
        INSERT INTO assessments (user_id, wood_score, fire_score, earth_score, metal_score, water_score, answers_json)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        scores["wood"], scores["fire"], scores["earth"], scores["metal"], scores["water"],
        json.dumps(answers, ensure_ascii=False)
    ))
    conn.commit()
    aid = cur.lastrowid
    conn.close()
    return aid


def get_assessments(user_id: int, limit: int = 30):
    """获取用户的历次评估记录"""
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM assessments WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_latest_assessment(user_id: int):
    """获取最近一次评估"""
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM assessments WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
        (user_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# ─── 对话操作 ───

def save_dialogue(user_id: int, session_id: str, session_type: str,
                  persona: str, role: str, content: str, crisis_flagged: int = 0) -> int:
    """保存一条对话记录"""
    conn = get_conn()
    cur = conn.execute("""
        INSERT INTO dialogues (user_id, session_id, session_type, persona, role, content, crisis_flagged)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, session_id, session_type, persona, role, content, crisis_flagged))
    conn.commit()
    did = cur.lastrowid
    conn.close()
    return did


def get_dialogues(user_id: int, limit: int = 50):
    """获取用户对话历史"""
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM dialogues WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── 危机事件 ───

def save_crisis_event(user_id: int, dialogue_id: int, risk_level: str,
                      keywords_matched: str, snippet: str, action_taken: str) -> int:
    """记录一次危机事件"""
    conn = get_conn()
    cur = conn.execute("""
        INSERT INTO crisis_events (user_id, dialogue_id, risk_level, keywords_matched, snippet, action_taken)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, dialogue_id, risk_level, keywords_matched, snippet, action_taken))
    conn.commit()
    eid = cur.lastrowid
    conn.close()
    return eid


def get_crisis_events(user_id: int, limit: int = 20):
    """获取用户危机事件历史"""
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM crisis_events WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
