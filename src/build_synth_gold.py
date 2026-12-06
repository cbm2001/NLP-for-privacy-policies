"""Read the checked synthetic test labels (synth_test_check, verify tab) into synth_test_gold.csv."""
import pandas as pd
v = pd.read_excel('synth_check.xlsx', sheet_name='verify', dtype=str).fillna('')
assert v.pair_id.is_unique and (v.labeler != '').all()
v['drop'] = v.notes.str.strip().str.lower().str.startswith('drop')
s = pd.read_csv('synth_test_v2.csv', keep_default_na=False, dtype=str)
lab = v.set_index('pair_id')
s['proposed_change_type'], s['proposed_direction'] = s['change_type'], s['direction']
for c in ['change_type', 'direction', 'notes', 'unsure']:
    s[c] = s.pair_id.map(lab[c])
s['substantive'] = s.pair_id.map(lab.substantive)
s['annotator'] = s.pair_id.map(lab.labeler)
s['verified'], s['label_source'] = True, 'human'
dropped = s[s.pair_id.map(lab['drop'])]
gold = s[~s.pair_id.map(lab['drop'])].reset_index(drop=True)
ok = ((gold.substantive == 'no') == (gold.change_type == 'none')) & ((gold.change_type != 'none') | (gold.direction == 'neutral_unclear'))
assert ok.all(), gold[~ok][['pair_id', 'substantive', 'change_type', 'direction']].values.tolist()
gold.to_csv('synth_test_gold.csv', index=False)
print(f'gold {len(gold)}; dropped {len(dropped)}')
print(pd.crosstab(gold.source, gold.direction))
print('type', gold.change_type.value_counts().to_dict())
print('prefilled label kept:', round(((gold.change_type == gold.proposed_change_type) & (gold.direction == gold.proposed_direction)).mean(), 2))
