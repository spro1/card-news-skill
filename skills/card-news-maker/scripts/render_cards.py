"""Card-news renderer: one story per card, 1080x1350 PNG (cover + N story cards + closing card).

Usage:
    python3 render_cards.py cards.json OUT_DIR [ICONS_DIR]

cards.json fields:
    lang ("ko" | "en"), brand, handle, meta, accent ("#RRGGBB", optional),
    cover {title, subtitle?}, next (optional),
    items [{name, category, icon (lucide name), stat?, stat_label?, body,
            facts [[label, value], ... up to 4], sources [name, ...], short}]

Requirements: playwright (+ chromium), lucide-static icons, Noto Sans CJK KR font for Korean.
If a line "OVERFLOW card_NN <px>" is printed, that card's text does not fit: shorten it and re-render.
"""
import json, os, shutil, sys, html, re, pathlib
from playwright.sync_api import sync_playwright

def mix(hex_, w, base="#FFFFFF"):
    a = [int(hex_[i:i+2], 16) for i in (1, 3, 5)]; b = [int(base[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x*w + y*(1-w)):02X}" for x, y in zip(a, b))

def themes(accent):
    light = dict(bg="#FFFFFF", label="#000000", sec="#6C6C70", fill=mix(accent, .09), sep=mix(accent, .22), tint=accent, onTint="#FFFFFF")
    dark = dict(bg="#000000", label="#FFFFFF", sec="#A1A1A6", fill=mix(accent, .25, "#000000"), sep=mix(accent, .45, "#000000"), tint=mix(accent, .7), onTint="#000000")
    return light, dark

L = {"ko": dict(end="오늘은<br>여기까지.", save="저장해두고 다시 보세요.", follow="팔로우하고 소식 받기", src="출처"),
     "en": dict(end="That’s it<br>for today.", save="Save this for later.", follow="Follow for updates", src="Sources")}
FONT = "'Noto Sans CJK KR','Noto Sans KR','Apple SD Gothic Neo',-apple-system,sans-serif"
e = lambda s: html.escape(str(s or "")).replace("\n", "<br>")
def find_icons(arg=None):
    """Locate lucide icons: CLI arg > $LUCIDE_ICONS > node_modules next to the skill > ./node_modules."""
    here = pathlib.Path(__file__).resolve().parent
    for c in [arg, os.environ.get("LUCIDE_ICONS"), here / "node_modules/lucide-static/icons",
              here.parent / "node_modules/lucide-static/icons", pathlib.Path.cwd() / "node_modules/lucide-static/icons"]:
        if c and pathlib.Path(c).is_dir():
            return pathlib.Path(c)
    print("WARN: lucide-static icons not found; rendering without icons (run: npm install lucide-static@0.460.0)", file=sys.stderr)
    return pathlib.Path("/nonexistent")

ICONS = pathlib.Path("/nonexistent")

def icon_svg(name, size, color, sw="2"):
    f = ICONS / f"{name}.svg"
    if not f.exists():
        f = ICONS / "newspaper.svg"
        if not f.exists():
            return ""
    s = re.sub(r"<!--.*?-->", "", f.read_text(), flags=re.S)
    s = re.sub(r'width="\d+"', f'width="{size}"', s, count=1)
    s = re.sub(r'height="\d+"', f'height="{size}"', s, count=1)
    s = s.replace('stroke="currentColor"', f'stroke="{color}"').replace('stroke-width="2"', f'stroke-width="{sw}"')
    return s.replace("<svg", '<svg aria-hidden="true"', 1)

def page(t, body):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}body{{margin:0}}
.c{{width:1080px;height:1350px;padding:72px;background:{t['bg']};color:{t['label']};font-family:{FONT};display:flex;flex-direction:column;gap:36px;overflow:hidden;word-break:keep-all;overflow-wrap:anywhere}}
.top{{display:flex;justify-content:space-between;align-items:center;font-size:28px;font-weight:700}}
.sec{{color:{t['sec']};font-weight:500}}.tint{{color:{t['tint']}}}
.fill{{background:{t['fill']};border-radius:40px}}
.row{{display:flex;gap:28px;padding:22px 0;border-bottom:2px solid {t['sep']};font-size:30px;line-height:1.4;align-items:baseline}}
.row:last-child{{border-bottom:0}}.k{{width:190px;flex:none;font-size:27px;font-weight:500;color:{t['sec']}}}.v{{font-weight:700;flex:1 1 0}}
.foot{{margin-top:auto;display:flex;justify-content:space-between;align-items:center;gap:24px;font-size:26px}}
h1{{margin:0;font-size:104px;line-height:1.12;font-weight:800;letter-spacing:-3px}}
h2{{margin:0;font-size:60px;line-height:1.22;font-weight:800;letter-spacing:-1.5px}}
p{{margin:0}}.body{{font-size:34px;line-height:1.62;font-weight:400}}
</style></head><body><div class="c">{body}</div></body></html>"""

def hero(it, t):
    ic = f'<div style="width:132px;height:132px;border-radius:66px;background:{t["tint"]};display:flex;align-items:center;justify-content:center;flex:none">{icon_svg(it.get("icon") or "newspaper", 72, t["onTint"])}</div>'
    if it.get("stat"):
        st = str(it["stat"]); fs = 76 if len(st) <= 8 else (62 if len(st) <= 12 else 50)
        left = f'<div style="display:flex;flex-direction:column;gap:8px"><span class="tint" style="font-size:{fs}px;font-weight:800;letter-spacing:-1.5px;line-height:1.05">{e(st)}</span><span class="sec" style="font-size:28px">{e(it.get("stat_label",""))}</span></div>'
    else:
        left = f'<span style="font-size:40px;font-weight:700">{e(it.get("category",""))}</span>'
    return f'<div class="fill" style="flex:none;height:220px;padding:0 48px;display:flex;align-items:center;justify-content:space-between;gap:24px">{left}{ic}</div>'

def cover(d, t):
    n = len(d["items"]); fs = 40 if n <= 3 else (36 if n <= 5 else 31); pad = 30 if n <= 3 else (22 if n <= 5 else 14)
    # Few stories: size the list box to its content instead of stretching it to fill the card.
    box = "flex:none;padding:24px 48px" if n <= 3 else "flex:1 1 0;min-height:0;padding:16px 48px;display:flex;flex-direction:column;justify-content:center"
    rows = "".join(f'<div class="row" style="align-items:center;padding:{pad}px 0;font-size:{fs}px"><span class="tint" style="font-weight:800;width:64px;flex:none">{i+1:02d}</span><span style="font-weight:700">{e(it["name"])}</span></div>' for i, it in enumerate(d["items"]))
    sub = f'<p class="sec" style="font-size:34px;margin-top:-12px">{e(d["cover"]["subtitle"])}</p>' if d["cover"].get("subtitle") else ""
    return page(t, f"""<div class="top"><span>{e(d.get('brand',''))}</span><span class="sec">{e(d.get('meta',''))}</span></div>
