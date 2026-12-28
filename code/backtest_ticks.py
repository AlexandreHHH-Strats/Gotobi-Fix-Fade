"""The strategy on real bid and ask ticks.

python backtest_ticks.py USDJPY EURJPY EURUSD ...

Sell at the bid at 9:55:00 AM Tokyo (00:55 UTC), buy back at the ask at 10:30:00 AM or when the ask is 12 pips above entry.
The stop fills at the first ask at or beyond the level, so its slippage is real. "buy" is the mirror trade.
Results are in pips, after the spread and before commission. Trades go to results/trades/.
"""
import os
import sys
import numpy as np
import pandas as pd
from common import START, RESULTS, gotobi_days, other_days, load_ticks, pip_size, profit_factor

ENTRY, EXIT, STOP, MAX_GAP = 3300, 5400, 12, 120  # seconds after 00:00 UTC, pips, seconds


def trades(ticks, days, pip, side=-1, delay=0):
    rows = []
    for day in days:
        if day not in ticks:
            continue
        s, bid, ask = ticks[day]
        i, j = np.searchsorted(s, ENTRY + delay), np.searchsorted(s, EXIT)
        if i >= len(s) or j >= len(s) or s[i] - ENTRY - delay > MAX_GAP or s[j] - EXIT > MAX_GAP:
            continue
        entry = bid[i] if side < 0 else ask[i]
        out = ask if side < 0 else bid
        hit = np.nonzero(side * (out[i:j] - entry) <= -STOP * pip + 1e-7 * pip)[0]
        q, why = (i + hit[0], "stop") if len(hit) else (j, "time")
        rows.append((day.date(), round(s[i] - ENTRY, 3), round(s[q] - ENTRY, 3), entry, out[q], why,
                     round(side * (out[q] - entry) / pip, 4), round((ask[i] - bid[i]) / pip, 2)))
    return pd.DataFrame(rows, columns="date entry_s exit_s entry exit reason pips spread".split())


def summary(t):
    x, total = t.pips, t.pips.cumsum()
    r = lambda v, n: round(float(v), n)
    return dict(trades=len(x), winners=r((x > 0).mean() * 100, 1), avg_pips=r(x.mean(), 2),
                profit_factor=r(profit_factor(x), 2), total_pips=round(x.sum()),
                max_drawdown=round((total.cummax().clip(lower=0) - total).max()),
                stopped=r((t.reason == "stop").mean() * 100, 1), median_spread=r(t.spread.median(), 1))


if __name__ == "__main__":
    os.makedirs(os.path.join(RESULTS, "trades"), exist_ok=True)
    for pair in sys.argv[1:] or ["USDJPY"]:
        ticks, pip = load_ticks(pair), pip_size(pair)
        days, others = gotobi_days(START, max(ticks)), other_days(max(ticks))
        for name, side in (("sell", -1), ("buy", 1)):
            if name == "buy" and pair.endswith("JPY"):
                continue
            t = trades(ticks, days, pip, side)
            t.to_csv(os.path.join(RESULTS, "trades", f"{pair}_{name}.csv"), index=False)
            print(pair, name, "| gotobi", summary(t), "\n   other days", summary(trades(ticks, others, pip, side)))
        if pair == "USDJPY":
            print("   by year", trades(ticks, days, pip).pipe(lambda t: t.pips.groupby(pd.to_datetime(t.date).dt.year).mean().round(2).to_dict()))
            print("   seconds late", {d: summary(trades(ticks, days, pip, delay=d))["avg_pips"] for d in (0, 1, 2, 5, 10, 30, 60)})
