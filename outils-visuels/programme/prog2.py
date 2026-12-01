"""Thème « Tableau des départs » : photo + panneau façon afficheur à palettes (split-flap).
Usage : python3 prog2.py journee.json sortie.png — couleurs : bloc "theme" (cadre, accent, panneau)."""
import sys, os, json, asyncio, random
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)
R = '/home/claude/theo31470/ambiancerugby'; LG = f'{HERE}/logos'
D = json.load(open(sys.argv[1])); OUT = sys.argv[2]
T = D['theme']; FR, AC, PN = T['cadre'], T['accent'], T['panneau']
def rgb(h): return ','.join(str(int(h[i:i+2], 16)) for i in (1, 3, 5))
CSS = f'''@font-face{{font-family:BS;src:url(file://{SP}/fonts-bs/package/files/big-shoulders-display-latin-900-normal.woff2);font-weight:900}}
@font-face{{font-family:Shrik;src:url(file://{R}/src/app/fonts/shrikhand.woff2)}}
@font-face{{font-family:Bric;src:url(file://{R}/src/app/fonts/bricolage.woff2);font-weight:200 800}}
*{{margin:0;box-sizing:border-box}} body{{background:#000}}
.p{{position:relative;width:1080px;height:1350px;overflow:hidden;background:#07090f;color:#fff;font-family:Bric}}
.a{{position:absolute}} .d{{font-family:BS;font-weight:900;text-transform:uppercase;line-height:.84}}
.i{{font-family:Bric;font-weight:800;font-style:italic;text-transform:uppercase}}
.l{{font-family:Bric;font-weight:700;letter-spacing:.3em;text-transform:uppercase}}
.flap{{position:relative;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;
 background:linear-gradient(180deg,#2b2e35 0%,#1b1d22 49%,#0d0e11 51%,#1a1c21 100%);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.12),inset 0 -1px 0 rgba(0,0,0,.6),0 3px 6px rgba(0,0,0,.6)}}
.flap::after{{content:"";position:absolute;left:0;right:0;top:50%;height:2px;margin-top:-1px;background:#050608;box-shadow:0 1px 0 rgba(255,255,255,.06)}}
.flap::before{{content:"";position:absolute;top:50%;width:3px;height:8px;margin-top:-4px;left:-1px;background:#4a4e57;border-radius:1px}}'''
C = D['clubs']
PX, PY, PW, PH = 400, 34, 646, 1282
def flaps(txt, w, h, fs, col):
    return ''.join((f'<span class="flap d" style="width:{w}px;height:{h}px;margin-right:3px;font-size:{fs}px;color:{col};padding-top:{fs*.1:.0f}px">{ch}</span>'
                    if ch != ' ' else f'<span style="display:inline-block;width:{w*.35:.0f}px"></span>') for ch in txt)
def logo(k, s):
    f = f'{LG}/{C[k].get("logo", k)}.png'; c = C[k]
    if os.path.exists(f):
        wh = 'brightness(0) invert(1) ' if k in D.get('logos_blancs', []) else ''
        return (f'<img src="file://{f}" style="width:{s}px;height:{s}px;object-fit:contain;'
                f'filter:{wh}drop-shadow(0 0 1px rgba(255,255,255,.55)) drop-shadow(0 0 10px rgba(255,255,255,.18)) drop-shadow(0 8px 10px rgba(0,0,0,.65))">')
    return (f'<div style="width:{s}px;height:{s}px;border-radius:50%;background:radial-gradient(circle at 38% 30%,{c["c1"]},#0b0c10 95%);display:flex;align-items:center;justify-content:center;'
            f'box-shadow:0 0 0 2px rgba(255,255,255,.9),0 8px 14px rgba(0,0,0,.6)"><span class="d" style="font-size:{s*.3:.0f}px;color:#fff;padding-top:3px">{c["abr"]}</span></div>')
