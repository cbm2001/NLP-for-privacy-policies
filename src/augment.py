"""Training data v3: realistic cosmetic pairs and cleaner silver labels.

The edit patterns come from small edits in the real silver pairs (training
companies only), never from the test sets:
number and ID changes, connective swaps ("for example" -> "such as"),
word-form and spelling changes, product or vendor renames, "Inc." added,
contact details changed, headings added, typo fixes.

build() writes synth_train_v3.csv and real_silver_train_v3.csv next to the v2 files.
"""
import os
import random
import re

import numpy as np
import pandas as pd

from baselines import TYPE_KEYWORDS, diff_tokens, _strip

SEED = 42
N_COSMETIC = 400
SMALL_EDIT = 4      # silver edits changing at most this many words are checked for relabeling

SWAPS = [
    ("such as", "like"), ("for example", "such as"), ("including", "such as"), ("e.g.", "for example"),
    ("in order to", "to"), ("whether", "if"), ("upon", "at"), ("utilize", "use"), ("via", "through"),
    ("personal data", "personal information"), ("privacy policy", "privacy notice"),
    ("Privacy Policy", "Privacy Notice"), ("website", "site"), ("Website", "Site"), ("Services", "services"),
    ("you", "users"), ("we", "the company"), ("our", "the company's"), ("and/or", "or"), ("may", "might"),
]
SPELLING = [("anonymize", "anonymise"), ("personalize", "personalise"), ("organization", "organisation"),
            ("customize", "customise"), ("analyze", "analyse"), ("behavior", "behaviour"), ("center", "centre")]
BRANDS = ["Braze", "Acoustic", "Segment", "Mixpanel", "Zendesk", "Intercom", "Salesforce", "HubSpot",
          "Optimizely", "Amplitude", "Twilio", "Mailchimp", "Qualtrics", "Okta", "Stripe", "Adyen"]
HEADINGS = ["Information We Collect", "How We Use Information", "Your Choices", "Contact Us",
            "Table of Contents", "Overview", "Cookies and Similar Technologies", "Updates"]
LANGS = ["Greek", "Hebrew", "Ukrainian", "Polish", "Czech", "Korean", "Turkish", "Vietnamese"]


def _rid(rng, n=12):
    return "".join(rng.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(n))


def t_swap(s, rng):
    opts = [(a, b) for a, b in SWAPS + SPELLING if re.search(rf"\b{re.escape(a)}\b", s)]
    opts += [(b, a) for a, b in SWAPS + SPELLING if re.search(rf"\b{re.escape(b)}\b", s)]
    if not opts:
        return None
    a, b = rng.choice(opts)
    return re.sub(rf"\b{re.escape(a)}\b", b, s, count=1)


def t_number(s, rng):
    m = list(re.finditer(r"\b(\d{1,2})(\.\d+)?\b(?!\s*(day|week|month|year|hour)s?)", s))
    if m:   # renumber a section or list number; numbers attached to time spans are left alone
        x = rng.choice(m)
        return s[:x.start(1)] + str(int(x.group(1)) + rng.choice([1, -1, 2])) + s[x.end(1):]
    return f"{rng.randint(1, 12)}.{rng.randint(1, 9)} {s}"


def t_id(s, rng):
    if rng.random() < 0.5:
        return f"{s} [{_rid(rng, 4)}](#{_rid(rng)})"
    return f"[#{_rid(rng)}] {s}"


def t_brand(s, rng):
    found = [b for b in BRANDS if b in s]
    if found:
        b = rng.choice(found)
        return s.replace(b, rng.choice([x for x in BRANDS if x != b]), 1)
    caps = [m for m in re.finditer(r"(?<=\s)[A-Z][a-z]{3,}\b", s)]
    if caps:
        m = rng.choice(caps)
        return s[:m.start()] + rng.choice(BRANDS) + s[m.end():]
    return None


def t_inc(s, rng):
    m = re.search(r"\b([A-Z][a-zA-Z]+)(,? Inc\.?)?\b", s[1:])
    if not m:
        return None
    i = m.start() + 1
    name = m.group(1)
    if m.group(2):
        return s[:i] + name + s[i + len(m.group(0)):]
    return s[:i] + name + ", Inc." + s[i + len(name):]


