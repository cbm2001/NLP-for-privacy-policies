"""Single source of truth for paths, label sets, and output schemas.

Every notebook imports this module. Change a value here, not in a notebook.
Paths default to this checkout. Set CSE595_BASE_DIR to use another data folder.
"""
import os
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------- paths
BASE_DIR = os.environ.get("CSE595_BASE_DIR", str(Path(__file__).resolve().parents[1]))
OPP_DIR = os.path.join(BASE_DIR, "OPP-115")          # raw, read-only
PROCESSED_DIR = os.path.join(BASE_DIR, "processed")  # Phase 0 outputs (frozen split)
Q1_DIR = os.path.join(PROCESSED_DIR, "q1")
Q2_DIR = os.path.join(PROCESSED_DIR, "q2")
LABELING_DIR = os.path.join(BASE_DIR, "labeling")    # Google Sheets for labeling

# Drive folder IDs, used to create Google Sheets in the right folder.
DRIVE_IDS = {
    "base": "1qR_n59vx54eXVyZziq21BkS0489RFZ40",
    "opp115": "1q2Vgm1E7HfujQrewzShaiRNsWlCBvaSm",
    "processed": "1DP3Pz8tO_0825LdbktgyepU0ehxRdRe5",
    "q1": "1KpsuHkEt4zpp9MSuFQIwrFZoI5pOw8nD",
    "q2": "1vOQviI2xBMScPbwXDqCLijT-cgiazZ1q",
    "labeling": "1VRxIo_dbeO-jMKXLsnKqwxWjp1M5Wx6G",
    "src": "1QKuTZZGr0J5yVM7oHkPCRNcTpzriPZ3s",
    "notebooks": "1U9lJjWtROtSfSdAXRat65y3j9tkMTGRp",
}

SEED = 42
SPLITS = ["train", "dev", "test"]

# ---------------------------------------------------------------- Q1 labels
Q1_CHANGE_TYPES = [
    "retention", "recipient", "data_collected", "purpose",
    "user_right", "notification", "other", "none",
]
Q1_DIRECTIONS = ["more_protective", "less_protective", "neutral_unclear"]
Q1_SOURCES = ["rule", "llm", "paraphrase", "ota"]  # synthetic pairs use the first three; real pairs use "ota"

# One-line definitions, kept identical to guidelines.md section 3. Used in LLM prompts.
Q1_CHANGE_TYPE_DEFINITIONS = {
    "retention": "How long data is kept, or when it is deleted.",
    "recipient": "Who receives or can access the data (third parties, affiliates, the public).",
    "data_collected": "Which kinds of personal data are collected.",
    "purpose": "Why the data is collected or used.",
    "user_right": "What the user can do: opt out, access, correct, delete, or control their data.",
    "notification": "Whether and how users are told about policy changes or data events.",
    "other": "A substantive change that fits none of the types above.",
    "none": "No change to the user's data, rights, or choices.",
}

# ---------------------------------------------------------------- Q2 labels
Q2_FIELDS = ["retention", "recipient"]
Q2_LABELS = ["specific", "vague", "absent"]
Q2_FAITHFULNESS_LABELS = ["unsupported_claim", "omission"]
Q2_SOURCES = ["opp115", "mendeley"]

# OPP-115 attribute holding each Q2 field, and the segment column Phase 0 wrote it to.
Q2_FIELD_COLUMNS = {"retention": "retention_period", "recipient": "third_party_entity"}

# Raw OPP-115 value -> Q2 label. "review" means a person reads the clause and decides.
Q2_VALUE_MAP = {
    "retention": {  # OPP-115 attribute: Retention Period
        "Stated Period": "specific",
        "Indefinitely": "specific",
        "Limited": "vague",
        "Unspecified": "vague",
        "Other": "review",
    },
    "recipient": {  # OPP-115 attribute: Third Party Entity
        "Named third party": "specific",
        "Unnamed third party": "vague",
        "Unspecified": "vague",
        "Other part of company/affiliate": "vague",
        "Public": "specific",
        "Other users": "specific",
        "Other": "review",
    },
}

# ---------------------------------------------------------------- output schemas
SEGMENT_COLUMNS = [
    "policy_id", "policy_name", "segment_id", "split", "text", "annotated",
    "categories", "retention_period", "third_party_entity", "personal_info_type", "purpose",
]

# q1/synth_{train,dev,test}.csv
Q1_SYNTH_COLUMNS = [
    "pair_id", "policy_id", "segment_id", "split", "old_text", "new_text",
    "old_sentence", "new_sentence", "change_type", "direction", "source",
    "verified", "annotator", "notes",
]

# q1/real_test.csv and q1/real_silver_train.csv
Q1_REAL_COLUMNS = Q1_SYNTH_COLUMNS + [
    "company", "sector", "doc_type", "old_date", "new_date",
    "source_url", "llm_label", "llm_direction",
]

# q1/ota_companies.csv
OTA_COMPANY_COLUMNS = ["company", "sector", "doc_type", "role"]
OTA_ROLES = ["gold_test", "silver_train"]

# q2/fields_{train,dev,test}.csv: one row per data practice (plus policy-level "absent" rows)
Q2_FIELDS_COLUMNS = [
    "practice_id", "policy_id", "segment_id", "split", "field", "raw_value",
    "label", "span_text", "text", "source",
]

# OPP-115 category -> (Q2 field, attribute holding its value), for practice-level rows
Q2_PRACTICE_SOURCES = {
    "Third Party Sharing/Collection": ("recipient", "Third Party Entity"),
    "Data Retention": ("retention", "Retention Period"),
}
CONSOLIDATION = "threshold-0.75-overlap-similarity"

# q2/summary_clauses.csv
Q2_SUMMARY_COLUMNS = ["clause_id", "policy_id", "segment_id", "text", "field"]

# Labeling sheet header (guidelines.md, section 7)
LABEL_SHEET_COLUMNS = [
    "pair_id", "old", "new", "substantive", "change_type",
    "direction", "unsure", "notes", "labeler",
]

# Dropdown values for the labeling sheet columns.
LABEL_SHEET_DROPDOWNS = {
    "substantive": ["yes", "no"],
    "change_type": Q1_CHANGE_TYPES,
    "direction": Q1_DIRECTIONS,
    "unsure": ["yes", "no"],
}


# ---------------------------------------------------------------- helpers
def load_split(name):
    """Read processed/segments_{name}.csv for name in train, dev, test."""
    if name not in SPLITS:
        raise ValueError(f"split must be one of {SPLITS}, got {name!r}")
    path = os.path.join(PROCESSED_DIR, f"segments_{name}.csv")
    return pd.read_csv(path, keep_default_na=False)


def check_schema(df, columns, name="dataframe"):
    """Raise if df does not have exactly these columns in this order."""
    if list(df.columns) != list(columns):
        missing = [c for c in columns if c not in df.columns]
        extra = [c for c in df.columns if c not in columns]
        raise ValueError(f"{name}: schema mismatch. missing={missing} extra={extra}")
    return True


def print_paths():
    for k in ["BASE_DIR", "OPP_DIR", "PROCESSED_DIR", "Q1_DIR", "Q2_DIR", "LABELING_DIR"]:
        p = globals()[k]
        print(f"{k:14s} {p}  {'(ok)' if os.path.isdir(p) else '(missing)'}")
