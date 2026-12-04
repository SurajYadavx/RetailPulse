"""Compare candidate groups on scaled, log-transformed purchase history."""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, AgglomerativeClustering, DBSCAN
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from . import BI, REPORT, SEED


def cluster(df):
    z = StandardScaler().fit_transform(np.log1p(df[["recency","frequency","spend"]]))
    rows, models = [], {}
    for k in range(2, 7):
        model = KMeans(k, random_state=SEED, n_init=10).fit(z)
        models[k] = model
        quality = silhouette_score(z, model.labels_, sample_size=1500, random_state=SEED)
        rows.append([k, model.inertia_, quality])
    results = pd.DataFrame(rows, columns=["k","inertia","silhouette"])
    # Distance from the line joining the first and last inertia values.
    loss = results.inertia
    results["elbow"] = (loss.max()-loss)/(loss.max()-loss.min()) - (results.k-2)/4
    choices = results[results.k.between(3,5)].copy()
    best = (choices.silhouette + choices.elbow).idxmax()
    k = int(results.loc[best,"k"])
    results["chosen"] = results.k == k
    results.to_csv(REPORT / "cluster_choices.csv", index=False)
    groups = pd.DataFrame(index=df.index)
    groups["kmeans"] = models[k].labels_
    groups["hierarchical"] = AgglomerativeClustering(k).fit_predict(z)
    groups["dbscan"] = DBSCAN(eps=.25, min_samples=15).fit_predict(z)
    other = silhouette_score(z, groups.hierarchical, sample_size=1500, random_state=SEED)
    # Rank cluster medians from long gaps and low spend to frequent, high spend.
    med = df.groupby(groups.kmeans)[["recency","frequency","spend"]].median()
    rank = med.frequency.rank() + med.spend.rank() - med.recency.rank()
    names = {3:["Inactive buyers","Occasional buyers","Regular buyers"],
             4:["Inactive buyers","Occasional buyers","Returning buyers","Frequent buyers"],
             5:["Inactive buyers","Occasional buyers","Returning buyers","Regular buyers","Frequent buyers"]}[k]
    groups["segment"] = groups.kmeans.map(dict(zip(rank.sort_values().index, names)))
    groups.to_csv(BI / "segments.csv")
    return groups.segment, other
