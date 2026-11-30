"""Thème « Sous les projecteurs » : sol noir brillant, lignes en tubes de lumière, un faisceau + halo + reflet par joueur.
Usage : python3 xvn.py config.json sortie.png — couleurs : bloc "theme" (accent, ink, light, text)."""
import sys, os, json, asyncio, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)
R = '/home/claude/theo31470/ambiancerugby'; FN = f'{SP}/fonts-new'
C = json.load(open(sys.argv[1])); OUT = sys.argv[2]
TH = C['theme']; AC, INK, LI, TX = TH['accent'], TH['ink'], TH['light'], TH['text']
def rgb(h): return ','.join(str(int(h[i:i+2], 16)) for i in (1, 3, 5))
ACR, LR = rgb(AC), rgb(LI); HD = C.get('heads', f'{SP}/ncxv/head')
P, TDEG, YB, PW, PH = 1500, 38, 1380, 1400, 3200
ct, st = math.cos(math.radians(TDEG)), math.sin(math.radians(TDEG))
M, MW = 36, 19; TRY = 2600; HALF = TRY - 50 * M
def v_of_y(y): d = YB - y; return d * P / (ct * P - d * st)
def s_of_y(y): return P / (P + st * v_of_y(y))
def proj(u, v): s = P / (P + st * v); return 540 + u * s, YB - ct * v * s, s
CSS = f'''@font-face{{font-family:BS;src:url(file://{SP}/fonts-bs/package/files/big-shoulders-display-latin-900-normal.woff2);font-weight:900}}
@font-face{{font-family:AWn;src:url(file://{FN}/fontsource-variable-archivo-5.3.0/package/files/archivo-latin-wdth-normal.woff2);font-weight:100 900;font-stretch:62% 125%}}
@font-face{{font-family:Shrik;src:url(file://{R}/src/app/fonts/shrikhand.woff2)}}
@font-face{{font-family:Bric;src:url(file://{R}/src/app/fonts/bricolage.woff2);font-weight:200 800}}
*{{margin:0;box-sizing:border-box}} body{{background:#000}}
.p{{position:relative;width:1080px;height:1350px;overflow:hidden;background:#030407;color:{TX};font-family:Bric}}
.a{{position:absolute}} .d{{font-family:BS;font-weight:900;text-transform:uppercase;line-height:.84}}
.w{{font-family:AWn;font-weight:800;font-stretch:125%;text-transform:uppercase;letter-spacing:.06em}}
.l{{font-family:Bric;font-weight:700;letter-spacing:.24em;text-transform:uppercase}}
.fl{{font-family:"Noto Color Emoji"}}'''
GLOW = lambda o=1: f'0 0 2px rgba(255,255,255,{.8*o}),0 0 8px rgba({LR},{.35*o})'
# ---------- fond ----------
def layer(pts, fill, op=1, sh='0 18px 28px rgba(0,0,0,.55)'):
    return (f'<div class="a" style="inset:0;filter:drop-shadow({sh});opacity:{op}"><div class="a" style="inset:0;clip-path:polygon({",".join(f"{x}px {y}px" for x,y in pts)});background:{fill}"></div></div>')
def bigface():
    out = f'{SP}/render/xv-bigface.png'
    if not os.path.exists(out):
        from PIL import Image, ImageOps
        im = Image.open(C['bigface']).convert('RGBA'); g = ImageOps.grayscale(im.convert('RGB'))
        g = ImageOps.colorize(g, black=(8, 9, 12), mid=(110, 112, 104), white=(246, 242, 226)).convert('RGBA'); g.putalpha(im.split()[-1]); g.save(out)
    return out
