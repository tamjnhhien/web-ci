"""Bản tham chiếu viết riêng bằng Python, sinh expected.json. Lõi C++ phải khớp từng nút.
Chạy: python3 make_expected.py"""
import json
LINES = [(1,2,3),(4,5,6),(7,8,9),(1,4,7),(2,5,8),(3,6,9),(1,5,9),(3,5,7)]
ORDER = [5,1,3,7,9,2,4,6,8]
DEPTH = {1:1, 2:2, 3:3, 4:5, 5:9}
INF = 1000

def winner(b):
    for l in LINES:
        if b[l[0]] and b[l[0]] == b[l[1]] == b[l[2]]: return b[l[0]]
    return None
def board(moves):
    b = {i: None for i in range(1,10)}
    for i, m in enumerate(moves): b[m] = "XO"[i % 2]
    return b
def heuristic(b, me):
    opp = "O" if me == "X" else "X"; s = 0
    for l in LINES:
        v = [b[c] for c in l]
        if me in v and opp not in v: s += 1
        if opp in v and me not in v: s -= 1
    return s
def search(moves, depth):
    b = board(moves); me = "XO"[len(moves) % 2]; opp = "O" if me == "X" else "X"; nodes = []
    def rec(parent, move, ply, alpha, beta):
        n = dict(id=len(nodes), parent=parent, move=move, ply=ply, kind="INNER", score=None, bound="EXACT"); nodes.append(n)
        w = winner(b)
        if w: n.update(kind="WIN", score=(100-ply) * (1 if w == me else -1)); return n["score"]
        free = [m for m in ORDER if not b[m]]
        if not free: n.update(kind="DRAW", score=0); return 0
        if ply == depth: n.update(kind="LIMIT", score=heuristic(b, me)); return n["score"]
        mx = ply % 2 == 0; a0, b0 = alpha, beta; best = -INF if mx else INF
        for i, m in enumerate(free):
            b[m] = me if mx else opp
            s = rec(n["id"], m, ply+1, alpha, beta); b[m] = None
            if (s > best) if mx else (s < best): best = s
            if mx: alpha = max(alpha, best)
            else: beta = min(beta, best)
            if alpha >= beta:
                for c in free[i+1:]: nodes.append(dict(id=len(nodes), parent=n["id"], move=c, ply=ply+1, kind="CUT", score=None, bound=None))
                break
        n["score"] = best; n["bound"] = "UPPER" if best <= a0 else "LOWER" if best >= b0 else "EXACT"
        return best
    rec(-1, 0, 0, -INF, INF); return nodes
def best_move(nodes):
    best = None
    for n in nodes:
        if n["parent"] == 0 and (best is None or n["score"] > best["score"]): best = n
    return best["move"]
def perft(b, side, d):
    """Số nút của cây đầy đủ, kể cả gốc, không cắt nhánh."""
    if d == 0 or winner(b): return 1
    t = 1
    for m in range(1,10):
        if not b[m]: b[m] = side; t += perft(b, "O" if side == "X" else "X", d-1); b[m] = None
    return t
def case(moves, level, full=True):
    n = search(moves, DEPTH[level]); b = board(moves)
    r = dict(moves=moves, level=level, bestmove=best_move(n), score=n[0]["score"], nodes=sum(x["kind"] != "CUT" for x in n), cut=sum(x["kind"] == "CUT" for x in n), full=perft(b, "XO"[len(moves) % 2], DEPTH[level]))
    if full: r["tree"] = [[x["id"],x["parent"],x["move"],x["ply"],x["kind"],x["score"],x["bound"]] for x in n]
    return r
if __name__ == "__main__":
    small = [[1,5,9],[5,1,9],[1,5,9,2,8],[1,5,2],[1,2,5],[5,2,1],[2,5,8],[1,9,3,2,7],[1,5,9,3,7,4,6]]
    out = [case(m, l) for m in small for l in (1,2,3,4,5)]
    out += [case(m, l, False) for m in ([], [1], [5], [2], [5,1], [1,5]) for l in (1,2,3,4,5)]
    def budget(moves, level, limit):
        """Đào sâu dần: độ sâu 1, 2, 3... Lượt nào vượt ngân sách nút thì bỏ cả lượt, giữ kết quả lượt trước."""
        used = 0; kept = None
        for d in range(1, min(DEPTH[level], 9-len(moves)) + 1):
            n = search(moves, d); used += sum(x["kind"] != "CUT" for x in n)
            if d > 1 and used > limit: break
            kept = (d, best_move(n))
        return dict(moves=moves, level=level, maxNodes=limit, depth=kept[0], bestmove=kept[1])
    budgets = [budget(m, 5, k) for m in ([1], [1,5,9], [2,5,8]) for k in (1, 30, 100, 300, 100000)]
    out = dict(cases=out, budgets=budgets)
    json.dump(out, open("expected.json","w"), separators=(",",":"))
    for c in out["cases"]:
        if c["level"] == 5: print({k:v for k,v in c.items() if k != "tree"})
    for c in budgets: print(c)
    # Mức 5 khong bao gio thua, du nguoi di kieu gi, ca hai ben
    def never(moves, bot):
        b = board(moves); w = winner(b)
        if w: return w == bot
        if len(moves) == 9: return True
        if "XO"[len(moves)%2] == bot: return never(moves+[best_move(search(moves, 9))], bot)
        return all(never(moves+[m], bot) for m in range(1,10) if not b[m])
    print("muc 5 khong thua:", never([],"O"), never([],"X"))
