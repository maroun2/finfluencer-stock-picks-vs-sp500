#!/usr/bin/env python3
"""Write README.md and the list of removed calls from the files in this repo.

    python3 scripts/summary.py          write both
    python3 scripts/summary.py --check  fail when either differs from the data

The first version of data/calls.csv is read from git history, so this needs a full clone.
"""
import csv
import io
import statistics
import subprocess
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent.parent
FIRST = "b749776"            # the first published version
FIRST_DAY = "2026-11-09"     # its "data as of" date
REASON_DAY = "2026-12-24"    # when the reasons of the first removed list were recorded
REMOVED = ROOT / "data" / f"removed-since-{FIRST_DAY}.csv"
MIN_CALLS = 20
REASONS = {  # words of https://alphacord.io/corrections/
    "name": "the name in the video does not match the ticker, or we could not tell",
    "coin": "about a crypto coin (we score shares and funds, not coins)",
    "symbol": "a ticker that was reused, renamed or delisted, or that we could not verify",
    "stale": "prices stop before the end of the holding period",
    "extreme": "a result above +200% or below −80% that we have not checked yet",
    "break": "a price jump that looks like a data error",
    "unknown": "unknown",
}


def rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def read(path):
    return rows((ROOT / path).read_text(encoding="utf-8"))


def first_version():
    p = subprocess.run(["git", "-C", str(ROOT), "show", f"{FIRST}:data/calls.csv"],
                       capture_output=True, encoding="utf-8")
    if p.returncode:
        sys.exit(f"cannot read the first version from git history (commit {FIRST}): use a full clone\n{p.stderr}")
    return rows(p.stdout)


def key(r):
    return r["video_url"], r["ticker"]


def day(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%b %Y}"


def num(n):
    return f"{n:,}"


def signed(v, places=1):
    s = f"{v:+.{places}f}"
    if float(s) == 0:
        return f"{0:.{places}f}"
    return s.replace("-", "−")


def stats(calls):
    x = [float(r["excess"]) for r in calls]
    return {"n": len(x), "beat": 100 * sum(v > 0 for v in x) / len(x),
            "avg": 100 * statistics.fmean(x), "med": 100 * statistics.median(x)}


def by_channel(calls):
    out = {}
    for r in calls:
        out.setdefault(r["channel"], []).append(r)
    return out


def removed_list(old, new):
    """Calls of the first version that the live data no longer has. Recorded reasons are kept."""
    known = {key(r): r for r in read(REMOVED.relative_to(ROOT))} if REMOVED.exists() else {}
    have = {key(r) for r in new}
    out = []
    for r in old:
        if key(r) in have:
            continue
        k = known.get(key(r), {})
        out.append({
            **{c: r[c] for c in ("channel", "channel_page", "date", "ticker", "direction", "entry_date",
                                 "exit_or_asof_date", "status")},
            "old_return": r["return"], "old_spy_return": r["spy_return"], "old_excess": r["excess"],
            "video_url": r["video_url"],
            "reason": k.get("reason") or "unknown",
            "reason_recorded": k.get("reason_recorded", ""),
        })
    return out


def as_csv(table):
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(table)
    return f.getvalue()


def channel_table(chs):
    out = ["| Channel | Priced calls | Beat SPY | Average vs SPY | Median vs SPY |", "|---|--:|--:|--:|--:|"]
    for c in chs:
        out.append(f"| [{c['name']}]({c['page_url']}) | {num(int(c['priced_calls']))} | {c['beat_spy_pct']}% | "
                   f"{signed(float(c['avg_vs_spy_pct']))}% | {signed(float(c['median_vs_spy_pct']))}% |")
    return "\n".join(out)


