"""Clean the OTA Q1 files.
1. Google services share one privacy policy, so they are one company group: Google, Google Ads, Gmail, YouTube,
   AdSense, Google Analytics. Test keeps AdSense and Google Analytics; the Google group is removed from silver.
2. Exact duplicate pairs in test (the same Google sentence under two services) are dropped.
3. ota_companies.csv is rebuilt from the companies actually used."""
import pandas as pd

GOOGLE = {'Google', 'Google Ads', 'Gmail', 'YouTube', 'AdSense', 'Google Analytics'}
t = pd.read_csv('real_test.csv', keep_default_na=False, dtype=str)
s = pd.read_csv('real_silver_train.csv', keep_default_na=False, dtype=str)
for d in (t, s):
    d['company_group'] = d['company'].where(~d['company'].isin(GOOGLE), 'Google')

n_t, n_s = len(t), len(s)
t = t.drop_duplicates(['old_sentence', 'new_sentence'], keep='first').reset_index(drop=True)
s = s[~s['company_group'].isin(set(t['company_group']))].reset_index(drop=True)
assert not set(t.company_group) & set(s.company_group)
print(f'test {n_t} -> {len(t)}; silver {n_s} -> {len(s)}')

rows = []
for role, d in [('gold_test', t), ('silver_train', s)]:
    g = d.groupby(['company', 'company_group', 'sector', 'doc_type']).agg(
        pairs=('pair_id', 'size'), old_date=('old_date', 'min'), new_date=('new_date', 'max')).reset_index()
    g['role'] = role
    rows.append(g)
comp = pd.concat(rows, ignore_index=True)
t.to_csv('real_test_v2.csv', index=False)
s.to_csv('real_silver_train_v2.csv', index=False)
comp.to_csv('ota_companies_v2.csv', index=False)
print(comp.groupby('role').agg(companies=('company', 'nunique'), groups=('company_group', 'nunique'), pairs=('pairs', 'sum')))
print(t.sector.value_counts().to_dict())
