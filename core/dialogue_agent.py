"""
三体对话状态机 — 晨间王者→军师→将军 / 晚间复盘→情绪→感恩→预览
使用 st.session_state 驱动的手动状态机（Streamlit 兼容方案）
"""
from core.llm import chat
from core.personas import (
    build_system_prompt, get_beast_greeting,
    get_morning_roles, get_evening_roles,
)
from db.sqlite_client import save_dialogue
from db.chroma_client import add_dialogue_memory
import uuid


def get_role_sequence(session_type: str) -> list[str]:
    """返回当前时段的角色顺序"""
    if session_type == "evening":
        return get_evening_roles()
    return get_morning_roles()


def get_max_rounds(session_type: str, role: str) -> int:
    """返回当前角色的最大对话轮数"""
    # 晨间：king=3, adviser=4, general=3
    # 晚间：review=3, emotion=3, gratitude=2, preview=2
    limits = {
        "king": 3, "adviser": 4, "general": 3,
        "review": 3, "emotion": 3, "gratitude": 2, "preview": 2,
    }
    return limits.get(role, 3)


def init_dialogue_state(beast: str, session_type: str, user_name: str) -> dict:
    """创建新的对话状态"""
    session_id = uuid.uuid4().hex[:12]
    roles = get_role_sequence(session_type)
    return {
        "session_id": session_id,
        "session_type": session_type,
        "beast": beast,
        "user_name": user_name,
        "phase_index": 0,       # 当前在第几个角色
        "phase_round": 0,       # 当前角色内第几轮
        "messages": [],         # [{"role":"user"/"assistant", "content":"..."}]
        "done": False,
    }


def _get_next_role(state: dict) -> str:
    """获取当前角色 key"""
    roles = get_role_sequence(state["session_type"])
    idx = state["phase_index"]
    if idx < len(roles):
        return roles[idx]
    return ""


def start_dialogue(state: dict) -> str:
    """开始对话——返回 AI 开场白，并写入数据库"""
    beast = state["beast"]
    session_type = state["session_type"]
    greeting = get_beast_greeting(beast, session_type)
    state["messages"].append({"role": "assistant", "content": greeting})
    return greeting


def process_user_message(state: dict, user_message: str,
                         user_id: int) -> str:
    """
    处理用户消息，返回 AI 回复。
    自动推进阶段、写入数据库和向量记忆。
    返回 "" 表示对话结束。
    """
    if state.get("done"):
        return ""

    session_type = state["session_type"]
    beast = state["beast"]
    role = _get_next_role(state)
    if not role:
        state["done"] = True
        return ""

    # 记录用户消息
    state["messages"].append({"role": "user", "content": user_message})
    # 保存到 SQLite
    save_dialogue(
        user_id=user_id,
        session_id=state["session_id"],
        session_type=session_type,
        persona=beast,
        role=role,
        content=user_message,
        crisis_flagged=0,
    )

    # 判断是否需要推进到下一个角色
    max_rounds = get_max_rounds(session_type, role)
    state["phase_round"] += 1

    if state["phase_round"] >= max_rounds:
        # 推进到下一个角色
        state["phase_index"] += 1
        state["phase_round"] = 0
        role = _get_next_role(state)
        if not role:
            state["done"] = True
            closing = _get_closing(beast, session_type)
            state["messages"].append({"role": "assistant", "content": closing})
            return closing

    # 构建消息历史给 LLM
    system_prompt = build_system_prompt(
        beast_key=beast,
        role_key=role,
        session_type=session_type,
        user_name=state.get("user_name", ""),
    )
    llm_messages = [{"role": "system", "content": system_prompt}]
    # 只取最近 10 条对话历史，控制 token 消耗
    recent = state["messages"][-10:]
    for m in recent:
        llm_messages.append({"role": m["role"], "content": m["content"]})

    # 调用 LLM
    ai_response = chat(llm_messages, temperature=0.7, max_tokens=256)
    state["messages"].append({"role": "assistant", "content": ai_response})

    # 保存 AI 回复到 SQLite
    save_dialogue(
        user_id=user_id,
        session_id=state["session_id"],
        session_type=session_type,
        persona=beast,
        role=role,
        content=ai_response,
        crisis_flagged=0,
    )

    # TODO: ChromaDB 写入暂时禁用，等 ONNX 模型下载完成后再启用
    # 写入 ChromaDB 语义记忆
    # try:
    #     add_dialogue_memory(
    #         user_id=user_id,
    #         content=f"{role}: {ai_response}",
    #         role=role,
    #         beast=beast,
    #         session_type=session_type,
    #         phase=role,
    #     )
    # except Exception:
    #     pass

    return ai_response


def _get_closing(beast: str, session_type: str) -> str:
    """生成对话结束语"""
    if session_type == "morning":
        closings = {
            "crane": "今日之行止已明。去吧，心有所向，步履从容。我们晚间再见。",
            "sloth": "好啦，今天的准备都做好了～慢慢来，你比自己想象的更有力量。晚上再聊哦。",
            "dolphin": "漂亮！今天的作战计划已就绪。去执行吧，晚上回来复盘！",
            "owl": "方向已清，心已安定。带着这份觉知走进今天吧。晚安前，我们再会。",
        }
    else:
        closings = {
            "crane": "一日终了，来路可追。愿你在梦中继续生长。晚安。",
            "sloth": "今天辛苦啦～不管过得怎样，你都值得被温柔对待。好好休息，明天见。",
            "dolphin": "复盘完毕！今天不管是胜仗还是教训，都是经验值。睡个好觉，明天继续冲锋！",
            "owl": "夜安。今天的一切，都已沉淀为明天的养分。晚安。",
        }
    return closings.get(beast, closings["crane"])


def is_done(state: dict) -> bool:
    return state.get("done", False)


def get_current_role_label(state: dict) -> str:
    """获取当前角色中文名称，用于 UI 展示"""
    from core.personas import ROLE_CORES, EVENING_ROLES
    role = _get_next_role(state)
    if not role:
        return "完成"
    if state["session_type"] == "evening":
        return EVENING_ROLES.get(role, {}).get("name", role)
    return ROLE_CORES.get(role, {}).get("name", role)


def get_progress(state: dict) -> tuple[int, int]:
    """返回 (当前步骤, 总步骤)，用于进度条"""
    roles = get_role_sequence(state["session_type"])
    total = len(roles)
    current = min(state["phase_index"], total - 1)
    return (current + 1, total)