def ghost(k, side, h):
    """logo géant en filigrane coupé par le bord + halo couleur club derrière le logo (comme le programme Top 14)"""
    f = f'{LG}/{C[k].get("logo", k)}.png'; c = rgb(C[k]['c1']); pos = 'left' if side == 'L' else 'right'
    g = (f'<img class="a" src="file://{f}" style="{pos}:-34px;top:50%;height:{h*1.9:.0f}px;transform:translateY(-50%) rotate({-12 if side == "L" else 12}deg);opacity:.2;filter:grayscale(.15) brightness(1.4)">' if os.path.exists(f) else '')
    return (g + f'<div class="a" style="{pos}:-30px;top:50%;width:170px;height:170px;margin-top:-85px;border-radius:50%;background:radial-gradient(closest-side,rgba({c},.75),rgba({c},.25) 55%,transparent);"></div>')
def info(k, side):
    c = C[k]
    if 'rang' not in c: return ''
    col = {'V': '#2bd47d', 'N': '#b8bec8', 'D': '#ff4d5e'}
    dots = ''.join(f'<span style="width:9px;height:9px;border-radius:2px;background:{col[x]};display:inline-block;box-shadow:0 0 5px {col[x]}88"></span>' for x in c.get('forme', ''))
    return (f'<div style="display:flex;align-items:center;gap:7px;margin-top:7px;{"justify-content:flex-end" if side == "R" else ""}">'
            f'<span class="d" style="font-size:13px;color:#0b0d12;background:#fff;padding:3px 5px 1px;border-radius:2px">{c["rang"]}<sup style="font-size:8px">e</sup></span>'
            f'<span class="l" style="font-size:8.5px;letter-spacing:.14em;color:rgba(255,255,255,.75)">{c["pts"]} pts</span>'
            f'<span style="display:inline-flex;gap:3px">{dots}</span></div>')
def row(m, h, idx):
    L, Rr = m['dom'], m['ext']; nm = lambda k: C[k]['nom']
    fs = lambda k: 26 if len(nm(k)) <= 9 else 22
    br = lambda k: nm(k).replace('-', '-<br>').replace(' ', '<br>') if len(nm(k)) > 9 else nm(k)
    W = PW - 56
    return (f'<div style="position:relative;height:{h}px;width:{W}px">'
            f'<div class="a" style="left:0;right:0;top:6px;bottom:6px;border-radius:6px;background:linear-gradient(90deg,rgba({rgb(C[L]["c1"])},.62),rgba({rgb(C[L]["c1"])},.18) 34%,rgba(255,255,255,.03) 50%,rgba({rgb(C[Rr]["c1"])},.18) 66%,rgba({rgb(C[Rr]["c1"])},.62));'
            f'box-shadow:inset 0 1px 0 rgba(255,255,255,.08),inset 0 0 0 1px rgba(255,255,255,.05)"></div>'
            f'<div class="a" style="left:0;right:0;top:6px;bottom:6px;border-radius:6px;overflow:hidden">{ghost(L, "L", h)}{ghost(Rr, "R", h)}'
            f'<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(255,255,255,.07),transparent 45%,rgba(0,0,0,.25))"></div></div>'
            f'<div class="a" style="left:0;top:6px;bottom:6px;width:5px;border-radius:6px 0 0 6px;background:{C[L]["c1"]}"></div>'
            f'<div class="a" style="right:0;top:6px;bottom:6px;width:5px;border-radius:0 6px 6px 0;background:{C[Rr]["c1"]}"></div>'
            f'<div class="a" style="left:14px;top:{(h-66)/2}px">{logo(L, 66)}</div>'
            f'<div class="a" style="left:92px;top:0;height:{h}px;width:150px;display:flex;flex-direction:column;justify-content:center"><div class="d" style="font-size:{fs(L)}px;padding-top:4px;line-height:.95;text-shadow:0 3px 8px rgba(0,0,0,.5)">{br(L)}</div></div>'
            f'<div class="a" style="left:{W/2-80}px;top:0;width:160px;height:{h}px;display:flex;flex-direction:column;align-items:center;justify-content:center">'
            f'<div class="a" style="left:0;top:{h*.28:.0f}px;bottom:{h*.28:.0f}px;width:1px;background:rgba(255,255,255,.14)"></div><div class="a" style="right:0;top:{h*.28:.0f}px;bottom:{h*.28:.0f}px;width:1px;background:rgba(255,255,255,.14)"></div>'
            f'<div class="d" style="font-size:54px;letter-spacing:.01em;text-shadow:0 4px 0 rgba(0,0,0,.35),0 10px 20px rgba(0,0,0,.5)">{m["heure"][:2]}<span style="font-size:30px;color:{AC};margin:0 2px;position:relative;top:-14px">H</span>{m["heure"][3:]}</div>'
            f'<div class="l" style="font-size:8px;letter-spacing:.2em;color:#fff;margin-top:8px;padding:4px 8px 3px;border:1px solid rgba({rgb(AC)},.55);border-radius:20px;background:rgba({rgb(AC)},.10)">{m.get("tv", "")}</div></div>'
            f'<div class="a" style="right:92px;top:0;height:{h}px;width:150px;display:flex;flex-direction:column;justify-content:center;align-items:flex-end;text-align:right"><div class="d" style="font-size:{fs(Rr)}px;padding-top:4px;line-height:.95;text-shadow:0 3px 8px rgba(0,0,0,.5)">{br(Rr)}</div></div>'
            f'<div class="a" style="right:14px;top:{(h-66)/2}px">{logo(Rr, 66)}</div></div>')
