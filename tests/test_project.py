import json
import re
import sqlite3
import joblib
import numpy as np
import pandas as pd
from retailpulse import BI, CUT, DATA, END, ROOT, REPORT
from retailpulse.features import features, COLS
from retailpulse.labels import outcomes
from retailpulse.clean import clean


def sample():
    return pd.DataFrame({"customer_id":[1,1,1,2,1,2,3],
        "date":[CUT-pd.Timedelta(days=n) for n in [45,5,4,1,0,-90,-1]],
        "invoice":list("abcdefg"), "product":list("ababacc"),"country":"UK",
        "returned":[False,False,True,False,False,False,False],
        "amount":[10,30,-5,20,70,10,50]})


def test_features():
    x = features(sample())
    assert list(x.index)==[1,2]
    assert list(x.loc[1,["frequency","recency","spend","basket","products","gap","trend"]])==[2,5,40,20,2,40,20]
    assert x.loc[1,"returns"]==1/3


def test_churn_window():
    lines = sample()
    assert (END-CUT).days==90
    assert outcomes(lines,features(lines).index)[0].tolist()==[0,1]
    lines.loc[4,"returned"]=True
    assert outcomes(lines,features(lines).index)[0].tolist()==[1,1]


def test_no_leakage():
    lines = sample()
    past = features(lines)
    lines.loc[lines.date>=CUT,"amount"]=999999
    pd.testing.assert_frame_equal(past,features(lines))
    pd.testing.assert_frame_equal(past,features(lines[lines.date<CUT]))


def test_sql_and_exports():
    scores = pd.read_csv(BI/"churn_scores.csv")
    assert scores.probability.is_monotonic_decreasing
    assert scores.probability.between(0,1).all() and scores.customer_id.is_unique
    with sqlite3.connect(DATA/"retail.db") as conn:
        assert conn.execute("SELECT COUNT(*) FROM churn_scores").fetchone()[0]==len(scores)
        assert not conn.execute("PRAGMA foreign_key_check").fetchall()
    x = pd.read_csv(DATA/"features.csv").sort_values("customer_id")
    sql = pd.read_csv(DATA/"customer_summary.csv").sort_values("customer_id")
    np.testing.assert_allclose(x[sql.columns],sql,atol=.01)
    assert np.isclose(x.spend.sum(),pd.read_csv(BI/"sales_monthly.csv").sales.sum())
    model = joblib.load(DATA/"model.joblib")
    np.testing.assert_allclose(model.predict_proba(x[COLS])[:,1],
                               scores.sort_values("customer_id").probability)


def test_files():
    for name in ["customers","sales_monthly","churn_scores","segments","feature_importance"]:
        assert (BI/f"{name}.csv").stat().st_size>100
    for name in ["dashboard_preview.html","model_choice.md","data_story.md","model_comparison.csv",
                 "segments.md","figures/risk.png","figures/gaps.png"]:
        assert (REPORT/name).stat().st_size>100
    for path in [ROOT/"README.md",*REPORT.glob("*.md")]:
        for link in re.findall(r"\]\((.*?)\)",path.read_text(encoding="utf-8")):
            if not link.startswith("http"):
                assert (path.parent/link).is_file(),link


def test_app():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(ROOT/"app.py"),default_timeout=30).run()
    assert not app.exception
    app.selectbox[0].select("United Kingdom").run()
    app.selectbox[1].select("Inactive buyers").run()
    app.radio[0].set_value("All").run()
    assert not app.exception
    assert app.selectbox[1].value=="Inactive buyers"
