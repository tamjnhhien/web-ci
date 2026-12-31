#!/usr/bin/env python3
"""Chống trùng bản sắc. Chỉ dùng thư viện chuẩn của Python.

  identity.py catalog              kiểm 25 hồ sơ với nhau (chạy khi sửa catalog)
  identity.py repo DIR [--id X]    so code thật của một repo với các trang đã làm (chạy trong CI của từng trang)
  identity.py record DIR --id X    lưu dấu vân tay của trang đã nghiệm thu vào fingerprints/
  identity.py new ID DEST          tạo thư mục trang mới từ repo mẫu, kèm brief và prompt
"""
import argparse, colorsys, itertools, json, math, pathlib, re, shutil, sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
FP = ROOT / "fingerprints"
LIMIT = 0.35          # code giống nhau quá mức này thì CI đỏ
MIN_COVER = 0.4       # chỉ có màu và font thì chưa đủ bằng chứng để đánh trượt
CAPS = {"lang": 2, "fe": 2, "db": 2}
GENERIC = {"item", "items", "collection", "collectionitem", "activitylog", "activity", "tag", "tags",
           "user", "users", "note", "category", "categories", "product", "products"}
# Công cụ dev không tạo ra bản sắc nên không tính vào độ giống
DEV = re.compile(r"^(@types/|eslint|typescript|prettier|vitest|tsx|dotenv|@playwright|@eslint|vite$|postcss)")
SKIP = {".git", "node_modules", "dist", "build", "target", ".web-ci", ".venv", "deps", "vendor", "_build"}

def load(): return json.loads((ROOT / "catalog/sites.json").read_text("utf-8"))

