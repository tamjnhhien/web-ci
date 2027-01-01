"""Bản tham chiếu viết riêng bằng Python, sinh expected.json. Lõi Ruby phải khớp từng ngày.
Chạy: python3 make_expected.py   (cần pyyaml)"""
import json, math, yaml
from datetime import date, timedelta
D = timedelta
FIXED = yaml.safe_load(open("le-co-dinh.yml", encoding="utf-8")); PARISH = yaml.safe_load(open("sinh-hoat.yml", encoding="utf-8"))
ROMAN = ["", *"I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV XXVI XXVII XXVIII XXIX XXX XXXI XXXII XXXIII XXXIV".split()]
THU = ["Chúa Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"]
CAN = "Giáp Ất Bính Đinh Mậu Kỷ Canh Tân Nhâm Quý".split(); CHI = "Tý Sửu Dần Mão Thìn Tỵ Ngọ Mùi Thân Dậu Tuất Hợi".split()
wd = lambda d: (d.weekday() + 1) % 7                       # 0 là Chúa Nhật
sun_on_or_before = lambda d: d - D(wd(d)); sun_on_or_after = lambda d: d + D(-wd(d) % 7)

# ---------- Phục Sinh: thuật toán Gregory vô danh (Meeus/Jones/Butcher) ----------
def easter(y):
    a = y % 19; b, c = divmod(y, 100); d, e = divmod(b, 4); f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19*a + b - d - g + 15) % 30; i, k = divmod(c, 4); l = (32 + 2*e + 2*i - h - k) % 7; m = (a + 11*h + 22*l) // 451
    n, p = divmod(h + l - 7*m + 114, 31); return date(y, n, p + 1)

# ---------- Âm lịch Việt Nam, múi giờ 7 (thuật toán Hồ Ngọc Đức) ----------
TZ = 7.0
jdn = lambda d: d.toordinal() + 1721425
def new_moon(k):
    T = k/1236.85; r = math.pi/180
    J = 2415020.75933 + 29.53058868*k + 0.0001178*T*T - 0.000000155*T**3 + 0.00033*math.sin((166.56 + 132.87*T - 0.009173*T*T)*r)
    M = 359.2242 + 29.10535608*k - 0.0000333*T*T - 0.00000347*T**3; P = 306.0253 + 385.81691806*k + 0.0107306*T*T + 0.00001236*T**3; F = 21.2964 + 390.67050646*k - 0.0016528*T*T - 0.00000239*T**3
    s = lambda x: math.sin(x*r)
    C = (0.1734 - 0.000393*T)*s(M) + 0.0021*s(2*M) - 0.4068*s(P) + 0.0161*s(2*P) - 0.0004*s(3*P) + 0.0104*s(2*F) - 0.0051*s(M+P) - 0.0074*s(M-P) + 0.0004*s(2*F+M) - 0.0004*s(2*F-M) - 0.0006*s(2*F+P) + 0.0010*s(2*F-P) + 0.0005*s(2*P+M)
    dt = 0.001 + 0.000839*T + 0.0002261*T*T - 0.00000845*T**3 - 0.000000081*T*T*T*T if T < -11 else -0.000278 + 0.000265*T + 0.000262*T*T
    return math.floor(J + C - dt + 0.5 + TZ/24)
def sun_arc(j):
    T = (j - 2451545.5 - TZ/24)/36525; r = math.pi/180; M = 357.52910 + 35999.05030*T - 0.0001559*T*T - 0.00000048*T**3
    L = 280.46645 + 36000.76983*T + 0.0003032*T*T + (1.914600 - 0.004817*T - 0.000014*T*T)*math.sin(M*r) + (0.019993 - 0.000101*T)*math.sin(2*M*r) + 0.000290*math.sin(3*M*r)
    return math.floor((L % 360)/30)
def month11(y):
    k = math.floor((jdn(date(y, 12, 31)) - 2415021)/29.530588853); nm = new_moon(k)
    return new_moon(k - 1) if sun_arc(nm) >= 9 else nm