def backdrop():
    return (f'<div class="a" style="inset:0;background:radial-gradient(55% 38% at 78% 10%,rgba({LR},.16) 0,rgba({LR},.05) 45%,transparent 100%),'
            f'radial-gradient(70% 50% at 0% 45%,#1d2638 0,#10151f 55%,transparent 100%),radial-gradient(60% 40% at 100% 100%,rgba({ACR},.10),transparent 100%),linear-gradient(#0d0f13,#07080b 55%,#040506)"></div>'
            + layer([(640,-40),(1120,300),(780,560),(340,250)], 'linear-gradient(135deg,rgba(255,255,255,.22),rgba(255,255,255,.04))', .9) + f'<div class="a" style="inset:0;clip-path:polygon(1120px 300px,780px 560px,772px 552px,1112px 292px);background:{AC};opacity:.9"></div>'
            + layer([(0,40),(300,0),(380,160),(80,260)], 'linear-gradient(160deg,rgba(255,255,255,.30),rgba(255,255,255,.06))', .8, '0 14px 22px rgba(0,0,0,.35)')
            + layer([(880,1010),(1080,950),(1080,1090),(930,1120)], 'linear-gradient(160deg,rgba(255,255,255,.14),rgba(255,255,255,.03))', .8)
            + layer([(-20,880),(150,840),(110,980),(-20,1010)], 'linear-gradient(160deg,rgba(255,255,255,.16),rgba(255,255,255,.03))', .8)
            + f'<img class="a" src="file://{bigface()}" style="left:520px;top:-20px;width:720px;height:900px;opacity:.6;filter:contrast(1.12);-webkit-mask-image:radial-gradient(ellipse 34% 40% at 52% 26%,#000 45%,transparent 100%)">'
            + f'<div class="a" style="left:-200px;top:520px;width:1600px;height:46px;transform:rotate(-14deg);background:linear-gradient(90deg,transparent,rgba(255,255,255,.10) 25%,rgba(255,255,255,.16) 55%,transparent);filter:blur(2px);mix-blend-mode:screen"></div>'
            + f'<div class="a" style="left:0;top:0;width:10px;height:1350px;background:{AC};z-index:12"></div>')
# ---------- sol ----------
def floor():
    W = 70 * MW
    def hl(v, dash=False, w=4, o=1):
        bg = (f'repeating-linear-gradient(90deg,#fff 0 30px,transparent 30px 52px)' if dash else '#fff')
        return f'<div class="a" style="left:0;right:0;top:{PH - v}px;height:{w}px;background:{bg};box-shadow:{GLOW(o)};opacity:{o}"></div>'
    lines = (hl(TRY + 10 * M, w=3, o=.7) + hl(TRY, w=5) + hl(TRY - 5 * M, True, 3, .6) + hl(TRY - 22 * M) + hl(HALF + 10 * M, True, 4, .8) + hl(HALF, w=5) + hl(HALF - 10 * M, True, 4, .8))
    side = ''.join(f'<div class="a" style="left:{(PW - W) / 2 + x}px;top:{PH - TRY - 10 * M}px;bottom:0;width:{w}px;background:{"#fff" if w > 3 else "repeating-linear-gradient(180deg,rgba(255,255,255,.6) 0 26px,transparent 26px 120px)"};box-shadow:{GLOW(.8 if w > 3 else .35)}"></div>'
                   for x, w in ((0, 5), (W - 5, 5), (5 * MW, 2), (15 * MW, 2), (W - 15 * MW, 2), (W - 5 * MW, 2)))
    surf = (f'background:radial-gradient(40% 30% at 50% 62%,rgba({LR},.10),transparent 70%),'
            f'repeating-linear-gradient(0deg,rgba(255,255,255,.018) 0 {5*M}px,transparent {5*M}px {10*M}px),linear-gradient(180deg,#05070c,#0a0d14 40%,#06080d)')
    return (f'<div class="a" style="left:{540 - PW / 2}px;top:{YB - PH}px;width:{PW}px;height:{PH}px;transform-origin:50% 100%;transform:perspective({P}px) rotateX({TDEG}deg)">'
            f'<div class="a" style="left:-2400px;right:-2400px;top:{PH - TRY - 10 * M - 40}px;bottom:-300px;{surf};-webkit-mask-image:linear-gradient(180deg,transparent,#000 260px)"></div>'
            f'{side}{lines}</div>'
            # reflet brillant du sol
            f'<div class="a" style="left:0;right:0;top:470px;bottom:0;background:linear-gradient(180deg,rgba({LR},.06),transparent 30%),radial-gradient(80% 20% at 50% 0%,rgba({LR},.12),transparent 70%)"></div>')
def posts():
    x, y, s = proj(0, TRY); w = 2.8 * MW * s * 1.5; h = 225 * s; cb = 80 * s
    stl = f'background:#fff;box-shadow:{GLOW(.9)}'
    ref = f'opacity:.18;filter:blur(2px)'
    return (f'<div class="a" style="left:{x - w - 3}px;top:{y - h}px;width:5px;height:{h}px;{stl}"></div><div class="a" style="left:{x + w - 2}px;top:{y - h}px;width:5px;height:{h}px;{stl}"></div>'
            f'<div class="a" style="left:{x - w - 3}px;top:{y - cb}px;width:{2 * w + 6}px;height:4px;{stl}"></div>'
            f'<div class="a" style="left:{x - w - 3}px;top:{y}px;width:5px;height:{h*.5}px;{stl};{ref}"></div><div class="a" style="left:{x + w - 2}px;top:{y}px;width:5px;height:{h*.5}px;{stl};{ref}"></div>')
