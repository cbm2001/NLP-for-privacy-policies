"""Build synth_{train,dev,test}_v2.csv from Cheryl's v1 files.
Set Q1_DIR (folder with synth_*.csv) and SEGMENTS_CSV before calling run(); outputs go to Q1_DIR."""
import os
import random
import re
import sys

import pandas as pd

from textutils import one_sentence_diff, split_sentences  # noqa: E402
from fix_lib import (SEED, NEW_RULES, diversify_location, extra_rule_pairs, is_scope_reword,  # noqa: E402
                     make_pair)
from relabels import (CURATED_DEV_PREFIXES, CURATED_TEST_PREFIXES, HAND_EDITS_TEST, RELABELS)  # noqa: E402

LLAMA = 'llama3.2:latest (Ollama, temperature 0)'
CLAUDE = 'claude-opus-5.5 (hand-written edit)'
RULE_LESS_CAP = {'test': 45, 'train': 150}        # downsample v1 less_protective rule edits so rule != less_protective
Q1_DIR = '.'
SEGMENTS_CSV = 'segments.csv'

COLS = ['pair_id', 'policy_id', 'segment_id', 'split', 'old_text', 'new_text', 'old_sentence', 'new_sentence',
        'change_type', 'direction', 'source', 'model', 'label_source', 'verified', 'annotator', 'notes']

REWORDINGS = [(re.compile(p, re.I), r) for p, r in [
    (r'\bin order to\b', 'to'), (r'\butilize\b', 'use'), (r'\be-mail\b', 'email'), (r'\bprior to\b', 'before'),
    (r'\bin the event that\b', 'if'), (r'\bsubsequent to\b', 'after'), (r'\bat this time\b', 'currently'),
    (r'\bsuch as\b', 'for example'), (r'\bin addition\b', 'also'), (r'\bpurchase\b', 'buy'),
    (r'\bassist\b', 'help'), (r'\bobtain\b', 'get'), (r'\bprovide you with\b', 'give you'),
]]


def reword(text):
    sents = split_sentences(text)
    for i, s in enumerate(sents):
        for rx, r in REWORDINGS:
            if rx.search(s):
                new = rx.sub(r, s, count=1)
                return ' '.join(sents[:i] + [new[0].upper() + new[1:] if s[0].isupper() else new] + sents[i + 1:])
    return None


