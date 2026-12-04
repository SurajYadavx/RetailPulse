import numpy as np
import pandas as pd
from . import BI
from .features import COLS, NAMES


def score(model, frame, dev, engine):
    x = frame[COLS]
    risk = model.predict_proba(x)[:,1]
    # Compare each input with its typical training value.
    changes = {}
    for col, title in zip(COLS, NAMES):
        alternative = x.copy()
        alternative[col] = dev[col].median()
        changes[title] = risk - model.predict_proba(alternative)[:,1]
    effects = pd.DataFrame(changes,index=x.index)
    effects.abs().mean().sort_values(ascending=False).rename("importance").rename_axis(
        "feature").to_csv(BI/"feature_importance.csv")
    def explain(row):
        top = row.abs().nlargest(3).index
        return " | ".join(f"{key} {row[key]*100:+.1f} pp" for key in top)
    scores = frame[["country","segment","recency","frequency","recent_spend","churn","split"]].copy()
    scores["probability"] = risk
    scores["risk_band"] = np.select([risk>=.7,risk>=.4],["High","Medium"],default="Low")
    scores["reasons"] = effects.apply(explain,axis=1)
    scores["action"] = scores.segment.map(ACTIONS)
    scores = scores.reset_index().sort_values(["probability","customer_id"],ascending=[False,True])
    scores.to_csv(BI/"churn_scores.csv",index=False)
    scores[["customer_id","probability","risk_band","segment","reasons"]].to_sql(
        "churn_scores",engine,if_exists="append",index=False)
    return scores


ACTIONS = {"Inactive buyers":"Check whether a win-back message fits",
           "Occasional buyers":"Review a reminder for a past purchase",
           "Returning buyers":"Check for an unresolved return",
           "Regular buyers":"Review a personal check-in",
           "Frequent buyers":"Ask a manager to check recent service"}
