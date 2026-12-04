from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.tree import DecisionTreeClassifier
from .features import preprocessing
from . import SEED


def logistic(ratio=0):
    return make_pipeline(preprocessing(), LogisticRegression(
        solver="saga", l1_ratio=ratio, max_iter=2000, tol=.001, random_state=SEED))


def baseline():
    tree = GridSearchCV(DecisionTreeClassifier(random_state=SEED),
        {"max_depth":[3,5], "ccp_alpha":[.001,.004]}, scoring="roc_auc", cv=3)
    return {"Majority": DummyClassifier(strategy="most_frequent"),
            "Logistic L2": logistic(), "Pruned tree":tree}