# ---------- joueurs ----------
SIL = ('<svg viewBox="0 0 100 100" style="width:100%;height:100%;display:block"><circle cx="50" cy="36" r="20" fill="#020203"/><path d="M8 100c3-28 20-40 42-40s39 12 42 40z" fill="#020203"/></svg>')
random.seed(7)
BEAMS = []
def player(n, x, y, hero=False):
    p = C['joueurs'][str(n)]; k = .67 + .21 * (s_of_y(y) - .52) / .4
    D = 150 * k * p.get('s2', 1); cx, cy = x, y - D * .12
    img = f'{HD}/{p["img"]}.png'; has = os.path.exists(img)
    face = (f'<img src="file://{img}" style="width:100%;display:block">' if has else SIL)
    rw1, rw2 = max(2.2, 3 * k), max(2.2, 3 * k)
    contact = (f'<div class="a" style="left:{cx-D*.6}px;top:{cy+D*.38}px;width:{D*1.2}px;height:{D*.32}px;border-radius:50%;'
               f'background:radial-gradient(closest-side,rgba(0,0,0,.8),rgba(0,0,0,.35) 55%,transparent);filter:blur(4px)"></div>')
    disc = (f'<div class="a" style="left:{cx-D/2}px;top:{cy-D/2}px;width:{D}px;height:{D}px;border-radius:50%;'
            f'background:radial-gradient(circle at 50% 28%,#5a5f68,#262a31 55%,#121418 85%);'
            f'box-shadow:0 0 0 {rw1}px rgba(255,255,255,.95),0 0 0 {rw1+rw2}px {AC},0 0 22px rgba({ACR},.28),0 16px 26px rgba(0,0,0,.7),0 30px 40px -10px rgba(0,0,0,.5),'
            f'inset 0 -{D*.08:.0f}px {D*.14:.0f}px rgba(0,0,0,.5),inset 0 4px 8px rgba(255,255,255,.18)"></div>')
    br = p.get('br', 1.03); grade = f'contrast(1.06) brightness({br})' if has else ''
    iw = D * 1.12
    bust = (f'<div class="a" style="left:{cx-D/2}px;top:{cy-D/2}px;width:{D}px;height:{D}px;clip-path:inset(-90% 0 0 0 round 0 0 50% 50%)">'
            f'<div class="a" style="left:{(D-iw)/2}px;top:{D-iw+D*.03}px;width:{iw}px;height:{iw}px;filter:{grade} drop-shadow(0 6px 8px rgba(0,0,0,.55)) drop-shadow(0 0 1px rgba(0,0,0,.6))">{face}</div></div>')
    depth = (f'<div class="a" style="left:{cx-D/2}px;top:{cy-D/2}px;width:{D}px;height:{D}px;border-radius:50%;clip-path:inset(40% 0 0 0);'
             f'box-shadow:inset 0 -{D*.10:.0f}px {D*.12:.0f}px -{D*.04:.0f}px rgba(0,0,0,.55)"></div>')
    bd = D * .34
    num = (f'<div class="a d" style="left:{cx-D/2-bd*.18}px;top:{cy-D/2-bd*.02}px;width:{bd}px;height:{bd}px;border-radius:50%;background:{AC};color:{INK};border:2px solid #fff;'
           f'display:flex;align-items:center;justify-content:center;font-size:{bd*.6:.0f}px;line-height:1;padding-top:{bd*.06:.0f}px;box-shadow:0 4px 10px rgba(0,0,0,.6);z-index:6">{n}</div>')
    fs = round(16 + 9 * k); clip = 'clip-path:polygon(7px 0,100% 0,calc(100% - 7px) 100%,0 100%)'
    inner = (f'<span class="fl" style="font-size:{fs*.62:.0f}px;margin-right:7px;position:relative;top:-2px">{p["flag"]}</span>{p["nom"]}'
             f'<span style="display:inline-block;margin-left:8px;background:{INK};color:{AC};padding:3px 6px 1px;font-size:{fs*.86:.0f}px;position:relative;top:-1px">{p["note"]}</span>')
    label = (f'<div class="a" style="left:{cx}px;top:{cy + D/2 + 9}px;transform:translateX(-50%);z-index:5;filter:drop-shadow(0 8px 10px rgba(0,0,0,.6))">'
             f'<div class="a d" style="left:4px;top:4px;white-space:nowrap;font-size:{fs}px;padding:5px 11px 3px;background:{AC};{clip}"><span style="visibility:hidden">{inner}</span></div>'
             f'<div class="d" style="position:relative;white-space:nowrap;font-size:{fs}px;padding:5px 11px 3px;background:linear-gradient(#fff,#e8e6dc);color:{INK};{clip}">{inner}</div></div>')
    return contact + disc + bust + depth + num + label