def leap_offset(a11):
    k = math.floor((a11 - 2415021.076998695)/29.530588853 + 0.5); last = None; i = 1; arc = sun_arc(new_moon(k + i))
    while arc != last and i < 14: last = arc; i += 1; arc = sun_arc(new_moon(k + i))
    return i - 1
def lunar(d):
    n = jdn(d); k = math.floor((n - 2415021.076998695)/29.530588853); start = new_moon(k + 1)
    if start > n: start = new_moon(k)
    a = b = month11(d.year)
    if a >= start: y = d.year; a = month11(y - 1)
    else: y = d.year + 1; b = month11(d.year + 1)
    diff = (start - a)//29; m = diff + 11; leap = False
    if b - a > 365:
        lo = leap_offset(a)
        if diff >= lo: m = diff + 10; leap = diff == lo
    if m > 12: m -= 12
    if m >= 11 and diff < 4: y -= 1
    return dict(day=n - start + 1, month=m, leap=leap, year=f"{CAN[(y+6)%10]} {CHI[(y+8)%12]}")
def tet(d):
    l = lunar(d); return l["day"] if l["month"] == 1 and not l["leap"] and l["day"] <= 3 else None

# ---------- Khung mùa ----------
def frame(y):
    E = easter(y); xmas = date(y, 12, 25); epi = sun_on_or_after(date(y, 1, 2)); ash = E - D(46)
    real_ash = ash
    while tet(real_ash): real_ash += D(1)                   # đặc ân 1998: trùng mồng 1, 2, 3 thì dời sang mồng 4
    return dict(E=E, epi=epi, bap=epi + D(1 if epi.day >= 7 else 7), ash=ash, real_ash=real_ash, palm=E - D(7), pent=E + D(49), adv=sun_on_or_before(xmas - D(1)) - D(21))
def weekday_of(d, f):
    """(mùa, tuần, tên ngày, màu, mức ưu tiên) khi chưa xét lễ nào."""
    y = d.year; E = f["E"]; w = wd(d); t = THU[w]; S = w == 0
    if d >= f["adv"]:
        if d >= date(y, 12, 25) and S and d.day > 25: return "CHRISTMAS", None, "Chúa Nhật trong Tuần Bát Nhật Giáng Sinh", "WHITE", 6
        if d >= date(y, 12, 25): return "CHRISTMAS", None, f"Ngày thứ {['','nhất','hai','ba','tư','năm','sáu','bảy'][d.day-24]} trong Tuần Bát Nhật Giáng Sinh", "WHITE", 9
        n = (d - f["adv"]).days//7 + 1
        if S: return "ADVENT", n, f"Chúa Nhật {ROMAN[n]} Mùa Vọng", "ROSE" if n == 3 else "PURPLE", 2
        if d.day >= 17 and d.month == 12: return "ADVENT", n, f"Ngày {d.day} tháng 12", "PURPLE", 9
        return "ADVENT", n, f"{t} tuần {ROMAN[n]} Mùa Vọng", "PURPLE", 13
    if d == f["epi"]: return "CHRISTMAS", None, "Chúa Nhật Lễ Hiển Linh", "WHITE", 6
    if d <= f["bap"]: return "CHRISTMAS", None, f"{t} {'trước' if d < f['epi'] else 'sau'} Lễ Hiển Linh", "WHITE", 6 if S else 13
    if f["ash"] <= d < E:
        if d == f["real_ash"]: return "LENT", 0, "Lễ Tro" if d != f["ash"] else "Thứ Tư Lễ Tro", "PURPLE", 2
        if d < f["ash"] + D(4): return "LENT", 0, f"{t} sau Lễ Tro" if d > f["real_ash"] else "Thứ Tư Lễ Tro" if d == f["ash"] else f"{t} sau Thứ Tư Lễ Tro", "PURPLE", 9
        n = (d - f["ash"] - D(4)).days//7 + 1
        if d == f["palm"]: return "LENT", 6, "Chúa Nhật Lễ Lá", "RED", 2
        if n == 6: return "LENT", 6, f"{t} Tuần Thánh", {4: "WHITE", 5: "RED", 6: "WHITE"}.get(w, "PURPLE"), 1 if w >= 5 else 2
        if S: return "LENT", n, f"Chúa Nhật {ROMAN[n]} Mùa Chay", "ROSE" if n == 4 else "PURPLE", 2
        return "LENT", n, f"{t} tuần {ROMAN[n]} Mùa Chay", "PURPLE", 9
    if E <= d <= f["pent"]:
        n = (d - E).days//7 + 1
        if d == E: return "EASTER", 1, "Chúa Nhật Phục Sinh", "WHITE", 1
        if n == 1: return "EASTER", 1, f"{t} trong Tuần Bát Nhật Phục Sinh", "WHITE", 2
        if d == f["pent"]: return "EASTER", n, "Chúa Nhật Hiện Xuống", "RED", 2
        if S: return "EASTER", n, "Chúa Nhật II Phục Sinh, kính Lòng Chúa Thương Xót" if n == 2 else f"Chúa Nhật {ROMAN[n]} Phục Sinh", "WHITE", 2
        return "EASTER", n, f"{t} tuần {ROMAN[n]} Phục Sinh", "WHITE", 13
    if d < f["ash"]: n = (sun_on_or_before(d) - sun_on_or_before(f["bap"])).days//7 + 1
    else: n = 34 - (f["adv"] - D(7) - sun_on_or_before(d)).days//7
    return "ORDINARY", n, f"{'Chúa Nhật' if S else t + ' tuần'} {ROMAN[n]} Thường Niên", "GREEN", 6 if S else 13

