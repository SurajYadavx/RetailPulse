"""One command generates the database, analysis and teaching materials."""
from time import perf_counter
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, mean_absolute_error, r2_score)
from sklearn.model_selection import train_test_split
from threadpoolctl import threadpool_limits
from . import ROOT, RAW, DATA, REPORT, FIG, BI, CUT, SEED
from .get_data import get_data
from .clean import clean
from .build_db import build_db
from .features import features, COLS, preprocessing
from .labels import outcomes
from .cluster import cluster
from .stats_tests import tests
from .select_model import select
from .score import score


def evaluate(scores):
    test = scores[scores.split=="Test"]
    y, p = test.churn, test.probability
    pred = p >= .5
    return dict(accuracy=accuracy_score(y,pred), precision=precision_score(y,pred),
                recall=recall_score(y,pred), f1=f1_score(y,pred), roc_auc=roc_auc_score(y,p),
                confusion=confusion_matrix(y,pred).tolist())


def spend(dev,test):
    reg = LinearRegression().fit(dev[COLS],dev.future_spend)
    pred = reg.predict(test[COLS])
    residuals = test.future_spend - pred
    fig, ax = plt.subplots(1,2,figsize=(9,3))
    ax[0].scatter(pred,residuals,s=8,alpha=.4)
    ax[0].axhline(0,color="orange")
    ax[0].set(xlabel="Predicted spend (£)",ylabel="Actual minus prediction (£)")
    ax[1].hist(residuals,bins=40)
    ax[1].set(xlabel="Error (£)",ylabel="Customers")
    fig.tight_layout()
    fig.savefig(FIG/"residuals.png")
    plt.close(fig)
    return {"mae":mean_absolute_error(test.future_spend,pred),"r2":r2_score(test.future_spend,pred)}


def main():
    start = perf_counter()
    for folder in [RAW,DATA,BI,REPORT,FIG]:
        folder.mkdir(exist_ok=True,parents=True)
    raw, source = get_data()
    print(source, len(raw), flush=True)
    lines = clean(raw)
    x = features(lines)
    x["churn"], x["future_spend"] = outcomes(lines,x.index)
    engine = build_db(lines)
    past = lines[(lines.date<CUT) & ~lines.returned].copy()
    past["month"] = past.date.dt.strftime("%Y-%m-01")
    monthly = past.groupby(["month","customer_id"]).agg(
        sales=("amount","sum"),orders=("invoice","nunique")).reset_index()
    monthly.to_csv(BI/"sales_monthly.csv",index=False)
    x[["country"]].to_csv(BI/"customers.csv")
    with threadpool_limits(limits=1):
        x["segment"], hierarchy = cluster(x)
        train_ids, test_ids = train_test_split(x.index,test_size=.2,stratify=x.churn,random_state=SEED)
        x["split"] = "Train"
        x.loc[test_ids,"split"] = "Test"
        x.to_csv(DATA/"features.csv")
        dev, test = x.loc[train_ids], x.loc[test_ids]
        stats = tests(dev)
        z = preprocessing().fit_transform(dev[COLS])
        variance = PCA(2,random_state=SEED).fit(z).explained_variance_ratio_.sum()
        model, winner, details = select(dev[COLS],dev.churn)
        scores = score(model,x,dev,engine)
        info = dict(source=source, raw=len(raw), cleaned=len(lines), winner=winner,
                    test=evaluate(scores), searches=details, pca=variance, hierarchy=hierarchy,
                    stats=stats, spend=spend(dev,test), seconds=round(perf_counter()-start))
    engine.dispose()
    (REPORT/"metrics.json").write_text(json.dumps(info,indent=2))
    print(info,flush=True)
    from .eda import publish
    publish(scores,monthly,dev,info)


if __name__=="__main__":
    main()
