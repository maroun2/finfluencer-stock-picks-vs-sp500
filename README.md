<!-- Written by scripts/summary.py from scripts/readme.tmpl. Edit the template, not this file. -->
# Finance YouTubers vs the S&P 500

Buy calls that Alphacord's software extracted from YouTube investing channels, each compared with holding SPY over the same dates.

Data as of **23 Dec 2026**, downloaded 24 Dec 2026. The first version of this data set (9 Nov 2026) had wrong numbers, see [Corrections](#corrections).

## Findings

- 17,133 explicit buy calls from 52 channels were priced (56 channels tracked), made between 2 Aug 2012 and 21 Dec 2026.
- 43% of the calls beat SPY. The median call ended −3.2% against SPY, the average +1.8%.
- Of the 41 channels with at least 20 priced calls, 29 had fewer than half of their calls beat SPY. 12 had a median call that came out ahead.
- 313 calls were on SPY itself, so they tied and count as not beating it. Without them the count stays 29 channels.

### Highest average vs SPY, channels with 20+ calls

| Channel | Priced calls | Open calls | Beat SPY | Average vs SPY | Median vs SPY | Record |
|---|--:|--:|--:|--:|--:|---|
| [Business With Brian](https://alphacord.io/channels/business-with-brian/) | 167 | 71 | 50% | +21.4% | +0.1% | **incomplete** |
| [Tom Nash](https://alphacord.io/channels/tom-nash/) | 199 | 57 | 53% | +17.1% | +1.7% | **incomplete** |
| [Financial Education](https://alphacord.io/channels/financial-education/) | 1,664 | 166 | 49% | +15.0% | −1.1% | complete |
| [Felix & Friends](https://alphacord.io/channels/felix-friends-goat-academy/) | 641 | 19 | 50% | +11.7% | +0.1% | complete |
| [Couch Investor](https://alphacord.io/channels/couch-investor/) | 20 | 20 | 75% | +10.0% | +9.6% | complete |

### Lowest average vs SPY, channels with 20+ calls

| Channel | Priced calls | Open calls | Beat SPY | Average vs SPY | Median vs SPY | Record |
|---|--:|--:|--:|--:|--:|---|
| [Ross Givens](https://alphacord.io/channels/ross-givens/) | 429 | 339 | 26% | −15.2% | −14.8% | complete |
| [Options With Ryan](https://alphacord.io/channels/options-with-ryan/) | 534 | 232 | 35% | −9.1% | −10.8% | **incomplete** |
| [Meet Kevin](https://alphacord.io/channels/meet-kevin/) | 874 | 136 | 35% | −8.8% | −16.8% | **incomplete** |
| [Chris Sain](https://alphacord.io/channels/chris-sain/) | 103 | 103 | 35% | −8.7% | −2.5% | **incomplete** |
| [Ticker Symbol YOU](https://alphacord.io/channels/ticker-symbol-you/) | 60 | 60 | 25% | −7.8% | −9.4% | **incomplete** |

A high average can come from a few big winners; compare the median. *Open* calls are younger than 12 months. *Incomplete*: not every upload of the last 12 months is stored. All channels are in [`data/channels.csv`](data/channels.csv).

## Corrections

**What was wrong.** Prices were looked up by ticker letters only. So some calls were scored with the shares of a different company: videos about the coin VeChain (VET) got the price of Vermilion Energy. This changed averages and hit rates of channels, up and down. Our error, not the creators'. Since 24 December 2026 a call is scored only when the price fits the company, fund or index named in the video ([corrections log](https://alphacord.io/corrections/)).

**638 calls of the first version are no longer scored.** Each is in [`data/removed-since-2026-11-09.csv`](data/removed-since-2026-11-09.csv). Most frequent tickers: BTC 188, LINK 27, GOLD 24, CHEF 20. The reason per call comes from Alphacord's own check of 24 December 2026; the site shows only counts per channel.

| Calls | `reason` | Meaning |
|--:|---|---|
| 354 | `name` | the name in the video does not match the ticker, or we could not tell |
| 233 | `coin` | about a crypto coin (we score shares and funds, not coins) |
| 29 | `symbol` | a ticker that was reused, renamed or delisted, or that we could not verify |
| 20 | `stale` | prices stop before the end of the holding period |
| 1 | `extreme` | a result above +200% or below −80% that we have not checked yet |
| 1 | `break` | a price jump that looks like a data error |

Not every removed call had a wrong price; some we only could not confirm. Across all current records 933 calls in 41 channels are left out ([`data/left-out.csv`](data/left-out.csv)); including calls never in this repo.

**Coins: leaving them out raises the averages.** Some coin calls had the price of a company with the same letters. Most of the removed coin calls are Bitcoin and Ethereum calls that were priced with a fund holding the coin, so their results were roughly right. We left them out because we do not score coins. The 233 removed coin calls averaged −3.76 points against SPY in the first version. All calls of the first version averaged +1.98; without the coin calls, +2.08.

**Dividends: the old text was wrong.** It said returns are price returns without dividends. Prices are adjusted for splits and dividends, so returns of stock and SPY mostly include them. Some newer rows miss part or all. Checked on 24 Dec 2026, SPY was 0.25 to 0.38 points short on 4,242 of 17,133 rows, 3,923 of them open calls, which flatters those calls. Some stock returns are short too. (The [methodology page](https://alphacord.io/legal/methodology/) said dividends are not modelled when we checked on 24 December 2026.)

**What else changed**, so the two versions are not a before and after of the repair alone:

- 3,683 calls were added. 2,681 of them are from videos published by 9 Nov 2026; 2,904 are from channels that had no calls in the first version.
- Open calls are measured to newer prices.
- 23 calls that had already closed show another stock return than in the first version (all of them lower): they lost part of their dividends.

| | First version, 9 Nov 2026 (wrong) | Now, 23 Dec 2026 |
|---|--:|--:|
| Calls | 14,088 | 17,133 |
| Channels with a priced call | 30 | 52 |
| Channels with 20 or more calls | 26 | 41 |
| Calls that beat SPY | 42.7% | 42.9% |
| Average vs SPY, points | +1.98 | +1.81 |
| Median vs SPY, points | −3.92 | −3.20 |

The first version is in the git history: `git show b749776:data/calls.csv`.

## Files

| File | What it is |
|---|---|
| [`data/calls.csv`](data/calls.csv) | One row per priced call, the report's [CSV download](https://alphacord.io/research/finfluencers-vs-sp500/calls.csv). |
| [`data/channels.csv`](data/channels.csv) | One row per channel with a priced call, from [the public API](https://alphacord.io/api/public/channels). |
| [`data/removed-since-2026-11-09.csv`](data/removed-since-2026-11-09.csv) | Calls of the first version that are gone, with the reason. `old_` values are the old, unreliable results. `unknown` = no reason recorded. |
| [`data/spy-reference.csv`](data/spy-reference.csv), [`data/spy-gap-log.csv`](data/spy-gap-log.csv) | SPY with and without dividends (Yahoo Finance) and each check's result. |
| [`data/left-out.csv`](data/left-out.csv) | New. Per tracked channel: priced calls, calls left out by reason, coverage (`full`, `partial`, `unknown`). |
| [`scripts/refresh.sh`](scripts/refresh.sh) | One command: downloads, rebuilds and checks. Needs `curl`, `python3`, a full git clone. Dividend check: [`spy.py`](scripts/spy.py). |
| [`scripts/summary.py`](scripts/summary.py) | Writes this README; `--check` compares it with the data. |

The columns of `calls.csv` and `channels.csv` are the same as in the first version. One difference: under 20 calls, `beat_spy_pct`, `avg_vs_spy_pct` and `median_vs_spy_pct` are now **empty**, because Alphacord no longer publishes a record for so few calls.

Columns of `calls.csv`: `date` is the day the video was published, `status` is `closed_12m` (12,366 rows) or `open` (4,767), `return` and `spy_return` are fractions over the same dates (0.1633 = +16.33%), `excess` is their difference, `direction` is always `long`. `calls.csv` is rounded to four decimals, so a percentage recomputed from it can differ from the report by a point. Totals here come from `calls.csv`, channel tables from `channels.csv`.

## Method

A language model reads each new video's transcript and labels stocks as explicit calls or passing mentions. Each explicit buy or buy-below call counts once per video and ticker: entry at the first close after the day of publishing, exit 12 months later or at the latest close, result minus SPY's over the same dates, equal weights.

What is left out and why: see Corrections and the [methodology](https://alphacord.io/legal/methodology/). A call with no price within 7 days of the video, or with a 20x move that points to bad data, is left out too. Confirmed reader reports change the numbers too.

## Caveats

- **About half the calls are missing.** On a 50-video test set the extractor had recall 0.53 and precision 1.00 (35 of 66 explicit calls found). Precision means these were real calls, not that the ticker was right. The AI that labelled them saw the extracted calls; two creators made 47 of the 66.
- **The 12-month hold is our rule, not the creator's.** A creator may have meant a short trade or an option, or may have sold earlier.
- **The price check is not proof.** It can pass a wrong company or leave out a right one.
- **No fees, taxes or spreads.** Some dividends are missing, see Corrections.
- **Open calls will move:** 4,767 of 17,133 (28%).
- **One channel dominates:** Dividend Talks made 3,205 calls (19%).
- **Survivorship bias:** faded channels and deleted videos are missing. For 22 of 52 channels, some uploads of the last 12 months are missing too.
- **Buy calls only.** A guest's call can be credited to the host. The entry price is often after the stock has moved.
- **Small samples:** under 20 calls the result can easily be luck.

## Citation and license

```bibtex
@misc{alphacord_finfluencers_2026,
  author       = {{Alphacord}},
  title        = {Do finance YouTubers beat the {S\&P} 500? Call-level dataset},
  year         = {2026},
  howpublished = {\url{https://alphacord.io/research/finfluencers-vs-sp500/}},
  note         = {Data as of 2026-12-23. https://github.com/maroun2/finfluencer-stock-picks-vs-sp500}
}
```

The data in `data/` is licensed under [CC BY 4.0](LICENSE): use it for any purpose with credit and a link to https://alphacord.io/, and say if you changed it. Video URLs point to content of the respective channels; channel names and tickers belong to their owners. No channel endorses this data set. Not financial advice.
