import os
import re
import json
import subprocess
from datetime import datetime

def clean_text(text: str) -> str:
    text = re.sub(r"-\n", "", text)
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def extract_json(s: str) -> dict:
    s = s.strip()
    m = re.search(r"\{.*\}", s, flags=re.DOTALL)
    if not m:
        raise ValueError("No JSON object found in model output.")
    return json.loads(m.group(0))

def run_ollama(model: str, prompt: str) -> str:
    proc = subprocess.run(
        ["ollama", "run", model, prompt],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Ollama failed:\n{proc.stderr}")
    return proc.stdout

if __name__ == "__main__":
    in_path = "data/fomc.txt"
    out_dir = "data/signals"
    os.makedirs(out_dir, exist_ok=True)

    with open(in_path, "r", encoding="utf-8") as f:
        raw = f.read()

    text = clean_text(raw)

    max_chars = 12000
    text_in = text[:max_chars]

    prompt = f"""
You are a macro strategist.

Analyze the following FOMC document and return ONLY valid JSON (no markdown, no extra text).

Schema:
{{
  "date_guess": "YYYY-MM-DD or null",
  "hawkishness": -1.0 to +1.0,
  "policy_bias": "hawkish" | "dovish" | "neutral" | "mixed",
  "rate_path_next_6m": "up" | "down" | "flat" | "uncertain",
  "inflation_focus": 0.0 to 1.0,
  "growth_concern": 0.0 to 1.0,
  "asset_implications": {{
    "equities": "positive" | "negative" | "mixed",
    "long_duration_bonds": "positive" | "negative" | "mixed",
    "usd": "positive" | "negative" | "mixed",
    "gold": "positive" | "negative" | "mixed"
  }},
  "key_sentences": ["...","..."],
  "one_paragraph_summary": "..."
}}

Document:
<<<{text_in}>>>
"""

    model = "llama3:8b"
    out = run_ollama(model, prompt)
    data = extract_json(out)

    stamp = datetime.now().strftime("%Y%m%d")
    out_path = os.path.join(out_dir, f"fomc_signal_{stamp}.json")

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("Saved:", os.path.abspath(out_path))
    print("Hawkishness:", data.get("hawkishness"))
    print("Policy bias:", data.get("policy_bias"))
