"""The strategy on 1-minute bars of the CME yen future (6J). Selling USD/JPY means buying 6J.

Needs data/6J_1m.parquet with columns: time (UTC, bar open), open, high, low, close, contract (any id that changes at a roll).
python backtest_futures.py
Costs: 1 tick of slippage per side and $5 a round trip. A trade is skipped if a price is missing for over 5 minutes or if the contract changes.
"""
import os
import numpy as np
import pandas as pd
from common import DATA, RESULTS, START, gotobi_days, profit_factor

TICK, SIZE = 5e-7, 12.5e6
END = "2026-12-24"


def run(bars, days, slip=1, fee=5.0, stop=12, entry=55, exit=90):
    t, o, low, contract = bars
    rows = []
    for day in days:
        m = int(day.to_datetime64().astype("datetime64[m]").astype("int64"))
        i, j = np.searchsorted(t, [m + entry, m + exit])
        if j >= len(t) or t[i] - (m + entry) > 5 or t[j] - (m + exit) > 5 or contract[i] != contract[j]:
            continue
        buy = o[i] + slip * TICK
        usdjpy = 1 / buy
        level = round(1 / (usdjpy + stop / 100) / TICK) * TICK
        hit = np.nonzero(low[i:j] <= level + 1e-12)[0]
        k, sell, why = (i + hit[0], min(o[i + hit[0]], level), "stop") if len(hit) else (j, o[j], "time")
        sell -= slip * TICK
        dollars = (sell - buy) * SIZE - fee
        rows.append((day.date(), t[i] - m - 55, t[k] - m - 55, round(buy, 8), round(sell, 8), why, round(dollars, 4),
                     dollars / (SIZE * 0.01 / usdjpy ** 2)))
    return pd.DataFrame(rows, columns="date entry_min exit_min buy_6J sell_6J reason usd pips".split())


if __name__ == "__main__":
    d = pd.read_parquet(os.path.join(DATA, "6J_1m.parquet"))
    minutes = pd.DatetimeIndex(d.time).tz_localize(None).values.astype("datetime64[m]").astype("int64")
    bars = minutes, d.open.to_numpy(), d.low.to_numpy(), d.contract.to_numpy()
    days = gotobi_days(START, END)
    for name, options in (("no costs", dict(slip=0, fee=0)), ("1 tick a side", dict(fee=0)), ("full costs", {}),
                          ("full costs, 1 minute late", dict(entry=56))):
        x = run(bars, days, **options)
        print(f"{name}: {len(x)} trades, {x.pips.mean():+.2f} pips, {(x.pips > 0).mean():.1%} winners, "
              f"profit factor {profit_factor(x.usd):.2f}, ${x.usd.sum():,.0f}")
    x = run(bars, days)
    x["pips"] = x.pips.round(4)
    os.makedirs(os.path.join(RESULTS, "trades"), exist_ok=True)
    x.to_csv(os.path.join(RESULTS, "trades", "6J_futures.csv"), index=False)
