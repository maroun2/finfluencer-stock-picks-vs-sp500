"""How many SPY returns miss dividends?  python3 scripts/spy.py DIR

Reads DIR/calls.csv, asks the price source for SPY, and writes DIR/spy-reference.csv (SPY's
return for every pair of dates used, with and without dividends) and one line in
DIR/spy-gap-log.csv. refresh.sh runs it; summary.py counts from these files without network.
"""
import bisect
import csv
import io
import json
import statistics
import subprocess
import sys
import urllib.request
from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

FIRST = "b749776"  # the first published version
TOL = 0.001        # 0.1 point: above the rounding of calls.csv, below one SPY dividend
URL = "https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1=1325376000&period2={}&interval=1d&events=div"
LOG_COLUMNS = ["checked_on", "data_as_of", "state", "rows", "short", "open_short", "closed_short", "min_points",
               "max_points", "closed_lower", "closed_higher", "beat_pct", "avg_points", "median_points"]


def first_version(root):
    p = subprocess.run(["git", "-C", str(root), "show", f"{FIRST}:data/calls.csv"],
                       capture_output=True, encoding="utf-8")
    if p.returncode:
        sys.exit(f"cannot read the first version from git history (commit {FIRST}): use a full clone\n{p.stderr}")
    return list(csv.DictReader(io.StringIO(p.stdout)))


def fetch():
    req = urllib.request.Request(URL.format(int(datetime.now(timezone.utc).timestamp()) + 86400),
                                 headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)["chart"]["result"][0]
    days = [datetime.fromtimestamp(t, timezone.utc).date().isoformat() for t in res["timestamp"]]
    close = res["indicators"]["quote"][0]["close"]
    adj = res["indicators"]["adjclose"][0]["adjclose"]
    return {d: (c, a) for d, c, a in zip(days, close, adj) if c and a}


def reference(windows, prices):
    """Same dates as Alphacord: first close on or after entry, last close on or before exit."""
    days = sorted(prices)
    if max(exit_ for _, exit_ in windows) > days[-1]:
        sys.exit(f"the price source ends on {days[-1]}, before the data does: try again later")
    out = []
    for entry, exit_ in sorted(windows):
        i, j = bisect.bisect_left(days, entry), bisect.bisect_right(days, exit_) - 1
        if i >= len(days) or j <= i or (date.fromisoformat(exit_) - date.fromisoformat(days[j])).days > 5:
            sys.exit(f"no SPY price for {entry} to {exit_}: nothing measured")
        (c0, a0), (c1, a1) = prices[days[i]], prices[days[j]]
        out.append({"entry_date": entry, "exit_or_asof_date": exit_,
                    "with_dividends": f"{a1 / a0 - 1:.5f}", "price_only": f"{c1 / c0 - 1:.5f}"})
    return out


def points(v):
    """A gap in points, two decimals, rounded half up (0.245 is 0.25)."""
    return str(v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def measure(calls, ref):
    """Count the rows whose spy_return is below the return with dividends."""
    ref = {(r["entry_date"], r["exit_or_asof_date"]): (Decimal(r["with_dividends"]), Decimal(r["price_only"]))
           for r in ref}
    tol = Decimal(str(TOL))
    short, other, telling, price_like = [], 0, 0, 0
    for r in calls:
        k = r["entry_date"], r["exit_or_asof_date"]
        if k not in ref:
            sys.exit(f"spy-reference.csv has no line for {k}: run scripts/refresh.sh")
        full, price = ref[k]
        got = Decimal(r["spy_return"])
        if full - price > 2 * tol:  # a row where the two readings differ
            telling += 1
            price_like += abs(got - price) <= tol
        if abs(got - full) <= tol:
            continue
        if got < full and got >= price - tol:
            short.append((100 * (full - got), r["status"]))
        else:
            other += 1
    return {"rows": len(calls), "short": len(short),
            "open_short": sum(s == "open" for _, s in short),
            "closed_short": sum(s != "open" for _, s in short),
            "min": points(min((g for g, _ in short), default=Decimal(0))),
            "max": points(max((g for g, _ in short), default=Decimal(0))),
            "other": other, "price_only": telling > 0 and price_like > 0.8 * telling}


def state(m):
    """gap: some SPY returns miss dividends. repaired: none does. price-only: they were taken out."""
    return "price-only" if m["price_only"] else "gap" if m["short"] else "repaired"


def closed_changes(old, new):
    """Closed calls of the first version whose stock return is now lower, or higher."""
    now = {(r["video_url"], r["ticker"]): r for r in new}
    diffs = [float(now[k]["return"]) - float(r["return"]) for r in old
             if r["status"] == "closed_12m" and (k := (r["video_url"], r["ticker"])) in now]
    return sum(d < -0.0005 for d in diffs), sum(d > 0.0005 for d in diffs)


def write(path, rows, columns):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    folder, root = Path(sys.argv[1]), Path(__file__).resolve().parent.parent
    calls = list(csv.DictReader((folder / "calls.csv").open(encoding="utf-8")))
    old = first_version(root)
    ref = reference({(r["entry_date"], r["exit_or_asof_date"]) for r in calls + old}, fetch())
    write(folder / "spy-reference.csv", ref, list(ref[0]))

    m = measure(calls, ref)
    lower, higher = closed_changes(old, calls)
    excess = [float(r["excess"]) for r in calls]
    line = dict(zip(LOG_COLUMNS, map(str, [
        datetime.now(timezone.utc).date().isoformat(), max(r["exit_or_asof_date"] for r in calls),
        state(m), m["rows"], m["short"], m["open_short"], m["closed_short"], m["min"], m["max"],
        lower, higher, f"{100 * sum(v > 0 for v in excess) / len(excess):.1f}",
        f"{100 * statistics.fmean(excess):.2f}", f"{100 * statistics.median(excess):.2f}"])))
    log = folder / "spy-gap-log.csv"
    rows = list(csv.DictReader(log.open(encoding="utf-8"))) if log.exists() else []
    if not rows or {**rows[-1], "checked_on": ""} != {**line, "checked_on": ""}:
        rows.append(line)
    write(log, rows, LOG_COLUMNS)
    print(f"SPY: {m['short']} of {m['rows']} rows short of dividends ({m['open_short']} open, "
          f"{m['closed_short']} closed, {m['min']} to {m['max']} points), {m['other']} differ otherwise")


if __name__ == "__main__":
    main()
