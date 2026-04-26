from openai import OpenAI
from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, LLM_MODEL

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_BASE_URL,
)


def chat(messages: list[dict], temperature: float = 0.7, max_tokens: int = 1024) -> str:
    """调用 DeepSeek API，返回回复文本。失败时返回降级文案。"""
    try:
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=15,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"（心屿暂时无法回应，请稍后再试...）\n错误：{str(e)}"
