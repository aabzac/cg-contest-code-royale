# Inputs read from records: docs/local-screen.md (table 'Local results against the arena'),
# docs/arena-uploads.md, exp READMEs (scales, field/rival deltas, maps changed), study READMEs (arena mechanism HP).
import math, sys
sys.stdout.reconfigure(encoding="utf-8")
# name, league, class, S_eval(head-to-head vs replaced), scale used in its record, arena dPlacementMean, arena dPerf,
# field dpp(eval), rival dpp(eval; R0 unless noted), frac maps changed (eval/screen), arena HP/game saved (post-hoc, None=unmeasured)
rows = [
 ("v02 UNSTICK",   "B","defect-fix(walk)",   0.5032,1.33, +0.05,-0.24, None, None, 0.073, None),
 ("v03 towers",    "B","structure(opening)", 0.8146,1.33, +4.15,+4.06, None, None, 0.998, None),
 ("v04 route",     "B","efficiency(walk)",   0.5856,1.33, +0.07,-0.38, None, None, 0.995, None),
 ("v05 mines1st",  "B","structure(opening)", 0.7556,1.50, +2.70,+2.86, None, None, 1.000, None),
 ("v06 safety",    "B","defence(contact)",   0.6519,1.72, +0.85,+0.69, None, None, 0.999, None),
 ("v07 kite",      "B","defence(contact)",   0.6803,1.95, -0.71,-0.41, 3.52, None, 1.000, None),
 ("v08 kite2",     "B","defence(contact)",   0.6670,1.97, +2.46,+2.17, 14.84,None, 1.000, None),
 ("v10 fwdBarr",   "S","army",               0.5764,3.16, -0.20,-0.08, 1.49, 8.43, 0.919, None),
 ("v11 safeLadd",  "S","defect-fix(walk)",   0.5030,3.16, +0.92,+0.98, 0.00, 0.13, 0.074, 4.5),
 ("v12 anchor",    "G","first-wave",         0.5716,2.71, +3.28,+3.48,-1.23, 1.63, 0.650, 4.5),
 ("v13 ladClear",  "G","defect-fix(walk)",   0.5958,2.71, +1.44,+1.48, 4.34, 6.61, 0.971, 0.0),
 ("v14 overlap",   "G","cover-optimise",     0.5533,2.71, +0.81,+0.50, 1.51, 2.45, 0.900, 3.2),
 ("v15 sites",     "G","cover-optimise",     0.5510,3.00, -0.38,-0.26, 0.39, 2.51, 0.862, 1.1),
 ("v16 deadMine",  "G","economy-optimise",   0.5376,3.00, -0.56,-0.06, 0.64, 1.82, 0.759, -2.8),
]
def logit(p): return math.log(p/(1-p))
print(f"{'cand':14s} {'lg':2s} {'class':20s} {'S':>6s} {'pred':>6s} {'dPerf':>6s} {'ratio':>6s} {'dMean':>6s} {'maps':>5s}")
for r in rows:
    pred = r[4]*logit(r[3])
    ratio = r[6]/pred if abs(pred)>0.05 else float('nan')
    print(f"{r[0]:14s} {r[1]:2s} {r[2]:20s} {r[3]:6.4f} {pred:+6.2f} {r[6]:+6.2f} {ratio:+6.2f} {r[5]:+6.2f} {r[9]:5.2f}")
def pearson(x,y):
    n=len(x); mx=sum(x)/n; my=sum(y)/n
    sxy=sum((a-mx)*(b-my) for a,b in zip(x,y)); sx=math.sqrt(sum((a-mx)**2 for a in x)); sy=math.sqrt(sum((b-my)**2 for b in y))
    return sxy/(sx*sy)
def ranks(v):
    s=sorted(range(len(v)), key=lambda i:v[i]); r=[0]*len(v)
    for k,i in enumerate(s): r[i]=k+1
    return r
