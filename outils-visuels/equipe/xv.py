"""L'équipe de la journée — thème 'buvette' aux couleurs Ambiance Rugby. python3 xv.py data.json out.png"""
import asyncio, json, os, sys, math
import numpy as np
from PIL import Image
SP = '/home/claude/atelier'; R = '/home/claude/theo31470/ambiancerugby'; HERE = os.path.dirname(os.path.abspath(__file__))
M = f'{SP}/fonts-gz/montserrat/files'
D = json.load(open(sys.argv[1])); OUT = sys.argv[2]
OR, FOND, CR, MV, MVD, ROSE = '#ffffff', '#6e3644', '#ffffff', '#934f5e', '#3f1a23', '#f6d3db'
CLUB = {'st': '#c8102e', 'r92': '#4fa3dc', 'mhr': '#1d4f91', 'sr': '#e8c100', 'rcv': '#1c3f7a', 'bay': '#5fa8dc', 'usap': '#d9a400', 'asm': '#e8c600',
        'co': '#1b4fa0', 'lou': '#c8102e', 'sp': '#0a6b3a', 'sfp': '#e0388f', 'rct': '#c8102e', 'ubb': '#7a1f4a'}
CSS = f'''@font-face{{font-family:Shrik;src:url(file://{R}/src/app/fonts/shrikhand.woff2)}}
@font-face{{font-family:M;src:url(file://{M}/montserrat-latin-900-italic.woff2);font-weight:900;font-style:italic}}
@font-face{{font-family:M;src:url(file://{M}/montserrat-latin-800-italic.woff2);font-weight:800;font-style:italic}}
@font-face{{font-family:M;src:url(file://{M}/montserrat-latin-600-normal.woff2);font-weight:600}}
@font-face{{font-family:M;src:url(file://{M}/montserrat-latin-800-normal.woff2);font-weight:800}}
*{{margin:0;box-sizing:border-box}} body{{background:#000}}
.p{{position:relative;width:1080px;height:1350px;overflow:hidden;background:{FOND};color:{CR};font-family:M}}
.a{{position:absolute}} .t{{font-family:M;font-weight:900;font-style:italic;text-transform:uppercase;line-height:1}}'''
# positions (centre du rond) façon feuille de match
POS = {1: (226, 330), 2: (540, 330), 3: (854, 330), 4: (380, 462), 5: (700, 462), 8: (540, 574), 6: (212, 600), 7: (868, 600),
       9: (370, 708), 10: (532, 786), 12: (356, 894), 13: (704, 912), 11: (180, 968), 15: (532, 1000), 14: (894, 978)}
RD = 64   # rayon

def terrain():
    # trapèze en perspective + lignes du terrain
    TL, TR, BL, BR, T0, B0 = (150, 300), (930, 300), (42, 1140), (1038, 1140), 300, 1140
    lx = lambda y, l: (TL[0] + (BL[0] - TL[0]) * (y - T0) / (B0 - T0)) if l else (TR[0] + (BR[0] - TR[0]) * (y - T0) / (B0 - T0))
    svg = (f'<polygon points="{TL[0]},{TL[1]} {TR[0]},{TR[1]} {BR[0]},{BR[1]} {BL[0]},{BL[1]}" fill="{MVD}" fill-opacity=".55" stroke="#ffffff" stroke-opacity=".9" stroke-width="3"/>')
    for y, dash in ((372, False), (470, True), (650, False), (740, True), (860, False), (1030, True), (1090, False)):
        a, b = lx(y, 1) + 22, lx(y, 0) - 22
        svg += f'<line x1="{a:.0f}" y1="{y}" x2="{b:.0f}" y2="{y}" stroke="{OR}" stroke-width="2.5" stroke-opacity=".55" {"stroke-dasharray=\"26 22\"" if dash else ""}/>'
    for y0, y1 in ((390, 440), (600, 680), (770, 830), (980, 1060)):   # pointillés verticaux (lignes de 5 m)
        for l in (1, 0):
            x0 = lx(y0, l) + (58 if l else -58); x1 = lx(y1, l) + (58 if l else -58)
            svg += f'<line x1="{x0:.0f}" y1="{y0}" x2="{x1:.0f}" y2="{y1}" stroke="{OR}" stroke-width="2.5" stroke-opacity=".45" stroke-dasharray="14 14"/>'
    svg += f'<line x1="470" y1="1090" x2="470" y2="1140" stroke="{OR}" stroke-opacity=".55" stroke-width="2.5"/><line x1="610" y1="1090" x2="610" y2="1140" stroke="{OR}" stroke-opacity=".55" stroke-width="2.5"/>'
    return f'<svg class="a" style="left:0;top:0" width="1080" height="1350">{svg}</svg>'