<h1>{e(d['cover']['title'])}</h1>{sub}
<div class="fill" style="{box}">{rows}</div>
<div class="foot"><span class="sec">{e(d.get('handle',''))}</span></div>""")

def item(d, i, l, t):
    it = d["items"][i]; n = len(d["items"])
    facts = "".join(f'<div class="row"><span class="k">{e(k)}</span><span class="v">{e(v)}</span></div>' for k, v in (it.get("facts") or [])[:4])
    srcs = " · ".join(e(s) for s in (it.get("sources") or [])[:3])
    return page(t, f"""<div class="top"><span class="tint">{i+1:02d} / {n:02d}</span><span class="sec">{e(it.get('category',''))}</span></div>
{hero(it, t)}
<h2>{e(it['name'])}</h2>
<p class="body">{e(it.get('body',''))}</p>
{f'<div class="fill" style="padding:6px 44px">{facts}</div>' if facts else ''}
<div class="foot"><span class="sec">{l['src']}: {srcs}</span><span class="sec">{e(d.get('handle',''))}</span></div>""")

def close(d, l, t):
    n = len(d["items"]); pad = 22 if n <= 5 else (14 if n <= 6 else 8); fs = 32 if n <= 6 else 28
    rows = "".join(f'<div class="row" style="padding:{pad}px 0;align-items:center;font-size:{fs}px"><span class="tint" style="font-weight:800;width:60px;flex:none">{i+1:02d}</span><span style="font-weight:700;flex:1 1 0">{e(it["name"])}</span><span class="sec" style="font-size:26px">{e(it.get("short",""))}</span></div>' for i, it in enumerate(d["items"]))
    return page(t, f"""<div class="top"><span>{e(d.get('brand',''))}</span><span class="sec">{e(d.get('meta',''))}</span></div>
<h1>{l['end']}</h1><div class="fill" style="padding:8px 44px">{rows}</div>
<div style="display:flex;flex-direction:column;gap:10px"><p style="font-size:36px;font-weight:700">{l['save']}</p><p class="sec" style="font-size:30px">{e(d.get('next',''))}</p></div>
<div class="foot"><span class="sec">{e(d.get('handle',''))}</span><span class="tint" style="font-weight:700;font-size:30px">{l['follow']}</span></div>""")

def main(src, out, icons=None):
    global ICONS
    ICONS = find_icons(icons)
    d = json.loads(pathlib.Path(src).read_text(encoding="utf-8"))
    l = L[d.get("lang", "ko")]
    light, dark = themes(d.get("accent") or "#007AFF")
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    pages = [cover(d, light)] + [item(d, i, l, light) for i in range(len(d["items"]))] + [close(d, l, dark)]
    with sync_playwright() as p:
        chrome = shutil.which("google-chrome") or shutil.which("chrome")
        try:
            b = p.chromium.launch()
        except Exception:
            if not chrome:
                raise
            b = p.chromium.launch(executable_path=chrome)
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for k, h in enumerate(pages, 1):
            f = out / f"card_{k:02d}.html"; f.write_text(h, encoding="utf-8")
            pg.goto(f.as_uri()); pg.wait_for_timeout(300)
            over = pg.evaluate("() => { const c = document.querySelector('.c'); const f = c.querySelector('.foot'); const kids = [...c.children].filter(x => x !== f); const last = kids[kids.length-1].getBoundingClientRect().bottom; const cb = c.getBoundingClientRect().bottom - 72; return Math.round(Math.max(last - f.getBoundingClientRect().top + 24, f.getBoundingClientRect().bottom - cb)); }")
            pg.screenshot(path=str(out / f"card_{k:02d}.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
            if over > 0:
                print(f"OVERFLOW card_{k:02d} {over}px")
        b.close()
    print("\n".join(str(x) for x in sorted(out.glob("*.png"))))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