def build():
    old, new = first_version(), read("data/calls.csv")
    channels, left = read("data/channels.csv"), read("data/left-out.csv")
    removed = removed_list(old, new)

    # The files must agree with each other.
    per, per_old = by_channel(new), by_channel(old)
    if {c["name"]: int(c["priced_calls"]) for c in channels} != {k: len(v) for k, v in per.items()}:
        sys.exit("channels.csv and calls.csv disagree on the number of calls")
    for c in channels:
        s = stats(per[c["name"]])
        if not c["avg_vs_spy_pct"]:
            if int(c["priced_calls"]) >= MIN_CALLS:
                sys.exit(f"{c['name']}: no rates in channels.csv for {c['priced_calls']} calls")
            continue
        for col, v in (("avg_vs_spy_pct", s["avg"]), ("median_vs_spy_pct", s["med"])):
            if abs(float(c[col]) - v) > 0.11:  # calls.csv is rounded to 4 decimals
                sys.exit(f"{c['name']}: {col} is {c[col]} in channels.csv, {v:.2f} from calls.csv")
        # A call just above or below SPY shows as excess 0.0000, so the beat rate has a range.
        maybe = sum(float(r["excess"]) == 0 and r["ticker"] != "SPY" for r in per[c["name"]])
        high = s["beat"] + 100 * maybe / s["n"]
        if not s["beat"] - 0.51 <= float(c["beat_spy_pct"]) <= high + 0.51:
            sys.exit(f"{c['name']}: beat_spy_pct is {c['beat_spy_pct']} in channels.csv, "
                     f"{s['beat']:.2f} to {high:.2f} from calls.csv")

    now, then = stats(new), stats(old)
    eligible = [c for c in channels if int(c["priced_calls"]) >= MIN_CALLS]
    eligible_old = [k for k, v in per_old.items() if len(v) >= MIN_CALLS]
    worse = sum(stats(per[c["name"]])["beat"] < 50 for c in eligible)
    med_up = sum(stats(per[c["name"]])["med"] > 0 for c in eligible)
    spy = sum(r["ticker"] == "SPY" for r in new)
    worse_no_spy = sum(stats([r for r in per[c["name"]] if r["ticker"] != "SPY"])["beat"] < 50 for c in eligible)
    best = sorted(eligible, key=lambda c: -float(c["avg_vs_spy_pct"]))[:5]
    worst = sorted(eligible, key=lambda c: float(c["avg_vs_spy_pct"]))[:5]
    skew = [c["name"] for c in best if float(c["median_vs_spy_pct"]) < 0]

    old_keys, new_keys = {key(r) for r in old}, {key(r): r for r in new}
    added = [r for r in new if key(r) not in old_keys]
    added_before = sum(r["date"] <= FIRST_DAY for r in added)
    closed_changed = [(r, new_keys[key(r)]) for r in old
                      if r["status"] == "closed_12m" and key(r) in new_keys
                      and abs(float(r["return"]) - float(new_keys[key(r)]["return"])) > 0.0005]
    lower = sum(float(b["return"]) < float(a["return"]) for a, b in closed_changed)

    # The dividend text holds only while prices are adjusted: SPY's price alone rose under 22% here.
    if any(float(r["spy_return"]) < 0.22 for r in new
           if (r["entry_date"], r["exit_or_asof_date"]) == ("2012-08-07", "2013-08-07")):
        sys.exit("returns no longer include dividends: fix the text in readme.tmpl")

    no_spy = (f"Without them the count stays {worse_no_spy} channels." if worse_no_spy == worse else
              f"Without them, {worse_no_spy} channels, not {worse}, had fewer than half of their calls beat SPY.")
    closed_text = ""
    if closed_changed:
        n_changed = len(closed_changed)
        closed_text = (f"- {n_changed} calls that had already closed show another stock return "
                       f"({'all' if lower == n_changed else lower} of them lower). We have not found out why.")
    why = Counter(r["reason"] for r in removed)
    coin_keys = {(r["video_url"], r["ticker"]) for r in removed if r["reason"] == "coin"}
    coins = stats([r for r in old if key(r) in coin_keys])
    no_coins = stats([r for r in old if key(r) not in coin_keys])
    if not coins["avg"] < then["avg"] < no_coins["avg"]:
        sys.exit("leaving out coins no longer raises the average: fix the text in readme.tmpl")
    reason_table = "\n".join(["| Calls | `reason` | Meaning |", "|--:|---|---|"] + [
        f"| {num(n)} | `{k}` | {REASONS[k]} |" for k, n in why.most_common()])
    tickers = Counter(r["ticker"] for r in removed).most_common(4)

    total_left = sum(int(c["left_out"]) for c in left)
    as_of = max(r["exit_or_asof_date"] for r in new)
    top = max(per, key=lambda k: len(per[k]))
    compare = "\n".join([
        f"| | First version, {day(FIRST_DAY)} (wrong) | Now, {day(as_of)} |", "|---|--:|--:|",
        f"| Calls | {num(then['n'])} | {num(now['n'])} |",
        f"| Channels with a priced call | {len(per_old)} | {len(per)} |",
        f"| Channels with {MIN_CALLS} or more calls | {len(eligible_old)} | {len(eligible)} |",
        f"| Calls that beat SPY | {then['beat']:.1f}% | {now['beat']:.1f}% |",
        f"| Average vs SPY, points | {signed(then['avg'], 2)} | {signed(now['avg'], 2)} |",
        f"| Median vs SPY, points | {signed(then['med'], 2)} | {signed(now['med'], 2)} |",
    ])

    values = dict(
        as_of=day(as_of), as_of_iso=as_of, year=as_of[:4],
        downloaded=day((ROOT / "data" / "downloaded.txt").read_text().strip()),
        first_day=day(FIRST_DAY), first_commit=FIRST,
        n=num(now["n"]), channels=len(per), tracked=len(left),
        first_call=day(min(r["date"] for r in new)), last_call=day(max(r["date"] for r in new)),
        beat=f"{now['beat']:.0f}", median=signed(now["med"]), average=signed(now["avg"]),
        eligible=len(eligible), worse=worse, med_up=med_up, spy=num(spy), no_spy=no_spy,
        min_calls=MIN_CALLS, best=channel_table(best), worst=channel_table(worst),
        skew=(f"{' and '.join(skew)} {'has' if len(skew) == 1 else 'have'} a high average and a negative median: "
              "a few big winners carry the average, the typical call trailed SPY. " if skew else ""),
        compare=compare, removed=num(len(removed)), removed_file=REMOVED.name, reason_table=reason_table,
        top_tickers=", ".join(f"{t} {n}" for t, n in tickers),
        total_left=num(total_left), left_channels=sum(int(c["left_out"]) > 0 for c in left),
        coins=num(coins["n"]), coins_avg=signed(coins["avg"], 2), then_avg=signed(then["avg"], 2),
        no_coins_avg=signed(no_coins["avg"], 2),
        added=num(len(added)), added_before=num(added_before),
        added_new_channels=num(sum(r["channel"] not in per_old for r in added)),
        closed_text=closed_text,
        open=num(sum(r["status"] == "open" for r in new)),
        open_pct=f"{100 * sum(r['status'] == 'open' for r in new) / now['n']:.0f}",
        closed=num(sum(r["status"] == "closed_12m" for r in new)),
        top_name=top, top_n=num(len(per[top])), top_pct=f"{100 * len(per[top]) / now['n']:.0f}",
        partial=sum(c["coverage"] == "partial" and int(c["priced_calls"]) > 0 for c in left),
    )
    readme = Template((ROOT / "scripts" / "readme.tmpl").read_text(encoding="utf-8")).substitute(values)
    return {ROOT / "README.md": readme, REMOVED: as_csv(removed)}


def main():
    out = build()
    if "--check" in sys.argv[1:]:
        bad = [p.name for p, text in out.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        if bad:
            sys.exit(f"CHECK FAILED, differs from the data: {', '.join(bad)} (run scripts/summary.py)")
        print(f"CHECK OK: {', '.join(p.name for p in out)} match the data")
        return
    for p, text in out.items():
        p.write_text(text, encoding="utf-8")
        print(f"wrote {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
