# Gotobi Fix Fade

![Gotobi, a second chance](charts/thumbnail.png)

Sell USD/JPY right after Tokyo sets its daily bank rate at 9:55 AM, on Japanese payment days only, and close 35 minutes later. This repository has the rules, the results, every trade and the code.

**The short version:** the pattern is real in my data, and it only shows up on yen pairs. On yen futures, costs eat most of it and I wouldn't trade it. On spot forex it keeps +2.80 pips per trade after the real spread and before commission, but only if your costs are low and your order goes in within seconds.

This is the second part of my gotobi research. The first strategy bought the dollar *before* 9:55 and faded in 2025: [Gotobi-Yen-Strategy](https://github.com/AlexandreHHH-Strats/Gotobi-Yen-Strategy).

## The idea

*Gotobi* (五十日) are the 5th, 10th, 15th, 20th, 25th and 30th, when many Japanese companies pay their bills. Importers need dollars for that, and they buy them before banks set the day's rate at 9:55 AM Tokyo time. Once the rate is set, that buying stops, and the dollar often slips back.

![Average path](charts/1_average_path.png)

## The rules

1. **Days:** the 5th, 10th, 15th, 20th, 25th and 30th. If one falls on a weekend or a Japanese bank holiday, use the business day before. February has no 30th.
2. **Entry:** sell USD/JPY at market at 9:55:00 AM Tokyo (00:55 UTC). On futures, that means buying 6J.
3. **Stop:** 12 pips above the entry.
4. **Exit:** 10:30 AM Tokyo (01:30 UTC). No profit target.
5. **Size:** the stop costs 0.5% of the account.

The rules were given to me. I tested them as written and tuned nothing.

## Results

### Yen futures (6J): not worth it

One full-size contract, January 2020 to December 24, 2026, 483 trades.

| Costs | Avg pips | Winners | Profit factor | Net |
|---|---|---|---|---|
| None | +3.56 | 59.0% | 2.22 | $11,825 |
| 1 tick of slippage per side | +1.63 | 54.7% | 1.45 | $5,538 |
| **1 tick per side and $5 commission** | **+0.88** | **53.6%** | **1.23** | **$3,123** |

- The 95% range for the average trade after full costs is -0.21 to +1.99 pips, so it could be luck.
- 2022 made 55% of the profit.
- Entering one minute late turns the $3,123 profit into a $2,096 loss.

![Futures costs](charts/2_futures_costs.png)

### Spot USD/JPY at real bid and ask: better

Sold at the bid and bought back at the ask, tick by tick, January 2020 to November 13, 2026, 485 trades.

| Entry | Commission | Avg pips | Winners | Profit factor | Total pips |
|---|---|---|---|---|---|
| **On time** | none | **+2.80** | **59.0%** | **1.84** | **+1,357** |
| On time | 0.7 pips | +2.10 | 56.5% | 1.58 | +1,018 |
| 5 seconds late | none | +2.03 | 55.1% | 1.58 | +987 |
| 5 seconds late | 0.7 pips | +1.33 | 53.4% | 1.35 | +647 |
| 60 seconds late | none | +1.27 | 53.6% | 1.35 | +615 |

- The 95% range for the average trade, on time and before commission, is +1.72 to +3.91 pips.
- The typical spread at 9:55 was 0.4 pips.
- The worst drawdown was 128 pips, about 5% of the account at 0.5% risk per trade.
- The same trade on other Tokyo business days made +0.50 pips.

| Year | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| Avg pips, on time, before commission | +2.53 | +0.97 | +4.75 | +2.53 | +2.91 | +4.12 | +1.61 |

![Spot growth](charts/3_spot_growth.png)

### The other yen pairs: same move, less money

If the yen is the reason, it should rise against everything. It did: all nine yen pairs fell on average between 9:55 and 10:30 on gotobi days. After the real spread, only USD/JPY and EUR/JPY kept much.

| Pair | Trades | Typical spread | Avg pips | Winners | Profit factor | Total pips |
|---|---|---|---|---|---|---|
| USD/JPY | 485 | 0.4 | +2.80 | 59.0% | 1.84 | +1,357 |
| EUR/JPY | 485 | 0.8 | +1.89 | 55.1% | 1.53 | +918 |
| CHF/JPY | 483 | 2.3 | +1.10 | 51.6% | 1.30 | +531 |
| CAD/JPY | 485 | 1.3 | +0.68 | 49.9% | 1.22 | +328 |
| GBP/JPY | 485 | 2.0 | +0.67 | 47.8% | 1.14 | +326 |
| AUD/JPY | 485 | 0.7 | +0.53 | 49.3% | 1.14 | +255 |
| NZD/JPY | 483 | 1.0 | -0.09 | 48.7% | 0.98 | -41 |
| SGD/JPY | 485 | 2.7 | -0.85 | 43.9% | 0.76 | -414 |
| ZAR/JPY | 480 | 0.8 | -0.90 | 18.8% | 0.11 | -434 |

![Yen pairs](charts/4_yen_pairs.png)

These are not nine separate proofs, because they all share the same yen. On NZD/JPY and ZAR/JPY, the gap to other days could be chance.

### The placebo test: no yen, no effect

Same days, same minutes, on two pairs without the yen. They barely moved, and all four versions lost money.

| Trade | Trades | Avg pips | Winners | Profit factor | Total pips |
|---|---|---|---|---|---|
| Sell EUR/USD | 485 | -0.72 | 47.0% | 0.71 | -349 |
| Buy EUR/USD | 485 | -0.20 | 44.7% | 0.92 | -97 |
| Sell GBP/USD | 484 | -1.22 | 42.6% | 0.65 | -591 |
| Buy GBP/USD | 484 | -0.93 | 41.7% | 0.72 | -449 |

![Placebo](charts/5_placebo.png)

It is not a perfect placebo, because both pairs still contain the dollar. It also doesn't prove who is behind the move.

## What could go wrong

- **Your broker is not my data.** The spot prices come from one free source that names no broker. Your spread at 9:55 could be wider.
- **Speed matters.** Five seconds late costs about a quarter of the profit, a full minute more than half.
- **The stop gets hit.** About one USD/JPY trade in five hits it. That costs about 12 pips, while the average winner makes about 10.
- **Futures slippage is assumed.** I had no 6J quotes.
- **Edges fade.** My first gotobi strategy did.

Before risking money, record your own spread at 9:55 on a demo account for several gotobi days.

## What's in here

| Folder | Contents |
|---|---|
| `report/` | the full 11-page PDF report |
| `results/trades/` | every trade, one CSV per market. Pips are after the spread, or after full costs for 6J. Spot commission is not included |
| `charts/` | the charts above |
| `code/` | the backtest code and the Japanese bank holiday list |

In the spot files, `entry_s` and `exit_s` are seconds after 9:55:00 AM Tokyo. In the 6J file, `entry_min` and `exit_min` are minutes.

## Run it yourself

The price data is not included, because it isn't mine to share.

```
cd code
pip install -r requirements.txt
```

**Spot:** download the monthly "ASCII / Tick Data Quotes" files for a pair from [HistData.com](https://www.histdata.com), put the zips in one folder, then:

```
python prepare_ticks.py USDJPY path/to/zips
python backtest_ticks.py USDJPY
python move_after_fix.py USDJPY
```

**Futures:** save your own 6J 1-minute bars as `data/6J_1m.parquet` (columns: `time` in UTC, `open`, `high`, `low`, `close`, `contract`), then run `python backtest_futures.py`.

Totals can differ from the tables by 1 because of rounding.

**A warning about HistData's clock:** the site says its times ignore daylight saving. In the files I checked, they are London time minus 5 hours, so they follow the European clock changes. Without that fix, every summer trade is an hour off. `prepare_ticks.py` handles it.

## Disclaimer

Research and education only. Not financial advice. These are backtests, not live trades, and past results do not predict future results.

MIT license, see [LICENSE](LICENSE).