def celebrations(y, f):
    """Mọi lễ của năm, mỗi lễ: key, name, rank, color, p (nhỏ thắng), ngày gốc."""
    E = f["E"]; out = []
    def add(d, key, name, rank, color, p): out.append(dict(date=d, home=d, key=key, name=name, rank=rank, color=color, p=p))
    add(f["epi"], "hien_linh", "Chúa Hiển Linh", "SOLEMNITY", "WHITE", 2)
    add(f["bap"], "chiu_phep_rua", "Chúa Giêsu chịu phép rửa", "FEAST", "WHITE", 5)
    add(E + D(42), "thang_thien", "Chúa Thăng Thiên", "SOLEMNITY", "WHITE", 2)
    add(f["pent"], "hien_xuong", "Chúa Thánh Thần Hiện Xuống", "SOLEMNITY", "RED", 2)
    add(E + D(50), "me_hoi_thanh", "Đức Maria, Mẹ Hội Thánh", "MEMORIAL", "WHITE", 10)
    add(E + D(56), "ba_ngoi", "Chúa Ba Ngôi", "SOLEMNITY", "WHITE", 3)
    add(E + D(63), "minh_mau_thanh", "Mình và Máu Thánh Chúa Kitô", "SOLEMNITY", "WHITE", 3)
    add(E + D(68), "thanh_tam", "Thánh Tâm Chúa Giêsu", "SOLEMNITY", "WHITE", 3)
    add(E + D(69), "trai_tim_duc_me", "Trái Tim Vô Nhiễm Đức Mẹ", "MEMORIAL", "WHITE", 10)
    add(sun_on_or_after(date(y, 10, 1)), "man_coi", "Đức Mẹ Mân Côi", "SOLEMNITY", "WHITE", 4)
    add(f["adv"] - D(14), "tu_dao_viet_nam_cn", "Kính trọng thể Các Thánh Tử Đạo Việt Nam", "SOLEMNITY", "RED", 4)
    add(f["adv"] - D(7), "kito_vua", "Chúa Kitô Vua Vũ Trụ", "SOLEMNITY", "WHITE", 3)
    x = date(y, 12, 25); add(date(y, 12, 30) if wd(x) == 0 else sun_on_or_after(x + D(1)), "thanh_gia", "Thánh Gia: Chúa Giêsu, Đức Maria và thánh Giuse", "FEAST", "WHITE", 5)
    for i, n in enumerate(["Mồng Một Tết, cầu bình an cho năm mới", "Mồng Hai Tết, kính nhớ tổ tiên và ông bà cha mẹ", "Mồng Ba Tết, thánh hóa công ăn việc làm"]):
        d = next(d for d in (date(y, 1, 15) + D(k) for k in range(50)) if tet(d) == i + 1); add(d, f"tet_{i+1}", n, "TET", "WHITE", 4)
    for c in FIXED:
        m, dd = map(int, c["day"].split("-")); r = c["rank"]; lord = c.get("of_lord"); prop = c.get("proper")
        p = 2 if c["key"] == "giang_sinh" else {"SOLEMNITY": 4 if prop else 3, "COMMEMORATION": 3, "FEAST": 5 if lord else 8 if prop else 7, "MEMORIAL": 11}[r]
        add(date(y, m, dd), c["key"], c["name"], r, c["color"], p)
    return out

