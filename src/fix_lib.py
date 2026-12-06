"""Phase 1a v2 fixes for the synthetic Q1 pairs (built on Cheryl's v1 output).

Fixes:
  1. Diversify the data types inserted by the add_location rule (v1 always inserted "precise location").
  2. Add more_protective rule edits and extra retention edits, so the edit source no longer predicts direction.
  3. Drop rewordings that change scope ("personally identifiable information" -> "personal information").
  4. Merge proposed labels for the LLM edits (relabels file), add model / label_source columns.
"""
import random
import re
import sys

import pandas as pd

from textutils import one_sentence_diff, split_sentences  # noqa: E402

SEED = 42

# ---------------------------------------------------------------- 1. diversify inserted data types
DATA_TYPES = [
    'precise location', 'date of birth', 'browsing history', 'contact list', 'device identifiers',
    'purchase history', 'voice recordings', 'photos you upload', 'social media profile information',
    'health information', 'biometric data', 'government ID number',
]


def diversify_location(row, rng):
    """v1 add_location rows: swap 'precise location' for a data type drawn from DATA_TYPES."""
    if 'rule=add_location' not in str(row['notes']):
        return row
    dt = rng.choice(DATA_TYPES)
    for col in ['new_text', 'new_sentence']:
        row[col] = str(row[col]).replace('precise location', dt, 1)
    row['notes'] = f'rule=add_data_type ({dt})'
    return row


# ---------------------------------------------------------------- 2. extra rules
def _r(name, ct, d, pattern, repl=None, fn=None):
    return dict(name=name, change_type=ct, direction=d, regex=re.compile(pattern, re.I), repl=repl, fn=fn)


def _append_opt_out(m, s):
    if re.search(r'opt[- ]?out|unsubscribe', s, re.I):
        return None
    return s.rstrip(' .') + ', and you can opt out of these messages at any time.'


NEW_RULES = [
    # retention, more protective
    _r('necessary_to_period', 'retention', 'more_protective',
       r'\b(for )?as long as (is |reasonably |it is )?(necessary|needed|required)\b', 'for no longer than 12 months'),
    _r('indefinite_to_period', 'retention', 'more_protective', r'\bindefinitely\b', 'for no longer than two years'),
    _r('reasonable_to_period', 'retention', 'more_protective',
       r'\bfor a (commercially )?reasonable (period of )?time\b', 'for no longer than 90 days'),

    _r('store_add_deletion', 'retention', 'more_protective',
       r'^(?=[^.]{0,300}$)(?![^.]*\b(days?|months?|years?|indefinitely|as long as)\b)[^.]*\b(we|will be|are|is) (store[sd]?|retain(ed|s)?|kept|keep|maintain(ed|s)?)\b[^.]*\b(information|data)\b',
       fn=lambda m, s: s.rstrip(' .') + ', and we delete it after 12 months.'),
    _r('not_deleted_to_period', 'retention', 'more_protective',
       r'\bnot (be )?(automatically )?deleted( from our servers)? ever\b', r'deleted from our servers after 12 months'),
    # retention, less protective
    _r('deleted_after_to_indefinite', 'retention', 'less_protective',
       r'\bdeleted (from our servers )?after \w+ (days?|weeks?|months?|years?)\b', 'kept on our servers indefinitely'),
    _r('retain_as_necessary_to_indefinite', 'retention', 'less_protective',
       r'\bretain (and use )?(your |the |this )?(personal )?(information|data) (only )?(as|for as long as) (is )?(necessary|needed|required)\b',
       r'retain \1\2\3\4 indefinitely'),
    _r('period_to_necessary', 'retention', 'less_protective',
       r'(?=[^.]*\b(retain|keep|kept|store|stored|delete|deleted)\b)\b(for|up to|within) (a period of )?(\w+ )?\(?\d+\)? (days?|weeks?|months?|years?)\b', 'for as long as necessary'),
    _r('delete_to_retain', 'retention', 'less_protective',
       r'\b(we will|we) (delete|destroy|erase) (it|them|your (personal )?(information|data))\b',
       r'\1 retain \3 for as long as necessary'),
    # recipient, more protective
    _r('may_share_to_do_not', 'recipient', 'more_protective',
       r'^(?![^.]*\b(law|legal|subpoena|court|consent|comply|fraud|safety|merger|merge|acquisition|bankruptcy|buy|messages|provide you)\b)'
       r'([^.]*?)\b(W|w)e may (share|disclose|sell|rent|provide)\b(?=[^.]*\b(third[- ]part|advertis|marketing|partners|affiliates|sponsors|companies)\b)',
       r'\2\3e do not \4'),
    _r('drop_affiliates', 'recipient', 'more_protective',
       r'(\b(share|disclose|provide|transfer|sell|pass)\w*\b[^.]*\bwith (our )?[a-z][a-z -]*?) (and|or) (with )?(our )?(affiliates|advertisers|advertising partners|marketing partners|business partners)\b',
       r'\1'),
    # data collected, more protective
    _r('drop_data_item', 'data_collected', 'more_protective',
       r', (telephone number|phone number|postal address|mailing address|date of birth|IP address|gender|age)\b', ''),
    # purpose, more protective
    _r('use_only_to', 'purpose', 'more_protective',
       r'\b(use|uses) (your |the |this |such )?((personal |collected )?information|data) to\b', r'\1 \2\3 only to'),
    _r('no_marketing_use', 'purpose', 'more_protective',
       r',? (and|or) (for|to send you) (marketing|promotional|advertising)( purposes| offers| communications| materials)?\b', ''),
    # user right, more protective
    _r('add_opt_out', 'user_right', 'more_protective',
       r'\b(send|e-?mail) you\b[^.]*\b(newsletters?|promotional|marketing|offers|updates)\b', fn=_append_opt_out),
    # notification, more protective
    _r('post_and_email', 'notification', 'more_protective',
       r'\bpost(ed|ing)? (the |any |such )?(changes|revisions|updates|modifications|revised policy|updated policy)'
       r'( to this policy)? (on|to) (this page|our (web)?site|the (web)?site|this (web)?site)\b',
       r'\g<0> and notify you by email'),
]


