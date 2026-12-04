"""Thème « Tableau des départs » : photo + panneau façon afficheur à palettes (split-flap).
Usage : python3 prog2.py journee.json sortie.png — couleurs : bloc "theme" (cadre, accent, panneau)."""
import sys, os, json, asyncio, random
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)
R = '/home/claude/theo31470/ambiancerugby'
D = json.load(open(sys.argv[1])); OUT = sys.argv[2]; LG = D.get('logos_dir', f'{HERE}/logos')
T = D['theme']; FR, AC, PN = T['cadre'], T['accent'], T['panneau']
FOND = T.get('fond', '#07090f'); CG = T.get('cadre_grad', f'linear-gradient(135deg,#9fb4d6 0%,{FR} 18%,#0d1d4d 50%,{FR} 82%,#9fb4d6 100%)')
TG = T.get('titre_grad', 'linear-gradient(180deg,#ffffff 0%,#ffffff 48%,#cfe4ff 52%,#ffffff 100%)'); RL = T.get('relief', [FR, '#0d1d4d'])
FLIP = D.get('flip', False)
GH = ('opacity:.16;filter:brightness(0) invert(1) drop-shadow(2px 3px 0 rgba(0,0,0,.9))' if T.get('ghost') == 'overlay' else 'opacity:.2;filter:grayscale(.15) brightness(1.4)')
def rgb(h): return ','.join(str(int(h[i:i+2], 16)) for i in (1, 3, 5))
CSS = f'''@font-face{{font-family:BS;src:url(file://{SP}/fonts-bs/package/files/big-shoulders-display-latin-900-normal.woff2);font-weight:900}}
@font-face{{font-family:Shrik;src:url(file://{R}/src/app/fonts/shrikhand.woff2)}}
@font-face{{font-family:Bric;src:url(file://{R}/src/app/fonts/bricolage.woff2);font-weight:200 800}}
*{{margin:0;box-sizing:border-box}} body{{background:#000}}
.p{{position:relative;width:1080px;height:1350px;overflow:hidden;background:{FOND};color:#fff;font-family:Bric}}
.a{{position:absolute}} .d{{font-family:BS;font-weight:900;text-transform:uppercase;line-height:.84}}
.i{{font-family:Bric;font-weight:800;font-style:italic;text-transform:uppercase}}
.l{{font-family:Bric;font-weight:700;letter-spacing:.3em;text-transform:uppercase}}
.flap{{position:relative;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;
 background:linear-gradient(180deg,#2b2e35 0%,#1b1d22 49%,#0d0e11 51%,#1a1c21 100%);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.12),inset 0 -1px 0 rgba(0,0,0,.6),0 3px 6px rgba(0,0,0,.6)}}
.flap::after{{content:"";position:absolute;left:0;right:0;top:50%;height:2px;margin-top:-1px;background:#050608;box-shadow:0 1px 0 rgba(255,255,255,.06)}}
.flap::before{{content:"";position:absolute;top:50%;width:3px;height:8px;margin-top:-4px;left:-1px;background:#4a4e57;border-radius:1px}}'''
C = D['clubs']
PX, PY, PW, PH = (34 if FLIP else 400), 34, 646, 1282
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
    """logo géant en filigrane + halo couleur club derrière le logo"""
    f = f'{LG}/{C[k].get("logo", k)}.png'; c = rgb(C[k]['c1']); pos = 'left' if side == 'L' else 'right'
    if T.get('ghost') == 'top14':      # rendu de l'ancien programme Top 14 : logo couleur centré derrière l'écusson
        G = h * 1.9; off = 47 - G / 2 - G * .12
        g = (f'<img class="a" src="file://{f}" style="{pos}:{off:.0f}px;top:{h/2-6-G/2:.0f}px;width:{G:.0f}px;height:{G:.0f}px;object-fit:contain;transform:rotate({-12 if side == "L" else 12}deg);opacity:.2;filter:saturate(1.2)">' if os.path.exists(f) else '')
        return (g + f'<div class="a" style="inset:0;background:radial-gradient(60% 120% at {"0%" if side == "L" else "100%"} 50%,rgba({c},1),transparent 70%);opacity:.45;mix-blend-mode:screen"></div>')
    g = (f'<img class="a" src="file://{f}" style="{pos}:-34px;top:50%;height:{h*1.9:.0f}px;transform:translateY(-50%) rotate({-12 if side == "L" else 12}deg);{GH}">' if os.path.exists(f) else '')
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
def ROWBG(L, Rr):
    if T.get('ghost') == 'top14':
        return 'linear-gradient(180deg,#1b1813,#0c0b09)'
    return f'linear-gradient(90deg,rgba({rgb(C[L]["c1"])},.62),rgba({rgb(C[L]["c1"])},.18) 34%,rgba(255,255,255,.03) 50%,rgba({rgb(C[Rr]["c1"])},.18) 66%,rgba({rgb(C[Rr]["c1"])},.62))'
