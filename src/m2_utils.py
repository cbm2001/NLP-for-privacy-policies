"""Helpers shared by the M2 notebooks (transformer and LLM)."""
import difflib
import json
import os
import re
import time

import numpy as np
import pandas as pd

TYPES = ["retention", "recipient", "data_collected", "purpose", "user_right", "notification", "other", "none"]
DIRECTIONS = ["more_protective", "less_protective", "neutral_unclear"]


def focus(old, new, context=30, max_words=180):
    """Cut both sides down to the changed region plus `context` words around it.

    Real pairs can run to hundreds of words; the change is often a few words in
    the middle. Truncating from the end would cut the change off.
    """
    a, b = str(old).split(), str(new).split()
    ops = [op for op in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes() if op[0] != "equal"]
    if not ops:
        return " ".join(a[:max_words]), " ".join(b[:max_words])
    a0, a1 = max(0, ops[0][1] - context), min(len(a), ops[-1][2] + context)
    b0, b1 = max(0, ops[0][3] - context), min(len(b), ops[-1][4] + context)
    cut = lambda w, i, j: ("... " if i > 0 else "") + " ".join(w[i:j][:max_words]) + (" ..." if j < len(w) else "")
    return cut(a, a0, a1), cut(b, b0, b1)


def finalize(ctype, direction):
    """Apply the label rules: none implies neutral_unclear; substantive = type is not none."""
    ctype = ctype if ctype in TYPES else "none"
    direction = direction if direction in DIRECTIONS else "neutral_unclear"
    if ctype == "none":
        direction = "neutral_unclear"
    return ("no" if ctype == "none" else "yes"), ctype, direction


# ---------------------------------------------------------------- LLM prompting (L13)
def rubric_from_guidelines(path):
    """Sections 2 to 5 of guidelines.md: substantive, change types, direction, edge-case rulings."""
    text = open(path, encoding="utf-8").read()
    start, end = text.index("## 2."), text.index("## 5b.")
    return text[start:end].strip()


OUTPUT_SPEC = ('Answer with JSON only: {"change_type": one of ' + json.dumps(TYPES) +
               ', "direction": one of ' + json.dumps(DIRECTIONS) + "}")
OUTPUT_SPEC_COT = ('Answer with JSON only: {"reasoning": "two or three sentences on what changed and why it matters", '
                   '"change_type": one of ' + json.dumps(TYPES) + ', "direction": one of ' + json.dumps(DIRECTIONS) + "}")


def pair_block(old, new, fmt="tags"):
    old, new = focus(old, new)
    if fmt == "tags":
        return f"<old>\n{old}\n</old>\n<new>\n{new}\n</new>"
    if fmt == "plain":
        return f"OLD VERSION: {old}\nNEW VERSION: {new}"
    if fmt == "markdown":
        return f"### Old policy text\n{old}\n\n### New policy text\n{new}"
    raise ValueError(fmt)


def build_messages(row, rubric, strategy="zero_shot", examples=None, fmt="tags"):
    """strategy: zero_shot, few_shot or cot. fmt changes only the layout of the pair."""
    system = ("You label changes between two versions of a privacy policy passage. "
              "Follow these labeling guidelines exactly.\n\n" + rubric + "\n\n" +
              (OUTPUT_SPEC_COT if strategy == "cot" else OUTPUT_SPEC))
    msgs = [{"role": "system", "content": system}]
    if strategy == "few_shot":
        for _, ex in examples.iterrows():
            msgs.append({"role": "user", "content": pair_block(ex.old_sentence, ex.new_sentence, fmt)})
            msgs.append({"role": "assistant", "content": json.dumps({"change_type": ex.change_type, "direction": ex.direction})})
    msgs.append({"role": "user", "content": pair_block(row.old_sentence, row.new_sentence, fmt)})
    return msgs


def parse(text):
    """Pull change_type and direction out of a reply. Returns (ctype, direction, ok)."""
    m = re.search(r"\{.*\}", str(text), re.S)
    try:
        d = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        d = {}
    ct, di = str(d.get("change_type", "")).strip(), str(d.get("direction", "")).strip()
    return ct, di, (ct in TYPES and di in DIRECTIONS)


class Cache:
    """One JSON line per prompt, so a stopped run picks up where it left off."""

    def __init__(self, path):
        self.path, self.d = path, {}
        if os.path.exists(path):
            for line in open(path, encoding="utf-8"):
                r = json.loads(line)
                self.d[r["key"]] = r["reply"]

    def get(self, key):
        return self.d.get(key)

    def put(self, key, reply):
        self.d[key] = reply
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"key": key, "reply": reply}) + "\n")


def ollama_chat(messages, model, url="http://127.0.0.1:11434/api/chat", retries=3, json_mode=True):
    import requests
    body = {"model": model, "messages": messages, "stream": False,
            "options": {"temperature": 0, "seed": 42, "num_ctx": 8192}}
    if json_mode:
        body["format"] = "json"
    for i in range(retries):
        try:
            r = requests.post(url, json=body, timeout=300)
            r.raise_for_status()
            return r.json()["message"]["content"]
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(5)