def screws():
    s = lambda x, y: (f'<div class="a" style="left:{x}px;top:{y}px;width:14px;height:14px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#e6ebf2,#7d8796 60%,#3a414d);'
                      f'box-shadow:0 2px 3px rgba(0,0,0,.6);z-index:6"><div style="position:absolute;left:2px;right:2px;top:6px;height:2px;background:#3a414d;transform:rotate(35deg)"></div></div>')
    return s(PX + 10, PY + 10) + s(PX + PW - 24, PY + 10) + s(PX + 10, PY + PH - 24) + s(PX + PW - 24, PY + PH - 24)
def panel():
    out = (f'<div class="a" style="left:{PX}px;top:{PY}px;width:{PW}px;height:{PH}px;border-radius:14px;'
           f'background:linear-gradient(135deg,#9fb4d6 0%,{FR} 18%,#0d1d4d 50%,{FR} 82%,#9fb4d6 100%);box-shadow:-30px 10px 60px rgba(0,0,0,.65),0 24px 50px rgba(0,0,0,.55)"></div>'
           f'<div class="a" style="left:{PX+12}px;top:{PY+12}px;width:{PW-24}px;height:{PH-24}px;border-radius:9px;background:radial-gradient(100% 35% at 50% 0%,#23262e,{PN} 70%);'
           f'box-shadow:inset 0 0 0 1px rgba(0,0,0,.8),inset 0 12px 30px rgba(0,0,0,.6)"></div>'
           f'<div class="a" style="left:{PX+12}px;top:{PY+12}px;width:{PW-24}px;height:{PH-24}px;border-radius:9px;background-image:repeating-linear-gradient(0deg,rgba(255,255,255,.018) 0 1px,transparent 1px 4px)"></div>' + '')
    # en-tête
    out += (f'<div class="a" style="left:{PX}px;width:{PW}px;top:{PY+44}px;text-align:center;z-index:4"><span class="l" style="font-size:11px;color:#fff;padding:6px 14px 5px;border-radius:20px;border:1px solid rgba({rgb(AC)},.5);background:rgba({rgb(AC)},.12)">{D["comp"]} · <span style="color:{AC}">{D["journee"]}</span></span></div>'
            f'<div class="a" style="left:{PX}px;width:{PW}px;top:{PY+96}px;text-align:center;z-index:4"><div style="position:relative;display:inline-block;padding-left:18px">'
            f'<span style="position:absolute;left:-26px;top:-34px;font-family:Shrik;font-size:62px;color:{AC};transform:rotate(-10deg);text-shadow:0 4px 0 #0d1d4d,0 8px 16px rgba(0,0,0,.6);z-index:2">Le</span>'
            f'<span class="d" style="display:inline-block;font-size:100px;letter-spacing:.005em;transform:skewX(-7deg);background:linear-gradient(180deg,#ffffff 0%,#ffffff 48%,#cfe4ff 52%,#ffffff 100%);-webkit-background-clip:text;color:transparent;'
            f'filter:drop-shadow(3px 3px 0 {FR}) drop-shadow(3px 3px 0 #0d1d4d) drop-shadow(0 12px 18px rgba(0,0,0,.6));padding-top:.12em">Programme</span></div></div>'
            f'<div class="a" style="left:{PX+28}px;right:{1080-PX-PW+28}px;top:{PY+232}px;height:2px;background:linear-gradient(90deg,transparent,rgba({rgb(AC)},.7),transparent);z-index:4"></div>')
    y = PY + 248; rh = D.get('row_h', 96); k = 0
    for day in D['jours']:
        out += (f'<div class="a" style="left:{PX+28}px;top:{y}px;z-index:4;display:flex;align-items:center;gap:12px">'
                f'<span class="d" style="font-size:15px;color:#0b0d12;background:{AC};padding:5px 9px 3px;border-radius:3px">{day["jour"].split()[0]}</span>'
                f'<span class="d" style="font-size:28px;color:#fff">{" ".join(day["jour"].split()[1:])}</span></div>'); y += 44
        for m in day['matchs']:
            out += f'<div class="a" style="left:{PX+28}px;top:{y}px;z-index:4">{row(m, rh, k)}</div>'; y += rh; k += 1
        y += 10
    out += (f'<div class="a" style="left:{PX+28}px;right:{1080-PX-PW+28}px;top:{PY+PH-86}px;height:1px;background:rgba(255,255,255,.12);z-index:4"></div>'
            f'<div class="a" style="left:{PX+28}px;right:{1080-PX-PW+28}px;top:{PY+PH-66}px;display:flex;justify-content:center;align-items:center;z-index:4">'
            f'<span class="l" style="font-size:10px;color:rgba(255,255,255,.7)">Tous les matchs en direct sur <span style="color:{AC}">ambiance-rugby.fr</span></span>'
            f'</div>')
    return out
