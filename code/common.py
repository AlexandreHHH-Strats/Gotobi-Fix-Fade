"""Gotobi calendar and small helpers shared by the scripts."""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("GOTOBI_DATA", os.path.join(HERE, "..", "data"))
RESULTS = os.path.join(HERE, "..", "results")
START = "2020-01-02"

HOLIDAYS = set(pd.to_datetime(pd.read_csv(os.path.join(HERE, "japan_bank_holidays.csv")).d))


def is_business_day(day):
    return day.dayofweek < 5 and day not in HOLIDAYS


def gotobi_days(start, end):
    """5, 10, 15, 20, 25, 30. Weekend or bank holiday: the business day before. February has no 30th."""
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    days = set()
    for month in pd.date_range(start.replace(day=1), end + pd.Timedelta("31D"), freq="MS"):
        for number in (5, 10, 15, 20, 25, 30):
            if number > month.days_in_month:
                continue
            day = month.replace(day=number)
            while not is_business_day(day):
                day -= pd.Timedelta("1D")
            days.add(day)
    return sorted(d for d in days if start <= d <= end)


def other_days(end):
    gotobi = set(gotobi_days(START, end))
    return [d for d in pd.bdate_range("2020-01-06", end) if is_business_day(d) and d not in gotobi]


def profit_factor(x):
    return x[x > 0].sum() / -x[x < 0].sum()


def pip_size(pair):
    return 0.01 if pair.endswith("JPY") else 0.0001


def load_ticks(pair):
    """{day: (seconds after 00:00 UTC, bid, ask)} from data/ticks/PAIR/*.parquet (columns t, bid, ask; t in UTC)."""
    folder = os.path.join(DATA, "ticks", pair)
    files = sorted(f for f in os.listdir(folder) if f.endswith(".parquet"))
    ticks = pd.concat([pd.read_parquet(os.path.join(folder, f), columns=["t", "bid", "ask"]) for f in files])
    ticks = ticks.sort_values("t", kind="stable")
    day = ticks.t.dt.normalize()
    seconds = (ticks.t - day).dt.total_seconds().to_numpy()
    day, bid, ask = day.to_numpy(), ticks.bid.to_numpy(), ticks.ask.to_numpy()
    cut = np.r_[0, np.flatnonzero(day[1:] != day[:-1]) + 1, len(day)]
    return {pd.Timestamp(day[i]): (seconds[i:j], bid[i:j], ask[i:j]) for i, j in zip(cut[:-1], cut[1:])}