def joueur(n, p):
    cx, cy = POS[n]; c = CLUB[p['c']]; k = p['c']
    pr, nom = p['prenom'], p['nom']
    # nom en arc au-dessus du rond (comme la feuille de match), prénom blanc + NOM or
    r = RD + 14; pid = f'arc{n}'
    a0, a1 = math.radians(182), math.radians(358)
    x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0); x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    L = len(pr + nom) + 1; fs = min(18, 226 / (L * .74))
    arc = (f'<svg class="a" style="left:0;top:0;overflow:visible;z-index:6" width="1080" height="1350"><defs><path id="{pid}" d="M{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {x1:.1f},{y1:.1f}"/></defs>'
           f'<text font-family="M" font-weight="800" font-size="{fs}" fill="#fff" letter-spacing="0.5" text-anchor="middle" style="text-transform:uppercase;paint-order:stroke" stroke="rgba(40,12,20,.75)" stroke-width="3.5">'
           f'<textPath href="#{pid}" startOffset="50%"><tspan font-weight="600" fill="{ROSE}">{pr.upper()} </tspan><tspan fill="{OR}" font-weight="900">{nom.upper()}</tspan></textPath></text></svg>')
    rond = (f'<div class="a" style="left:{cx - RD}px;top:{cy - RD}px;width:{2 * RD}px;height:{2 * RD}px;border-radius:50%;overflow:hidden;z-index:5;'
            f'background:{c};box-shadow:0 0 0 5px #fff,0 0 0 8px {MVD},0 14px 22px rgba(0,0,0,.5)">'
            f'<img class="a" src="file://{HERE}/fonds/{k}.jpg" style="left:0;top:0;width:{2 * RD}px;height:{2 * RD}px;filter:brightness(.92) saturate(1.1)">'
            f'<div class="a" style="inset:0;background:radial-gradient(70% 60% at 50% 45%,rgba(0,0,0,.28),transparent 75%)"></div>'
            f'<img class="a" src="file://{HERE}/tetes/{p["slug"]}.png" style="left:0;top:0;width:{2 * RD}px;filter:drop-shadow(0 0 6px rgba(0,0,0,.55))"></div>')
    num = (f'<div class="a t" style="left:{cx - RD - 14}px;top:{cy + RD - 40}px;width:42px;height:42px;border-radius:50%;background:#fff;color:{MV};'
           f'display:flex;align-items:center;justify-content:center;font-size:21px;z-index:7;box-shadow:0 0 0 3px {MVD}">{n}</div>')
    note = (f'<div class="a t" style="left:{cx + RD - 34}px;top:{cy + RD - 36}px;z-index:7;background:{MVD};color:#fff;border:2px solid #fff;'
            f'font-size:17px;padding:5px 7px 4px;border-radius:5px">{p["note"]}</div>')
            
    return arc + rond + num + note

def page():
    o = (f'<img class="a" src="file://{SP}/bg/twk-nuit.png" style="left:-300px;top:-200px;width:1700px;filter:grayscale(1) blur(3px) brightness(.6);opacity:.35;mix-blend-mode:luminosity">'
         f'<div class="a" style="inset:0;background:radial-gradient(90% 60% at 50% 35%,rgba(147,79,94,.55),rgba(63,26,35,.92))"></div>'
         f'<div class="a" style="left:0;right:0;top:64px;text-align:center"><div class="t" style="font-size:24px;color:{ROSE};font-weight:800">{D["sur"]}</div>'
         f'<div style="font-family:Shrik;font-size:78px;color:#fff;margin-top:8px;line-height:1.05;text-shadow:0 6px 0 {MVD}">{D["titre"]}</div></div>'
         + terrain() + ''.join(joueur(int(n), p) for n, p in D['xv'].items()) +
         f'<img class="a" src="file://{R}/public/logo-blanc.png" style="left:50%;top:1170px;height:90px;transform:translateX(-50%)">'
         f'<div class="a" style="left:0;right:0;bottom:30px;text-align:center;font-size:15px;font-weight:600;letter-spacing:.04em;color:{ROSE};opacity:.9">'
         f'{D.get("cta", "Toutes les notes et les stats sur")} <span style="font-weight:800;color:#fff">www.ambiance-rugby.fr</span></div>')
    return o

async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        br = await pw.chromium.launch(args=['--allow-file-access-from-files'])
        pg = await br.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=2)
        f = f'{HERE}/xv.html'; open(f, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="p">{page()}</div></body></html>')
        await pg.goto(f'file://{f}'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(500)
        await pg.screenshot(path=OUT); await br.close()
asyncio.run(main())
a = np.array(Image.open(OUT).convert('RGB')).astype(np.float32); a += np.random.default_rng(5).normal(0, 4.5, a.shape[:2])[..., None]
Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(OUT); print('ok', OUT)
