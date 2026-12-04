import pandas as pd
from sklearn.preprocessing import StandardScaler, FunctionTransformer
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from . import CUT

COLS = ["recency","frequency","spend","basket","products","gap","returns","tenure","trend"]
NAMES = ["Days since purchase","Order count","Past spend","Average order","Different products",
         "Days between orders","Return share","Shopping history","Monthly spend change"]


def features(lines):
    past = lines[lines.date < CUT]
    sales = past[~past.returned]
    g = sales.groupby("customer_id")
    x = g.agg(frequency=("invoice","nunique"), spend=("amount","sum"),
              products=("product","nunique"), country=("country","last"))
    x["recency"] = (CUT - g.date.max().dt.normalize()).dt.days
    x["tenure"] = (CUT - g.date.min().dt.normalize()).dt.days
    x["basket"] = x.spend / x.frequency
    x["gap"] = ((x.tenure - x.recency) / (x.frequency-1).replace(0, float("nan"))).fillna(0)
    x["returns"] = past.groupby("customer_id").returned.mean()
    def month(offset):
        start = CUT - pd.DateOffset(months=offset)
        rows = sales[(sales.date >= start) & (sales.date < start + pd.DateOffset(months=1))]
        return rows.groupby("customer_id").amount.sum().reindex(x.index, fill_value=0)
    x["trend"] = month(1) - month(2)
    x["recent_spend"] = sales[sales.date >= CUT-pd.Timedelta(days=90)].groupby(
        "customer_id").amount.sum().reindex(x.index, fill_value=0)
    return x


def cap(x):
    # Fixed caps limit wholesale extremes without learning from future customers.
    limits = [730, 100, 30000, 3000, 1200, 730, 1, 730, 10000]
    return x.clip(lower=[-n for n in limits], upper=limits, axis=1)


def preprocessing():
    return make_pipeline(FunctionTransformer(cap), SimpleImputer(strategy="median"), StandardScaler())
