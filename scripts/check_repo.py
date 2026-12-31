"""Check demo data and source syntax without calling models."""
import ast
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for file in (ROOT / 'src').glob('*.py'):
    ast.parse(file.read_text(encoding='utf-8-sig'), filename=str(file))
spec = importlib.util.spec_from_file_location('demo_app', ROOT / 'demo/app.py')
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)
data = app.payload()
assert len(data['revisions']) == 127
assert len(data['summaries']) == 50
for row in data['revisions']:
    for name, pred in row['predictions'].items():
        assert pred.get('pair_id') == row['pair_id'], (name, row['pair_id'])
        assert all(k in pred for k in ['substantive', 'change_type', 'direction'])
for row in data['summaries']:
    for label in ['unsupported_claim', 'omission', 'specificity_kept']:
        assert row['human'][label] in ['yes', 'no', 'na']
        assert row['judge'][label] in ['yes', 'no', 'na']
print('Checked source syntax, 127 revision joins and 50 summary joins.')
