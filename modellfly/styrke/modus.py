"""Hvor knekker det? Største utslag i første knekkform, fra .frd"""
import sys, re, numpy as np
def les(f):
    X = {}; B = []; cur = None; mode = 0
    for l in open(f):
        if l.startswith("    2C"): mode = 1
        elif l.startswith(" -4") and "DISP" in l: cur = {}; B.append(cur); mode = 2
        elif l.startswith(" -4"): mode = 0
        elif l.startswith(" -3"): mode = 0
        elif l.startswith(" -1") and mode: v = [float(l[13 + 12 * i:25 + 12 * i]) for i in range(3)]; (X if mode == 1 else cur)[int(l[3:13])] = v
    return X, B
X, B = les(sys.argv[1]); 
for k, b in enumerate(B[:3]):
    n = np.array(list(b)); u = np.linalg.norm([b[i] for i in n], axis=1); o = np.argsort(-u)[:400]; P = np.array([X[i] for i in n[o]]); print(sys.argv[1][-22:], "blokk", k, "utslag størst ved", P[0].round(0), "senter", P.mean(0).round(0), "retning", np.round(b[n[o[0]]], 2))
