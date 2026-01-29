import requests
import time
import sys
import os

# ================= API KEYS (ENV ONLY) =================

OPENAI_KEY = os.getenv("OPENAI_API_KEY")
GROK_KEY = os.getenv("GROK_API_KEY")
PPLX_KEY = os.getenv("PPLX_API_KEY")

if not OPENAI_KEY:
    print("❌ OPENAI_API_KEY not set")
    sys.exit(1)

# ================= SAFE REQUEST =================

def safe_request(url, headers, data, retries=3):
    for attempt in range(retries):
        try:
            r = requests.post(url, headers=headers, json=data, timeout=60)
            r.raise_for_status()
            res = r.json()

            # OpenAI / Grok style
            if "choices" in res:
                return res["choices"][0]["message"]["content"]

            # Fallback
            return str(res)

        except requests.exceptions.HTTPError:
            if r.status_code == 429:
                print("⏳ Rate limit hit. Retrying...")
                time.sleep(5)
            else:
                print("❌ API Error:", r.text)
                sys.exit(1)

    print("❌ Too many retries. Exiting.")
    sys.exit(1)

# ================= AI FUNCTIONS =================

def ask_chatgpt(prompt):
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-4.1-mini",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0
    }
    return safe_request(url, headers, data)


def ask_grok(prompt):
    if not GROK_KEY:
        return ""
    url = "https://api.x.ai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {GROK_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "grok-2-latest",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0
    }
    return safe_request(url, headers, data)


def ask_perplexity(prompt):
    if not PPLX_KEY:
        return ""
    url = "https://api.perplexity.ai/chat/completions"
    headers = {
        "Authorization": f"Bearer {PPLX_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "llama-3.1-sonar-large-128k-online",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0
    }
    return safe_request(url, headers, data)

# ================= MAIN SYSTEM =================

def main():
    question = input("\n🧑 Enter your coding question: ").strip()

    base_prompt = f"""
Write ONLY clean, executable Python code.
No explanation. No markdown.
Task:
{question}
"""

    print("\n⏳ Asking ChatGPT...")
    code1 = ask_chatgpt(base_prompt)

    print("⏳ Asking Grok...")
    code2 = ask_grok(base_prompt)

    print("⏳ Asking Perplexity...")
    code3 = ask_perplexity(base_prompt)

    merge_prompt = f"""
You are given up to three Python code solutions.
Choose the BEST correct logic.
Fix bugs if needed.
Return ONLY final working Python code.

Code A:
{code1}

Code B:
{code2}

Code C:
{code3}
"""

    print("\n🧠 Merging solutions...")
    final_code = ask_chatgpt(merge_prompt)

    print("\n===== FINAL CODE =====\n")
    print(final_code)

    with open("final_code.py", "w", encoding="utf-8") as f:
        f.write(final_code)

    print("\n💾 Saved as final_code.py")

# ================= RUN =================

if __name__ == "__main__":
    main()
