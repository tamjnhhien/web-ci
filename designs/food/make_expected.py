"""Bản tham chiếu viết riêng bằng Python, sinh expected.json. Lõi Prolog phải khớp từng ca.
Chạy: python3 make_expected.py"""
import json, random, re
F = {}
for line in open("du-lieu.pl", encoding="utf-8"):
    m = re.match(r"(\w+)\((.*)\)\.$", line.strip())
    if m and not line.startswith("%"):
        F.setdefault(m[1], []).append([int(a) if re.fullmatch(r"-?\d+", a) else a.strip("'") for a in re.split(r",\s*", m[2])])
ITEMS = [f[0] for f in F["nguyen_lieu"]]; GROUPS = [f[0] for f in F["ten_nhom"]]; DISHES = [f[0] for f in F["mon"]]
URGENT = 2

def solve(inp):
    have = {i["id"]: i for i in inp["items"]}; P = inp["people"]; avoid = inp["avoids"]
    grp = lambda n: next((g for i, g in F["nhom"] if i == n and g in avoid), None)
    def stock(n): return have[n]["amount"] if n in have and have[n]["daysLeft"] >= 0 else 0
    def why_not(n, need): return ["da_hong", n, have[n]["daysLeft"]] if n in have and have[n]["daysLeft"] < 0 else ["khong_du", n, need, stock(n)]
    good = lambda n: [["con_tot", n, have[n]["amount"], have[n]["daysLeft"]], []]
    out = []; proofs = {}
    for k, d in enumerate(DISHES):
        uses, missing, blocked, kids, bk = [], [], [], [], []
        for _, n, q in [c for c in F["can"] if c[0] == d]:
            need = q * P; g = grp(n)
            if not g and stock(n) >= need:
                uses.append(dict(item=n, amount=need)); kids.append([["du", n], [[["can", n, need], []], good(n), [["khong_tranh", n], []]]]); continue
            laws = [(s, a * P) for dd, nn, s, a in F["luat_thay"] if dd == d and nn == n and not grp(s)]
            reason = ["tranh", n, g] if g else why_not(n, need)
            hit = next(((s, a) for s, a in laws if stock(s) >= a), None)
            if hit:
                s, a = hit; uses.append(dict(item=s, amount=a, insteadOf=n))
                kids.append([["thay", n, s], [[reason, []], [["luat_thay", d, n, s], []], [["can", s, a], []], good(s), [["khong_tranh", s], []]]])
            elif g and laws:
                s, a = laws[0]; missing.append(dict(item=s, amount=a - stock(s), insteadOf=n))
                kids.append([["thieu", s, a - stock(s)], [[reason, []], [["luat_thay", d, n, s], []], [why_not(s, a), []]]])
            elif g:
                blocked.append(dict(item=n, group=g)); bk.append([["chan", n], [[reason, []], [["khong_co_luat_thay", d, n], []]]])
            else:
                missing.append(dict(item=n, amount=need - stock(n))); kids.append([["thieu", n, need - stock(n)], [[reason, []]]])
        st = "EXCLUDED" if blocked else "MISSING" if missing else "COOKABLE"
        if blocked: uses, missing = [], []
        days = lambda u: have[u["item"]]["daysLeft"]
        res = sorted([dict(item=u["item"], daysLeft=days(u)) for u in uses if days(u) <= URGENT], key=lambda r: (r["daysLeft"], ITEMS.index(r["item"])))
        md = min([days(u) for u in uses], default=10**6)
        key = {"COOKABLE": (0, 0, md, -len(res), sum("insteadOf" in u for u in uses), k), "MISSING": (1, len(missing), md, -len(res), sum("insteadOf" in u for u in uses), k), "EXCLUDED": (2, 0, 0, 0, 0, k)}[st]
        out.append((key, dict(id=d, status=st, rescues=res, uses=uses, missing=missing, blockedBy=blocked)))
        proofs[d] = [[{"COOKABLE": "nau_duoc", "MISSING": "con_thieu", "EXCLUDED": "loai"}[st], d], bk if blocked else kids]
    return dict(dishes=[o for _, o in sorted(out, key=lambda t: t[0])], spoiled=[n for n in ITEMS if n in have and have[n]["daysLeft"] < 0]), proofs

START = dict(people=2, avoids=[], items=[dict(id=i, amount=a, daysLeft=d) for i, a, d in [("trung",4,9),("heo",400,1),("bo",300,3),("dau_hu",2,2),("com",3,1),("nuoc_dua",500,6),("ca_chua",3,4),("hanh_tay",200,12),("hanh_la",5,-1),("rau_muong",200,0),("gung",50,20),("lap_xuong",200,30)]])
def rnd(r):
    big = dict(g=[20,60,100,150,200,300,500,900], ml=[100,300,600,1200]); unit = {f[0]: f[2] for f in F["nguyen_lieu"]}
    items = [dict(id=i, amount=r.choice(big.get(unit[i], [1,2,3,4,6])), daysLeft=r.choice([-3,-1,0,1,2,3,5,9,30])) for i in ITEMS if r.random() < .75]
    r.shuffle(items); av = [g for g in GROUPS if r.random() < .2]; r.shuffle(av)
    return dict(people=r.choice([1,1,2,2,3,4]), avoids=av, items=items)
if __name__ == "__main__":
    r = random.Random(7); inputs = [START] + [dict(START, avoids=[g]) for g in GROUPS] + [dict(START, people=p) for p in (1,3,4)] + [dict(people=2, avoids=[], items=[])] + [rnd(r) for _ in range(188)]
    cases = []
    for n, i in enumerate(inputs):
        res, pr = solve(i); c = dict(input=i, result=res)
        if n < 60: c["proofs"] = pr
        cases.append(c)
    json.dump(cases, open("expected.json", "w"), separators=(",", ":"), ensure_ascii=False)
    for o in cases[0]["result"]["dishes"]: print(o)
    from collections import Counter
    print(len(cases), Counter(o["status"] for c in cases for o in c["result"]["dishes"]), "co thay:", sum("insteadOf" in u for c in cases for o in c["result"]["dishes"] for u in o["uses"]))
    fs = Counter()
    def walk(t): fs[t[0][0]] += 1; [walk(k) for k in t[1]]
    for c in cases:
        for p in c.get("proofs", {}).values(): walk(p)
    print(dict(fs))
