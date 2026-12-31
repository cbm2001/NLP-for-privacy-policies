"""Serve the saved experiment explorer using Python's standard library."""
import argparse
import csv
import json
import gzip
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]


def read_csv(relative):
    with (ROOT / relative).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def payload():
    predictions = {}
    for name, file in {
        "Keyword rules": "results/m1/q1_predictions/keyword__real.csv",
        "Qwen": "results/m2/q1_predictions/qwen__few_shot__real.csv",
        "RoBERTa": "results/m2/q1_predictions/roberta__v3__s42__real.csv",
    }.items():
        predictions[name] = {r["pair_id"]: r for r in read_csv(file)}
    revisions = read_csv("processed/q1/real_test_gold.csv")
    for row in revisions:
        row["predictions"] = {name: pred.get(row["pair_id"], {}) for name, pred in predictions.items()}
    gold = {r["clause_id"]: r for r in read_csv("results/m3/faithfulness_gold.csv")}
    judge = {r["clause_id"]: r for r in read_csv("results/m3/judge_labels.csv")}
    summaries = read_csv("results/m3/summaries.csv")
    for row in summaries:
        row["human"] = gold.get(row["clause_id"], {})
        row["judge"] = judge.get(row["clause_id"], {})
    return {"revisions": revisions, "summaries": summaries}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/examples":
            data = payload()
            catalog = {"revisions": [{k: r.get(k, "") for k in ["pair_id", "company", "change_type"]} for r in data["revisions"]],
                       "summaries": [{k: r[k] for k in ["clause_id", "field"]} for r in data["summaries"]]}
            body = json.dumps(catalog, ensure_ascii=False).encode("utf-8")
            content_type = "application/json; charset=utf-8"
        elif self.path.startswith('/api/revisions/') or self.path.startswith('/api/summaries/'):
            group, identifier = self.path.split('/')[-2:]
            key = 'pair_id' if group == 'revisions' else 'clause_id'
            record = next((r for r in payload()[group] if r[key] == identifier), None)
            if record is None:
                self.send_error(404)
                return
            body = json.dumps(record, ensure_ascii=False).encode('utf-8')
            content_type = 'application/json; charset=utf-8'
        elif self.path in ("/", "/index.html"):
            body = (ROOT / "demo/index.html").read_bytes()
            content_type = "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
        compressed = 'gzip' in self.headers.get('Accept-Encoding', '')
        if compressed:
            body = gzip.compress(body)
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Vary", "Accept-Encoding")
        if compressed:
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8501)
    args = parser.parse_args()
    payload()  # Fail early if a required results file is missing.
    print(f"Open http://127.0.0.1:{args.port} (Ctrl+C stops the demo)", flush=True)
    try:
        ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
