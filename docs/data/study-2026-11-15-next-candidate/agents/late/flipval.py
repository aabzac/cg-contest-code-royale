import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
for v, R, S in (("v17", 22.89, 3.136), ("v16", 21.89, 3.136)):
    G = load(v)
    info = sum((lambda p: p * (1 - p))(1 / (1 + math.exp(-(R - g["m"]["rating"]) / S))) for g in G.values())
    print(v, "sum p(1-p) %.1f -> one flip = %.3f rating points over 270 games" % (info, S / info))
