"""
ChromaDB 语义记忆 — 对话记忆存储 + 相似历史检索
两个集合：dialogue_memory（对话片段）/ assessment_summary（评估摘要）
"""
import chromadb
from chromadb.config import Settings
from config import CHROMA_PATH
import uuid
import json

_client = None


def get_client():
    """获取 ChromaDB 持久化客户端（单例）"""
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(
            path=CHROMA_PATH,
            settings=Settings(anonymized_telemetry=False),
        )
    return _client


def get_dialogue_collection():
    """对话记忆集合"""
    client = get_client()
    return client.get_or_create_collection(
        name="dialogue_memory",
        metadata={"description": "三体对话历史片段，用于语义检索相似对话"},
    )


def get_assessment_collection():
    """评估摘要集合"""
    client = get_client()
    return client.get_or_create_collection(
        name="assessment_summary",
        metadata={"description": "五元评估摘要，用于趋势分析和个性化建议"},
    )


# ─── 对话记忆 ───

def add_dialogue_memory(user_id: int, content: str, role: str,
                        beast: str = "", session_type: str = "",
                        phase: str = "", crisis_flagged: bool = False):
    """将一段对话存入向量记忆"""
    col = get_dialogue_collection()
    doc_id = str(uuid.uuid4())
    col.add(
        documents=[content],
        metadatas=[{
            "user_id": user_id,
            "role": role,
            "beast": beast,
            "session_type": session_type,
            "phase": phase,
            "crisis_flagged": crisis_flagged,
        }],
        ids=[doc_id],
    )
    return doc_id


def search_similar_dialogues(user_id: int, query: str,
                              n_results: int = 3) -> list[dict]:
    """搜索与该用户相关的相似对话记忆"""
    col = get_dialogue_collection()
    try:
        results = col.query(
            query_texts=[query],
            n_results=n_results,
            where={"user_id": user_id},
        )
    except Exception:
        return []

    memories = []
    if results.get("documents") and results["documents"][0]:
        for i, doc in enumerate(results["documents"][0]):
            meta = results["metadatas"][0][i] if results.get("metadatas") else {}
            memories.append({
                "content": doc,
                "role": meta.get("role", ""),
                "beast": meta.get("beast", ""),
                "phase": meta.get("phase", ""),
                "distance": results["distances"][0][i] if results.get("distances") else None,
            })
    return memories


# ─── 评估摘要 ───

def add_assessment_summary(user_id: int, scores: dict):
    """将评估结果摘要存入向量记忆"""
    col = get_assessment_collection()
    # 构造描述性文本用于向量化
    dim_labels = {
        "wood": "木·成长", "fire": "火·热情",
        "earth": "土·安稳", "metal": "金·决断", "water": "水·内省",
    }
    parts = [f"{dim_labels.get(d, d)}:{s:.1f}" for d, s in scores.items()]
    summary_text = f"五元评估：{'，'.join(parts)}"

    doc_id = f"assessment_{user_id}_{uuid.uuid4().hex[:8]}"
    col.add(
        documents=[summary_text],
        metadatas=[{
            "user_id": user_id,
            "scores_json": json.dumps(scores, ensure_ascii=False),
        }],
        ids=[doc_id],
    )
    return doc_id


def search_similar_assessments(user_id: int, n_results: int = 3) -> list[dict]:
    """搜索该用户最近的评估摘要"""
    col = get_assessment_collection()
    try:
        results = col.query(
            query_texts=["最近的评估状态"],
            n_results=n_results,
            where={"user_id": user_id},
        )
    except Exception:
        return []

    summaries = []
    if results.get("documents") and results["documents"][0]:
        for i, doc in enumerate(results["documents"][0]):
            meta = results["metadatas"][0][i] if results.get("metadatas") else {}
            scores = json.loads(meta.get("scores_json", "{}"))
            summaries.append({
                "text": doc,
                "scores": scores,
            })
    return summaries