def photo():
    p = D['photo']
    return (f'<img class="a" src="file://{p}" style="left:0;top:0;width:{PX+120}px;height:1350px;object-fit:cover;object-position:{D.get("photo_pos", "50% 50%")};filter:contrast(1.08) saturate(1.05)">'
            f'<div class="a" style="left:0;top:0;width:{PX+120}px;height:1350px;background:linear-gradient(90deg,rgba(7,9,15,0) 45%,rgba(7,9,15,.85)),linear-gradient(180deg,rgba(7,9,15,.4),transparent 18%,transparent 70%,rgba(7,9,15,.7))"></div>'
            f'<div class="a" style="left:{PX+120}px;top:0;right:0;height:1350px;background:#07090f"></div>'
            # grand PRO D2 vertical en contour
            f'<div class="a d" style="left:-8px;bottom:40px;transform-origin:0 100%;transform:rotate(-90deg) translateY(100%);font-size:210px;white-space:nowrap;color:transparent;-webkit-text-stroke:2px rgba(255,255,255,.55);letter-spacing:.02em;z-index:3">{D["comp"]}</div>'
            + (f'<div class="a" style="left:120px;bottom:54px;z-index:6;filter:drop-shadow(0 6px 10px rgba(0,0,0,.6))"><div class="d" style="display:inline-block;font-size:24px;color:#0b0d12;background:#fff;padding:6px 12px 3px;clip-path:polygon(6px 0,100% 0,calc(100% - 6px) 100%,0 100%)">{D["legende"][0]}</div>'
               f'<div class="l" style="font-size:10px;color:#fff;margin:8px 0 0 4px;text-shadow:0 2px 6px #000">{D["legende"][1]}</div></div>' if D.get('legende') else '') +
            f'<img class="a" src="file://{R}/public/logo-blanc.png" style="left:40px;top:34px;height:96px;filter:drop-shadow(0 6px 12px rgba(0,0,0,.6));z-index:7">'
            )
PAGE = f'<div class="p">{photo()}{panel()}</div>'
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        br = await pw.chromium.launch(args=['--allow-file-access-from-files'])
        f = f'{HERE}/prog2.html'; open(f, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{PAGE}</body></html>')
        pg = await br.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=2)
        await pg.goto(f'file://{f}'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(600)
        await pg.screenshot(path=OUT); await br.close()
asyncio.run(main())
def finish(path):
    import numpy as np
    from PIL import Image
    a = np.array(Image.open(path).convert('RGB')).astype(np.float32); rng = np.random.default_rng(5)
    a += rng.normal(0, 4, a.shape[:2])[..., None]
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(path)
finish(OUT); print('ok', OUT)
