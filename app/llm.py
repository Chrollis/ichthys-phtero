import os, time, json, httpx
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("DEEPSEEK_API_KEY")
URL = "https://api.deepseek.com/chat/completions"


def chat_once(messages: list[dict], model: str = "deepseek-flash") -> dict:
    resp = httpx.post(
        URL,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={"model": model, "messages": messages},
        timeout=60,
    )
    resp.raise_for_status()
    data = resp.json()
    return {
        "content": data["choices"][0]["message"]["content"],
        "usage": data["usage"],
    }


def stream_chat(messages: list[dict], model: str = "deepseek-flash"):
    payload = {"model": model, "messages": messages, "stream": True}
    headers = {"Authorization": f"Bearer {API_KEY}"}
    with httpx.stream("POST", URL, headers=headers, json=payload, timeout=60) as resp:
        resp.raise_for_status()
        for line in resp.iter_lines():
            if not line.startswith("data: "):
                continue
            data = line[6:]
            if data == "[DONE]":
                break
            obj = json.loads(data)
            delta = obj["choices"][0]["delta"].get("content")
            if delta:
                yield delta


LONG_SYSTEM = (
    "You are a terse assistant. Always answer in one short sentence. "
    + "Keep the answer factual and do not add explanations. " * 40
)

if __name__ == "__main__":
    messages = [{"role": "system", "content": LONG_SYSTEM}]
    for i in range(5):
        messages.append({"role": "user", "content": f"Round {i}: say ok."})
        result = chat_once(messages)
        u = result["usage"]
        print(
            f"round={i} prompt={u['prompt_tokens']} hit={u['prompt_cache_hit_tokens']} miss={u['prompt_cache_miss_tokens']}"
        )
        messages.append({"role": "assistant", "content": result["content"]})
        time.sleep(5)