def year(y):
    f = frame(y); base = {date(y, 1, 1) + D(i): None for i in range(366 if y % 4 == 0 and (y % 100 or y % 400 == 0) else 365)}
    for d in base: base[d] = weekday_of(d, f)
    cel = celebrations(y, f); by = lambda k: next(c for c in cel if c["key"] == k)
    # Ba ngoại lệ trước luật dời chung
    g = by("giuse")
    if f["palm"] <= g["date"] < f["E"]: g["date"] = f["palm"] - D(1)
    if by("gioan_tay_gia")["date"] == by("thanh_tam")["date"]: by("gioan_tay_gia")["date"] -= D(1)
    if wd(by("tu_dao_viet_nam")["date"]) == 0: cel.remove(by("tu_dao_viet_nam"))      # đã mừng Chúa Nhật XXXIII
    imp = {}
    def strongest(d): return min([base[d][4]] + [c["p"] for c in cel if c["date"] == d])
    # Lễ trọng (3, 4, trừ Tết) gặp ngày ưu tiên hơn thì dời tới ngày trống đầu tiên sau đó; trống là không có gì từ mức 8 trở lên
    for c in sorted([c for c in cel if c["p"] in (3, 4) and c["rank"] in ("SOLEMNITY", "COMMEMORATION")], key=lambda c: (c["p"], c["date"])):
        lord = ("thanh_tam", "minh_mau_thanh", "ba_ngoi", "kito_vua")
        riv = [o for o in cel if o is not c and o["date"] == c["date"] and (o["p"] < c["p"] or (o["p"] == c["p"] and o["key"] in lord and c["key"] not in lord))]
        if base[c["date"]][4] < c["p"] or riv:
            d = c["date"] + D(1)
            while min([base[d][4]] + [o["p"] for o in cel if o["date"] == d and o is not c]) <= 8: d += D(1)
            c["date"] = d
    out = {}
    for d, (season, week, label, color, p0) in base.items():
        here = sorted([c for c in cel if c["date"] == d], key=lambda c: c["p"]); top = here[0] if here and here[0]["p"] <= p0 else None      # cùng mức 2 thì lễ trọng thay chính Chúa Nhật của nó
        also, impeded = [], []
        for c in here:
            if c is top: continue
            (also if c["rank"] == "MEMORIAL" and p0 == 9 and not top else impeded).append(c)
        moved_out = [c for c in cel if c["home"] == d and c["date"] != d]
        adv = date(d.year, 12, 25); start = f["adv"]; ly = d.year + (d >= start)
        rank = top["rank"] if top else "SUNDAY" if wd(d) == 0 else "WEEKDAY"
        if not top and (p0 == 1 or "Bát Nhật Phục Sinh" in label): rank = "TRIDUUM" if p0 == 1 and label != "Chúa Nhật Phục Sinh" else "SOLEMNITY"
        if not top and wd(d) and p0 == 2 and season == "LENT": rank = "HOLY"           # Lễ Tro và thứ Hai tới thứ Năm Tuần Thánh
        ref = lambda c: dict(key=c["key"], name=c["name"], rank=c["rank"])
        r = dict(date=d.isoformat(), lunar=lunar(d), season=season, week=week, label=label, title=top["name"] if top else label, key=top["key"] if top else None, rank=rank,
            color=top["color"] if top else color, sundayCycle="CAB"[ly % 3], weekdayCycle="I" if ly % 2 else "II", fast=d == f["real_ash"] or d == f["E"] - D(2),
            movedFrom=top["home"].isoformat() if top and top["home"] != d else f["ash"].isoformat() if d == f["real_ash"] != f["ash"] else None,
            alsoOptional=[ref(c) for c in also],
            impeded=[dict(ref(c), movedTo=None) for c in impeded] + [dict(ref(c), movedTo=c["date"].isoformat()) for c in moved_out] + ([dict(key="le_tro", name="Lễ Tro", rank="HOLY", movedTo=f["real_ash"].isoformat())] if d == f["ash"] != f["real_ash"] else []))
        out[d] = r
    return out

