"""Dựng shots.csv và match.json từ bộ dữ liệu Wyscout (Pappalardo và cộng sự, 2019, CC BY 4.0).
Chỉ chạy lại khi muốn dựng lại dữ liệu; trang không cần mạng để build.
  git clone --depth 1 https://github.com/koenvo/wyscout-soccer-match-event-dataset   (commit ebc4c54)
  giải nén raw_data/events.zip và raw_data/matches.zip vào <nguồn>/x, rồi: python3 make_data.py <nguồn>
"""
import csv, json, sys
R = sys.argv[1]
GIAI = ["England", "France", "Germany", "Italy", "Spain", "World_Cup", "European_Championship"]
CHUNG_KET = 2058017
ten = lambda s: s.encode().decode("unicode_escape") if "\\u" in s else s
nguoi = {p["wyId"]: ten(p["shortName"]) for p in json.load(open(f"{R}/raw_data/players.json"))}
rows = []; tran = None
for giai in GIAI:
    ev = json.load(open(f"{R}/x/events_{giai}.json"))
    for i, e in enumerate(ev):
        tag = {t["id"] for t in e["tags"]}; sub = e["subEventName"]
        kind = "OPEN" if e["eventName"] == "Shot" else {"Free kick shot": "FREE_KICK", "Penalty": "PENALTY"}.get(sub)
        if kind is None or e["matchPeriod"] == "P": continue      # bỏ loạt luân lưu
        p = e["positions"][0]
        rows.append([giai, e["matchId"], e["matchPeriod"], round(e["eventSec"], 1), e["teamId"], kind, p["x"], p["y"],
                     int(403 in tag), int(1901 in tag), int(101 in tag), int(1801 in tag)])
    if giai != "World_Cup": continue
    doi = {4418: "FRA", 9598: "CRO"}; T = [e for e in ev if e["matchId"] == CHUNG_KET]; ds = []
    phut = lambda e: round(e["eventSec"] / 60 + (45 if e["matchPeriod"] == "2H" else 0), 2)
    for i, e in enumerate(T):
        tag = {t["id"] for t in e["tags"]}; sub = e["subEventName"]
        loai = "OPEN" if e["eventName"] == "Shot" else "PENALTY" if sub == "Penalty" else "OWN_GOAL" if 102 in tag else None
        if loai is None: continue
        p = e["positions"][0]; duong = []
        if loai == "OPEN":                                          # các đường bóng ngay trước cú sút, của chính đội đó
            j = i - 1
            while j >= 0 and T[j]["matchPeriod"] == e["matchPeriod"] and e["eventSec"] - T[j]["eventSec"] < 20 and len(duong) < 6:
                q = T[j]; j -= 1
                if q["eventName"] in ("Duel", "Others on the ball", "Save attempt", "Goalkeeper leaving line"): continue
                if q["teamId"] != e["teamId"]: break
                if q["eventName"] in ("Pass", "Free Kick") and len(q["positions"]) == 2:
                    a, b = q["positions"]; duong.insert(0, [a["x"], a["y"], b["x"], b["y"]])
        ds.append(dict(id=len(ds), minute=phut(e), half=1 if e["matchPeriod"] == "1H" else 2, team=doi[e["teamId"]], player=nguoi[e["playerId"]], kind=loai,
                       x=p["x"], y=p["y"], head=403 in tag, counter=1901 in tag, goal=101 in tag, blocked=2101 in tag,
                       onTarget=1801 in tag and loai != "OWN_GOAL", passes=duong))
    dai = {h: max(e["eventSec"] for e in T if e["matchPeriod"] == h) / 60 for h in ("1H", "2H")}
    tran = dict(id=CHUNG_KET, name="Chung kết World Cup 2018", date="2018-07-15", home="FRA", away="CRO", score=[4, 2],
                half1=round(dai["1H"], 1), half2=round(dai["2H"], 1), events=ds)
w = csv.writer(open("shots.csv", "w", newline=""), lineterminator="\n")
w.writerow("comp match_id period sec team_id kind x y head counter goal on_target".split()); w.writerows(rows)
json.dump(tran, open("match.json", "w"), ensure_ascii=False, indent=1)
print(len(rows), len(tran["events"]))