F = C["formation"]
order = sorted(F.items(), key=lambda kv: kv[1][1])
players = ''.join(player(int(n), x, y, hero=(int(n) == C['mvp'])) for n, (x, y) in order)
def beams_svg():
    polys = ''.join(f'<polygon points="{xt-9},-10 {xt+9},-10 {x+rw*.8},{y} {x-rw*.8},{y}" fill="url(#bm)" opacity="{min(1,.8*I)}" filter="url(#bb{1 if k>.75 else 0})"/>' for xt, x, y, rw, I, k in BEAMS)
    return (f'<svg class="a" style="inset:0;width:1080px;height:1350px;mix-blend-mode:screen" viewBox="0 0 1080 1350"><defs>'
            f'<linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="rgb({LR})" stop-opacity="0"/><stop offset=".5" stop-color="rgb({LR})" stop-opacity=".07"/><stop offset="1" stop-color="rgb({LR})" stop-opacity=".30"/></linearGradient>'
            '<filter id="bb0" x="-50%" y="-10%" width="200%" height="120%"><feGaussianBlur stdDeviation="5"/></filter><filter id="bb1" x="-50%" y="-10%" width="200%" height="120%"><feGaussianBlur stdDeviation="8"/></filter></defs>'
            + polys + '</svg>')
def watermark():
    return (f'<div class="a d" style="left:0;right:0;top:820px;text-align:center;font-size:150px;line-height:.86;color:rgba(255,255,255,.045);letter-spacing:.02em">Nations<br>Championship</div>')
def lights():
    cones = ''
    for side in (-1, 1):
        x0 = 540 + side * 600
        cones += (f'<polygon points="{x0-side*10},{150} {x0+side*30},{180} {540-side*40},{1150} {540-side*420},{1050}" fill="url(#cone)" filter="url(#cb)"/>')
    svg = (f'<svg class="a" style="inset:0;width:1080px;height:1350px;mix-blend-mode:screen;opacity:.55" viewBox="0 0 1080 1350"><defs>'
           f'<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="rgb({LR})" stop-opacity=".32"/><stop offset=".55" stop-color="rgb({LR})" stop-opacity=".07"/><stop offset="1" stop-color="rgb({LR})" stop-opacity="0"/></linearGradient>'
           f'<filter id="cb" x="-30%" y="-10%" width="160%" height="120%"><feGaussianBlur stdDeviation="22"/></filter></defs>{cones}</svg>')
    # brume au niveau de l'en-but
    haze = (f'<div class="a" style="left:-100px;right:-100px;top:360px;height:260px;background:radial-gradient(60% 50% at 50% 55%,rgba({LR},.10),transparent 75%);filter:blur(10px)"></div>')
    # mur de projecteurs (rampes) dans les angles
    def rig(x, y, flip):
        dots = ''.join(f'<div class="a" style="left:{c*13}px;top:{r*11}px;width:9px;height:7px;border-radius:2px;background:#fffbe8;box-shadow:0 0 6px #fff,0 0 14px rgba({LR},.9)"></div>' for r in range(3) for c in range(5))
        return (f'<div class="a" style="left:{x}px;top:{y}px;width:64px;height:32px;transform:rotate({flip*-8}deg);filter:blur(.6px);z-index:10">{dots}</div>'
                f'<div class="a" style="left:{x-140}px;top:{y+15}px;width:344px;height:2px;background:linear-gradient(90deg,transparent,rgba({LR},.55),transparent);filter:blur(1px);z-index:10"></div>'
                f'<div class="a" style="left:{x-70}px;top:{y-60}px;width:200px;height:150px;border-radius:50%;background:radial-gradient(closest-side,rgba({LR},.35),transparent);mix-blend-mode:screen;z-index:10"></div>')
    low = '<div class="a" style="left:0;right:0;bottom:0;height:140px;background:linear-gradient(180deg,transparent,rgba(0,0,0,.7))"></div>'
    return svg + haze + low, ''
