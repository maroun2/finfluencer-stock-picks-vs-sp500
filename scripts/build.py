"""Turn the downloads in TMP into channels.csv and left-out.csv. Used by refresh.sh."""
import csv
import json
import sys
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

CALL_COLUMNS = ("channel,channel_page,date,ticker,direction,entry_date,exit_or_asof_date,"
                "status,return,spy_return,excess,video_url")
REASONS = ["coin", "name", "symbol", "stale", "extreme", "break"]

tmp, base = Path(sys.argv[1]), sys.argv[2]


def pct(v, places):
    if v is None:
        return ""
    q = Decimal(1).scaleb(-places)
    return str((Decimal(repr(v)) * 100).quantize(q, rounding=ROUND_HALF_UP))


def write(name, rows):
    with open(tmp / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


with open(tmp / "calls.csv", newline="", encoding="utf-8") as f:
    header = f.readline().strip()
    if header != CALL_COLUMNS:
        sys.exit(f"calls.csv columns changed: {header}")
    per_channel = Counter(r["channel"] for r in csv.DictReader(f, fieldnames=header.split(",")))

channels = json.loads((tmp / "channels.json").read_text(encoding="utf-8"))["channels"]
summary, left = [], []
for c in channels:
    t = c.get("track_record") or {}
    n = t.get("n") or 0
    if n != per_channel.get(c["name"], 0):
        sys.exit(f"{c['name']}: API says {n} calls, calls.csv has {per_channel.get(c['name'], 0)}")
    out = t.get("excluded") or {}
    if set(out) - set(REASONS):
        sys.exit(f"new left-out reason {sorted(set(out) - set(REASONS))}: add it to build.py and summary.py")
    left.append({
        "name": c["name"], "slug": c["slug"], "priced_calls": n,
        "left_out": sum(out.values()), **{f"left_out_{r}": out.get(r, 0) for r in REASONS},
        "coverage": t.get("coverage_status") or "",
    })
    if not n:
        continue  # no priced calls, not in the report
    summary.append({
        "name": c["name"],
        "slug": c["slug"],
        "priced_calls": n,
        "beat_spy_pct": pct(t.get("hit_rate"), 0),
        "avg_vs_spy_pct": pct(t.get("alpha"), 1),
        "median_vs_spy_pct": pct(t.get("median_excess"), 1),
        "few_calls": "true" if n < 20 else "false",
        "as_of": t.get("as_of") or "",
        "page_url": base + c["page_url"],
    })
if sum(per_channel.values()) != sum(r["priced_calls"] for r in summary):
    sys.exit("calls.csv has calls of a channel that the API does not list")
# The API gives no rates under 20 calls; those cells stay empty and the rows go last.
summary.sort(key=lambda r: (not r["avg_vs_spy_pct"], -float(r["avg_vs_spy_pct"] or 0), r["name"]))
left.sort(key=lambda r: (-r["left_out"], r["name"]))
write("channels.csv", summary)
write("left-out.csv", left)
