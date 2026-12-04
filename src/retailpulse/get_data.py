"""Cache the original UCI archive. A seeded practice dataset works offline."""
from io import BytesIO
from urllib.request import urlopen
from zipfile import ZipFile, is_zipfile, BadZipFile
import numpy as np
import pandas as pd
from . import RAW, SEED

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"


def synthetic():
    rng = np.random.default_rng(SEED)
    n, m = 5000, 60000
    start = rng.integers(0, 480, n)
    # Regulars buy more often. Some shoppers slowly stop coming back.
    rate = rng.lognormal(0, .8, n)
    fade = rng.integers(490, 900, n)
    who = rng.choice(n, m, p=rate / rate.sum())
    end = np.minimum(fade[who], 730)
    days = rng.integers(start[who], end)
    late = rng.random(m) < .07
    days[late] = rng.integers(start[who][late], 730)
    ids = np.repeat(np.arange(m), 3)
    products = rng.integers(1, 800, len(ids))
    prices = rng.uniform(.5, 22, 800).round(2)
    country = rng.choice(["United Kingdom","France","Germany","Spain"], n, p=[.8,.08,.08,.04])
    data = pd.DataFrame({
        "Invoice": (100000 + ids).astype(str), "StockCode": products.astype(str),
        "Description": np.char.add("Gift ", products.astype(str)),
        "Quantity": rng.integers(1, 10, len(ids)),
        "InvoiceDate": pd.Timestamp("2009-12-01") + pd.to_timedelta(days[ids], unit="D"),
        "Price": prices[products], "Customer ID": 12000 + who[ids], "Country": country[who[ids]]})
    cancel = rng.random(m)[ids] < .04
    data.loc[cancel, "Invoice"] = "C" + data.loc[cancel, "Invoice"]
    data.loc[cancel, "Quantity"] *= -1
    data.loc[::300, "Customer ID"] = np.nan
    data.loc[::5000, "Quantity"] = 999
    return pd.concat([data, data.head(50)], ignore_index=True)


def get_data():
    archive = RAW / "uci.zip"
    cache = RAW / "transactions.csv"
    if cache.exists():
        return pd.read_csv(cache, dtype={"Invoice":str,"StockCode":str}), "Real · UCI Online Retail II"
    try:
        if not is_zipfile(archive):
            with urlopen(URL, timeout=60) as response:
                archive.write_bytes(response.read())
        with ZipFile(archive) as bundle:
            book = next(n for n in bundle.namelist() if n.endswith(".xlsx"))
            sheets = pd.read_excel(BytesIO(bundle.read(book)), sheet_name=None,
                                   engine="calamine", dtype={"Invoice":str, "StockCode":str})
        raw = pd.concat(sheets.values(), ignore_index=True)
        raw.to_csv(cache, index=False)
        return raw, "Real · UCI Online Retail II"
    except (OSError, ValueError, StopIteration, EOFError, BadZipFile) as error:
        print("UCI unavailable, using practice data.", error)
        raw = synthetic()
        raw.to_csv(RAW / "synthetic.csv", index=False)
        return raw, "Synthetic · seeded practice transactions"

