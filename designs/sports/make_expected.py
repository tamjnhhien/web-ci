"""Đáp án viết riêng bằng Python/numpy, không dùng code của trang. python3 make_expected.py"""
import csv, json, math, numpy as np
L, W, G = 105.0, 68.0, 7.32
R = list(csv.DictReader(open("shots.csv"))); M = json.load(open("match.json"))
CUP = {"World_Cup", "European_Championship"}
def geo(x, y):
    dx = (100 - x) * L / 100; dy = (y - 50) * W / 100
    return math.hypot(dx, dy), math.atan2(G * dx, dx * dx + dy * dy - G * G / 4)
O = [r for r in R if r["kind"] == "OPEN"]; cup = np.array([r["comp"] in CUP for r in O]); col = lambda k: np.array([float(r[k]) for r in O])
D = np.array([geo(float(r["x"]), float(r["y"])) for r in O]); g = col("goal")
def fit(X):
    X = np.c_[np.ones(len(X)), X]; A, t = X[~cup], g[~cup]; b = np.zeros(X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-A @ b)); s = np.linalg.solve((A * (p * (1 - p))[:, None]).T @ A, A.T @ (t - p)); b += s
        if abs(s).max() < 1e-13: break
    return b, 1 / (1 + np.exp(-X @ b))
def auc(p, t):
    u, inv, n = np.unique(p, return_inverse=True, return_counts=True); hang = np.cumsum(n) - (n - 1) / 2; r = hang[inv]; k = t.sum()
    return (r[t == 1].sum() - k * (k + 1) / 2) / (k * (len(t) - k))
ll = lambda p, t: float(-np.mean(t * np.log(p) + (1 - t) * np.log(1 - p)))
X = np.c_[D, col("head"), col("counter")]; b, p = fit(X); _, q = fit(np.c_[X, col("on_target")])
pt, gt = p[cup], g[cup]; E = [0, .02, .04, .07, .1, .15, .25, .4, 1]
tran = lambda f: len({r["match_id"] for r in O if f(r["comp"] in CUP)})
pen = [r for r in R if r["kind"] == "PENALTY" and r["comp"] not in CUP]
model = dict(coef=dict(zip(["intercept", "distance", "angle", "head", "counter"], map(float, b))), penalty=dict(shots=len(pen), goals=sum(int(r["goal"]) for r in pen)),
    train=dict(matches=tran(lambda c: not c), shots=int((~cup).sum()), goals=int(g[~cup].sum())),
    test=dict(matches=tran(lambda c: c), shots=int(cup.sum()), goals=int(gt.sum()), expected=float(pt.sum()), auc=float(auc(pt, gt)), logLoss=ll(pt, gt), brier=float(np.mean((pt - gt) ** 2)),
        baseLogLoss=ll(np.full(len(gt), g[~cup].mean()), gt),
        bins=[dict(lo=a, hi=c, shots=int(m.sum()), goals=int(gt[m].sum()), mean=float(pt[m].mean())) for a, c in zip(E, E[1:]) for m in [(pt >= a) & (pt < c)]]),
    leak=dict(auc=float(auc(q[cup], gt)), logLoss=ll(q[cup], gt)))
def xg(x, y, h, c): d, a = geo(x, y); return 1 / (1 + math.exp(-(b @ [1, d, a, h, c])))
def near(x, y, h, r):
    k = [s for s in O if int(s["head"]) == h and math.hypot((float(s["x"]) - x) * L / 100, (float(s["y"]) - y) * W / 100) <= r]
    return dict(shots=len(k), goals=sum(int(s["goal"]) for s in k))
P = [(89.52, 50), (100, 50), (100, 20), (99.9, 50), (88, 50), (94, 73), (75.5, 56.25), (50, 50), (0, 0), (100, 100), (83.3, 21.7), (97, 47), (91, 32)]
o = lambda e: (e["half"], e["minute"])
def luc(h, m):
    s = {t: dict(goals=0, xg=0.0) for t in ("FRA", "CRO")}
    for e in M["events"]:
        if o(e) > (h, m): continue
        if e["kind"] == "OWN_GOAL": s["CRO" if e["team"] == "FRA" else "FRA"]["goals"] += 1; continue
        s[e["team"]]["goals"] += e["goal"]
        s[e["team"]]["xg"] += model["penalty"]["goals"] / len(pen) if e["kind"] == "PENALTY" else xg(e["x"], e["y"], e["head"], e["counter"])
    return s
json.dump(dict(model=model, geometry=[dict(x=x, y=y, distance=geo(x, y)[0], angle=geo(x, y)[1]) for x, y in P],
    xg=[dict(x=x, y=y, head=bool(h), counter=bool(c), xg=xg(x, y, h, c)) for x, y in P for h in (0, 1) for c in (0, 1)],
    near=[dict(x=x, y=y, head=bool(h), radius=r, **near(x, y, h, r)) for x, y in P for h in (0, 1) for r in (1, 2.5)],
    state=[dict(half=h, minute=m, **luc(h, m)) for h, m in [(1, 0), (1, 17.98), (1, 17.97), (1, 45), (1, 48.4), (2, 45), (2, 46.17), (2, 58.6), (2, 64.62), (2, 90), (2, 95)]]),
    open("expected.json", "w"), indent=1)
if __name__ == "__main__": print(json.dumps(model, indent=1)); print(luc(2, 95))
