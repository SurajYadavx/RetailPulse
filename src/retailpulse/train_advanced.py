import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.ensemble import (AdaBoostClassifier, BaggingClassifier, ExtraTreesClassifier,
    GradientBoostingClassifier, RandomForestClassifier, StackingClassifier, VotingClassifier)
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RandomizedSearchCV, train_test_split
from sklearn.tree import DecisionTreeClassifier
from .train_baseline import logistic
from . import SEED

class Blend(ClassifierMixin, BaseEstimator):
    """Fit base learners on one part and learn their weights on a separate part."""
    def fit(self, X, y):
        a, b, ya, yb = train_test_split(X, y, test_size=.25, stratify=y, random_state=SEED)
        self.models_ = [model.fit(a, ya) for _, model in bases()]
        self.meta_ = LogisticRegression().fit(self.inputs(b), yb)
        self.classes_ = self.meta_.classes_
        return self

    def inputs(self, X):
        return np.column_stack([model.predict_proba(X)[:, 1] for model in self.models_])

    def predict_proba(self, X):
        return self.meta_.predict_proba(self.inputs(X))

    def predict(self, X):
        return self.meta_.predict(self.inputs(X))




def bases():
    return [("logit", logistic()), ("forest", RandomForestClassifier(
        n_estimators=35, min_samples_leaf=12, random_state=SEED))]


def advanced():
    forest = RandomizedSearchCV(RandomForestClassifier(n_estimators=50, oob_score=True,
        random_state=SEED), {"min_samples_leaf":[4,12,25], "max_depth":[5,9,None]},
        n_iter=3, cv=3, scoring="roc_auc", random_state=SEED)
    models = {
        "Logistic L1":logistic(1), "Elastic Net":logistic(.5),
        "Bagging":BaggingClassifier(DecisionTreeClassifier(min_samples_leaf=15),
                                    n_estimators=35, random_state=SEED),
        "Random forest":forest,
        "Extra trees":ExtraTreesClassifier(n_estimators=65, bootstrap=True,
            oob_score=True, min_samples_leaf=6, random_state=SEED),
        "AdaBoost":AdaBoostClassifier(random_state=SEED),
        "Gradient boosting":GradientBoostingClassifier(n_estimators=55, random_state=SEED),
        "Voting":VotingClassifier(bases(), voting="soft"),
        "Stacking":StackingClassifier(bases(), cv=3), "Blending":Blend()
    }
    try:
        from lightgbm import LGBMClassifier
        models["LightGBM"] = LGBMClassifier(n_estimators=50, num_leaves=12, verbosity=-1,
                                            n_jobs=1, random_state=SEED)
    except (ImportError, OSError):
        print("LightGBM unavailable. Using scikit-learn gradient boosting.")
    return models
