"""How far does the middle price move from 9:55 to 10:30 AM Tokyo? No stop, no costs, in basis points.

python move_after_fix.py USDJPY EURUSD ...
Compares gotobi days with every other Tokyo business day, with a bootstrap range and a permutation test.
"""
import sys
import numpy as np
from common import START, gotobi_days, other_days, load_ticks


def moves(ticks, days):
    out = []
    for day in days:
        if day not in ticks:
            continue
        s, bid, ask = ticks[day]
        i, j = np.searchsorted(s, 3300), np.searchsorted(s, 5400)
        if j < len(s) and s[i] - 3300 <= 120 and s[j] - 5400 <= 120:
            out.append(((ask[j] + bid[j]) / (ask[i] + bid[i]) - 1) * 1e4)
    return np.array(out)


for pair in sys.argv[1:] or ["USDJPY"]:
    ticks, rng = load_ticks(pair), np.random.default_rng(1)
    a, b = moves(ticks, gotobi_days(START, max(ticks))), moves(ticks, other_days(max(ticks)))
    both, gap = np.r_[a, b], a.mean() - b.mean()
    shuffled = np.empty(20000)
    for k in range(20000):
        p = rng.permutation(both)
        shuffled[k] = p[:len(a)].mean() - p[len(a):].mean()
    low, high = np.percentile(rng.choice(a, (20000, len(a))).mean(1), [2.5, 97.5])
    print(f"{pair}: gotobi {a.mean():+.2f} bp ({low:+.2f} to {high:+.2f}, {len(a)} days), other days {b.mean():+.2f} bp "
          f"({len(b)} days), p = {(abs(shuffled) >= abs(gap)).mean():.4f}", flush=True)
