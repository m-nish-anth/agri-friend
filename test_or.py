import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

providers = [
    {
        "name": "OpenRouter_Llama33",
        "key_env": "OPENROUTER_API_KEY",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "meta-llama/llama-3.3-70b-instruct:free"
    },
    {
        "name": "OpenRouter_Llama32",
        "key_env": "OPENROUTER_API_KEY",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "meta-llama/llama-3.2-3b-instruct:free"
    },
    {
        "name": "OpenRouter_Hermes",
        "key_env": "OPENROUTER_API_KEY",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "nousresearch/hermes-3-llama-3.1-405b:free"
    }
]

print("Testing OpenRouter candidates...")
for p in providers:
    name = p["name"]
    key_val = os.environ.get(p["key_env"], "")
    try:
        start_t = time.time()
        client = OpenAI(
            api_key=key_val,
            base_url=p["base_url"],
            timeout=15.0
        )
        resp = client.chat.completions.create(
            model=p["model"],
            messages=[{"role": "user", "content": "Reply 'OK'."}],
            max_tokens=10
        )
        latency = round(time.time() - start_t, 2)
        content = str(resp.choices[0].message.content).strip() if resp.choices else ""
        print(f"[PASS] {p['model']} ({latency}s) -> {content}")
    except Exception as e:
        err_msg = str(e).split('\n')[0]
        print(f"[FAIL] {p['model']} -> {err_msg}")
