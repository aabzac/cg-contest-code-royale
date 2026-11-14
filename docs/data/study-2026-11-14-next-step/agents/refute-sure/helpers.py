import numpy as np
def logit(X, y, names):
    X = np.asarray(X, float); y = np.asarray(y, float); b = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b)); Wt = p * (1 - p)
        Hm = X.T @ (X * Wt[:, None]); g = X.T @ (y - p); b += np.linalg.solve(Hm, g)
    se = np.sqrt(np.diag(np.linalg.inv(Hm)))
    return "  ".join("%s %+.3f (%.3f)" % (n, b[i], se[i]) for i, n in enumerate(names) if n != '1'), b, se

def ols(X, y, names):
    X = np.asarray(X, float); y = np.asarray(y, float)
    c, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ c; s2 = e @ e / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return "  ".join("%s %+.2f (%.2f)" % (n, c[i], se[i]) for i, n in enumerate(names) if n != '1'), c, se

def kd_before(turns, t0, t1):
    return sum(v[2] for t, v in turns.items() if t0 <= t < t1)