def row(m, h, idx):
    sc = m.get('score'); dimL = sc and sc[0] < sc[1]; dimR = sc and sc[1] < sc[0]
    L, Rr = m['dom'], m['ext']; nm = lambda k: C[k]['nom']
    fs = lambda k: 26 if len(nm(k)) <= 9 else 22
    br = lambda k: nm(k).replace('-', '-<br>').replace(' ', '<br>') if len(nm(k)) > 9 else nm(k)
    W = PW - 56
    return (f'<div style="position:relative;height:{h}px;width:{W}px">'
            f'<div class="a" style="left:0;right:0;top:6px;bottom:6px;border-radius:6px;background:{ROWBG(L, Rr)};'
            f'box-shadow:inset 0 1px 0 rgba(255,255,255,.08),inset 0 0 0 1px rgba(255,255,255,.05)"></div>'
            f'<div class="a" style="left:0;right:0;top:6px;bottom:6px;border-radius:6px;overflow:hidden">{ghost(L, "L", h)}{ghost(Rr, "R", h)}'
            f'<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(255,255,255,.07),transparent 45%,rgba(0,0,0,.25))"></div></div>'
            f'<div class="a" style="left:0;top:6px;bottom:6px;width:5px;border-radius:6px 0 0 6px;background:{C[L]["c1"]}"></div>'
            f'<div class="a" style="right:0;top:6px;bottom:6px;width:5px;border-radius:0 6px 6px 0;background:{C[Rr]["c1"]}"></div>'
            f'<div class="a" style="left:14px;top:{(h-66)/2}px">{logo(L, 66)}</div>'
            f'<div class="a" style="left:92px;top:0;height:{h}px;width:150px;display:flex;flex-direction:column;justify-content:center"><div class="d" style="font-size:{fs(L)}px;padding-top:4px;line-height:.95;text-shadow:0 3px 8px rgba(0,0,0,.5);opacity:{.55 if dimL else 1}">{br(L)}</div></div>'
            f'<div class="a" style="left:{W/2-80}px;top:0;width:160px;height:{h}px;display:flex;flex-direction:column;align-items:center;justify-content:center">'
            f'<div class="a" style="left:0;top:{h*.28:.0f}px;bottom:{h*.28:.0f}px;width:1px;background:rgba(255,255,255,.14)"></div><div class="a" style="right:0;top:{h*.28:.0f}px;bottom:{h*.28:.0f}px;width:1px;background:rgba(255,255,255,.14)"></div>'
            + (f'<div class="d" style="font-size:52px;letter-spacing:.01em;white-space:nowrap;text-shadow:0 4px 0 rgba(0,0,0,.35),0 10px 20px rgba(0,0,0,.5)"><span style="opacity:{1 if sc[0]>=sc[1] else .45}">{sc[0]}</span><span style="font-size:30px;color:{AC};margin:0 6px;position:relative;top:-10px">–</span><span style="opacity:{1 if sc[1]>=sc[0] else .45}">{sc[1]}</span></div>' if sc else f'<div class="d" style="font-size:54px;letter-spacing:.01em;text-shadow:0 4px 0 rgba(0,0,0,.35),0 10px 20px rgba(0,0,0,.5)">{m["heure"][:2]}<span style="font-size:30px;color:{AC};margin:0 2px;position:relative;top:-14px">H</span>{m["heure"][3:]}</div>') +
            f'<div class="l" style="font-size:8px;letter-spacing:.2em;color:#fff;margin-top:8px;padding:4px 8px 3px;border:1px solid rgba({rgb(AC)},.55);border-radius:20px;background:rgba({rgb(AC)},.10)">{m.get("tv", "")}</div></div>'
            f'<div class="a" style="right:92px;top:0;height:{h}px;width:150px;display:flex;flex-direction:column;justify-content:center;align-items:flex-end;text-align:right"><div class="d" style="font-size:{fs(Rr)}px;padding-top:4px;line-height:.95;text-shadow:0 3px 8px rgba(0,0,0,.5);opacity:{.55 if dimR else 1}">{br(Rr)}</div></div>'
            f'<div class="a" style="right:14px;top:{(h-66)/2}px">{logo(Rr, 66)}</div></div>')
