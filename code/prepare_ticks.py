"""Turn HistData.com monthly tick zips into the small files the backtest reads.

1. On histdata.com, download "ASCII / Tick Data Quotes" for a pair, month by month.
2. Put the zips in one folder.
3. python prepare_ticks.py USDJPY path/to/zips

Only 9:45 to 10:35 AM Tokyo time is kept.

Clock: the site says its times are fixed EST, but in the files I checked they are London time minus 5 hours,
so they follow the European clock changes. That is what is converted to UTC here.
"""
import glob
import os
import re
import sys
import zipfile
import pandas as pd
from common import DATA


def convert(path, pair):
    with zipfile.ZipFile(path) as archive:
        name = next(n for n in archive.namelist() if n.lower().endswith(".csv"))
        if pair not in name.upper():
            return None
        month = re.search(r"(20\d{4})", name).group(1)
        parts = []
        with archive.open(name) as handle:
            for chunk in pd.read_csv(handle, header=None, names=["t", "bid", "ask", "volume"], usecols=[0, 1, 2],
                                     dtype={"t": str}, chunksize=200_000):
                t = pd.to_datetime(chunk.t, format="%Y%m%d %H%M%S%f") + pd.Timedelta(hours=5)
                t = t.dt.tz_localize("Europe/London", ambiguous=True, nonexistent="shift_forward")
                chunk["t"] = t.dt.tz_convert("UTC").dt.tz_localize(None).astype("datetime64[ns]")
                minute = chunk.t.dt.hour * 60 + chunk.t.dt.minute
                parts.append(chunk[(minute >= 45) & (minute <= 95)])
    ticks = pd.concat(parts).sort_values("t", kind="stable").reset_index(drop=True)
    assert (ticks.ask >= ticks.bid).all() and not ticks.isna().any().any(), "bad prices in " + path
    folder = os.path.join(DATA, "ticks", pair)
    os.makedirs(folder, exist_ok=True)
    ticks.to_parquet(os.path.join(folder, f"{pair}_ticks_{month}.parquet"))
    return month, len(ticks)


if __name__ == "__main__":
    pair, source = sys.argv[1].upper(), sys.argv[2]
    for path in sorted(glob.glob(os.path.join(source, "*.zip"))):
        done = convert(path, pair)
        if done:
            print(pair, *done)
