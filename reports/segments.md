*Real · UCI Online Retail II*

# What do the groups mean?

Read the middle shopper in each group using the medians below.

| Group | Buyers | Days since purchase | Orders | Spend |
|---|---:|---:|---:|---:|
| Frequent buyers | 886 | 23 | 13.0 | £5,281 |
| Inactive buyers | 2,068 | 322 | 1.0 | £290 |
| Occasional buyers | 764 | 32 | 3.0 | £647 |
| Returning buyers | 1,531 | 178 | 4.0 | £1,443 |

K-Means uses scaled log values of recency, frequency and spend. Names follow
the ranking of their medians. We tested two through six groups and chose
4 by combining elbow distance and silhouette among three to five
groups, enough for distinct actions. K-Means silhouette was 0.379
versus 0.253 for hierarchical clustering. Higher means better
separation. DBSCAN labels isolated points as -1. These groups describe customers
and never enter the classifier. See [group assignments](../bi/exports/segments.csv).
