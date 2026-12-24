<!-- Written by scripts/summary.py from scripts/readme.tmpl. Edit the template, not this file. -->
# Finance YouTubers vs the S&P 500

Buy calls that Alphacord's software extracted from YouTube investing channels, each compared with holding SPY over the same dates.

Data as of **23 Dec 2026**, downloaded 24 Dec 2026. The first version of this data set (9 Nov 2026) had wrong numbers, see [Corrections](#corrections). Not financial advice.

## Findings

- 17,133 explicit buy calls from 52 channels were priced (56 channels tracked), made between 2 Aug 2012 and 21 Dec 2026.
- 43% of the calls beat SPY. The median call ended −3.2% against SPY, the average +1.8%.
- Of the 41 channels with at least 20 priced calls, 29 had fewer than half of their calls beat SPY. 12 had a median call that came out ahead.
- 313 calls were on SPY itself, so they tied and count as not beating it. Without them the count stays 29 channels.

### Highest average vs SPY, channels with 20+ calls

| Channel | Priced calls | Beat SPY | Average vs SPY | Median vs SPY |
|---|--:|--:|--:|--:|
| [Business With Brian](https://alphacord.io/channels/business-with-brian/) | 167 | 50% | +21.4% | +0.1% |
| [Tom Nash](https://alphacord.io/channels/tom-nash/) | 199 | 53% | +17.1% | +1.7% |
| [Financial Education](https://alphacord.io/channels/financial-education/) | 1,664 | 49% | +15.0% | −1.1% |
| [Felix & Friends](https://alphacord.io/channels/felix-friends-goat-academy/) | 641 | 50% | +11.7% | +0.1% |
| [Couch Investor](https://alphacord.io/channels/couch-investor/) | 20 | 75% | +10.0% | +9.6% |

### Lowest average vs SPY, channels with 20+ calls

| Channel | Priced calls | Beat SPY | Average vs SPY | Median vs SPY |
|---|--:|--:|--:|--:|
| [Ross Givens](https://alphacord.io/channels/ross-givens/) | 429 | 26% | −15.2% | −14.8% |
| [Options With Ryan](https://alphacord.io/channels/options-with-ryan/) | 534 | 35% | −9.1% | −10.8% |
| [Meet Kevin](https://alphacord.io/channels/meet-kevin/) | 874 | 35% | −8.8% | −16.8% |
| [Chris Sain](https://alphacord.io/channels/chris-sain/) | 103 | 35% | −8.7% | −2.5% |
| [Ticker Symbol YOU](https://alphacord.io/channels/ticker-symbol-you/) | 60 | 25% | −7.8% | −9.4% |

Financial Education has a high average and a negative median: a few big winners carry the average, the typical call trailed SPY. All channels are in [`data/channels.csv`](data/channels.csv). Live figures: [the report](https://alphacord.io/research/finfluencers-vs-sp500/).

## Corrections

**What was wrong.** Prices were looked up by ticker letters only. So some calls were scored with the shares of a different company: videos about the coin VeChain (VET) got the price of Vermilion Energy. This changed averages and hit rates of channels, up and down. It was our error, not the creators'. Since 24 December 2026 a call is scored only when the price fits the company, fund or index named in the video ([corrections log](https://alphacord.io/corrections/)).

**638 calls of the first version are no longer scored.** Each is in [`data/removed-since-2026-11-09.csv`](data/removed-since-2026-11-09.csv). Most frequent tickers: BTC 188, LINK 27, GOLD 24, CHEF 20. The reason per call comes from Alphacord's own check of 24 December 2026; the site shows only counts per channel.

| Calls | `reason` | Meaning |
|--:|---|---|
| 354 | `name` | the name in the video does not match the ticker, or we could not tell |
| 233 | `coin` | about a crypto coin (we score shares and funds, not coins) |
| 29 | `symbol` | a ticker that was reused, renamed or delisted, or that we could not verify |
| 20 | `stale` | prices stop before the end of the holding period |
| 1 | `extreme` | a result above +200% or below −80% that we have not checked yet |
| 1 | `break` | a price jump that looks like a data error |

Not every removed call had a wrong price; some we only could not confirm. Across all current records 933 calls in 41 channels are left out ([`data/left-out.csv`](data/left-out.csv)); that includes calls that were never in this repo.

**Coins: leaving them out raises the averages.** Some coin calls had the price of a company with the same letters. Most were Bitcoin and Ethereum calls priced with a fund holding the coin, so their results were roughly right. We left them out because we do not score coins. The 233 removed coin calls averaged −3.76 points against SPY in the first version. All its calls averaged +1.98; without the coin calls, +2.08.

**Dividends: the old text was wrong, and the data is uneven.** It said returns are price returns without dividends. The prices are adjusted for splits and dividends, so most returns, of the stock and of SPY, include dividends, in the first version and now. Some miss part of them. We compared a sample of rows since 2025 with the price source on 24 December 2026: the odd ones fell between the price-only and the dividend-adjusted return, so they are somewhat low. The closed calls that changed since the first version (below) are such cases: the old value matched the adjusted price, the new one misses a dividend paid after the call closed. (The [methodology page](https://alphacord.io/legal/methodology/) still said "not modelled" on 24 December 2026.)

**What else changed**, so the two versions are not a before and after of the repair alone:

- 3,683 calls were added. 2,681 of them are from videos published by 9 Nov 2026; 2,904 are from channels that had no calls in the first version.
- Open calls are measured to newer prices.
- 23 calls that had already closed show another stock return (all of them lower), see Dividends above.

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
| [`data/calls.csv`](data/calls.csv) | One row per priced call. Same file as the report's [CSV download](https://alphacord.io/research/finfluencers-vs-sp500/calls.csv). |
| [`data/channels.csv`](data/channels.csv) | One row per channel with a priced call, from [the public API](https://alphacord.io/api/public/channels). |
| [`data/removed-since-2026-11-09.csv`](data/removed-since-2026-11-09.csv) | Calls of the first version that are gone, with the reason. `old_` values are the old, unreliable results. `unknown` = no reason recorded. |
| [`data/left-out.csv`](data/left-out.csv) | New. Per tracked channel: priced calls, calls left out by reason, coverage (`full`, `partial`, `unknown`). |
| [`scripts/refresh.sh`](scripts/refresh.sh) | One command: downloads the live data, rebuilds the derived files and this README, checks them. Needs `curl`, `python3`, a full git clone. |
| [`scripts/summary.py`](scripts/summary.py) | Writes this README. `--check` fails when it and the data differ. |

The columns of `calls.csv` and `channels.csv` are the same as in the first version. One difference: under 20 calls, `beat_spy_pct`, `avg_vs_spy_pct` and `median_vs_spy_pct` are now **empty**, because Alphacord no longer publishes a record for so few calls.

`calls.csv`: `channel`, `channel_page`, `date` (video published), `ticker`, `direction` (always `long`), `entry_date`, `exit_or_asof_date`, `status` (`closed_12m`: 12,366 rows, `open`: 4,767 rows), `return` (stock, mostly with dividends, as a fraction: 0.1633 = +16.33%), `spy_return` (same dates), `excess` (`return` minus `spy_return`), `video_url`.

`channels.csv`: `name`, `slug`, `priced_calls`, `beat_spy_pct`, `avg_vs_spy_pct`, `median_vs_spy_pct`, `few_calls` (under 20 calls), `as_of`, `page_url`.

`calls.csv` is rounded to four decimals, `channels.csv` and the report are computed from unrounded values. A percentage recomputed from `calls.csv` can differ by a point, and a count by a few calls. Totals here come from `calls.csv`, channel tables from `channels.csv`.

## Method

Full text: [alphacord.io/legal/methodology](https://alphacord.io/legal/methodology/).

1. Alphacord checks tracked channels for new videos and takes the transcript, or transcribes the audio. A language model lists the stocks discussed and labels each an explicit call or a passing mention.
2. Each explicit buy or buy-below call counts once per video and ticker. Entry is the first close after the day of publishing. Exit is the first close 12 months later, or the latest close for younger calls.
3. Excess return is the stock's return minus SPY's over the same dates. Calls are weighted equally.
4. A call is scored only when the price fits the company, fund or index named in the video. Left out: crypto coins; reused, renamed or delisted tickers unless checked; names that do not fit (letters alone count unless they are also a coin's or usually mean something else); prices that stop early or jump like a data error; results above +200% or below −80% not yet checked. Also left out: no price within 7 days of the video, or a 20x move that points to bad data.
5. Reader reports that we confirm are listed in the [corrections log](https://alphacord.io/corrections/) and count in the corrected form.

## Caveats

- **About half the calls are missing.** On a 50-video test set the extractor had recall 0.53 and precision 1.00: it flagged 35 of 66 explicit calls, and all 35 were real. The test labels came from an AI model, not a blinded human.
- **The price check is not proof.** It can still pass a wrong company or leave out a right one.
- **No fees, taxes, spreads or slippage.** Dividends are mostly, not always, included, see above.
- **Open calls will move.** 4,767 of 17,133 calls (28%) are younger than 12 months.
- **One channel dominates.** Dividend Talks made 3,205 calls (19%). Compare channels, not only the pooled numbers.
- **Survivorship bias.** The channels are popular today; faded channels and deleted videos are missing.
- **Partial coverage.** For 22 of the 52 channels not every upload of the last 12 months is stored.
- **Buy calls only.** A guest's call can be credited to the host. The entry price is often after the stock has already moved.
- **Small samples.** Under 20 calls the result can easily be luck.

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

The data in `data/` is licensed under [CC BY 4.0](LICENSE): use it for any purpose with credit and a link to https://alphacord.io/, and say if you changed it. Video URLs point to content of the respective channels; channel names and tickers belong to their owners. No listed channel is affiliated with or endorses this data set. Not financial advice.
