import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

providers = [
    {
        "name": "Google",
        "key_env": "GOOGLE_API_KEY",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "model": "gemini-3.5-flash"
    },
    {
        "name": "GitHub",
        "key_env": "GITHUB_MODEL_TOKEN",
        "base_url": "https://models.inference.ai.azure.com",
        "model": "gpt-4o"
    },
    {
        "name": "Groq",
        "key_env": "GROQ_API_KEY",
        "base_url": "https://api.groq.com/openai/v1",
        "model": "allam-2-7b"
    },
    {
        "name": "Mistral",
        "key_env": "MISTRAL_API_KEY",
        "base_url": "https://api.mistral.ai/v1",
        "model": "mistral-large-latest"
    },
    {
        "name": "OpenRouter",
        "key_env": "OPENROUTER_API_KEY",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "google/gemma-2-9b-it:free"
    },
    {
        "name": "NVIDIA",
        "key_env": "NVIDIA_API_KEY",
        "base_url": "https://integrate.api.nvidia.com/v1",
        "model": "moonshotai/kimi-k2.6"
    },
    {
        "name": "ZEN",
        "key_env": "ZEN_API_KEY",
        "base_url": "https://api.deepseek.com/v1",
        "model": "deepseek-v4-flash-free"
    }
]

def main():
    print("="*60)
    print("TESTING 7 MULTI-LLM API KEYS & MODELS")
    print("="*60)

    results = []

    for p in providers:
        name = p["name"]
        key_val = os.environ.get(p["key_env"], "")

        print(f"\nTesting {name} ({p['model']})...")
        if not key_val:
            print(f"  [FAIL] Key {p['key_env']} is missing or empty.")
            results.append((name, p['model'], "FAILED", "Key Missing"))
            continue

        try:
            start_t = time.time()
            client = OpenAI(
                api_key=key_val,
                base_url=p["base_url"],
                timeout=20.0
            )
            resp = client.chat.completions.create(
                model=p["model"],
                messages=[{"role": "user", "content": "Reply with only the word 'SUCCESS'."}],
                max_tokens=15
            )
            latency = round(time.time() - start_t, 2)
            content = ""
            if resp and resp.choices and len(resp.choices) > 0:
                msg = resp.choices[0].message
                content = str(msg.content).strip() if msg and msg.content else "Empty content"
            print(f"  [PASS] ({latency}s): Response -> {content}")
            results.append((name, p['model'], "PASSED", f"{latency}s | {content[:30]}"))
        except Exception as e:
            err_msg = str(e).split('\n')[0]
            print(f"  [FAIL]: {err_msg}")
            results.append((name, p['model'], "FAILED", err_msg[:60]))

    print("\n" + "="*60)
    print("FINAL SUMMARY REPORT")
    print("="*60)
    for name, model, status, detail in results:
        icon = "[PASS]" if status == "PASSED" else "[FAIL]"
        print(f"{icon} {name:<12} | {model:<25} | {status:<6} | {detail}")


if __name__ == "__main__":
    main()
