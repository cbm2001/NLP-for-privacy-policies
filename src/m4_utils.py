"""Helpers for the post-presentation next steps (M4).

Rule-based specificity check for summaries: does a summary keep the specific
terms (time spans, named recipients) that its source clause states?
Written before looking at any M4 result; the rules reuse the Q2 keyword rules.
"""
import re

TIME_RE = re.compile(
    r"\b(\d+|one|two|three|four|five|six|seven|ten|twelve|thirty|sixty|ninety)\s*[- ]?\s*"
    r"(day|week|month|year|hour)s?\b|\bindefinite(ly)?\b|\bforever\b|\bnever\b(?= (be )?delet)",
    re.I)
NAMED_RE = re.compile(r"\b[A-Z][a-zA-Z0-9]+(?:[ .&-][A-Z][a-zA-Z0-9]+)*")
PUBLIC_RE = re.compile(r"\b(the public|publicly|other users|law enforcement)\b", re.I)
# Capitalized words that name the policy's own parts, not recipients.
STOP = {"We", "You", "Your", "Our", "Us", "The", "This", "These", "If", "When", "In", "For", "To", "As",
        "Privacy", "Policy", "Privacy Policy", "Site", "Sites", "Service", "Services", "Website", "Websites",
        "Terms", "Information", "Personal", "Personally Identifiable Information", "Covered Sites",
        "Account", "Please", "Note", "However", "Also", "Any", "All", "Such", "Other", "It", "A", "An",
        "Data", "Retention", "Upon", "Except", "By", "Each", "Some", "Certain", "U.S", "United States"}


def _norm(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def specific_terms(text, field):
    """The specific terms a clause states for its field: time spans (retention) or named recipients."""
    text = _norm(text)
    if field == "retention":
        return {m.group(0).lower() for m in TIME_RE.finditer(text)}
    names = {m.group(0) for m in NAMED_RE.finditer(text)}
    names = {n for n in names if n not in STOP and n.split()[0] not in STOP and len(n) > 2}
    return {n.lower() for n in names} | {m.group(0).lower() for m in PUBLIC_RE.finditer(text)}


def _number_key(term):
    m = re.match(r"(\w+)", term)
    return m.group(1).lower() if m else term


def specificity_check(clause, summary, field):
    """Return 'na' if the clause states no specific term, 'no' if the summary drops any of them, else 'yes'.

    A time span counts as kept if its number appears in the summary (\"90 days\" vs \"90-day\");
    a named recipient counts as kept if its name appears, case ignored.
    """
    terms = specific_terms(clause, field)
    if not terms:
        return "na"
    s = _norm(summary).lower()
    for t in terms:
        key = _number_key(t) if field == "retention" and t[0].isalnum() and TIME_RE.match(t) else t
        if key not in s:
            return "no"
    return "yes"