def build(split, segs, rng):
    v1 = pd.read_csv(os.path.join(Q1_DIR, f'synth_{split}.csv'), keep_default_na=False)
    v1['verified'] = False
    df = v1.copy()
    df['model'] = df['source'].map({'llm': LLAMA, 'rule': 'none (rule)', 'paraphrase': 'none (rule)'})
    df['label_source'] = df['source'].map({'llm': 'generator target (llama3.2)', 'rule': 'rule intent',
                                           'paraphrase': 'rule intent'})
    log = {'v1': len(df)}

    # 1. diversify inserted data types
    df = df.apply(lambda r: diversify_location(r, rng), axis=1)

    # 2. relabel or drop LLM edits (test and dev)
    if split in RELABELS:
        rel = RELABELS[split]
        keep = []
        for i, r in df.iterrows():
            if r['source'] != 'llm':
                keep.append(True); continue
            lab = rel[r['pair_id'][-3:]]
            if lab == 'DROP':
                keep.append(False); continue
            df.at[i, 'change_type'], df.at[i, 'direction'] = lab
            df.at[i, 'label_source'] = 'claude_proposed'
            keep.append(True)
        log['llm_dropped'] = len(df) - sum(keep)
        df = df[keep]

    # 3. drop scope-changing rewordings
    scope = df.apply(is_scope_reword, axis=1)
    log['scope_rewords_dropped'] = int(scope.sum())
    df = df[~scope]

    # 4. downsample v1 less_protective rule edits (test and train)
    if split in RULE_LESS_CAP:
        rl = df[(df.source == 'rule') & (df.direction == 'less_protective')]
        drop = rl.sample(len(rl) - RULE_LESS_CAP[split], random_state=SEED).index if len(rl) > RULE_LESS_CAP[split] else []
        log['rule_less_downsampled'] = len(drop)
        df = df.drop(drop)

    used = set(zip(v1.policy_id, v1.segment_id))
    s = segs[segs.split == split]
    new_rows = []

    # 5. new rule edits (curated for test and dev, all for train)
    pairs, _ = extra_rule_pairs(s, used, {r['name']: 10 ** 6 for r in NEW_RULES}, used_sentences=set(v1.old_sentence))
    prefixes = {'test': CURATED_TEST_PREFIXES, 'dev': CURATED_DEV_PREFIXES}.get(split)
    if prefixes:
        pairs = [p for p in pairs if any(p['old_sentence'].startswith(x) for x in prefixes)]
    for p in pairs:
        p.update(model='none (rule)', label_source='rule intent')
    new_rows += pairs
    log['new_rule_edits'] = len(pairs)

    # 6. hand-written retention edits (test)
    if split == 'test':
        seg_text = {(r.policy_id, r.segment_id): r.text for r in s.itertuples()}
        for pid, sid, old_s, new_s, d in HAND_EDITS_TEST:
            text = ' '.join(split_sentences(seg_text[(pid, sid)]))
            assert old_s in text, (pid, sid)
            p = make_pair({'policy_id': pid, 'segment_id': sid, 'split': split, 'text': text},
                          text.replace(old_s, new_s, 1), 'retention', d, 'llm', 'hand-written retention edit')
            assert p, (pid, sid)
            p.update(model=CLAUDE, label_source='claude_proposed')
            new_rows.append(p)
        log['hand_edits'] = len(HAND_EDITS_TEST)

    # 7. top up rewordings to 25% of the split
    taken = used | {(p['policy_id'], p['segment_id']) for p in new_rows}
    n_subst = (df.change_type != 'none').sum() + sum(p['change_type'] != 'none' for p in new_rows)
    n_none = (df.change_type == 'none').sum()
    want = round(n_subst * 0.25 / 0.75) - n_none
    added = 0
    for seg in s.sample(frac=1, random_state=SEED).itertuples(index=False):
        if added >= want:
            break
        seg = seg._asdict()
        if (seg['policy_id'], seg['segment_id']) in taken:
            continue
        new_text = reword(seg['text'])
        p = make_pair(seg, new_text, 'none', 'neutral_unclear', 'paraphrase', 'reword v2') if new_text else None
        if p:
            p.update(model='none (rule)', label_source='rule intent')
            new_rows.append(p)
            taken.add((seg['policy_id'], seg['segment_id']))
            added += 1
    log['rewordings_added'] = added

    new = pd.DataFrame(new_rows)
    if len(new):
        new.insert(0, 'pair_id', [f'syn2-{split}-{i:05d}' for i in range(len(new))])
    out = pd.concat([df, new], ignore_index=True)
    out['annotator'] = ''
    out['verified'] = False
    out = out[COLS].sample(frac=1, random_state=SEED).reset_index(drop=True)

    # checks
    pids = set(segs.loc[segs.split == split, 'policy_id'])
    assert set(out.policy_id) <= pids, 'pair from another split'
    assert not out.duplicated(['old_text', 'new_text']).any(), 'duplicate pair'
    assert all(one_sentence_diff(a, b) is not None for a, b in zip(out.old_text, out.new_text)), 'not one-sentence diff'
    log['v2'] = len(out)
    return out, log


def run():
    segs = pd.read_csv(SEGMENTS_CSV, keep_default_na=False)
    segs = segs[segs.text.str.len() > 0]
    rng = random.Random(SEED)
    outs = {}
    for split in ['test', 'dev', 'train']:
        out, log = build(split, segs, rng)
        out.to_csv(os.path.join(Q1_DIR, f'synth_{split}_v2.csv'), index=False)
        print(split, log)
        outs[split] = out
    return outs


if __name__ == '__main__':
    sys.path.insert(0, 'src')
    run()
