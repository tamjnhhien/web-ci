#!/usr/bin/env python3
"""Sinh trip.log (định dạng candump) và expected.json. Chạy lại luôn ra đúng file cũ."""
import json, math, pathlib
D = pathlib.Path(__file__).parent
P = [(0, 0), (3, 0), (14, 60), (24, 58), (34, 92), (44, 90), (56, 0), (60, 0)]
RATIO = [0, 210, 115, 75, 55, 42]
rnd = lambda x: math.floor(x + .5)
def speed(t):
    i = next((i for i in range(1, len(P)) if P[i][0] >= t), len(P) - 1)
    (a, x), (b, y) = P[i - 1], P[i]; k = min(1, max(0, (t - a) / (b - a)))
    return x + (y - x) * (1 - math.cos(math.pi * k)) / 2
gear = lambda v: 0 if v < 1 else 1 if v < 15 else 2 if v < 30 else 3 if v < 48 else 4 if v < 68 else 5
def seal(b):
    b[7] = 0
    for x in b[:7]: b[7] ^= x
    return bytes(b)
def abs1(ms): r = rnd(speed(ms / 1000) / .01); return seal([r & 255, r >> 8, 0, 0, 0, 0, ms // 20 & 15, 0])
def engine(ms):
    v = speed(ms / 1000); g = gear(v); r = rnd(max(850, v * RATIO[g]) / .25)
    return seal([r >> 8, r & 255, rnd(62 + ms * .00045) + 40, g, 0, 0, ms // 10 & 15, 0])
def body(ms): t = ms / 1000; return seal([126, 2 if 1 < t < 5 and int(t * 2.5) % 2 else 0, 0, 0, 0, 0, ms // 100 & 15, 0])
rows = []
for ms in range(0, 60001, 10):
    rows.append((ms, 0x1A0, engine(ms)))
    if ms % 20 == 0: rows.append((ms, 0x2B4, abs1(ms)))
    if ms % 100 == 0: rows.append((ms, 0x3D0, body(ms)))
(D / "trip.log").write_text("".join(f"({ms/1000:.6f}) can0 {i:03X}#{b.hex().upper()}\n" for ms, i, b in rows))
