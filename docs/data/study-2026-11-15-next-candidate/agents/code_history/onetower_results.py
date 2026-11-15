"""Results of the games by the own towers standing on the first contact turn (T=1 against T=2), v17 and v16 Gold placements:
share won, mean opponent rating, and the logit coefficient of T=1 at equal opponent rating (win ~ 1 + rating + [T=1]; Newton).
Usage: python -B -I onetower_results.py <probe dir> <manifest> [<manifest> ...]"""
import csv, sys, json, math, collections

P = sys.argv[1]
res = {}
for mf in sys.argv[2:]:
    d = json.load(open(mf, encoding='utf-8'))
    for g in d['games']:
        r = g.get('ranks')
        if not r: continue
        res[str(g['gameId'])] = (1 if r[g['seat']] == 0 else 0, g['opponent'].get('ratingAtFetch'), g.get('scores'))
first = {}
kd49 = collections.Counter()
for r in csv.DictReader(open(P + '/turns.csv')):
    if r['us'] != '1': continue
    g = r['gid']
    if int(r['t']) < 50: kd49[g] += int(r['kd'])
    if g not in first and int(r['k250']) > 0: first[g] = (int(r['T']), int(r['t']))
X = []; Y = []
grp = collections.defaultdict(list)
for g, (T, t) in first.items():
    if g not in res or res[g][1] is None: continue
    w, rt, sc = res[g]
    if T not in (1, 2): continue
    grp[T].append((w, rt, kd49[g], t))
    X.append((1.0, rt, 1.0 if T == 1 else 0.0)); Y.append(w)
for T in (1, 2):
    v = grp[T]; n = len(v)
    p = sum(x[0] for x in v) / n
    print('T=%d at the first contact: %d games, won %.1f %% (SE %.1f), opponents rated %.2f on average, HP to knights 0-49 %.2f, contact turn %.1f' % (
        T, n, 100 * p, 100 * math.sqrt(p * (1 - p) / n), sum(x[1] for x in v) / n, sum(x[2] for x in v) / n, sum(x[3] for x in v) / n))
mr = sum(x[1] for x in X) / len(X)
X = [(a, b - mr, c) for a, b, c in X]
beta = [0.0, 0.0, 0.0]
for it in range(50):
    g = [0.0] * 3; H = [[0.0] * 3 for _ in range(3)]
    for x, y in zip(X, Y):
        z = sum(b * xi for b, xi in zip(beta, x)); p = 1 / (1 + math.exp(-z))
        for i in range(3):
            g[i] += (y - p) * x[i]
            for j in range(3): H[i][j] += p * (1 - p) * x[i] * x[j]
    # solve H d = g
    A = [row[:] + [g[i]] for i, row in enumerate(H)]
    for i in range(3):
        piv = A[i][i]
        for j in range(i, 4): A[i][j] /= piv
        for k in range(3):
            if k != i:
                f = A[k][i]
                for j in range(i, 4): A[k][j] -= f * A[i][j]
    dlt = [A[i][3] for i in range(3)]
    beta = [b + d for b, d in zip(beta, dlt)]
    if max(abs(d) for d in dlt) < 1e-10: break
# covariance = H^-1
A = [row[:] + [1.0 if i == j else 0.0 for j in range(3)] for i, row in enumerate(H)]
for i in range(3):
    piv = A[i][i]
    for j in range(6): A[i][j] /= piv
    for k in range(3):
        if k != i:
            f = A[k][i]
            for j in range(6): A[k][j] -= f * A[i][j]
se = [math.sqrt(A[i][3 + i]) for i in range(3)]
print('logit: intercept %.3f (%.3f), per rating point %.3f (%.3f), T=1 at the first contact %.3f (SE %.3f, z %.2f); %d games' % (
    beta[0], se[0], beta[1], se[1], beta[2], se[2], beta[2] / se[2], len(X)))