def apply_rule(text, rule):
    sents = split_sentences(text)
    for i, s in enumerate(sents):
        m = rule['regex'].search(s)
        if not m:
            continue
        new_s = rule['fn'](m, s) if rule['fn'] else rule['regex'].sub(rule['repl'], s, count=1)
        if not new_s or new_s == s:
            continue
        new_s = re.sub(r'\s+', ' ', new_s).replace(' ,', ',').strip()
        return ' '.join(sents[:i] + [new_s] + sents[i + 1:])
    return None


def make_pair(seg, new_text, change_type, direction, source, notes):
    old_text = ' '.join(split_sentences(seg['text']))
    diff = one_sentence_diff(old_text, new_text)
    if diff is None:
        return None
    return dict(policy_id=seg['policy_id'], segment_id=seg['segment_id'], split=seg['split'],
                old_text=old_text, new_text=new_text, old_sentence=diff[0], new_sentence=diff[1],
                change_type=change_type, direction=direction, source=source,
                verified=False, annotator='', notes=notes)


RETENTION_RULES = {r['name'] for r in NEW_RULES if r['change_type'] == 'retention'}


def extra_rule_pairs(segs, used, quotas, seed=SEED, used_sentences=()):
    """quotas: {rule_name: max pairs}. One new pair per segment. Segments used in v1 are skipped,
    except that retention rules may use them if they edit a different sentence than v1 did."""
    rng = random.Random(seed)
    order = list(segs.sample(frac=1, random_state=seed).itertuples(index=False))
    pairs, count = [], {k: 0 for k in quotas}
    taken, done = set(used), set()
    rules = [r for r in NEW_RULES if r['name'] in quotas]
    for seg in order:
        seg = seg._asdict()
        key = (seg['policy_id'], seg['segment_id'])
        in_v1 = key in taken
        rs = [r for r in rules if not in_v1 or r['name'] in RETENTION_RULES]
        if not rs or key in done:
            continue
        rng.shuffle(rs)
        rs.sort(key=lambda r: r['name'] not in RETENTION_RULES)   # retention first: it is the scarce type
        for r in rs:
            if count[r['name']] >= quotas[r['name']]:
                continue
            new_text = apply_rule(seg['text'], r)
            p = make_pair(seg, new_text, r['change_type'], r['direction'], 'rule', f"rule={r['name']}") if new_text else None
            if p and p['old_sentence'] in used_sentences:
                p = None
            if p:
                pairs.append(p)
                count[r['name']] += 1
                done.add(key)
                break
    return pairs, count


# ---------------------------------------------------------------- 3. scope-changing rewordings
SCOPE_REWORD = re.compile(r'personally identifiable information', re.I)


def is_scope_reword(row):
    return row['source'] == 'paraphrase' and bool(SCOPE_REWORD.search(str(row['old_sentence']))) \
        and not SCOPE_REWORD.search(str(row['new_sentence']))
