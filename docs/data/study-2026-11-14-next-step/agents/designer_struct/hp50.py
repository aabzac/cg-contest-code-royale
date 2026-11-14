"""How much is an HP of the first 50 turns worth on the arena? logit won ~ rating + dealt50 + taken50 over v15+v16 Gold
games (the exchange a replay-proxy would measure), and the implied rating points per HP at scale 2.894."""
import numpy as np, math
exec(open('fwd_check.py').read().split("allrows = []")[0])
R = []
for name, (d, mans) in SETS.items():
    R += load(d, manifest(mans))
def arr(k): return np.array([r[k] for r in R], dtype=float)
X = np.column_stack([arr('rating'), arr('dealt50'), arr('taken50')])
b, se = logit(X, arr('won'))
print(f'n={len(R)} logit won ~ rating {b[1]:+.3f} ({se[1]:.3f}) + dealt50 {b[2]:+.4f} ({se[2]:.4f}) + taken50 {b[3]:+.4f} ({se[3]:.4f})')
print(f'rating points per HP at scale 2.894: dealt {b[2]*2.894:+.3f}, taken {b[3]*2.894:+.3f}')
print(f'  so +10 HP dealt by t50 ~ {10*b[2]*2.894:+.2f} points; -4.5 HP taken (v12 size) ~ {-4.5*b[3]*2.894:+.2f} points')
X = np.column_stack([arr('rating'), arr('dealt50') - arr('taken50')])
b, se = logit(X, arr('won'))
print(f'logit won ~ rating + margin50 {b[2]:+.4f} ({se[2]:.4f}) -> {b[2]*2.894:+.3f} points per HP of margin')