def spearman(x,y): return pearson(ranks(x),ranks(y))
allp=[r[4]*logit(r[3]) for r in rows]; alla=[r[6] for r in rows]
print("\nAll 14: Pearson(pred rating from S, arena perf) = %.2f; Spearman = %.2f" % (pearson(allp,alla), spearman(allp,alla)))
g=[r for r in rows if r[1]=="G"]
gp=[r[4]*logit(r[3]) for r in g]; ga=[r[6] for r in g]
print("Gold 5: Pearson(pred, perf)=%.2f Spearman=%.2f" % (pearson(gp,ga), spearman(gp,ga)))
gf=[r[7] for r in g]; gr=[r[8] for r in g]; gm=[r[9] for r in g]; gh=[r[10] for r in g]
print("Gold 5: Pearson(field dpp, perf)=%.2f; Pearson(rival dpp, perf)=%.2f; Pearson(maps frac, perf)=%.2f; Pearson(arena HP saved, perf)=%.2f" % (pearson(gf,ga), pearson(gr,ga), pearson(gm,ga), pearson(gh,ga)))
r1={"v12 anchor":4.1,"v13 ladClear":9.9,"v14 overlap":3.7,"v15 sites":4.8,"v16 deadMine":1.8}
print("Gold 5: Pearson(R1 step pp, perf)=%.2f Spearman=%.2f" % (pearson([r1[r[0]] for r in g],ga), spearman([r1[r[0]] for r in g],ga)))
mf=[r[9] for r in rows]
print("All 14: Pearson(maps frac, perf)=%.2f" % pearson(mf,alla))
# predicted vs actual by group
tr=[r for r in rows if r[6]>=1.4]; nt=[r for r in rows if r[6]<1.4]
for name,grp in (("transferred (perf>=+1.4)",tr),("not (perf<+1.4)",nt)):
    print(name, [r[0] for r in grp], "mean S=%.3f mean pred=%+.2f mean perf=%+.2f" % (sum(r[3] for r in grp)/len(grp), sum(r[4]*logit(r[3]) for r in grp)/len(grp), sum(r[6] for r in grp)/len(grp)))
# S 0.53-0.56 candidates
mid=[r for r in rows if 0.53<=r[3]<=0.56]
print("S in 0.53-0.56:", [r[0] for r in mid], "sum pred %+.2f sum perf %+.2f" % (sum(r[4]*logit(r[3]) for r in mid), sum(r[6] for r in mid)))
# Surprise of each arena result against the S-predicted rating gain.
# SE of the performance difference from docs/local-screen.md / docs/arena-uploads.md; placement SD = M/2 = 1.23 (M 2.46).
se = {"v02 UNSTICK":0.37,"v03 towers":0.45,"v04 route":0.43,"v05 mines1st":0.51,"v06 safety":0.58,"v07 kite":0.63,"v08 kite2":0.68,
      "v10 fwdBarr":0.82,"v11 safeLadd":1.09,"v12 anchor":0.69,"v13 ladClear":0.62,"v14 overlap":0.69,"v15 sites":0.68,"v16 deadMine":0.54}
npl = {"v02 UNSTICK":(2,3),"v03 towers":(2,2),"v04 route":(2,3),"v05 mines1st":(2,2),"v06 safety":(2,3),"v07 kite":(2,2),"v08 kite2":(2,2),
       "v10 fwdBarr":(2,3),"v11 safeLadd":(2,2),"v12 anchor":(2,2),"v13 ladClear":(2,2),"v14 overlap":(2,2),"v15 sites":(3,2),"v16 deadMine":(3,3)}
print("\ncand            pred  perf  z(rating SE)  dMean  z(placement SD 1.23)")
tot_short=0; tot_var_se=0; tot_var_m=0
for r in rows:
    pred=r[4]*logit(r[3]); a,b=npl[r[0]]; sdm=1.23*math.sqrt(1/a+1/b)
    print(f"{r[0]:14s} {pred:+5.2f} {r[6]:+5.2f} {(r[6]-pred)/se[r[0]]:+6.1f}      {r[5]:+5.2f}  {(r[5]-pred)/sdm:+5.1f}")
    if r[0] in ("v14 overlap","v15 sites","v16 deadMine"):
        tot_short += r[6]-pred; tot_var_se += se[r[0]]**2; tot_var_m += sdm**2
print("v14+v15+v16 pooled shortfall %+.2f; z by rating SE %.2f; by placement SD %.2f" % (tot_short, tot_short/math.sqrt(tot_var_se), tot_short/math.sqrt(tot_var_m)))