def screws():
    s = lambda x, y: (f'<div class="a" style="left:{x}px;top:{y}px;width:14px;height:14px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#e6ebf2,#7d8796 60%,#3a414d);'
                      f'box-shadow:0 2px 3px rgba(0,0,0,.6);z-index:6"><div style="position:absolute;left:2px;right:2px;top:6px;height:2px;background:#3a414d;transform:rotate(35deg)"></div></div>')
    return s(PX + 10, PY + 10) + s(PX + PW - 24, PY + 10) + s(PX + 10, PY + PH - 24) + s(PX + PW - 24, PY + PH - 24)
def panel():
    out = (f'<div class="a" style="left:{PX}px;top:{PY}px;width:{PW}px;height:{PH}px;border-radius:14px;'
           f'background:{CG};box-shadow:{30 if FLIP else -30}px 10px 60px rgba(0,0,0,.65),0 24px 50px rgba(0,0,0,.55)"></div>'
           f'<div class="a" style="left:{PX+12}px;top:{PY+12}px;width:{PW-24}px;height:{PH-24}px;border-radius:9px;background:radial-gradient(100% 35% at 50% 0%,#23262e,{PN} 70%);'
           f'box-shadow:inset 0 0 0 1px rgba(0,0,0,.8),inset 0 12px 30px rgba(0,0,0,.6)"></div>'
           f'<div class="a" style="left:{PX+12}px;top:{PY+12}px;width:{PW-24}px;height:{PH-24}px;border-radius:9px;background-image:repeating-linear-gradient(0deg,rgba(255,255,255,.018) 0 1px,transparent 1px 4px)"></div>' + '')
    # en-tête
    out += (f'<div class="a" style="left:{PX}px;width:{PW}px;top:{PY+44}px;text-align:center;z-index:4"><span class="l" style="font-size:11px;color:#fff;padding:6px 14px 5px;border-radius:20px;border:1px solid rgba({rgb(AC)},.5);background:rgba({rgb(AC)},.12)">{D["comp"]} · <span style="color:{AC}">{D["journee"]}</span></span></div>'
            f'<div class="a" style="left:{PX}px;width:{PW}px;top:{PY+96}px;text-align:center;z-index:4"><div style="position:relative;display:inline-block;padding-left:18px">'
            f'<span style="position:absolute;left:-26px;top:-34px;font-family:Shrik;font-size:62px;color:{AC};transform:rotate(-10deg);text-shadow:0 4px 0 {RL[1]},0 8px 16px rgba(0,0,0,.6);z-index:2">{D.get("script", "Le")}</span>'
            f'<span class="d" style="display:inline-block;font-size:100px;letter-spacing:.005em;transform:skewX(-7deg);background:{TG};-webkit-background-clip:text;color:transparent;'
            f'filter:drop-shadow(3px 3px 0 {RL[0]}) drop-shadow(3px 3px 0 {RL[1]}) drop-shadow(0 12px 18px rgba(0,0,0,.6));padding-top:.12em">{D.get("titre", "Programme")}</span></div></div>'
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
def star(x, y, z, o=1):
    """éclat de lumière façon reflet d'objectif : halo chaud, cœur blanc, rayons flous"""
    c = rgb(AC); H = z * 2.6; V = z * 1.7; g = z * 1.5
    return (f'<div class="a" style="left:{x-g}px;top:{y-g}px;width:{2*g}px;height:{2*g}px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,236,190,.75),rgba({c},.35) 40%,transparent);mix-blend-mode:screen;opacity:{o};z-index:9"></div>'
            f'<div class="a" style="left:{x-H}px;top:{y-2}px;width:{2*H}px;height:4px;background:linear-gradient(90deg,transparent,rgba(255,244,214,.95) 50%,transparent);filter:blur(1.2px);mix-blend-mode:screen;opacity:{o};z-index:9"></div>'
            f'<div class="a" style="left:{x-2}px;top:{y-V}px;width:4px;height:{2*V}px;background:linear-gradient(180deg,transparent,rgba(255,244,214,.9) 50%,transparent);filter:blur(1.2px);mix-blend-mode:screen;opacity:{o};z-index:9"></div>'
            f'<div class="a" style="left:{x-z*.9}px;top:{y-1}px;width:{z*1.8}px;height:2px;background:linear-gradient(90deg,transparent,rgba(255,244,214,.6),transparent);transform:rotate(45deg);filter:blur(1px);mix-blend-mode:screen;opacity:{o};z-index:9"></div>'
            f'<div class="a" style="left:{x-z*.9}px;top:{y-1}px;width:{z*1.8}px;height:2px;background:linear-gradient(90deg,transparent,rgba(255,244,214,.6),transparent);transform:rotate(-45deg);filter:blur(1px);mix-blend-mode:screen;opacity:{o};z-index:9"></div>'
            f'<div class="a" style="left:{x-z*.22}px;top:{y-z*.22}px;width:{z*.44}px;height:{z*.44}px;border-radius:50%;background:#fff;box-shadow:0 0 {z*.5:.0f}px {z*.2:.0f}px rgba(255,248,225,.95),0 0 {z*1.4:.0f}px rgba({c},.8);opacity:{o};z-index:9"></div>')
def sparkles():
    if not T.get('paillettes'): return ''
    rnd = random.Random(9); c = rgb(AC); out = ''
    side = (PX + PW + 10, 1075) if FLIP else (5, PX - 10)
    # quelques éclats sur le cadre doré
    for x, y, z in [(PX + PW - 3, PY + 110, 26), (PX + 4, PY + 620, 18), (PX + 170, PY + PH - 3, 20)] + T.get('eclats_titre', []):
        out += star(x, y, z, .95)
    # légère poussière sur le panneau
    for _ in range(10):
        x = rnd.randint(PX + 20, PX + PW - 20); y = rnd.randint(PY + 20, PY + PH - 20); z = rnd.choice([2, 2, 3])
        out += f'<div class="a" style="left:{x}px;top:{y}px;width:{z}px;height:{z}px;border-radius:50%;background:#fff3cf;opacity:{rnd.uniform(.25,.6):.2f};box-shadow:0 0 6px rgba({c},.8);z-index:8"></div>'
    return out
def photo():
    p = D['photo']; pw = 1080 - PW + 120 if FLIP else PX + 120; x0 = 1080 - pw if FLIP else 0; f0 = rgb(FOND)
    fade = f'linear-gradient({270 if FLIP else 90}deg,rgba({f0},0) 45%,rgba({f0},.85))'
    vert = (f'<div class="a d" style="right:-8px;bottom:40px;transform-origin:100% 100%;transform:rotate(90deg) translateY(100%);font-size:210px;white-space:nowrap;color:transparent;-webkit-text-stroke:2px rgba(255,255,255,.55);letter-spacing:.02em;z-index:3">{D["comp"]}</div>' if FLIP else
            f'<div class="a d" style="left:-8px;bottom:40px;transform-origin:0 100%;transform:rotate(-90deg) translateY(100%);font-size:210px;white-space:nowrap;color:transparent;-webkit-text-stroke:2px rgba(255,255,255,.55);letter-spacing:.02em;z-index:3">{D["comp"]}</div>')
    glow = (f'<div class="a" style="inset:0;background:radial-gradient(60% 30% at {70 if FLIP else 30}% 0%,rgba({rgb(AC)},.25),transparent 70%);z-index:2"></div>' if T.get('paillettes') else '')
    return (f'<div class="a" style="inset:0;background:{FOND}"></div>'
            f'<img class="a" src="file://{p}" style="left:{x0}px;top:0;width:{pw}px;height:1350px;object-fit:cover;object-position:{D.get("photo_pos", "50% 50%")};filter:contrast(1.08) saturate(1.05)">'
            f'<div class="a" style="left:{x0}px;top:0;width:{pw}px;height:1350px;background:{fade},linear-gradient(180deg,rgba({f0},.4),transparent 18%,transparent 70%,rgba({f0},.7))"></div>'
            + glow + vert +
            f'<img class="a" src="file://{R}/public/logo-blanc.png" style="{"right" if FLIP else "left"}:40px;top:34px;height:96px;filter:drop-shadow(0 6px 12px rgba(0,0,0,.6));z-index:7">')
PAGE = f'<div class="p">{photo()}{panel()}{sparkles()}</div>'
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
