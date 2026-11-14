"""Logistic fit win ~ a + b*(oppRating) + c*giants over v15+v16 Gold games; games-per-rating-point slope.
Usage: giants_logit.py <probeV16> <probeV15> <v16 manifests...> -- <v15 manifests...>"""
import csv, sys, json, math, collections

args = sys.argv[1:]
p16, p15 = args[0], args[1]
rest = args[2:]
cut = rest.index('--')
m16, m15 = rest[:cut], rest[cut + 1:]


def load(probe, manifests, tag):
    res, rating = {}, {}
    for m in manifests:
        for g in json.load(open(m))['games']:
            gid = str(g['gameId'])
            res[gid] = 1 if g['ranks'][g['seat']] == 0 else 0
            rating[gid] = g['opponent']['ratingAtFetch']
    giants = collections.Counter()
    first = {}
    for r in csv.DictReader(open(probe + '/waves.csv')):
        if r['us'] == '0' and r['type'] == 'G':
            giants[r['gid']] += 1
            first[r['gid']] = min(first.get(r['gid'], 999), int(r['t']))
    rows = [(res[g], rating[g], 1 if giants[g] else 0, tag) for g in res]
    return rows, giants, first, res


rows16, g16, f16, r16 = load(p16, m16, 16)
rows15, g15, f15, r15 = load(p15, m15, 15)
rows = rows16 + rows15
print('games', len(rows), 'giant games', sum(r[2] for r in rows))


def fit(rows, feats):
    k = len(feats) + 1
    w = [0.0] * k
    for _ in range(50):
        g = [0.0] * k
        H = [[0.0] * k for _ in range(k)]
        for r in rows:
            x = [1.0] + [f(r) for f in feats]
            z = sum(wi * xi for wi, xi in zip(w, x))
            p = 1 / (1 + math.exp(-z))
            for i in range(k):
                g[i] += (r[0] - p) * x[i]
                for j in range(k):
                    H[i][j] += p * (1 - p) * x[i] * x[j]
        # solve H d = g
        n = k
        A = [H[i][:] + [g[i]] for i in range(n)]
        for c in range(n):
            piv = max(range(c, n), key=lambda i: abs(A[i][c]))
            A[c], A[piv] = A[piv], A[c]
            for i in range(n):
                if i != c:
                    f = A[i][c] / A[c][c]
                    for j in range(c, n + 1):
                        A[i][j] -= f * A[c][j]
        d = [A[i][n] / A[i][i] for i in range(n)]
        w = [wi + di for wi, di in zip(w, d)]
    # covariance = H^-1 diag via inversion
    n = k
    A = [H[i][:] + [1.0 if j == i else 0.0 for j in range(n)] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda i: abs(A[i][c]))
        A[c], A[piv] = A[piv], A[c]
        pv = A[c][c]
        A[c] = [v / pv for v in A[c]]
        for i in range(n):
            if i != c:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[c])]
    se = [math.sqrt(A[i][n + i]) for i in range(n)]
    return w, se


w, se = fit(rows, [lambda r: r[1] - 20, lambda r: r[2], lambda r: 1 if r[3] == 16 else 0])
print('logit win = a + b*(opp-20) + c*giants + d*v16')
for name, wi, si in zip(['a', 'b', 'c(giants)', 'd(v16)'], w, se):
    print(f'  {name}: {wi:+.3f} (SE {si:.3f})')
# games lost to giants at the fitted model: sum over giant games of p(no giants) - p(giants)
lost = 0
for r in rows:
    if not r[2]: continue
    z0 = w[0] + w[1] * (r[1] - 20) + w[3] * (1 if r[3] == 16 else 0)
    lost += 1 / (1 + math.exp(-z0)) - 1 / (1 + math.exp(-(z0 + w[2])))
print(f'  expected wins lost in the giant games, both versions: {lost:.1f} of {len(rows)} games')
# b in rating points: implied scale = 1/b... games per rating point at v16's fitted model
b = w[1]
print(f'  implied logistic scale 1/|b| = {1/abs(b):.2f} rating points')
v16 = [r for r in rows if r[3] == 16]
slope = sum((lambda p: p * (1 - p))(1 / (1 + math.exp(-(w[0] + w[1] * (r[1] - 20) + w[3])))) for r in v16) / 1.33
print(f'  v16: dWins/dRating at scale 1.33: {slope:.1f} games of {len(v16)} per rating point (one game ~ {1/slope:.3f} points)')
for tag, first in ((16, f16), (15, f15)):
    ts = sorted(first.values())
    print(f'  v{tag}: first enemy giant release turn median {ts[len(ts)//2]}, quartiles {ts[len(ts)//4]}..{ts[3*len(ts)//4]}')
