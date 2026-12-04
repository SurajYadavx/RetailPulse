"""Create the offline dashboard and short reports from this run's numbers."""
import matplotlib.pyplot as plt
import pandas as pd
from . import ROOT, REPORT, FIG
from .view import STYLE, header, overview, queue
from .score import ACTIONS


def chart(values, title, filename, percent=False):
    fig, ax = plt.subplots(figsize=(7.3,3.1))
    bars = ax.barh(values.index,values,color="#137c76",height=.56)
    labels = [f"{v:.0%}" if percent else f"{v:,.0f}" for v in values]
    ax.bar_label(bars,labels=labels,padding=5)
    ax.set_xlim(0,1.05 if percent else max(values)*1.2)
    ax.set_title(title,loc="left",pad=12,fontsize=13,weight="bold")
    ax.set_xticks([])
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG/filename,dpi=135)
    plt.close(fig)


def publish(scores,monthly,dev,info):
    source = info["source"]
    def write(name,text):
        (REPORT/name).write_text(f"*{source}*\n\n"+text.strip()+"\n",encoding="utf-8")
    template = (ROOT/"README.template.md").read_text(encoding="utf-8")
    (ROOT/"README.md").write_text(template.format(**info),encoding="utf-8")
    high = scores[scores.probability>=.7]
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>RetailPulse | Dashboard preview</title>{STYLE}
    <body style="background:#f5f8fa;margin:0;padding:3%;font-family:Segoe UI,Arial;color:#183348">
    <main style="max-width:1120px;margin:auto"><p>Dashboard preview · All countries and groups</p>
    {header(source)}{overview(scores,monthly)}
    <h2>Who should we review first?</h2>{queue(high)}
    <p>Historical classroom example. Sales to watch represents past purchases, not a loss forecast.
    Open the Streamlit app to filter the list.</p></main></body></html>"""
    (REPORT/"dashboard_preview.html").write_text(page,encoding="utf-8")
    rates = scores.groupby("segment").probability.mean().sort_values()
    gaps = scores.groupby("risk_band").recency.median().sort_values()
    chart(rates,f"{rates.index[-1]} have the highest average risk","risk.png",True)
    chart(gaps,f"{gaps.index[-1]}-risk shoppers have the longest median gap in days","gaps.png")
    actions = "\n".join(f"- **{g}** — {ACTIONS[g]}." for g in rates.index[::-1][:3])
    write("data_story.md",f"""# The next customer review

## What happened?
Of {len(scores):,} buyers, {len(high):,} have at least a 70% estimated chance of placing
no order over the next 90 days. They spent £{high.recent_spend.sum():,.2f} in the previous
90 days. Many have already paused buying, so recent sales can be small even when
many shoppers are flagged.

![Average risk by group](figures/risk.png)

## Why does it matter?
The highest-risk group by customer segment averages {rates.max():.0%} risk.
A long gap is a useful warning, but a seasonal buyer may return without any offer.
Past spending is not a forecast of lost sales.

![Median days since purchase by risk band](figures/gaps.png)

## What should we do?
{actions}

Check consent first. Compare approved outreach with a randomly selected group
receiving usual service before expanding the campaign.""")
    choices = pd.read_csv(REPORT/"cluster_choices.csv")
    chosen = choices[choices.chosen].iloc[0]
    lines = []
    for name, group in scores.groupby("segment"):
        buyers = monthly[monthly.customer_id.isin(group.customer_id)]
        money = buyers.groupby("customer_id").sales.sum().median()
        lines.append(f"| {name} | {len(group):,} | {group.recency.median():.0f} | {group.frequency.median():.1f} | £{money:,.0f} |")
    write("segments.md",f"""# What do the groups mean?

Read the middle shopper in each group using the medians below.

| Group | Buyers | Days since purchase | Orders | Spend |
|---|---:|---:|---:|---:|
{chr(10).join(lines)}

K-Means uses scaled log values of recency, frequency and spend. Names follow
the ranking of their medians. We tested two through six groups and chose
{int(chosen.k)} by combining elbow distance and silhouette among three to five
groups, enough for distinct actions. K-Means silhouette was {chosen.silhouette:.3f}
versus {info['hierarchy']:.3f} for hierarchical clustering. Higher means better
separation. DBSCAN labels isolated points as -1. These groups describe customers
and never enter the classifier. See [group assignments](../bi/exports/segments.csv).""")
    decisions(scores,info,write)


def decisions(scores, info, write):
    test = scores[scores.split=="Test"].copy()
    test["wrong"] = (test.probability>=.5) != test.churn
    errors = test.groupby("segment").wrong.agg(["size","mean"]).sort_values("mean")
    breakdown = "\n".join(f"- {g} — {r['mean']:.1%} wrong among {int(r['size'])} shoppers."
                          for g,r in errors.iterrows())
    write("bias_checklist.md",f"""# Review before any contact