def lab(h):
    c = [int(h.lstrip("#")[i:i+2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    l, m, s = (v ** (1/3) for v in (.4122*r + .5363*g + .0515*b, .2119*r + .6807*g + .1074*b, .0883*r + .2817*g + .6300*b))
    return (.2105*l + .7936*m - .0041*s, 1.9780*l - 2.4286*m + .4506*s, .0259*l + .7828*m - .8087*s)

def jac(a, b): return len(a & b) / len(a | b) if a and b else 0.0

def check_catalog(sites):
    err = []
    axes = {"tên": lambda s: s["name"], "hành động đầu tiên": lambda s: s["act"], "tính năng chữ ký": lambda s: s["sig"],
            "kiến trúc": lambda s: s["arch"], "ẩn dụ": lambda s: s["look"]["meta"], "bố cục": lambda s: s["look"]["layout"],
            "điều hướng": lambda s: s["look"]["nav"], "font": lambda s: s["look"]["font"]}
    for name, f in axes.items():
        for v, n in Counter(f(s).lower() for s in sites).items():
            if n > 1: err.append(f"{name} bị dùng {n} lần: {v}")
    for k, cap in CAPS.items():
        for v, n in Counter(s[k] for s in sites).items():
            if n > cap: err.append(f"{k} “{v}” dùng {n} lần, tối đa {cap}")
    for s in sites:
        bad = {m for m in s["model"] if m.lower() in GENERIC}
        if bad: err.append(f"{s['id']}: tên bảng quá chung {sorted(bad)}")
    for a, b in itertools.combinations(sites, 2):
        d = sum(math.dist(lab(a["look"]["colors"][i]), lab(b["look"]["colors"][i])) for i in (0, 2, 3))
        if d < .12: err.append(f"{a['id']} và {b['id']}: bảng màu gần như một (khoảng cách {d:.2f})")
        j = jac({m.lower() for m in a["model"]}, {m.lower() for m in b["model"]})
        if j > .2: err.append(f"{a['id']} và {b['id']}: mô hình dữ liệu giống {j:.0%}")
    return err

def files(d):
    for p in pathlib.Path(d).rglob("*"):
        if p.is_file() and not p.is_symlink() and not SKIP & set(p.relative_to(d).parts) and p.stat().st_size < 400_000: yield p

def norm(h):
    h = h.lower().lstrip("#")
    return "".join(c * 2 for c in h) if len(h) == 3 else h[:6]

def hue(h):
    """Gộp màu về 12 cung màu; bỏ màu xám vì trang nào cũng có."""
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4)); H, L, S = colorsys.rgb_to_hls(r, g, b)
    return None if S < .25 or not .12 < L < .9 else f"h{int(H * 12)}"

def fingerprint(d):
    deps, ents, colors, fonts, routes = set(), set(), Counter(), set(), set()
    for p in files(d):
        n, suf = p.name, p.suffix.lower()
        rel = p.relative_to(d).as_posix()
        if n in {"page.tsx", "page.jsx", "+page.svelte"}: routes.add(re.sub(r"^.*?(app|routes)/", "", p.parent.as_posix() + "/"))
        if n != "package.json" and suf not in {".prisma", ".sql", ".css", ".scss", ".html", ".tsx", ".jsx", ".vue", ".svelte", ".toml", ".mod", ".txt", ".xml", ".kts"}: continue
        t = p.read_text("utf-8", "ignore")
        if n == "package.json":
            try: j = json.loads(t)
            except ValueError: continue
            deps |= {k for s in ("dependencies", "devDependencies") for k in (j.get(s) or {}) if not DEV.match(k)}
        elif n == "Cargo.toml": deps |= set(re.findall(r"^([a-z][\w-]+)\s*=\s*[\"{]", t.partition("dependencies]")[2], re.M))
        elif n == "go.mod": deps |= set(re.findall(r"^\s*(?:require )?([\w.]+/[\w./-]+) v", t, re.M))
        elif n == "requirements.txt": deps |= {x.lower() for x in re.findall(r"^([A-Za-z][\w-]+)", t, re.M)}
        elif n == "pyproject.toml": deps |= {x.lower() for x in re.findall(r"^\s*\"([A-Za-z][\w-]+)[^\"]*\",?\s*$", t, re.M)}
        elif n == "pom.xml": deps |= set(re.findall(r"<artifactId>([^<]+)", t))
        elif n == "components.json": pass
        if suf == ".prisma": ents |= {x.lower() for x in re.findall(r"^model\s+(\w+)", t, re.M)}
        if suf == ".sql": ents |= {x.lower() for x in re.findall(r"create table (?:if not exists )?[\"`]?(?:\w+\.)?(\w+)", t, re.I)}
        if suf in {".css", ".scss", ".html", ".vue", ".svelte"}:
            colors.update(filter(None, (hue(norm(x)) for x in re.findall(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", t))))
            fonts |= {x.strip("'\" ").lower() for x in re.findall(r"font-family:\s*([^,;}]+)", t)}
    if (pathlib.Path(d) / "components.json").exists(): deps.add("shadcn-ui")
    return {"deps": sorted(deps), "entities": sorted(ents), "hues": [c for c, _ in colors.most_common(3)],
            "fonts": sorted(f for f in fonts if not f.startswith("var(") and f not in {"inherit", "sans-serif", "monospace", "serif"}), "routes": sorted(routes)}

WEIGHT = {"deps": .45, "entities": .25, "routes": .15, "hues": .1, "fonts": .05}
def similar(a, b):
    """Chỉ tính những trục mà cả hai bên đều có dữ liệu, để repo trống không được coi là khác biệt."""
    use = {k: w for k, w in WEIGHT.items() if a[k] and b[k] and (k != "deps" or len(set(a[k]) | set(b[k])) >= 5)}
    if sum(use.values()) < MIN_COVER: return 0.0, {}
    parts = {k: jac(set(a[k]), set(b[k])) for k in use}
    return sum(parts[k] * w for k, w in use.items()) / sum(use.values()), parts

def cmd_repo(d, sid):
    fp, bad = fingerprint(d), 0
    rows = []
    for f in sorted(FP.glob("*.json")):
        if f.stem == sid: continue
        s, parts = similar(fp, json.loads(f.read_text("utf-8"))); rows.append((s, f.stem, parts))
    if not rows: print("Chưa có trang nào để so. Trang đầu tiên luôn qua."); return 0
    for s, n, parts in sorted(rows, reverse=True)[:5]:
        flag = s > LIMIT; bad += flag
        print(f"{'✗' if flag else '✓'} {n:24} {s:4.0%}  " + (", ".join(f"{k} {v:.0%}" for k, v in parts.items()) or "chưa đủ dữ liệu để so"))
    if bad: print(f"\nGiống trang đã có quá {LIMIT:.0%}. Đổi thư viện giao diện, mô hình dữ liệu hoặc luồng màn hình, đừng chỉ đổi màu.")
    return int(bool(bad))

BRIEF = """# {name}: {cat}

{one}

> Sinh từ `web-ci/catalog`. Muốn đổi bản sắc thì sửa catalog rồi sinh lại, đừng sửa tay ở đây.

## Lát cắt đầu tiên (làm xong mới được mở rộng)
{slice}

## Tính năng chữ ký
{sig}

Hành động đầu tiên người dùng làm khi mở trang: **{act}**.

## Business
{biz}

Luật nghiệp vụ, mỗi luật phải có ít nhất một test mang đúng tên luật:
{rules}

Thuật ngữ cần học: {terms}

## Tính năng
{feats}

## Kỹ thuật
| Phần | Chọn |
|---|---|
| Ngôn ngữ chính | {lang} |
| Frontend | {fe} |
| Backend | {be} |
| Nơi chạy | {run} |
| Database | {db} |
| Mô hình dữ liệu | {model} |
| Kiến trúc | {arch} |
| Dữ liệu | {data} |

## Thiết kế
| Phần | Chọn |
|---|---|
| Ẩn dụ | {meta} |
| Bố cục | {layout} |
| Điều hướng | {nav} |
| Font | {font} |
| Màu nền, chữ, chính, nhấn | {colors} |
| Chuyển động | {motion} |

Học UX từ: {refs}

## Cấm ở trang này
{ban}

## Học được gì
{learn}
"""
RUN = {"wasm": "Trình duyệt (WASM hoặc JS)", "ci": "GitHub Actions lúc build", "wasm+ci": "Trình duyệt, dữ liệu dựng sẵn trong Actions",
       "wasm+compose": "Bản Pages chạy trong trình duyệt; backend thật chạy bằng Docker Compose", "ci+compose": "Dựng trang tĩnh trong Actions; bản quản trị chạy bằng Docker Compose"}

def context(s):
    c = {**s, **s["look"]}
    c.update(rules="\n".join(f"{i}. {r}" for i, r in enumerate(s["rules"], 1)), feats="\n".join("- " + f for f in s["feats"]), terms=", ".join(s["terms"]),
             refs="; ".join(f"{a} ({b})" for a, b in s["refs"]), colors=" · ".join(s["look"]["colors"]), model=", ".join(s["model"]), run=RUN[s["run"]])
    return c

def cmd_new(sid, dest, template):
    s = next((x for x in load() if x["id"] == sid), None)
    if not s: sys.exit(f"Không có id {sid}. Các id: " + ", ".join(x["id"] for x in load()))
    dest = pathlib.Path(dest)
    if dest.exists() and any(p.name != ".git" for p in dest.iterdir()): sys.exit(f"{dest} không trống, dừng để khỏi ghi đè.")
    shutil.copytree(template, dest, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", "dist"))
    design = ROOT / "designs" / sid
    if design.is_dir():
        shutil.copytree(design, dest / "docs/design", ignore=shutil.ignore_patterns("contract"))
        if (design / "contract").is_dir(): shutil.copytree(design / "contract", dest / "contract", dirs_exist_ok=True)
    c = context(s); c["repo"] = dest.resolve().name
    (dest / "docs/brief.md").write_text(BRIEF.format(**c), "utf-8")
    (dest / "site.json").write_text(json.dumps({"id": sid, "name": s["name"], "budget_kb": 3000}, ensure_ascii=False, indent=2) + "\n", "utf-8")
    for p in [dest / "README.md", dest / "web/index.html", *(dest / "prompts").glob("*.md")]:
        t = p.read_text("utf-8")
        for k, v in c.items():
            if isinstance(v, str): t = t.replace("{{" + k + "}}", v)
        p.write_text(t, "utf-8")
    print(f"Đã tạo {dest}. Mở docs/brief.md, rồi đưa prompts/copilot.md và prompts/antigravity.md cho hai AI.")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
    sp.add_parser("catalog")
    for n in ("repo", "record"): q = sp.add_parser(n); q.add_argument("dir"); q.add_argument("--id", default="", required=n == "record")
    q = sp.add_parser("new"); q.add_argument("id"); q.add_argument("dest"); q.add_argument("--template", default=str(ROOT.parent / "web-template"))
    a = ap.parse_args()
    if a.c == "catalog":
        e = check_catalog(load()); print("\n".join("✗ " + x for x in e) or f"✓ {len(load())} hồ sơ, không trục nào trùng"); sys.exit(bool(e))
    if a.c == "repo": sys.exit(cmd_repo(a.dir, a.id))
    if a.c == "record":
        if not re.fullmatch(r"[a-z0-9-]+", a.id): sys.exit("id chỉ gồm chữ thường, số và gạch nối")
        FP.mkdir(exist_ok=True); (FP / f"{a.id}.json").write_text(json.dumps(fingerprint(a.dir), indent=1) + "\n"); print("Đã lưu", a.id)
    if a.c == "new": cmd_new(a.id, a.dest, a.template)
