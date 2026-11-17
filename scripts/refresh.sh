#!/usr/bin/env bash
# Re-download the call-level CSV and rebuild the channel summary from the live site.
# Needs curl and python3. Run from anywhere: scripts/refresh.sh
set -euo pipefail

BASE="https://alphacord.io"
DATA="$(cd "$(dirname "$0")/.." && pwd)/data"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

curl -fsS -o "$TMP/calls.csv" "$BASE/research/finfluencers-vs-sp500/calls.csv"
curl -fsS -o "$TMP/channels.json" "$BASE/api/public/channels"

python3 -I - "$TMP/channels.json" "$TMP/channels.csv" "$BASE" <<'PY'
import csv, json, sys
from decimal import Decimal, ROUND_HALF_UP

src, dst, base = sys.argv[1:4]

def pct(v, places):
    if v is None:
        return ""
    q = Decimal(1).scaleb(-places)
    return str((Decimal(repr(v)) * 100).quantize(q, rounding=ROUND_HALF_UP))

rows = []
for c in json.load(open(src))["channels"]:
    t = c.get("track_record") or {}
    if not t.get("n"):
        continue  # no priced calls, not in the report
    rows.append({
        "name": c["name"],
        "slug": c["slug"],
        "priced_calls": t["n"],
        "beat_spy_pct": pct(t.get("hit_rate"), 0),
        "avg_vs_spy_pct": pct(t.get("alpha"), 1),
        "median_vs_spy_pct": pct(t.get("median_excess"), 1),
        "few_calls": "true" if t["n"] < 20 else "false",
        "as_of": t.get("as_of") or "",
        "page_url": base + c["page_url"],
    })
rows.sort(key=lambda r: -float(r["avg_vs_spy_pct"]))
with open(dst, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
PY

mv "$TMP/calls.csv" "$DATA/calls.csv"
mv "$TMP/channels.csv" "$DATA/channels.csv"
echo "calls.csv: $(($(wc -l < "$DATA/calls.csv") - 1)) rows; channels.csv: $(($(wc -l < "$DATA/channels.csv") - 1)) channels"
