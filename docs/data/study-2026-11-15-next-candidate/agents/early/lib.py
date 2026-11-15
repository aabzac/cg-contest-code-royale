import math
import os
import pickle
import random

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 3.14   # Gold scale (task text)


def load(ver="v17"):
    return pickle.load(open(os.path.join(HERE, "games-%s.pkl" % ver), "rb"))


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def se(xs):
    xs = [x for x in xs if x is not None]
    n = len(xs)
    if n < 2:
        return float("nan")
    m = sum(xs) / n
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)


def med(xs):
    xs = sorted(x for x in xs if x is not None)
    return float(np.median(xs)) if xs else float("nan")


def q(xs, p):
    xs = [x for x in xs if x is not None]
    return float(np.percentile(xs, p)) if xs else float("nan")


def boot(xs, f=None, n=2000, seed=1):
    """95 % percentile bootstrap interval of f (mean by default) over items."""
    rnd = random.Random(seed)
    xs = list(xs)
    f = f or (lambda a: sum(a) / len(a))
    vals = []
    for _ in range(n):
        s = [xs[rnd.randrange(len(xs))] for _ in xs]
        try:
            vals.append(f(s))
        except ZeroDivisionError:
            pass
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def logit(X, y, names=None, ridge=0.0):
    """Newton logistic regression. X: n x k (include the constant yourself). Returns beta, se, loglik."""
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    b = np.zeros(X.shape[1])
    for _ in range(100):
        z = X @ b
        p = 1 / (1 + np.exp(-z))
        g = X.T @ (y - p) - ridge * b
        Hm = (X * (p * (1 - p))[:, None]).T @ X + ridge * np.eye(X.shape[1])
        step = np.linalg.solve(Hm, g)
        b = b + step
        if np.max(np.abs(step)) < 1e-10:
            break
    z = X @ b
    p = 1 / (1 + np.exp(-z))
    Hm = (X * (p * (1 - p))[:, None]).T @ X
    cov = np.linalg.inv(Hm)
    ll = float(np.sum(y * np.log(p + 1e-300) + (1 - y) * np.log(1 - p + 1e-300)))
    return b, np.sqrt(np.diag(cov)), ll


def ols(X, y):
    """OLS with HC1 robust SE. Returns beta, se, R2."""
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    n, k = X.shape
    XtX = np.linalg.inv(X.T @ X)
    b = XtX @ X.T @ y
    r = y - X @ b
    meat = (X * (r ** 2)[:, None]).T @ X
    cov = XtX @ meat @ XtX * n / (n - k)
    tss = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - float(np.sum(r ** 2)) / tss if tss > 0 else float("nan")
    return b, np.sqrt(np.diag(cov)), r2


def show(names, b, s, extra=""):
    for nme, bi, si in zip(names, b, s):
        print("    %-28s %+8.4f  SE %.4f  z %+5.2f" % (nme, bi, si, bi / si if si > 0 else float("nan")))
    if extra:
        print("    " + extra)
