"""Select on training folds. Keep the test customers separate until the end."""
import joblib
import pandas as pd
from sklearn.model_selection import StratifiedKFold, cross_validate
from . import BI, REPORT, DATA, SEED
from .features import NAMES
from .train_baseline import baseline
from .train_advanced import advanced


def select(X,y):
    models = {**baseline(), **advanced()}
    folds = StratifiedKFold(5, shuffle=True, random_state=SEED)
    rows, weights, details = [], {}, {}
    for name, model in models.items():
        print("Comparing", name, flush=True)
        scores = cross_validate(model, X, y, cv=folds, error_score="raise",
            scoring=["accuracy","roc_auc","precision","recall","f1"])
        metrics = {key[5:]:v.mean() for key,v in scores.items() if key.startswith("test_")}
        easy = name in ["Logistic L2","Logistic L1","Elastic Net","Pruned tree","Majority"]
        rows.append(dict(model=name, **metrics, seconds=scores["fit_time"].sum(),
                         explanation="Simple" if easy else "Ensemble"))
        if name in ["Logistic L2","Logistic L1","Elastic Net"]:
            weights[name] = model.fit(X,y)[-1].coef_[0]
        if name in ["Pruned tree","Random forest","Extra trees"]:
            model.fit(X,y)
            if hasattr(model,"best_params_"):
                details[name] = model.best_params_
                models[name] = model.best_estimator_
            if name != "Pruned tree":
                details[name+" OOB accuracy"] = models[name].oob_score_
    pd.DataFrame(weights,index=NAMES).rename_axis("feature").to_csv(REPORT/"coefficients.csv")
    table = pd.DataFrame(rows).sort_values("roc_auc",ascending=False)
    # Give a transparent model preference when the gap is small.
    close = table[(table.roc_auc >= table.roc_auc.max()-.015) & (table.explanation=="Simple")
                  & (table.model!="Majority")]
    winner = (close if len(close) else table).iloc[0].model
    table["selected"] = table.model == winner
    table.to_csv(REPORT/"model_comparison.csv",index=False)
    model = models[winner].fit(X,y)
    joblib.dump(model, DATA/"model.joblib")
    return model, winner, details
