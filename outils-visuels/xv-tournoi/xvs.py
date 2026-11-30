"""Slides stats du récap (même DA que le XV « compo » : noir, accent, tags inclinés, médaillons, grain).
Usage : python3 xvs.py slide.json sortie.png"""
import sys, os, json, asyncio, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)
R = '/home/claude/theo31470/ambiancerugby'; FN = f'{SP}/fonts-new'; HD = f'{SP}/ncxv/head'
D = json.load(open(sys.argv[1])); OUT = sys.argv[2]
TH = D['theme']; AC, INK, LI, TX = TH['accent'], TH['ink'], TH['light'], TH['text']
def rgb(h): return ','.join(str(int(h[i:i+2], 16)) for i in (1, 3, 5))
ACR, LR = rgb(AC), rgb(LI)
CSS = f'''@font-face{{font-family:BS;src:url(file://{SP}/fonts-bs/package/files/big-shoulders-display-latin-900-normal.woff2);font-weight:900}}
@font-face{{font-family:Shrik;src:url(file://{R}/src/app/fonts/shrikhand.woff2)}}
@font-face{{font-family:Bric;src:url(file://{R}/src/app/fonts/bricolage.woff2);font-weight:200 800}}
*{{margin:0;box-sizing:border-box}} body{{background:#000}}
.p{{position:relative;width:1080px;height:1350px;overflow:hidden;background:#07080b;color:{TX};font-family:Bric}}
.a{{position:absolute}} .d{{font-family:BS;font-weight:900;text-transform:uppercase;line-height:.84}}
.l{{font-family:Bric;font-weight:700;letter-spacing:.24em;text-transform:uppercase}}
.fl{{font-family:"Noto Color Emoji"}}'''
CLIP = 'clip-path:polygon(7px 0,100% 0,calc(100% - 7px) 100%,0 100%)'
def layer(pts, fill, op=1, sh='0 18px 28px rgba(0,0,0,.55)'):
    return (f'<div class="a" style="inset:0;filter:drop-shadow({sh});opacity:{op}"><div class="a" style="inset:0;clip-path:polygon({",".join(f"{x}px {y}px" for x,y in pts)});background:{fill}"></div></div>')
def backdrop():
    return (f'<div class="a" style="inset:0;background:radial-gradient(55% 38% at 78% 10%,rgba({LR},.14) 0,rgba({LR},.04) 45%,transparent 100%),'
            f'radial-gradient(70% 50% at 0% 45%,#1d2638 0,#10151f 55%,transparent 100%),radial-gradient(60% 40% at 100% 100%,rgba({ACR},.08),transparent 100%),linear-gradient(#0d0f13,#07080b 55%,#040506)"></div>'
            + layer([(640,-40),(1120,300),(780,560),(340,250)], 'linear-gradient(135deg,rgba(255,255,255,.20),rgba(255,255,255,.03))', .9)
            + layer([(0,40),(300,0),(380,160),(80,260)], 'linear-gradient(160deg,rgba(255,255,255,.28),rgba(255,255,255,.06))', .8, '0 14px 22px rgba(0,0,0,.35)')
            + layer([(880,1010),(1080,950),(1080,1090),(930,1120)], 'linear-gradient(160deg,rgba(255,255,255,.12),rgba(255,255,255,.03))', .8)
            + f'<div class="a" style="left:-200px;top:600px;width:1600px;height:46px;transform:rotate(-14deg);background:linear-gradient(90deg,transparent,rgba(255,255,255,.08) 25%,rgba(255,255,255,.14) 55%,transparent);filter:blur(2px);mix-blend-mode:screen"></div>'
            + f'<div class="a" style="left:0;top:0;width:10px;height:1350px;background:{AC};z-index:12"></div>')
def ghost():  # gros chiffre du leader en filigrane
    return (f'<div class="a d" style="right:-30px;top:180px;font-size:520px;line-height:.8;color:transparent;-webkit-text-stroke:2px rgba(255,255,255,.07);letter-spacing:-.02em">{D["ghost"]}</div>')
