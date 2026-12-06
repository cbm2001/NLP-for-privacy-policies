"""Q1 and Q2 baselines: majority, keyword rules, TF-IDF + logistic regression,
and sentence embeddings + logistic regression.

Q1 features come from the edit itself: words added to the policy get ADD_,
words removed get DEL_, and words after a negation get NOT_ (the L03 negation
trick), so "will not share" and "will share" look different to the model.
"""
import difflib
import re

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from evaluate import macro_f1, q1_gold

SEED = 42
# 1 = M1 v1 features. 2 = also drop emails and hash-like IDs before diffing, and add an edit-size feature.
FEATURE_VERSION = 1
C_GRID = [0.1, 0.3, 1, 3, 10, 30]

# ---------------------------------------------------------------- text to diff features
NEGATIONS = {"not", "no", "never", "without", "nor", "cannot", "don't", "doesn't", "won't"}
TOKEN_RE = re.compile(r"[a-z0-9]+(?:'[a-z]+)?|[.,;:!?()]")
PUNCT = set(".,;:!?()")


HASH_RE = re.compile(r"^(?=.*\d)(?=.*[a-z])[a-z0-9]{6,}$")


def tokenize(text):
    text = re.sub(r"https?://\S+|\[|\]|\*+|#+", " ", str(text).lower())
    if FEATURE_VERSION >= 2:
        text = re.sub(r"\S+@\S+", " ", text)
    toks = TOKEN_RE.findall(text.replace("’", "'"))
    if FEATURE_VERSION >= 2:
        toks = [t for t in toks if not HASH_RE.match(t)]
    return toks


def mark_negation(tokens):
    """Prefix NOT_ to every word after a negation, up to the next punctuation (L03)."""
    out, neg = [], False
    for t in tokens:
        if t in PUNCT:
            neg = False
            continue
        out.append("NOT_" + t if neg else t)
        if t in NEGATIONS:
            neg = True
    return out


def _side(row, side):
    s = row[f"{side}_sentence"]
    return s if isinstance(s, str) else ""