- [ ] Survivorship — keep customers who stopped buying, including one-time buyers.
- [ ] Selection — count missing IDs and compare countries. Anonymous buyers are absent.
- [ ] Confirmation — inspect unexpected returns and missed churners.
- [ ] Anchoring — compare recall, false alarms and ranking as well as accuracy.
- [ ] Overconfidence and automation — check service history before approving any action.
- [ ] Groupthink — ask reviewers to make independent choices before discussing.

## Error check on unseen customers
{breakdown}

The gap is {(errors['mean'].max()-errors['mean'].min())*100:.1f} percentage points
at a 50% threshold. Investigate the highest-error group before relying on scores.
Group sizes differ. This check cannot establish fairness.""")
    write("decision_memo.md","""# A person makes the decision

Review up to 100 highest scores each week. Confirm consent, check recent orders,
complaints and contact limits, then record the reviewer's decision and reason.
Ignore stale scores, open disputes, opt-outs and inappropriate seasonal reminders.
Never use the score to deny service, set prices or send automatic messages.
These historical data contain no outreach permissions. Do not contact anyone.
For a future pilot, track repeat purchases, costs, complaints and opt-outs.""")
    write("problem_statement.md","""# Who should we review first?

**Goal.** At the next weekly review, give the retention lead a list of up to 100
existing buyers. Aim for at least 1.2 times the usual inactivity rate in the
first 100 unseen cases. A small list fits manual review capacity. The business
goal is more repeat purchases, which needs a separate randomized outreach trial.

**Definition.** Include customers who bought before 1 September 2011. Churn
means no positive purchase from 1 September through 29 November inclusive.
Late sales, cancellations and refunds never count as purchases in that window.

**Hypotheses.** Long purchase gaps signal inactivity. Past spend differs between
returners and non-returners. Customer groups have different churn rates.

**Assumed interviews.** A manager needs a weekly shortlist. Agents need the last
order and an action to consider. Validate both during a trial review, train staff
on overrides, and track completion, complaints and repeat sales after 90 days.""")
    write("issue_tree.md","""# Why did the customer stop buying?

Assign one primary reason per case using the first matching answer from a
customer survey. Keep other explanations as notes to avoid double counting.

- Need ended or changed → lifecycle. Check seasonal history and survey responses.
- Need remains, but the item is unavailable → range. Check stock and search logs.
- Item available, but too expensive → price. Compare quotes and discount history.
- Price acceptable, but service failed → service. Check complaints and refunds.
- Service acceptable, but delivery failed → shipping. Check promised and actual dates.
- All of these acceptable, but another shop won → competition. Ask where they switched.
- No match or no response → unknown. Follow up with a voluntary interview.

Invoices show shopping patterns. They cannot establish the underlying motive.""")
    table = pd.read_csv(REPORT/"model_comparison.csv")
    selected = table[table.selected].iloc[0]
    leader = table.iloc[0]
    m = info["test"]
    lift = test.head(100).churn.mean()/test.churn.mean()
    write("model_choice.md",f"""# Why choose {info['winner']}?

The best five-fold ranking score was {leader.roc_auc:.4f} from {leader.model}.
The rule favors the best simple classifier within 0.015 ROC-AUC of the leader,
otherwise the leader wins. {selected.model} scored {selected.roc_auc:.4f}.
This lets us explain a small trade-off in ranking quality. The majority rule
is a reference only. The seconds column sums fitting time across five folds.

On {len(test):,} untouched customers the chosen model achieved ROC-AUC
{m['roc_auc']:.3f}, accuracy {m['accuracy']:.1%}, precision {m['precision']:.1%},
recall {m['recall']:.1%} and F1 {m['f1']:.3f}. The first 100 scores concentrated
churners at {lift:.2f} times the overall test rate. Confusion matrix at 50%,
actual rows and predicted columns ordered retained then churned, was {m['confusion']}.
Accuracy alone can hide a model that always predicts the common class.

Positive logistic coefficients raise estimated risk as a scaled feature rises,
holding the others fixed. Negative coefficients lower it. See coefficients.csv
for all three penalties. PCA kept {info['pca']:.1%} in two dimensions and was
used for teaching only. See metrics.json for pruning, forest settings and OOB accuracy.

{chr(10).join(info['stats'])}

These tests use training customers. They describe associations, not causes.""")
