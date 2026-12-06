"""Read the checked OTA labels back from real_test_check (tabs sneha, sneha-2) into real_test_gold.csv.
Rows whose notes start with 'drop' are removed. LLM pre-labels are kept in llm_label / llm_direction.
Also fixes the repo name in source_url (contri-versions -> contrib-versions) in test and silver."""
import pandas as pd

x = pd.ExcelFile('cur4.xlsx')
chk = pd.concat([x.parse(t, dtype=str).fillna('') for t in ['sneha', 'sneha-2']], ignore_index=True)
assert chk.pair_id.is_unique and (chk.labeler != '').all()
chk['drop'] = chk.notes.str.strip().str.lower().str.startswith('drop')

t = pd.read_csv('real_test_v2.csv', keep_default_na=False, dtype=str)
lab = chk.set_index('pair_id')
t['change_type'] = t.pair_id.map(lab.change_type)
t['direction'] = t.pair_id.map(lab.direction)
t['substantive'] = t.pair_id.map(lab.substantive)
t['notes'] = t.pair_id.map(lab.notes)
t['unsure'] = t.pair_id.map(lab.unsure)
t['annotator'] = t.pair_id.map(lab.labeler)
t['verified'] = True
t['label_source'] = 'human'
t['source_url'] = t.pair_id.map(lab.source_url)
dropped = t[t.pair_id.map(lab['drop'])]
gold = t[~t.pair_id.map(lab['drop'])].reset_index(drop=True)

ok = ((gold.substantive == 'no') == (gold.change_type == 'none')) & \
     ((gold.change_type != 'none') | (gold.direction == 'neutral_unclear'))
assert ok.all(), gold[~ok][['pair_id', 'substantive', 'change_type', 'direction']]
gold.to_csv('real_test_gold.csv', index=False)
dropped[['pair_id', 'company', 'notes']].to_csv('real_test_dropped.csv', index=False)

s = pd.read_csv('real_silver_train_v2.csv', keep_default_na=False, dtype=str)
s['source_url'] = s.source_url.str.replace('/contri-versions/', '/contrib-versions/', regex=False)
s.to_csv('real_silver_train_v2.csv', index=False)

print(f'gold {len(gold)} pairs from {gold.company.nunique()} companies; dropped {len(dropped)}')
print('substantive', gold.substantive.value_counts().to_dict())
print('type', gold.change_type.value_counts().to_dict())
print('direction', gold.direction.value_counts().to_dict())
print('human label == LLM label:', round((gold.change_type == gold.llm_label).mean(), 2),
      '| LLM called a cosmetic change substantive:', int(((gold.change_type == 'none') & (gold.llm_label != 'none')).sum()))
print(gold.groupby('sector').size().to_dict())
