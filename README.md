# Finance YouTubers vs the S&P 500

Every explicit buy call that Alphacord extracted from 30 YouTube investing channels, priced against holding SPY over the same dates. 14,088 calls made between Aug 2, 2012 and Nov 5, 2026.

This repo holds a snapshot of the data behind the report [Do finance YouTubers beat the S&P 500?](https://alphacord.io/research/finfluencers-vs-sp500/). The report rebuilds itself as new calls come in, so its numbers will drift away from this snapshot. For current figures, use the report.

- Data as of: **Nov 9, 2026**. This is the last close used to price open calls.
- Snapshot downloaded: Nov 17, 2026.

Not financial advice. This is a record of what was said in videos and how the named stocks moved afterwards.

## Headline findings

All numbers below are copied from the report as of Nov 9, 2026.

- 14,088 explicit buy calls from 30 channels were priced. 30 of the 33 channels Alphacord tracks have at least one priced call.
- 43% of the calls beat SPY over the same dates.
- The median call ended −3.9% versus SPY.
- 26 channels have at least 20 priced calls. In 20 of them, fewer than half of the calls beat SPY. 6 of them had a median call that came out ahead.
- 186 calls were on SPY itself, so they tied the index and count as not beating it. With those left out, 17 of the 26 channels, not 20, had fewer than half of their calls beat SPY.

### Highest average vs SPY, channels with 20+ priced calls

| Channel | Priced calls | Beat SPY | Average vs SPY | Median vs SPY |
|---|--:|--:|--:|--:|
| [Business With Brian](https://alphacord.io/channels/business-with-brian/) | 159 | 47% | +21.0% | −1.9% |
| [Jeremy Lefebvre - 1000xstocks](https://alphacord.io/channels/jeremy-lefebvre-1000xstocks/) | 23 | 70% | +16.6% | +7.2% |
| [Financial Education](https://alphacord.io/channels/financial-education/) | 1,720 | 49% | +15.3% | −0.4% |
| [Tom Nash](https://alphacord.io/channels/tom-nash/) | 186 | 48% | +15.0% | 0.0% |
| [Felix & Friends](https://alphacord.io/channels/felix-friends-goat-academy/) | 658 | 50% | +11.6% | 0.0% |

### Lowest average vs SPY, channels with 20+ priced calls

| Channel | Priced calls | Beat SPY | Average vs SPY | Median vs SPY |
|---|--:|--:|--:|--:|
| [Ticker Symbol YOU](https://alphacord.io/channels/ticker-symbol-you/) | 51 | 18% | −12.4% | −11.2% |
| [Ross Givens](https://alphacord.io/channels/ross-givens/) | 429 | 29% | −11.2% | −10.7% |
| [Chris Sain](https://alphacord.io/channels/chris-sain/) | 76 | 22% | −11.0% | −9.5% |
| [Meet Kevin](https://alphacord.io/channels/meet-kevin/) | 882 | 32% | −10.7% | −20.0% |
| [Everything Money](https://alphacord.io/channels/everything-money/) | 893 | 39% | −5.2% | −3.1% |

A high average with a negative median, as with Business With Brian and Financial Education, means a few big winners carry the average while the typical call trailed SPY. All 30 channels are in [`data/channels.csv`](data/channels.csv), and each has its own page under [alphacord.io/channels](https://alphacord.io/channels/).

## Files

| File | What it is |
|---|---|
| [`data/calls.csv`](data/calls.csv) | One row per priced call, 14,088 rows. Same file as the report's [CSV download](https://alphacord.io/research/finfluencers-vs-sp500/calls.csv). |
| [`data/channels.csv`](data/channels.csv) | One row per channel with at least one priced call, 30 rows. Built from the `track_record` fields of [alphacord.io/api/public/channels](https://alphacord.io/api/public/channels). |
| [`scripts/refresh.sh`](scripts/refresh.sh) | Downloads both again from the live site. |
| [`LICENSE`](LICENSE) | CC BY 4.0. |

Each channel also has its own CSV at `https://alphacord.io/channels/<slug>/calls.csv`, for example [meet-kevin](https://alphacord.io/channels/meet-kevin/calls.csv). Those files have the same columns as `data/calls.csv` minus `channel` and `channel_page`, and they reflect the live data, not this snapshot.

### `data/calls.csv` columns

| Column | Meaning |
|---|---|
| `channel` | Channel name on YouTube. |
| `channel_page` | The channel's page on alphacord.io. |
| `date` | Date the video was published, YYYY-MM-DD. |
| `ticker` | Ticker of the stock or ETF named in the call. |
| `direction` | Always `long`. Only buy and buy-below calls are scored. |
| `entry_date` | First trading day close after the video was published. |
| `exit_or_asof_date` | For closed calls, the close 12 months after entry. For open calls, the latest close available for that ticker when the data was built. Most open calls use Nov 6 or Nov 9, 2026. Some use an earlier date where newer prices were missing. |
| `status` | `closed_12m` if the 12-month window has ended, 10,474 rows. `open` if the call is younger than 12 months, 3,614 rows. |
| `return` | Stock price return from entry to exit, as a fraction. 0.1633 means +16.33%. |
| `spy_return` | SPY price return over the same dates, as a fraction. |
| `excess` | `return` minus `spy_return`. A call beats SPY when this is above zero. |
| `video_url` | The YouTube video the call came from. |

Values are rounded to 4 decimals. Recomputing channel stats from this file can differ from the report in the last digit. For example, it gives 38% instead of 39% for Everything Money's beat rate, and 196 rows show an excess of 0.0000 after rounding, while the report counts 186 exact ties. The report and `data/channels.csv` use unrounded values.

No cell in the file starts with `=`, `+`, `-`, `@` or a leading apostrophe added for spreadsheet formula escaping, so it opens safely in Excel or Sheets as is. Negative numbers do start with `-` and are plain numbers.

### `data/channels.csv` columns

| Column | Meaning |
|---|---|
| `name` | Channel name. |
| `slug` | Identifier used in alphacord.io URLs. |
| `priced_calls` | Number of priced calls, `n` in the methodology. |
| `beat_spy_pct` | Share of calls with a return above SPY's, in percent. |
| `avg_vs_spy_pct` | Average of `excess` across the channel's calls, in percentage points. Each call counts equally. |
| `median_vs_spy_pct` | Median of `excess`, in percentage points. |
| `few_calls` | `true` when there are fewer than 20 priced calls. The site flags these as "few calls" because the result could easily be luck. |
| `as_of` | Date of the last close used. |
| `page_url` | The channel's page on alphacord.io. |

Rows are sorted by `avg_vs_spy_pct`, highest first, which matches the "Every channel" table in the report.

## Methodology

The full method is at [alphacord.io/legal/methodology](https://alphacord.io/legal/methodology/). In short:

1. Alphacord fetches the transcript of each new video from a tracked channel.
2. A language model lists every stock discussed, with a direction, and labels each one an explicit call or a passing mention.
3. Each explicit buy or buy-below call counts once per video and ticker.
4. Entry is the first close after the video was published. Exit is the close 12 months later or, for younger calls, the latest close.
5. The call's excess return is its price return minus SPY's price return over the same dates. Calls are weighted equally.

Calls are left out when there are no prices for the ticker, no close within 7 days of the video, or an implausible 20x move that points to bad price data. Calls fixed through the public [corrections log](https://alphacord.io/corrections/) count in their corrected form.

## Caveats

Read these before drawing conclusions from the data.

- **About half the calls are missing.** On a 50-video test set the extractor had recall 0.53 and precision 1.00. It flagged 35 of 66 explicit calls, and all 35 were real. The labels for that test came from an AI model, not a blinded human, and two creators account for 47 of the 66 calls. The data here is the calls the extractor caught, not every call made.
- **No dividends.** Returns are price returns for both the stock and SPY. Dividends, fees, taxes, slippage and spreads are not modelled.
- **Open calls will move.** 3,614 of the 14,088 calls, 26%, are younger than 12 months and are measured to the latest close as of Nov 9, 2026.
- **Calls on SPY tie.** 186 calls, 1%, were calls on SPY itself. They returned exactly what SPY did and count as not beating it.
- **One channel dominates the pool.** Dividend Talks made 3,119 of the calls, 22%. Pooled numbers lean toward it, which is why the channel tables matter.
- **Survivorship bias.** The tracked channels are ones that are popular today. Channels that faded and videos that were deleted are missing.
- **Partial coverage.** For 16 of the 30 channels, Alphacord did not store every upload of the last 12 months. Each channel page lists the incomplete months.
- **Long calls only.** Sell and short calls and passing mentions are not in the data.
- **Attribution and timing.** A guest's call in an interview can be credited to the host. The entry price assumes you bought at the first close after the video, and many calls come after the stock has already moved.
- **Small samples.** Channels with fewer than 20 priced calls have noisy numbers. They are marked `few_calls` in `data/channels.csv` and left out of the top and bottom tables above.

## Updates

This repo is a snapshot. The report and per-channel pages on alphacord.io are rebuilt from the same calls whenever new videos are processed or a correction lands. To pull the current data:

```sh
scripts/refresh.sh
```

It needs `curl` and `python3`. It overwrites `data/calls.csv` and rebuilds `data/channels.csv` with the same code that produced the committed file. If you cite numbers, give the as-of date with them.

## Citation

If you use this data, credit Alphacord and link to alphacord.io. For example:

> Alphacord, alphacord.io. "Do finance YouTubers beat the S&P 500?" Data as of Nov 9, 2026. https://alphacord.io/research/finfluencers-vs-sp500/

```bibtex
@misc{alphacord_finfluencers_2026,
  author       = {{Alphacord}},
  title        = {Do finance YouTubers beat the {S\&P} 500? Call-level dataset},
  year         = {2026},
  howpublished = {\url{https://alphacord.io/research/finfluencers-vs-sp500/}},
  note         = {Data as of 2026-11-09. Snapshot: https://github.com/maroun2/finfluencer-stock-picks-vs-sp500}
}
```

## License

The data in `data/` is licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). You can share and adapt it for any purpose, including commercial use, if you give credit to Alphacord with a link to https://alphacord.io/ and say whether you changed the data. The full license text is in [`LICENSE`](LICENSE).

Video URLs point to content owned by the respective YouTube channels. Ticker symbols and channel names belong to their owners. This dataset is not affiliated with or endorsed by any channel listed.

Not financial advice.