def medal(img, size, rank, x, y):
    face = f'<img src="file://{HD}/{img}.png" style="width:100%;display:block">' if img and os.path.exists(f'{HD}/{img}.png') else ''
    iw = size * 1.12; r1 = 4
    return (f'<div class="a" style="left:{x-size*.6}px;top:{y+size*.38}px;width:{size*1.2}px;height:{size*.3}px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.8),transparent);filter:blur(5px)"></div>'
            f'<div class="a" style="left:{x-size/2}px;top:{y-size/2}px;width:{size}px;height:{size}px;border-radius:50%;background:radial-gradient(circle at 50% 28%,#5a5f68,#262a31 55%,#121418 85%);'
            f'box-shadow:0 0 0 {r1}px rgba(255,255,255,.95),0 0 0 {2*r1}px {AC},0 0 26px rgba({ACR},.3),0 18px 30px rgba(0,0,0,.7),inset 0 -14px 24px rgba(0,0,0,.5),inset 0 4px 8px rgba(255,255,255,.18)"></div>'
            f'<div class="a" style="left:{x-size/2}px;top:{y-size/2}px;width:{size}px;height:{size}px;clip-path:inset(-90% 0 0 0 round 0 0 50% 50%)">'
            f'<div class="a" style="left:{(size-iw)/2}px;top:{size-iw+size*.03}px;width:{iw}px;height:{iw}px;filter:contrast(1.06) drop-shadow(0 8px 10px rgba(0,0,0,.55))">{face}</div></div>'
            f'<div class="a" style="left:{x-size/2}px;top:{y-size/2}px;width:{size}px;height:{size}px;border-radius:50%;clip-path:inset(45% 0 0 0);box-shadow:inset 0 -{size*.10:.0f}px {size*.12:.0f}px -{size*.04:.0f}px rgba(0,0,0,.55)"></div>'
            f'<div class="a d" style="left:{x-size/2-6}px;top:{y-size/2-4}px;width:{size*.27}px;height:{size*.27}px;border-radius:50%;background:{AC};color:{INK};border:3px solid #fff;display:flex;align-items:center;justify-content:center;'
            f'font-size:{size*.16:.0f}px;padding-top:4px;box-shadow:0 6px 14px rgba(0,0,0,.6);z-index:6">{rank}</div>')
def tag(txt, fs, flag=''):
    inner = (f'<span class="fl" style="font-size:{fs*.62:.0f}px;margin-right:9px;position:relative;top:-3px">{flag}</span>' if flag else '') + txt
    return (f'<div style="position:relative;display:inline-block;filter:drop-shadow(0 8px 10px rgba(0,0,0,.6))">'
            f'<div class="a d" style="left:5px;top:5px;white-space:nowrap;font-size:{fs}px;padding:6px 13px 4px;background:{AC};{CLIP}"><span style="visibility:hidden">{inner}</span></div>'
            f'<div class="d" style="position:relative;white-space:nowrap;font-size:{fs}px;padding:6px 13px 4px;background:linear-gradient(#fff,#e8e6dc);color:{INK};{CLIP}">{inner}</div></div>')
def title():
    return (f'<div class="a l" style="left:52px;top:46px;font-size:13px;color:#fff;opacity:.92;z-index:9">{D["tag"]} · <span style="background:{AC};color:{INK};padding:3px 8px">{D["chip"]}</span></div>'
            f'<div class="a" style="left:46px;top:68px;z-index:9"><span style="position:absolute;left:8px;top:-2px;font-family:Shrik;font-size:56px;color:{AC};transform:rotate(-7deg);text-shadow:0 6px 14px rgba(0,0,0,.6);white-space:nowrap;z-index:2">{D["script"]}</span>'
            f'<div class="d" style="font-size:{D.get("tsize",150)}px;padding-top:50px;color:#fff;white-space:nowrap;text-shadow:3px 3px 0 #e8e6dc,6px 6px 0 {AC},9px 9px 0 #8a8d22,12px 14px 18px rgba(0,0,0,.6)">{D["titre"]}</div></div>')