LIGHTS, RIGS = lights()
# ---------- titrage ----------
title = (f'<div class="a l" style="left:52px;top:46px;font-size:13px;color:#fff;opacity:.92;z-index:9">{C["tag"]} · <span style="background:{AC};color:{INK};padding:3px 8px">{C.get("chip","Les mieux notés")}</span></div>'
         f'<div class="a" style="left:46px;top:68px;z-index:9"><span style="position:absolute;left:8px;top:-2px;font-family:Shrik;font-size:56px;color:{AC};transform:rotate(-7deg);text-shadow:0 6px 14px rgba(0,0,0,.6);white-space:nowrap;z-index:2">Le XV du</span>'
         f'<div class="d" style="font-size:150px;padding-top:50px;color:#fff;white-space:nowrap;text-shadow:3px 3px 0 #e8e6dc,6px 6px 0 {AC},9px 9px 0 #8a8d22,12px 14px 18px rgba(0,0,0,.6)">Tournoi</div></div>'
         f'<div class="a l" style="left:52px;top:256px;width:380px;font-size:11px;line-height:1.7;color:{TX};opacity:.7;z-index:9">{C["sous"]}</div>')
def corner(x, y, sx, sy):
    return (f'<div class="a" style="left:{x}px;top:{y}px;width:26px;height:26px;border-{"left" if sx>0 else "right"}:2px solid {AC};border-{"top" if sy>0 else "bottom"}:2px solid {AC};'
            f'transform:translate({0 if sx>0 else -26}px,{0 if sy>0 else -26}px);z-index:11"></div>')
foot = (f'<div class="a" style="left:52px;right:52px;top:1288px;height:46px;display:grid;grid-template-columns:1fr 80px 1fr;align-items:center;z-index:11">'
        f'<span class="d" style="font-size:26px">Nations Championship <span style="color:{AC}">2026</span></span><img src="file://{R}/public/logo-blanc.png" style="height:44px;width:80px;object-fit:contain">'
        f'<span class="d" style="font-size:26px;text-align:right">@ambiance<span style="color:{AC}">rugby</span></span></div>')
POST = ('<div class="a" style="inset:0;background:radial-gradient(110% 80% at 50% 55%,transparent 55%,rgba(0,0,0,.75));z-index:8;pointer-events:none"></div>'
        '<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(255,200,120,.05),rgba(40,70,140,.06));mix-blend-mode:soft-light;z-index:8"></div>'
        '<svg class="a" style="inset:0;width:100%;height:100%;mix-blend-mode:overlay;opacity:.22;pointer-events:none;z-index:90"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>'
        '<feColorMatrix type="saturate" values="0"/></filter><rect width="100%" height="100%" filter="url(#g)"/></svg>')
PAGE = f'<div class="p">{backdrop()}{floor()}{LIGHTS}{watermark()}{posts()}{players}{title}{RIGS}{foot}{POST}</div>'
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        br = await pw.chromium.launch(args=['--allow-file-access-from-files'])
        f = f'{HERE}/xvn.html'; open(f, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{PAGE}</body></html>')
        pg = await br.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=2)
        await pg.goto(f'file://{f}'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(900)
        await pg.screenshot(path=OUT); await br.close()
asyncio.run(main())
def finish(path):
    import numpy as np
    from PIL import Image, ImageFilter, ImageDraw
    im = Image.open(path).convert('RGB'); a = np.array(im).astype(np.float32); h, w, _ = a.shape; rng = np.random.default_rng(7)
    a = (a - 128) * 1.04 + 128; a += rng.normal(0, 4.5, a.shape[:2])[..., None]
    d = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(d); r = random.Random(3)
    for _ in range(70):
        x0, y0 = r.randint(0, w), r.randint(0, h); L_ = r.randint(40, 240); ang = r.uniform(-.9, -.5)
        dr.line([(x0, y0), (x0 + L_ * math.cos(ang), y0 + L_ * math.sin(ang))], fill=r.randint(50, 130), width=r.choice([1, 1, 2]))
    for _ in range(380):
        x0, y0 = r.randint(0, w), r.randint(0, h); rr = r.choice([1, 1, 2, 3]); dr.ellipse([x0 - rr, y0 - rr, x0 + rr, y0 + rr], fill=r.randint(40, 150))
    d = np.array(d.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)[..., None]
    Image.fromarray((a + d * .35).clip(0, 255).astype(np.uint8)).save(path)
finish(OUT); print('ok', OUT)
