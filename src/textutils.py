"""Sentence splitting, cosmetic normalization, and diff checks shared by the Q1 notebooks."""
import difflib
import json
import re

# Abbreviations that end in a period but do not end a sentence.
_ABBREV = r"(?<!\be\.g)(?<!\bi\.e)(?<!\betc)(?<!\bInc)(?<!\bLtd)(?<!\bCo)(?<!\bMr)(?<!\bMs)(?<!\bDr)(?<!\bU\.S)"
_SENT_RE = re.compile(_ABBREV + r"(?<=[.!?])\s+(?=[\"'(\[]?[A-Z0-9])")


def split_sentences(text):
    """Simple regex splitter. Good enough for policy prose; swap for spaCy or nltk if needed."""
    text = re.sub(r"\s+", " ", str(text)).strip()
    if not text:
        return []
    return [s.strip() for s in _SENT_RE.split(text) if s.strip()]


_MONTHS = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?"
_DATE_RES = [
    re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
    re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b"),
    re.compile(r"\b" + _MONTHS + r"\s+\d{1,2},?\s+\d{4}\b", re.I),
    re.compile(r"\b\d{1,2}\s+" + _MONTHS + r"\s+\d{4}\b", re.I),
]
_MD_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_URL = re.compile(r"https?://\S+|www\.\S+")


def normalize_cosmetic(s):
    """Strip things that do not change meaning: links, URLs, dates, markdown, case, punctuation, spacing."""
    s = _MD_LINK.sub(r"\1", str(s))
    s = _URL.sub(" ", s)
    for r in _DATE_RES:
        s = r.sub(" ", s)
    s = re.sub(r"[*_#>`|]", " ", s)          # markdown formatting
    s = re.sub(r"[^\w\s]", " ", s.lower())    # punctuation
    return re.sub(r"\s+", " ", s).strip()


def sentence_opcodes(old_sents, new_sents):
    """difflib opcodes over sentence lists, ignoring tags equal to 'equal'."""
    sm = difflib.SequenceMatcher(a=old_sents, b=new_sents, autojunk=False)
    return [op for op in sm.get_opcodes() if op[0] != "equal"]


def one_sentence_diff(old_text, new_text):
    """Return (old_sentence, new_sentence) if exactly one sentence differs, else None.
    A deletion gives new_sentence == '' and an insertion gives old_sentence == ''."""
    if str(old_text).strip() == str(new_text).strip():
        return None
    a, b = split_sentences(old_text), split_sentences(new_text)
    ops = sentence_opcodes(a, b)
    if len(ops) != 1:
        return None
    tag, i1, i2, j1, j2 = ops[0]
    if (i2 - i1) > 1 or (j2 - j1) > 1:
        return None
    return (a[i1] if i2 > i1 else "", b[j1] if j2 > j1 else "")


def parse_json_obj(raw):
    """Parse the first JSON object in an LLM reply. Returns dict or None."""
    if raw is None:
        return None
    m = re.search(r"\{.*\}", str(raw), re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
    return obj if isinstance(obj, dict) else None