def hero():
    L = D['leaders']; out = ''
    if len(L) == 1:
        p = L[0]; out += medal(p['img'], 290, 1, 250, 520)
        out += (f'<div class="a" style="left:470px;top:330px;z-index:7">'
                f'<div class="d" style="font-size:210px;color:{AC};text-shadow:5px 5px 0 #8a8d22,10px 14px 22px rgba(0,0,0,.6)">{p["val"]}</div>'
                f'<div class="l" style="font-size:20px;color:#fff;margin:10px 0 22px 4px">{D["unite"]}</div>'
                f'{tag(p["nom"], 46, p["flag"])}'
                f'<div class="l" style="font-size:13px;color:{TX};opacity:.8;margin:18px 0 0 4px;letter-spacing:.16em;line-height:1.7">{p["sub"]}</div></div>')
    else:
        for i, p in enumerate(L):
            x = 210 + i * 300
            out += medal(p['img'], 230, 1, x, 500)
            out += (f'<div class="a" style="left:{x}px;top:{500+115+22}px;transform:translateX(-50%);text-align:center;z-index:7">{tag(p["nom"], 34, p["flag"])}'
                    f'<div class="l" style="font-size:11px;color:{TX};opacity:.8;margin-top:12px;letter-spacing:.16em">{p["sub"]}</div></div>')
        out += (f'<div class="a" style="left:780px;top:360px;z-index:7;text-align:left">'
                f'<div class="d" style="font-size:230px;color:{AC};text-shadow:5px 5px 0 #8a8d22,10px 14px 22px rgba(0,0,0,.6)">{L[0]["val"]}</div>'
                f'<div class="l" style="font-size:20px;color:#fff;margin:10px 0 0 6px">{D["unite"]}</div>'
                f'<div class="l" style="font-size:12px;color:{TX};opacity:.7;margin:8px 0 0 6px">ex æquo</div></div>')
    return out
def rows():
    T = D['liste']; y0 = D.get('y0', 850); h = 74; out = ''
    out += (f'<div class="a l" style="left:52px;top:{y0-34}px;font-size:12px;color:{AC};z-index:7">{D["liste_titre"]}</div>')
    for i, r in enumerate(T):
        y = y0 + i * (h + 8)
        out += (f'<div class="a" style="left:52px;right:52px;top:{y}px;height:{h}px;z-index:7;filter:drop-shadow(0 10px 14px rgba(0,0,0,.5))">'
                f'<div class="a" style="inset:0;clip-path:polygon(12px 0,100% 0,calc(100% - 12px) 100%,0 100%);background:linear-gradient(90deg,rgba(255,255,255,.13),rgba(255,255,255,.05) 60%,rgba(255,255,255,.09));border-top:1px solid rgba(255,255,255,.2)"></div>'
                f'<div class="a d" style="left:0;top:0;width:{h+6}px;height:{h}px;clip-path:polygon(12px 0,100% 0,calc(100% - 12px) 100%,0 100%);background:{AC};color:{INK};display:flex;align-items:center;justify-content:center;font-size:40px;padding-top:4px">{r["rang"]}</div>'
                f'<div class="a" style="left:{h+30}px;top:0;height:{h}px;display:flex;align-items:center;gap:14px">'
                f'<span class="fl" style="font-size:26px">{r["flag"]}</span>'
                f'<span class="d" style="font-size:38px;color:#fff;padding-top:4px">{r["nom"]}</span>'
                f'<span class="l" style="font-size:11px;letter-spacing:.18em;color:{TX};opacity:.6;padding-top:2px">{r["nat"]}</span></div>'
                f'<div class="a" style="right:28px;top:0;height:{h}px;display:flex;align-items:center;gap:18px">'
                f'<span class="l" style="font-size:11px;letter-spacing:.14em;color:{TX};opacity:.65">{r.get("sub","")}</span>'
                f'<span class="d" style="font-size:46px;color:{AC};padding-top:4px">{r["val"]}</span></div></div>')
    return out
def foot():
    return (f'<div class="a" style="left:52px;right:52px;top:1288px;height:46px;display:grid;grid-template-columns:1fr 80px 1fr;align-items:center;z-index:11">'
            f'<span class="d" style="font-size:26px">Nations Championship <span style="color:{AC}">2026</span></span><img src="file://{R}/public/logo-blanc.png" style="height:44px;width:80px;object-fit:contain">'
            f'<span class="d" style="font-size:26px;text-align:right">@ambiance<span style="color:{AC}">rugby</span></span></div>')
POST = ('<div class="a" style="inset:0;background:radial-gradient(110% 80% at 50% 55%,transparent 55%,rgba(0,0,0,.6));z-index:8;pointer-events:none"></div>')
PAGE = f'<div class="p">{backdrop()}{ghost()}{title()}{hero()}{rows()}{foot()}{POST}</div>'
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        br = await pw.chromium.launch(args=['--allow-file-access-from-files'])
        f = f'{HERE}/xvs.html'; open(f, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{PAGE}</body></html>')
        pg = await br.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=2)
        await pg.goto(f'file://{f}'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(700)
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
