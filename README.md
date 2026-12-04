# RetailPulse
See how much customers bought and who might stop buying.  
Review the highest risks and decide whether a reminder makes sense.  
**Data for this run — Real · UCI Online Retail II.** This is a classroom project.

[Open the offline dashboard](reports/dashboard_preview.html) or read the
[store manager's story](reports/data_story.md). The preview opens in any browser.
Use Streamlit to change the filters.

## Run it

Use Python 3.11 or newer. Open a terminal in the FDS folder.
A virtual environment is optional.

```powershell
python -m pip install -r requirements.txt
make all
python -m streamlit run app.py
```

On Windows you can also run **python -m retailpulse.run_all** or **python run_all.py**.
The Makefile also runs **python -m pytest -q**. The measured build through scoring
took 105 seconds on this computer. Allow extra time for the first download,
Excel conversion and tests. Later runs use the cached CSV. Open the notebooks
with **python -m jupyterlab notebooks** after building.

## Explain it in class

1. Look back at orders before 1 September 2011. Remove repeat rows, anonymous
   sales and invalid prices. Keep returns separately. Count only positive purchases.
2. Group shoppers by how recently, how often and how much they bought.
3. Estimate the chance of no purchase from 1 September through 29 November 2011.
   Review high-risk shoppers first. The 70% contact-review threshold is stricter
   than the 50% threshold used to grade the model.
4. Open the [ranked list](bi/exports/churn_scores.csv). The three signed reasons
   compare the score with replacing one input at a time by its training median.
   “pp” means percentage points. Positive values raise the estimate. These are
   model sensitivities, not causes. The sales card shows recent gross purchases
   by high-risk customers, not money guaranteed to be lost.

## Eight Fractal courses

| Course | Project evidence |
|---|---|
| Structured Approach to Problem Solving | [Problem](reports/problem_statement.md) and [issue tree](reports/issue_tree.md) |
| Data Analysis Using SQL | [Load guide](sql/02_load_notes.md) and [SQL joins](sql/05_joins_subqueries.sql) |
| Insights of Power BI | [One-page guide](bi/README_powerbi.md) and [DAX](bi/measures.dax) |
| Python for Data Science | [Cleaning and charts](notebooks/02_wrangling_and_eda.ipynb) and [features](notebooks/03_features_and_preprocessing.ipynb) |
| Human Decision Making and its Biases | [Review rules](reports/decision_memo.md) and [bias checks](reports/bias_checklist.md) |
| Foundations of Machine Learning | [Baseline models](notebooks/04_models_baseline.ipynb) and [segments](reports/segments.md) |
| Advanced Machine Learning Algorithms | [Advanced models](notebooks/05_models_advanced.ipynb) and [model choice](reports/model_choice.md) |
| Data Storytelling | [Manager story](reports/data_story.md) and [interactive app](app.py) |

## What to keep in mind

The 90-day rule may flag seasonal shoppers. Results depend on this retailer
and date. A random holdout tests unseen shoppers at one date. It cannot
establish future performance or prove that a message changes behavior.
All scores are advisory. No production deployment or automated outreach.

The pipeline tries [Online Retail II, D. Chen, UCI](https://doi.org/10.24432/C5CG6D)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It cleans and
summarizes those transactions. If unavailable, it generates seeded practice
lines. Check the source above. Large raw and processed files stay local.
The saved model is in data/processed/model.joblib. Load only trusted models.
See [model comparison](reports/model_comparison.csv) for training times and
[metrics](reports/metrics.json) for the test results and spend regression.
