"""Capture the saved demo in an isolated headless browser with a temporary profile."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', help='Path to an installed Edge or Chromium executable')
    args = parser.parse_args()
    candidates = [args.browser, shutil.which('msedge'), shutil.which('chromium'),
                  shutil.which('chromium-browser')]
    if os.name == 'nt':
        candidates += [str(Path(os.environ.get('PROGRAMFILES(X86)', 'C:/Program Files (x86)')) /
                           'Microsoft/Edge/Application/msedge.exe')]
    browser = next((p for p in candidates if p and Path(p).is_file()), None)
    if not browser:
        raise RuntimeError('Edge or Chromium was not found. Supply its path with --browser.')
    spec = importlib.util.spec_from_file_location('demo_app', ROOT / 'demo/app.py')
    app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(app)
    encoded = json.dumps(app.payload(), ensure_ascii=True).replace('<', '\\u003c')
    loader = '''<script>const savedData=DATA;
window.fetch=async function(url){let value=savedData;
if(url!='/api/examples'){let parts=url.split('/');let group=parts[2],id=decodeURIComponent(parts[3]);
value=savedData[group].find(r=>(group==='revisions'?r.pair_id:r.clause_id)===id)}
return {ok:!!value,json:async()=>value}};</script>'''.replace('DATA', encoded, 1)
    html = (ROOT / 'demo/index.html').read_text(encoding='utf8').replace('<script>', loader + '<script>', 1)
    output = ROOT / 'docs/screenshots'
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='nlp-demo-capture-') as tmp:
        source = Path(tmp) / 'demo.html'
        source.write_text(html, encoding='utf8')
        for tab, example, name in [('q1', 'real-00126', 'q1-policy-revision.png'),
                                   ('q2', 'sum-047', 'q2-summary-review.png')]:
            target = output / name
            command = [browser, '--headless', '--disable-gpu', '--no-first-run',
                       f'--user-data-dir={Path(tmp) / tab}', '--window-size=1440,1150',
                       '--force-device-scale-factor=1', '--virtual-time-budget=8000',
                       f'--screenshot={target}', source.as_uri() + f'?tab={tab}&example={example}']
            subprocess.run(command, check=True, timeout=90)
            if not target.is_file() or target.read_bytes()[:8] != b'\x89PNG\r\n\x1a\n':
                raise RuntimeError(f'Browser produced no PNG at {target}. Check local browser execution permissions.')
            print(target)


if __name__ == '__main__':
    main()
