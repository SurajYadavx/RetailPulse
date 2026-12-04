"""Start with python -m streamlit run app.py."""
import json
import pandas as pd
import streamlit as st
from retailpulse import BI, REPORT
from retailpulse.view import STYLE, header, overview, queue

st.set_page_config(page_title="RetailPulse | Customer review", layout="wide")
if not (REPORT/"metrics.json").exists():
    st.info("Run python -m retailpulse.run_all first.")
    st.stop()

info = json.loads((REPORT/"metrics.json").read_text())
scores = pd.read_csv(BI/"churn_scores.csv")
sales = pd.read_csv(BI/"sales_monthly.csv")
st.html(STYLE + header(info["source"]))
left, right = st.columns(2)
country = left.selectbox("Country", ["All countries"] + sorted(scores.country.unique()))
if country != "All countries":
    scores = scores[scores.country == country]
segment = right.selectbox("Customer group", ["All groups"] + sorted(scores.segment.unique()))
if segment != "All groups":
    scores = scores[scores.segment == segment]
st.html(STYLE + overview(scores,sales))

st.subheader("Who should we review first?")
band = st.radio("Risk level",["High","Medium","Low","All"],horizontal=True,
                label_visibility="collapsed")
rows = scores if band=="All" else scores[scores.risk_band==band]
st.html(STYLE + queue(rows))
st.download_button("Download this list",rows.to_csv(index=False),"customer_review.csv",
                   mime="text/csv",disabled=rows.empty)
with st.expander("How do I explain this dashboard?"):
    st.write("We use past orders to estimate who may go 90 days without buying. A longer shopping gap can be a warning sign.")
    st.write("High means 70% or more. Medium starts at 40%. Low is below 40%. The buttons only filter the review list.")
    st.write("Sales to watch is what high-risk customers spent in the previous 90 days. It is not a forecast of money lost.")
    st.write("This is a historical classroom exercise. The list includes training customers. Use the separate test results below to judge the model.")
with st.expander("Course work · Compare the models"):
    st.write(f"Selected model — {info['winner']}. We prefer an easy explanation when ranking quality is close.")
    st.write(f"On unseen customers, the model identified {info['test']['recall']:.0%} of those who stopped buying at a 50% threshold.")
    st.caption("Training results averaged over five folds. Higher ROC-AUC means better ranking.")
    st.dataframe(pd.read_csv(REPORT/"model_comparison.csv").round(3),hide_index=True)
    st.bar_chart(scores.groupby("segment").churn.mean().mul(100).rename("Observed churn (%)"))
