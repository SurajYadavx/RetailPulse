*Real · UCI Online Retail II*

# Why choose Elastic Net?

The best five-fold ranking score was 0.8057 from Extra trees.
The rule favors the best simple classifier within 0.015 ROC-AUC of the leader,
otherwise the leader wins. Elastic Net scored 0.7928.
This lets us explain a small trade-off in ranking quality. The majority rule
is a reference only. The seconds column sums fitting time across five folds.

On 1,050 untouched customers the chosen model achieved ROC-AUC
0.781, accuracy 72.2%, precision 74.0%,
recall 79.4% and F1 0.766. The first 100 scores concentrated
churners at 1.62 times the overall test rate. Confusion matrix at 50%,
actual rows and predicted columns ordered retained then churned, was [[280, 168], [124, 478]].
Accuracy alone can hide a model that always predicts the common class.

Positive logistic coefficients raise estimated risk as a scaled feature rises,
holding the others fixed. Negative coefficients lower it. See coefficients.csv
for all three penalties. PCA kept 45.6% in two dimensions and was
used for teaching only. See metrics.json for pruning, forest settings and OOB accuracy.

Do the groups differ in mean past spend? p = 1.35e-14. Mean spend differs between the groups.
Does churn vary by segment? p = 5.33e-195. Segment and churn are associated.

These tests use training customers. They describe associations, not causes.
