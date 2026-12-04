from scipy.stats import ttest_ind, chi2_contingency
import pandas as pd


def tests(df):
    a = df.loc[df.churn == 1, "spend"]
    b = df.loc[df.churn == 0, "spend"]
    checks = [
        ("Do the groups differ in mean past spend?", ttest_ind(a,b,equal_var=False).pvalue,
         "Mean spend differs between the groups."),
        ("Does churn vary by segment?", chi2_contingency(pd.crosstab(df.segment,df.churn)).pvalue,
         "Segment and churn are associated.")]
    lines = []
    for question, p, finding in checks:
        conclusion = finding if p < .05 else "The sample gives too little evidence of a difference."
        value = f"{p:.3g}" if p else "below floating-point precision"
        lines.append(f"{question} p = {value}. {conclusion}")
        print(lines[-1])
    return lines