def diff_tokens(old, new):
    """Return (added, removed, kept) word lists between two texts."""
    a, b = mark_negation(tokenize(old)), mark_negation(tokenize(new))
    added, removed, kept = [], [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if op == "equal":
            kept += a[i1:i2]
        else:
            removed.append(a[i1:i2])
            added.append(b[j1:j2])
    return added, removed, kept


def _grams(chunks, prefix):
    feats = []
    for c in chunks:
        feats += [f"{prefix}{w}" for w in c]
        feats += [f"{prefix}{x}_{y}" for x, y in zip(c, c[1:])]
    return feats


def edit_doc(row, context=True):
    """One string of features for an edit: ADD_/DEL_ unigrams and bigrams, plus CTX_ for unchanged words."""
    added, removed, kept = diff_tokens(_side(row, "old"), _side(row, "new"))
    feats = _grams(added, "ADD_") + _grams(removed, "DEL_")
    if context:
        feats += [f"CTX_{w}" for w in kept]
    if FEATURE_VERSION >= 2:      # how many words changed, bucketed
        n = sum(map(len, added)) + sum(map(len, removed))
        feats.append("SIZE_" + next(b for lim, b in [(0, "0"), (2, "1-2"), (5, "3-5"), (10, "6-10"),
                                                       (30, "11-30"), (10**9, "31+")] if n <= lim))
    return " ".join(feats) if feats else "EMPTY_EDIT"


def edit_docs(df, context=True):
    return [edit_doc(r, context) for _, r in df.iterrows()]


# ---------------------------------------------------------------- majority
class Majority:
    def fit(self, train):
        g = q1_gold(train)
        self.mode = {t: g[t].mode()[0] for t in ["substantive", "change_type", "direction"]}
        return self

    def predict(self, df):
        out = pd.DataFrame({"pair_id": df["pair_id"].values})
        for t, v in self.mode.items():
            out[t] = v
        return out


# ---------------------------------------------------------------- keyword rules
# Checked in this order when several types match equally (config.Q1_CHANGE_TYPES order).
TYPE_KEYWORDS = {
    "retention": ["retain", "retention", "retained", "keep", "kept", "store", "stored", "storage", "delete",
                  "deleted", "deletion", "erase", "days", "months", "years", "period", "long"],
    "recipient": ["third", "share", "shared", "sharing", "disclose", "disclosed", "disclosure", "partner",
                  "partners", "affiliate", "affiliates", "vendor", "vendors", "advertiser", "advertisers",
                  "sell", "sold", "transfer", "provider", "providers", "processors"],
    "data_collected": ["collect", "collected", "collection", "location", "email", "address", "phone", "device",
                       "ip", "cookie", "cookies", "biometric", "name", "birth", "contacts", "identifier"],
    "purpose": ["purpose", "purposes", "use", "used", "advertising", "marketing", "analytics", "personalize",
                "improve", "research", "security", "fraud"],
    "user_right": ["opt", "right", "rights", "request", "access", "correct", "rectify", "withdraw", "consent",
                   "unsubscribe", "control", "choose", "choice", "object", "portability"],
    "notification": ["notify", "notice", "inform", "changes", "update", "updated", "effective", "post", "posted"],
}
# Words that, when added, make a policy more protective (or less, when removed)...
PROTECTIVE = {"only", "delete", "deleted", "deletion", "consent", "opt", "right", "rights", "request", "limit",
              "limited", "anonymized", "aggregated", "encrypt", "encrypted", "secure", "withdraw", "object"}
# ...and words that, when added, make it less protective.
EXPANSIVE = {"share", "shared", "sell", "sold", "disclose", "collect", "collected", "may", "partners",
             "third", "advertising", "advertisers", "track", "tracking", "indefinitely", "transfer", "combine",
             "retain", "affiliates"}


def _strip(w):
    return w[4:] if w.startswith("NOT_") else w


class Keyword:
    """Hand-written rules. Built from guidelines.md definitions only, never tuned on test data."""

    def fit(self, train):
        return self

    def _one(self, row):
        added, removed, _ = diff_tokens(_side(row, "old"), _side(row, "new"))
        add = [w for c in added for w in c]
        rem = [w for c in removed for w in c]
        changed = [_strip(w) for w in add + rem]
        hits = {t: sum(w in kw for w in changed) for t, kw in TYPE_KEYWORDS.items()}
        best = max(hits.values())
        ctype = next(t for t in TYPE_KEYWORDS if hits[t] == best) if best > 0 else "none"
        if ctype == "none":
            return "no", "none", "neutral_unclear"

        def score(words, sign):
            s = 0
            for w in words:
                base, neg = _strip(w), w.startswith("NOT_")
                if base in PROTECTIVE:
                    s += -sign if neg else sign
                elif base in EXPANSIVE:
                    s += sign if neg else -sign
            return s

        s = score(add, +1) + score(rem, -1)
        direction = "more_protective" if s > 0 else "less_protective" if s < 0 else "neutral_unclear"
        return "yes", ctype, direction

    def predict(self, df):
        rows = [self._one(r) for _, r in df.iterrows()]
        out = pd.DataFrame(rows, columns=["substantive", "change_type", "direction"])
        out.insert(0, "pair_id", df["pair_id"].values)
        return out


# ---------------------------------------------------------------- logistic regression (L04)
def _lr(C):
    # class_weight="balanced": rare classes such as retention count as much as common ones.
    return LogisticRegression(C=C, class_weight="balanced", max_iter=3000, random_state=SEED)


class LinearQ1:
    """Logistic regression on a feature matrix, in one of two designs.

    joint:     change_type over 8 classes (substantive = type is not none),
               direction over 3 classes (forced to neutral_unclear when type is none).
    two_stage: a yes/no substantive model first; type and direction models are
               trained only on substantive edits and used only when stage 1 says yes.
    """

    def __init__(self, featurizer, design="joint", C=1.0):
        self.featurizer, self.design, self.C = featurizer, design, C

    def fit(self, train):
        g = q1_gold(train)
        X = self.featurizer.fit_transform(train)
        if self.design == "joint":
            self.type_m = _lr(self.C).fit(X, g["change_type"])
            self.dir_m = _lr(self.C).fit(X, g["direction"])
        else:
            yes = (g["substantive"] == "yes").values
            self.sub_m = _lr(self.C).fit(X, g["substantive"])
            self.type_m = _lr(self.C).fit(X[yes], g["change_type"][yes])
            self.dir_m = _lr(self.C).fit(X[yes], g["direction"][yes])
        return self

    def predict(self, df):
        X = self.featurizer.transform(df)
        ctype = self.type_m.predict(X).astype(object)
        direction = self.dir_m.predict(X).astype(object)
        if self.design == "joint":
            sub = np.where(ctype == "none", "no", "yes")
        else:
            sub = self.sub_m.predict(X)
            ctype[sub == "no"] = "none"
        direction[ctype == "none"] = "neutral_unclear"
        return pd.DataFrame({"pair_id": df["pair_id"].values, "substantive": sub,
                             "change_type": ctype, "direction": direction})


class TfidfEdit:
    """TF-IDF over the ADD_/DEL_/CTX_ edit features (L05)."""

    def __init__(self, context=True):
        self.context = context

    def fit_transform(self, df):
        self.vec = TfidfVectorizer(tokenizer=str.split, lowercase=False, token_pattern=None,
                                   min_df=2, sublinear_tf=True)
        return self.vec.fit_transform(edit_docs(df, self.context))

    def transform(self, df):
        return self.vec.transform(edit_docs(df, self.context))


class EmbedEdit:
    """Frozen sentence-embedding features (L11, pre-trained model as feature extractor).

    Features are [old, new, new - old]; the difference carries what changed.
    Needs sentence-transformers and internet access to download the model (Colab is fine).
    """

    def __init__(self, model_name="sentence-transformers/all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)
        self.cache = {}

    def _emb(self, texts):
        todo = [t for t in set(texts) if t not in self.cache]
        if todo:
            for t, e in zip(todo, self.model.encode(todo, batch_size=64, normalize_embeddings=True)):
                self.cache[t] = e
        return np.vstack([self.cache[t] for t in texts])

    def transform(self, df):
        old = self._emb([_side(r, "old") for _, r in df.iterrows()])
        new = self._emb([_side(r, "new") for _, r in df.iterrows()])
        return np.hstack([old, new, new - old])

    fit_transform = transform


def tune_C(make_model, train, dev, grid=C_GRID):
    """Pick C by mean macro-F1 over the three Q1 tasks on dev. Returns (best C, scores by C)."""
    g = q1_gold(dev)
    scores = {}
    for C in grid:
        p = make_model(C).fit(train).predict(dev)
        scores[C] = np.mean([macro_f1(g[t], p[t]) for t in ["substantive", "change_type", "direction"]])
    return max(scores, key=scores.get), scores


# ---------------------------------------------------------------- Q2
def q2_text(df):
    """Field name plus the highlighted span (or the segment when there is no span)."""
    body = np.where(df["span_text"].astype(str).str.strip() != "", df["span_text"], df["text"])
    return [f"FIELD_{f} {b}" for f, b in zip(df["field"], body)]


class MajorityQ2:
    def fit(self, train):
        self.mode = train.groupby("field")["label"].agg(lambda s: s.mode()[0]).to_dict()
        return self

    def predict(self, df):
        return pd.DataFrame({"practice_id": df["practice_id"].values, "label": df["field"].map(self.mode).values})


TIME_RE = re.compile(r"\b(\d+|one|two|three|six|twelve|thirty|ninety)\s*(day|week|month|year)s?\b|indefinite", re.I)
NAMED_RE = re.compile(r"(?<![.!?]\s)(?<!^)\b[A-Z][a-zA-Z]+(?:\s[A-Z][a-zA-Z]+)*")
PUBLIC_RE = re.compile(r"\bpublic(ly)?\b|\bother users\b", re.I)


class KeywordQ2:
    """retention: a stated time span is specific, no text is absent, else vague.
    recipient: a named organisation, the public or other users is specific, else vague."""

    def fit(self, train):
        return self

    def _one(self, field, span, text):
        body = span if str(span).strip() else text
        if str(body).strip() in ("", "[]"):
            return "absent"
        if field == "retention":
            return "specific" if TIME_RE.search(str(body)) else "vague"
        return "specific" if (NAMED_RE.search(str(body)) or PUBLIC_RE.search(str(body))) else "vague"

    def predict(self, df):
        labels = [self._one(f, s, t) for f, s, t in zip(df["field"], df["span_text"], df["text"])]
        return pd.DataFrame({"practice_id": df["practice_id"].values, "label": labels})


class TfidfQ2:
    def __init__(self, C=1.0):
        self.C = C

    def fit(self, train):
        self.vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, lowercase=False)
        self.m = _lr(self.C).fit(self.vec.fit_transform(q2_text(train)), train["label"])
        return self

    def predict(self, df):
        return pd.DataFrame({"practice_id": df["practice_id"].values,
                             "label": self.m.predict(self.vec.transform(q2_text(df)))})


class EmbedQ2:
    def __init__(self, embedder, C=1.0):
        self.emb, self.C = embedder, C

    def _X(self, df):
        return self.emb._emb(q2_text(df))

    def fit(self, train):
        self.m = _lr(self.C).fit(self._X(train), train["label"])
        return self

    def predict(self, df):
        return pd.DataFrame({"practice_id": df["practice_id"].values, "label": self.m.predict(self._X(df))})


def tune_C_with_silver(make_model, synth_train, silver, dev, grid=C_GRID, n_folds=5):
    """Pick C for models trained on synthetic + silver data.

    Score for each C = mean of (a) synth dev macro-F1 and (b) 5-fold cross-validation
    on the silver pairs (L03), folding by company so a company never sits in both
    sides. Silver labels are LLM labels, so (b) is a noisy check, not a gold score.
    """
    from sklearn.model_selection import GroupKFold
    tasks = ["substantive", "change_type", "direction"]
    groups = silver["company_group"].replace("", np.nan).fillna(silver["company"])
    folds = list(GroupKFold(n_splits=n_folds).split(silver, groups=groups))
    gd = q1_gold(dev)
    scores = {}
    for C in grid:
        p = make_model(C).fit(pd.concat([synth_train, silver], ignore_index=True)).predict(dev)
        dev_score = np.mean([macro_f1(gd[t], p[t]) for t in tasks])
        cv = []
        for tr_i, te_i in folds:
            held = silver.iloc[te_i]
            p = make_model(C).fit(pd.concat([synth_train, silver.iloc[tr_i]], ignore_index=True)).predict(held)
            gh = q1_gold(held)
            cv.append(np.mean([macro_f1(gh[t], p[t]) for t in tasks]))
        scores[C] = (dev_score + np.mean(cv)) / 2
    return max(scores, key=scores.get), scores