# ---------- Sinh hoạt ----------
CODE = ["SU", "MO", "TU", "WE", "TH", "FR", "SA"]
def on(g, d):
    a = date.fromisoformat(g["from"]); iso = d.isoformat()
    if d < a or iso in g.get("except", []): return False
    if "rrule" not in g: return d == a
    r = dict(x.split("=") for x in g["rrule"].split(";"))
    if r["FREQ"] == "DAILY": return True
    if r["FREQ"] == "WEEKLY": return CODE[wd(d)] in r["BYDAY"].split(",")
    return CODE[wd(d)] == r["BYDAY"][-2:] and (d.day - 1)//7 + 1 == int(r["BYDAY"][:-2])
def agenda(d):
    res = []
    for g in PARISH["gatherings"]:
        if on(g, d):
            s = PARISH["signups"].get(d.isoformat(), {}).get(g["id"], {}); roles = []
            for role, need in g.get("roles", {}).items():
                v = s.get(role); roles.append(dict(role=role, need=need, have=len(v) if isinstance(v, list) else v or 0, people=v if isinstance(v, list) else []))
            h, m = map(int, g["start"].split(":")); e = h*60 + m + g["minutes"]
            res.append(dict(id=g["id"], title=g["title"], start=g["start"], end=f"{e//60:02}:{e%60:02}", place=g["place"], roles=roles))
    return sorted(res, key=lambda x: x["start"])
def shortages(d):
    """Ca thiếu người từ hôm nay tới hết ba ngày sau."""
    return [dict(date=(d+D(n)).isoformat(), daysLeft=n, id=a["id"], title=a["title"], start=a["start"], role=r["role"], missing=r["need"]-r["have"]) for n in range(4) for a in agenda(d+D(n)) for r in a["roles"] if r["have"] < r["need"]]

if __name__ == "__main__":
    S = lambda a, b: [d for d in (date.fromisoformat(a) + D(i) for i in range(400)) if d <= date.fromisoformat(b)]
    full = {y: year(y) for y in (2024, 2026, 2027, 2028)}
    exp = dict(easter={str(y): easter(y).isoformat() for y in range(2027, 2077)},
        days=[full[y][d] for y in full for d in full[y]],
        lunarNewYear={str(y): next(d.isoformat() for d in (date(y,1,15)+D(k) for k in range(50)) if tet(d) == 1) for y in range(2027, 2077)},
        moves=[dict(year=y, moves=[dict(key=r["key"] or "le_tro", home=r["movedFrom"], date=r["date"]) for r in year(y).values() if r["movedFrom"]]) for y in range(2022, 2077)],
        parish=[dict(date=d.isoformat(), agenda=agenda(d), shortages=shortages(d)) for d in S("2027-01-25", "2027-04-10")])
    json.dump(exp, open("expected.json", "w"), ensure_ascii=False, separators=(",", ":"))
    for y, a in ((2027, "02-04 02-06 02-07 02-08 02-10 03-19 03-25 03-27 03-28 04-05 05-09 05-30 06-04 06-05 10-03 11-14 11-24 12-26".split()), (2026, "02-17 02-18 02-19 02-20 02-21".split()), (2024, "03-25 04-08 11-24 12-08 12-09".split()), (2028, "03-20 01-02 01-03".split())):
        for x in a:
            r = full[y][date.fromisoformat(f"{y}-{x}")]; print(r["date"], f"{r['lunar']['day']}/{r['lunar']['month']}{'n' if r['lunar']['leap'] else ''} {r['lunar']['year']}", "|", r["title"], "|", r["label"], "|", r["rank"], r["color"], r["movedFrom"] or "", [(i["name"], i["movedTo"]) for i in r["impeded"]])
