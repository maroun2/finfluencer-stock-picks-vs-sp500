#!/usr/bin/env bash
# One command: download the live data, rebuild the derived files and README.md, check them.
# Needs curl, python3 and a full git clone (the first version of calls.csv is read from history).
# Read the "Dividends" or "Second repair" paragraph of README.md before you publish.
# Run from anywhere: scripts/refresh.sh
set -euo pipefail

BASE="${BASE:-https://alphacord.io}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# The site rebuilds several times an hour, so the two downloads can come from different builds.
for try in 1 2 3; do
  curl -fsS -o "$TMP/calls.csv" "$BASE/research/finfluencers-vs-sp500/calls.csv"
  curl -fsS -o "$TMP/channels.json" "$BASE/api/public/channels"
  if python3 -I "$ROOT/scripts/build.py" "$TMP" "$BASE"; then break; fi
  [ "$try" = 3 ] && { echo "download failed the checks three times, nothing changed" >&2; exit 1; }
  sleep 60
done

# Measure how many SPY returns miss dividends. If this fails, nothing is changed.
if [ -f "$ROOT/data/spy-gap-log.csv" ]; then cp "$ROOT/data/spy-gap-log.csv" "$TMP/"; fi
python3 -I "$ROOT/scripts/spy.py" "$TMP"

cp "$TMP/calls.csv" "$TMP/channels.csv" "$TMP/left-out.csv" "$TMP/spy-reference.csv" "$TMP/spy-gap-log.csv" "$ROOT/data/"
date -u +%F > "$ROOT/data/downloaded.txt"

python3 -I "$ROOT/scripts/summary.py"
python3 -I "$ROOT/scripts/summary.py" --check

# The method text in README.md is written by hand. Say so when the live page changes.
curl -fsS "$BASE/legal/methodology/" | python3 -I -c '
import html, re, sys
s = re.sub(r"(?s)<(script|style)\b.*?</\1>", "", sys.stdin.read())
s = re.search(r"(?s)<main\b.*?</main>", s)
s = html.unescape(re.sub(r"<[^>]+>", "\n", s.group(0)))
print("\n".join(" ".join(l.split()) for l in s.splitlines() if l.strip()))' > "$TMP/method.txt"
if ! cmp -s "$TMP/method.txt" "$ROOT/scripts/methodology-seen.txt"; then
  echo "WARNING: $BASE/legal/methodology/ differs from scripts/methodology-seen.txt."
  echo "         Read the difference, fix scripts/readme.tmpl, then store the new text there:"
  diff "$ROOT/scripts/methodology-seen.txt" "$TMP/method.txt" || true
  cp "$TMP/method.txt" "$ROOT/scripts/methodology-new.txt"
fi