def t_contact(s, rng):
    dom = rng.choice(["example.com", "privacy-team.net", "corp.io"])
    if re.search(r"\S+@\S+", s):
        return re.sub(r"\S+@\S+", f"privacy@{dom}", s, count=1)
    return f"{s} Questions can be sent to dpo@{dom}."


def t_heading(s, rng):
    return f"**{rng.choice(HEADINGS)}** {s}"


def t_typo(s, rng):
    words = [m for m in re.finditer(r"\b[a-z]{6,}\b", s)]
    if not words:
        return None
    m = rng.choice(words)
    w = m.group(0)
    i = rng.randint(1, len(w) - 2)
    return s[:m.start()] + w[:i] + w[i + 1] + w[i] + w[i + 2:] + s[m.end():]


def t_lang(s, rng):
    return f"{s} This notice is also available in {', '.join(rng.sample(LANGS, 3))}."


TRANSFORMS = [t_swap, t_swap, t_number, t_id, t_brand, t_inc, t_contact, t_heading, t_typo, t_lang]


def make_cosmetic(base, n=N_COSMETIC, seed=SEED):
    """Pairs whose new side is the old side with 1 or 2 cosmetic edits."""
    rng = random.Random(seed)
    pool = base[(base["old_sentence"].str.len() > 60)].drop_duplicates("old_sentence")
    rows, tries = [], 0
    for _, r in pool.sample(frac=1, random_state=seed).iterrows():
        if len(rows) >= n:
            break
        old, new = r["old_sentence"], r["old_sentence"]
        for f in rng.sample(TRANSFORMS, rng.choice([1, 1, 2])):
            out = f(new, rng)
            if out:
                new = out
        if new == old:
            continue
        if rng.random() < 0.5:      # either side can be the older version
            old, new = new, old
        rows.append({**r.to_dict(), "pair_id": f"cos_{len(rows):04d}", "old_sentence": old, "new_sentence": new,
                     "old_text": r["old_text"].replace(r["old_sentence"], old),
                     "new_text": r["old_text"].replace(r["old_sentence"], new),
                     "change_type": "none", "direction": "neutral_unclear", "source": "cosmetic",
                     "model": "", "label_source": "rule", "verified": False, "annotator": "augment.py",
                     "notes": "cosmetic augmentation"})
    return pd.DataFrame(rows)


def clean_silver(silver):
    """Small silver edits with no data-practice word become none / neutral_unclear."""
    out = silver.copy()
    kw = set(w for ws in TYPE_KEYWORDS.values() for w in ws)
    flips = 0
    for i, r in out.iterrows():
        added, removed, _ = diff_tokens(r["old_sentence"], r["new_sentence"])
        words = [_strip(w) for c in added + removed for w in c]
        if r["change_type"] != "none" and len(words) <= SMALL_EDIT and not any(w in kw for w in words):
            out.at[i, "change_type"], out.at[i, "direction"] = "none", "neutral_unclear"
            out.at[i, "notes"] = (str(r["notes"]) + " | relabeled none by clean_silver").strip(" |")
            flips += 1
    return out, flips


def build(q1_dir, write=True):
    read = lambda f: pd.read_csv(os.path.join(q1_dir, f), keep_default_na=False)
    synth, silver = read("synth_train_v2.csv"), read("real_silver_train_v2.csv")
    cos = make_cosmetic(synth)
    synth3 = pd.concat([synth, cos[synth.columns]], ignore_index=True)
    silver3, flips = clean_silver(silver)
    if write:
        synth3.to_csv(os.path.join(q1_dir, "synth_train_v3.csv"), index=False)
        silver3.to_csv(os.path.join(q1_dir, "real_silver_train_v3.csv"), index=False)
    print(f"synth_train_v3: {len(synth)} + {len(cos)} cosmetic = {len(synth3)}")
    print(f"real_silver_train_v3: {flips} of {len(silver)} small edits relabeled none")
    return synth3, silver3, cos
