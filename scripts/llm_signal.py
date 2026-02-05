import re
import numpy as np
from transformers import pipeline

clf = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

LABELS = [
    "hawkish (more tightening, higher rates)",
    "dovish (easing, lower rates)",
    "neutral / data dependent",
]

def clean_text(text: str) -> str:
    text = re.sub(r"-\n", "", text)
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def chunk_text(text: str, max_chars: int = 1800):
    return [text[i:i+max_chars] for i in range(0, len(text), max_chars)]

def score_chunk(chunk: str) -> float:
    out = clf(chunk, LABELS, multi_label=False)
    scores = dict(zip(out["labels"], out["scores"]))
    return float(scores.get(LABELS[0], 0.0) - scores.get(LABELS[1], 0.0))

if __name__ == "__main__":
    with open("data/fomc.txt", "r", encoding="utf-8") as f:
        raw = f.read()

    text = clean_text(raw)
    chunks = chunk_text(text)

    vals = [score_chunk(c) for c in chunks]
    score = float(np.mean(vals))

    print("Hawk-Dove score:", score)
    if score > 0.15:
        print("Interpretation: Hawkish tilt")
    elif score < -0.15:
        print("Interpretation: Dovish tilt")
    else:
        print("Interpretation: Neutral / mixed")
