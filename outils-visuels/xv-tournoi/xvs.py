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

SIL = '<svg viewBox="0 0 100 100" style="width:100%;height:100%;display:block"><circle cx="50" cy="40" r="19" fill="#3a3f48"/><path d="M10 100c3-26 19-38 40-38s37 12 40 38z" fill="#3a3f48"/></svg>'
def medal2(img, size, rank, x, y, badge=True, lead=False):
    """médaillon générique (tête qui dépasse), rang en pastille"""
    has = img and os.path.exists(f'{HD}/{img}.png')
    face = f'<img src="file://{HD}/{img}.png" style="width:100%;display:block">' if has else SIL
    iw = size * 1.12; r1 = 3 if size < 200 else 4
    out = (f'<div class="a" style="left:{x-size*.6}px;top:{y+size*.38}px;width:{size*1.2}px;height:{size*.3}px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.8),transparent);filter:blur(5px)"></div>'
           f'<div class="a" style="left:{x-size/2}px;top:{y-size/2}px;width:{size}px;height:{size}px;border-radius:50%;background:radial-gradient(circle at 50% 28%,#5a5f68,#262a31 55%,#121418 85%);'
           f'box-shadow:0 0 0 {r1}px rgba(255,255,255,.95),0 0 0 {2*r1}px {AC if lead else "rgba(255,255,255,.35)"},0 16px 26px rgba(0,0,0,.7),inset 0 -12px 20px rgba(0,0,0,.5)"></div>'
           f'<div class="a" style="left:{x-size/2}px;top:{y-size/2}px;width:{size}px;height:{size}px;clip-path:inset(-90% 0 0 0 round 0 0 50% 50%)">'
           f'<div class="a" style="left:{(size-iw)/2}px;top:{size-iw+size*.03}px;width:{iw}px;height:{iw}px;filter:contrast(1.06) drop-shadow(0 6px 8px rgba(0,0,0,.55))">{face}</div></div>')
    if badge:
        b = max(34, size * .27)
        out += (f'<div class="a d" style="left:{x-size/2-6}px;top:{y-size/2-4}px;width:{b}px;height:{b}px;border-radius:50%;background:{AC if lead else "#fff"};color:{INK};border:{3 if lead else 2}px solid {"#fff" if lead else AC};display:flex;align-items:center;justify-content:center;'
                f'font-size:{b*.6:.0f}px;padding-top:3px;box-shadow:0 6px 14px rgba(0,0,0,.6);z-index:6">{rank}</div>')
    return out
def cards():
    """A : leader en grand + 5 cartes médaillon"""
    T = D['liste']; n = len(T); w = 976 / n; out = hero()
    out += f'<div class="a l" style="left:52px;top:772px;font-size:12px;color:{AC};z-index:7">{D["liste_titre"]}</div>'
    for i, r in enumerate(T):
        cx = 52 + w * i + w / 2
        out += (f'<div class="a" style="left:{52+w*i+6}px;top:800px;width:{w-12}px;height:440px;clip-path:polygon(10px 0,100% 0,calc(100% - 10px) 100%,0 100%);'
                f'background:linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,.03));border-top:2px solid rgba(255,255,255,.25)"></div>')
        out += medal2(r.get('img'), 140, r['rang'], cx, 920)
        out += (f'<div class="a" style="left:{cx}px;top:1012px;transform:translateX(-50%);text-align:center;z-index:7;white-space:nowrap">'
                f'<div><span class="fl" style="font-size:22px">{r["flag"]}</span></div>'
                f'<div class="d" style="font-size:{30 if len(r["nom"])<11 else 23}px;color:#fff;margin-top:6px">{r["nom"]}</div>'
                f'<div class="d" style="font-size:72px;color:{AC};margin-top:14px;text-shadow:3px 3px 0 #8a8d22">{r["val"]}</div>'
                f'<div class="l" style="font-size:10px;letter-spacing:.14em;color:{TX};opacity:.65;margin-top:10px">{r.get("sub","")}</div></div>')
    return out
def bars():
    """B : classement en barres, un médaillon par joueur"""
    P = [dict(rang=1, nom=l['nom'], flag=l['flag'], val=l['val'], img=l['img'], sub=l['sub'].split(' · ', 1)[-1]) for l in D['leaders']] + D['liste']
    num = lambda v: float(''.join(c for c in str(v) if c.isdigit() or c == '.'))
    mx = max(num(p['val']) for p in P); y0 = 345; step = 152; out = ''
    for i, p in enumerate(P):
        y = y0 + i * step; lead = p['rang'] == 1; L = 360 + 520 * num(p['val']) / mx
        out += (f'<div class="a" style="left:150px;top:{y-44}px;width:{L}px;height:88px;filter:drop-shadow(0 12px 16px rgba(0,0,0,.55))">'
                f'<div class="a" style="inset:0;clip-path:polygon(0 0,100% 0,calc(100% - 22px) 100%,0 100%);background:{"linear-gradient(90deg,"+AC+",#c9cf2e)" if lead else "linear-gradient(90deg,rgba(255,255,255,.22),rgba(255,255,255,.08))"}"></div>'
                f'<div class="a" style="left:96px;top:0;height:88px;display:flex;flex-direction:column;justify-content:center">'
                f'<div class="d" style="font-size:38px;color:{INK if lead else "#fff"};white-space:nowrap"><span class="fl" style="font-size:24px;margin-right:8px;position:relative;top:-3px">{p["flag"]}</span>{p["nom"]}</div>'
                f'<div class="l" style="font-size:10px;letter-spacing:.14em;color:{INK if lead else TX};opacity:.75;margin-top:6px;white-space:nowrap">{p.get("sub","")}</div></div>'
                f'<div class="a d" style="right:40px;top:0;height:88px;display:flex;align-items:center;font-size:62px;padding-top:6px;color:{INK if lead else AC}">{p["val"]}</div></div>')
        out += medal2(p.get('img'), 124 if lead else 112, p['rang'], 122, y, lead=lead)
    out += f'<div class="a l" style="left:52px;top:1238px;font-size:11px;color:{TX};opacity:.6;z-index:7">{D["unite"]} · Nations Championship 2026</div>'
    return out
def podium():
    """C : podium 3D pour le top 3, mini-cartes pour 4 à 6"""
    P = [dict(rang=1, nom=l['nom'], flag=l['flag'], val=l['val'], img=l['img']) for l in D['leaders']] + D['liste']
    top, rest = P[:3], P[3:]; out = ''
    spots = [(540, 210, 250, 230), (250, 150, 190, 190), (830, 110, 190, 190)]  # cx, hauteur marche, largeur, taille médaillon
    base = 880
    for (cx, h, w, sz), p in zip(spots, top):
        lead = p['rang'] == 1; st = base - h
        out += (f'<div class="a" style="left:{cx-w/2}px;top:{st}px;width:{w}px;height:{h}px;background:linear-gradient(180deg,{"#3a3e22" if lead else "#2c3037"},#14161b);box-shadow:0 24px 40px rgba(0,0,0,.6);z-index:4;border-top:4px solid {AC if lead else "rgba(255,255,255,.5)"}"></div>'
                f'<div class="a d" style="left:{cx-w/2}px;top:{st+20}px;width:{w}px;text-align:center;font-size:{h*.5:.0f}px;color:{AC if lead else "rgba(255,255,255,.85)"};z-index:5">{p["rang"]}</div>')
        vy = st - 74; ty = vy - 54; my = ty - 14 - sz / 2
        out += medal2(p.get('img'), sz, p['rang'], cx, my, badge=False, lead=lead)
        out += (f'<div class="a" style="left:{cx}px;top:{ty}px;transform:translateX(-50%);z-index:7;white-space:nowrap">{tag(p["nom"], 30 if lead else 26, p["flag"])}</div>'
                f'<div class="a d" style="left:{cx}px;top:{vy}px;transform:translateX(-50%);z-index:7;white-space:nowrap;font-size:{58 if lead else 48}px;color:{AC};text-shadow:3px 3px 0 #8a8d22">{p["val"]} <span class="l" style="font-size:12px;color:#fff;text-shadow:none;letter-spacing:.2em">{D["unite_court"]}</span></div>')
    out += f'<div class="a l" style="left:52px;top:906px;font-size:12px;color:{AC};z-index:7">{D["liste_titre"]}</div>'
    w = 976 / max(1, len(rest))
    for i, r in enumerate(rest):
        x0 = 52 + w * i
        out += (f'<div class="a" style="left:{x0+6}px;top:932px;width:{w-12}px;height:290px;clip-path:polygon(10px 0,100% 0,calc(100% - 10px) 100%,0 100%);background:linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,.03));border-top:2px solid rgba(255,255,255,.25)"></div>')
        out += medal2(r.get('img'), 130, r['rang'], x0 + w / 2, 1040)
        out += (f'<div class="a" style="left:{x0+w/2}px;top:1126px;transform:translateX(-50%);text-align:center;z-index:7;white-space:nowrap">{tag(r["nom"], 24, r["flag"])}'
                f'<div class="d" style="font-size:46px;color:{AC};margin-top:10px">{r["val"]}</div></div>')
    return out

NAT = {  # couleur principale, secondaire, sombre
 'NZL': ('#2b2d31', '#e8e8e8', '#0a0a0b'), 'FRA': ('#1f3fa8', '#e2303e', '#0a1440'), 'ENG': ('#b4142c', '#f3f1ea', '#3a0710'),
 'RSA': ('#0b6b3e', '#f2b632', '#042716'), 'IRL': ('#138a55', '#f4f1e6', '#05311e'), 'WAL': ('#c4102b', '#1f8f4a', '#430611'),
 'ITA': ('#1d5fc4', '#ffffff', '#08224d'), 'AUS': ('#c79a00', '#0a6b3a', '#3d2f00'), 'JPN': ('#c0122d', '#ffffff', '#420613'),
 'ARG': ('#3f86c9', '#ffffff', '#0f2c4a'), 'FIJ': ('#2f7fb8', '#ffffff', '#0b2840'), 'SCO': ('#173a7a', '#ffffff', '#07142d')}
FLAG = {'NZL':['#0b0b0b','#ffffff','#9da3a8'],'FRA':['#1f3fa8','#ffffff','#e2303e'],'ENG':['#ffffff','#c8102e','#ffffff'],'RSA':['#007a4d','#ffb612','#0b0b0b'],
 'IRL':['#169b62','#ffffff','#ff883e'],'WAL':['#ffffff','#00a24a','#c8102e'],'ITA':['#009246','#ffffff','#ce2b37'],'AUS':['#ffcd00','#00843d','#ffcd00'],
 'JPN':['#ffffff','#bc002d','#ffffff'],'ARG':['#75aadb','#ffffff','#75aadb'],'FIJ':['#68bfe5','#ffffff','#0b0b0b'],'SCO':['#0065bd','#ffffff','#0065bd']}
NATN = {'NZL':'Nouvelle-Zélande','FRA':'France','ENG':'Angleterre','RSA':'Afrique du Sud','IRL':'Irlande','WAL':'Pays de Galles','ITA':'Italie','AUS':'Australie','JPN':'Japon','ARG':'Argentine','FIJ':'Fidji','SCO':'Écosse'}
def pays():
    """lignes aux couleurs de chaque nation (façon bandeaux clubs Top 14)"""
    J = D['joueurs']; y = 300; out = ''
    num = lambda v: float(''.join(ch for ch in str(v) if ch.isdigit() or ch == '.'))
    vmax = max(num(p['val']) for p in J)
    off = 44 * (max(len(str(p['val']).replace(' ', '')) for p in J) - 1)
    for i, p in enumerate(J):
        lead = p['rang'] == 1; h = 168 if lead else 134; c1, c2, c3 = NAT[p['c']]
        clip = 'clip-path:polygon(16px 0,100% 0,calc(100% - 16px) 100%,0 100%)'
        out += (f'<div class="a" style="left:52px;right:44px;top:{y}px;height:{h}px;filter:drop-shadow(0 14px 18px rgba(0,0,0,.6));z-index:3">'
                f'<div class="a" style="inset:0;{clip};overflow:hidden;background:linear-gradient(100deg,{c1} 0%,{c3} 62%,#0b0c10 100%)">'
                # bandes diagonales aux couleurs du drapeau
                + ''.join(f'<div class="a" style="right:{112+off+k*30}px;top:-20px;width:{w_}px;height:{h+40}px;background:{col};transform:skewX(-18deg);box-shadow:0 0 0 1px rgba(0,0,0,.15)"></div>' for k,(col,w_) in enumerate(zip(FLAG[p["c"]][::-1], (20,14,10)))) +
                # liseré bas aux couleurs du drapeau (comme un bas de maillot)
                f'<div class="a" style="left:0;right:0;bottom:0;height:5px;display:flex">' + ''.join(f'<div style="flex:1;background:{col}"></div>' for col in FLAG[p["c"]]) + '</div>'
                # code pays géant en filigrane
                f'<img class="a" src="file://{SP}/logos-nat/{p["c"].lower()}-w.png" style="right:{150+off}px;top:{-h*.45:.0f}px;height:{h*1.9:.0f}px;opacity:.13;transform:rotate(-12deg)">'
                # reflet + biseau
                f'<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(255,255,255,.16),transparent 40%,rgba(0,0,0,.25));"></div>'
                f'<div class="a" style="left:0;right:0;top:0;height:2px;background:rgba(255,255,255,.35)"></div></div>'
                + (f'<div class="a" style="inset:-3px;{clip};border:3px solid {AC};pointer-events:none"></div>' if lead else '') +
                # écusson de la sélection
                f'<img class="a" src="file://{SP}/logos-nat/{p["c"].lower()}{"" if p["c"] in ("FRA","ENG","RSA","ITA","ARG","JPN") else "-w"}.png" style="right:{(205 if lead else 200)+off}px;top:50%;transform:translateY(-50%);height:{h*.6:.0f}px;max-width:{h*.9:.0f}px;object-fit:contain;z-index:4;'
                f'filter:drop-shadow(0 0 1px rgba(255,255,255,.9)) drop-shadow(0 0 12px rgba(255,255,255,.35)) drop-shadow(0 8px 12px rgba(0,0,0,.55))">'
                # texte
                f'<div class="a" style="left:{h+64}px;top:0;height:{h}px;display:flex;flex-direction:column;justify-content:center;z-index:4">'
                f'<div class="l" style="font-size:{15 if lead else 13}px;letter-spacing:.22em;color:rgba(255,255,255,.9);white-space:nowrap"><span class="fl" style="font-size:{22 if lead else 18}px;letter-spacing:0;margin-right:10px;position:relative;top:2px">{p["flag"]}</span>{p["prenom"]}<span style="opacity:.55;font-size:10px;margin-left:12px">· {NATN[p["c"]]}</span></div>'
                f'<div class="d" style="font-size:{(62 if lead else 50) if len(p["nom"]) < 13 else (48 if lead else 38)}px;color:#fff;margin-top:6px;white-space:nowrap;text-shadow:0 4px 12px rgba(0,0,0,.4)">{p["nom"]}</div>'
                f'<div class="l" style="font-size:10px;letter-spacing:.16em;color:rgba(255,255,255,.75);margin-top:8px;white-space:nowrap">{p.get("sub","")}</div></div>'
                # valeur
                f'<div class="a" style="right:34px;top:0;height:{h}px;display:flex;flex-direction:column;align-items:flex-end;justify-content:center;z-index:4">'
                f'<div class="d" style="font-size:{92 if lead else 70}px;color:{AC if lead else "#fff"};text-shadow:3px 3px 0 rgba(0,0,0,.35),0 8px 20px rgba(0,0,0,.45)">{p["val"]}</div>'
                f'<div class="l" style="font-size:10px;letter-spacing:.2em;color:rgba(255,255,255,.8);margin-top:6px">{D["unite_court"]}</div></div></div>')
        # médaillon à gauche, anneau couleur nation
        sz = h - 26; cx = 52 + 30 + sz / 2; cy = y + h / 2
        has = os.path.exists(f'{HD}/{p.get("img")}.png'); face = f'<img src="file://{HD}/{p.get("img")}.png" style="width:100%;display:block">' if has else SIL
        iw = sz * 1.12
        out += (f'<div class="a" style="left:{cx-sz/2}px;top:{cy-sz/2}px;width:{sz}px;height:{sz}px;border-radius:50%;z-index:5;background:radial-gradient(circle at 50% 28%,{c1},{c3} 80%);'
                f'box-shadow:0 0 0 3px #fff,0 0 0 6px {AC if lead else c2},0 10px 18px rgba(0,0,0,.55),inset 0 -10px 18px rgba(0,0,0,.45)"></div>'
                f'<div class="a" style="left:{cx-sz/2}px;top:{cy-sz/2}px;width:{sz}px;height:{sz}px;z-index:6;clip-path:inset(-90% 0 0 0 round 0 0 50% 50%)">'
                f'<div class="a" style="left:{(sz-iw)/2}px;top:{sz-iw+sz*.03}px;width:{iw}px;height:{iw}px;filter:contrast(1.06) drop-shadow(0 6px 8px rgba(0,0,0,.55))">{face}</div></div>'
                f'<div class="a d" style="left:{cx-sz/2-10}px;top:{cy-sz/2-8}px;width:{40 if lead else 34}px;height:{40 if lead else 34}px;border-radius:50%;background:{AC if lead else "#fff"};color:{INK};display:flex;align-items:center;justify-content:center;'
                f'font-size:{24 if lead else 20}px;padding-top:3px;box-shadow:0 4px 10px rgba(0,0,0,.6);z-index:8">{p["rang"]}</div>')
        y += h + 14
    return out

def cover():
    P = D['panneaux']; n = len(P); W = 976; gap = 10; w = (W - gap * (n - 1)) / n; top = 430; H = 660; sk = 34; out = ''
    for i, p in enumerate(P):
        x = 52 + i * (w + gap); c1, c2, c3 = NAT[p['c']]
        clip = f'clip-path:polygon({sk}px 0,100% 0,calc(100% - {sk}px) 100%,0 100%)'
        out += (f'<div class="a" style="left:{x}px;top:{top}px;width:{w+sk}px;height:{H}px;filter:drop-shadow(0 18px 24px rgba(0,0,0,.6));z-index:3">'
                f'<div class="a" style="inset:0;{clip};overflow:hidden;background:linear-gradient(180deg,{c1} 0%,{c3} 70%,#0b0c10 100%)">'
                f'<img class="a" src="file://{SP}/logos-nat/{p["c"].lower()}-w.png" style="left:50%;top:24px;width:{w*1.4:.0f}px;transform:translateX(-50%) rotate(-10deg);opacity:.14">'
                f'<img class="a" src="file://{HD}/{p["img"]}.png" style="left:50%;top:{H-200-w*2.15:.0f}px;width:{w*2.15:.0f}px;transform:translateX(-50%);filter:contrast(1.06);-webkit-mask-image:linear-gradient(180deg,#000 70%,transparent 98%)">'
                f'<div class="a" style="left:0;right:0;bottom:0;height:320px;background:linear-gradient(180deg,transparent,rgba(0,0,0,.55) 35%,rgba(0,0,0,.88) 70%)"></div>'
                f'<div class="a" style="left:0;right:0;bottom:0;height:6px;display:flex">' + ''.join(f'<div style="flex:1;background:{col}"></div>' for col in FLAG[p['c']]) + '</div>'
                f'<div class="a" style="left:0;right:0;top:0;height:2px;background:rgba(255,255,255,.4)"></div></div>'
                f'<div class="a" style="left:{sk/2}px;right:{sk/2}px;bottom:30px;text-align:center;z-index:4">'
                f'<img src="file://{SP}/logos-nat/{p["c"].lower()}{"" if p["c"] in ("FRA","ENG","RSA","ITA","ARG","JPN") else "-w"}.png" style="height:34px;max-width:70px;object-fit:contain;filter:drop-shadow(0 4px 6px rgba(0,0,0,.5))">'
                f'<div class="d" style="font-size:{56 if len(p["val"])<4 else 48}px;color:{AC};margin-top:10px;text-shadow:3px 3px 0 rgba(0,0,0,.4)">{p["val"]}</div>'
                f'<div class="l" style="font-size:9px;letter-spacing:.16em;color:#fff;margin-top:6px">{p["quoi"]}</div>'
                f'<div class="d" style="font-size:{22 if len(p["nom"])<10 else 18}px;color:#fff;margin-top:12px">{p["nom"]}</div></div></div>')
    out += f'<div class="a l" style="left:56px;top:318px;font-size:15px;color:{TX};opacity:.85;z-index:7;letter-spacing:.28em">Tous les chiffres de la compétition · {D.get("sous","")}</div>'
    out += (f'<div class="a" style="left:0;right:0;top:1128px;text-align:center;z-index:7">'
            f'<div class="l" style="font-size:14px;color:#fff;letter-spacing:.3em">XV du tournoi · Marqueurs · Plaqueurs · Réalisateurs · Perforateurs · Gratteurs</div>'
            f'<div style="margin-top:22px;display:inline-flex;align-items:center;gap:14px;background:{AC};color:{INK};padding:10px 22px 8px;{CLIP}"><span class="d" style="font-size:30px">Swipe</span><span class="d" style="font-size:30px">→</span></div></div>')
    return out

def affiche():
    hero = D['hero']; out = ''
    # couches géométriques derrière le héros
    out += layer([(560,120),(1120,40),(1120,820),(700,980)], 'linear-gradient(160deg,rgba(255,255,255,.16),rgba(255,255,255,.03))', 1)
    out += layer([(760,60),(1120,0),(1120,420),(900,520)], 'linear-gradient(150deg,rgba(255,255,255,.22),rgba(255,255,255,.05))', .9)
    out += f'<div class="a" style="inset:0;clip-path:polygon(700px 980px,1120px 820px,1120px 828px,703px 990px);background:{AC}"></div>'
    # héros
    out += (f'<img class="a" src="file://{hero}" style="left:{D.get("hx",430)}px;top:{D.get("hy",150)}px;width:{D.get("hw",860)}px;z-index:2;'
            f'filter:contrast(1.08) saturate(1.05) drop-shadow(-18px 20px 30px rgba(0,0,0,.6));-webkit-mask-image:linear-gradient(180deg,#000 62%,transparent 86%),linear-gradient(90deg,transparent 17%,#000 32%);-webkit-mask-composite:source-in;mask-composite:intersect">')
    out += (f'<div class="a" style="left:{D.get("cx",600)}px;top:{D.get("cy",842)}px;z-index:8">{tag(D["hero_nom"], 26, D["hero_flag"])}'
            f'<div class="l" style="font-size:11px;color:#fff;margin:10px 0 0 4px;letter-spacing:.18em;text-shadow:0 2px 6px #000">{D["hero_txt"]}</div></div>')
    # champion
    ch = D['champion']
    out += (f'<div class="a" style="left:52px;top:330px;z-index:6">'
            f'<div class="l" style="display:inline-block;font-size:12px;background:{AC};color:{INK};padding:4px 10px 3px">🏆 Champion</div>'
            f'<div style="display:flex;align-items:center;gap:16px;margin-top:14px">'
            f'<img src="file://{SP}/logos-nat/{ch["c"].lower()}-w.png" style="height:74px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.5))">'
            f'<div><div class="d" style="font-size:64px;color:#fff;text-shadow:4px 4px 0 {AC},0 10px 20px rgba(0,0,0,.5)">{ch["nom"]}</div>'
            f'<div class="l" style="font-size:11px;color:{TX};opacity:.8;margin-top:10px;letter-spacing:.16em">{ch["txt"]}</div></div></div></div>')
    # chiffres clés
    for i, (v, l) in enumerate(D['chiffres']):
        y = 520 + i * 118
        out += (f'<div class="a" style="left:52px;top:{y}px;width:330px;z-index:6;border-top:1px solid rgba(255,255,255,.18);padding-top:16px;display:flex;align-items:baseline;gap:14px">'
                f'<div class="d" style="font-size:76px;color:{AC};text-shadow:3px 3px 0 #8a8d22,0 8px 18px rgba(0,0,0,.5)">{v}</div>'
                f'<div class="l" style="font-size:13px;color:#fff;letter-spacing:.22em">{l}</div></div>')
    # bandeau des 12 nations
    N = D['nations']; bw = 976 / len(N)
    out += (f'<div class="a" style="left:0;right:0;top:1030px;height:200px;background:linear-gradient(180deg,rgba(5,6,8,0),rgba(5,6,8,.92) 30%,rgba(5,6,8,.96));z-index:7"></div>'
            f'<div class="a l" style="left:52px;top:1076px;font-size:11px;color:{AC};z-index:8;letter-spacing:.3em">Les 12 nations engagées</div>')
    for i, c in enumerate(N):
        x = 52 + i * bw
        out += (f'<div class="a" style="left:{x+4}px;top:1102px;width:{bw-8}px;height:104px;z-index:8;background:linear-gradient(180deg,{NAT[c][0]},{NAT[c][2]});clip-path:polygon(8px 0,100% 0,calc(100% - 8px) 100%,0 100%)">'
                f'<img class="a" src="file://{SP}/logos-nat/{c.lower()}-w.png" style="left:50%;top:14px;transform:translateX(-50%);height:52px;max-width:{bw-26:.0f}px;object-fit:contain;filter:drop-shadow(0 4px 6px rgba(0,0,0,.45))">'
                f'<div class="a l" style="left:0;right:0;top:74px;text-align:center;font-size:9px;color:#fff;letter-spacing:.14em">{c}</div>'
                f'<div class="a" style="left:0;right:0;bottom:0;height:4px;display:flex">' + ''.join(f'<div style="flex:1;background:{col}"></div>' for col in FLAG[c]) + '</div></div>')
    out += (f'<div class="a" style="right:44px;top:1000px;z-index:9;display:flex;align-items:center;gap:12px;background:{AC};color:{INK};padding:8px 18px 6px;{CLIP}">'
            f'<span class="d" style="font-size:24px">Tous les chiffres</span><span class="d" style="font-size:24px">→</span></div>')
    return out

def une():
    out = (f'<img class="a" src="file://{D["photo"]}" style="inset:0;width:1080px;height:1350px;object-fit:cover;object-position:{D.get("pos","50% 20%")};filter:contrast(1.06) saturate(.95)">'
           f'<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(5,6,8,.75) 0%,rgba(5,6,8,0) 22%,rgba(5,6,8,0) 42%,rgba(5,6,8,.88) 66%,#050608 84%)"></div>'
           f'<div class="a" style="left:0;top:0;width:10px;height:1350px;background:{AC};z-index:12"></div>')
    out += (f'<div class="a l" style="left:52px;top:46px;font-size:13px;color:#fff;z-index:9">{D["tag"]} · <span style="background:{AC};color:{INK};padding:3px 8px">{D["chip"]}</span></div>'
            f'<img class="a" src="file://{R}/public/logo-blanc.png" style="right:44px;top:30px;height:62px;z-index:9">')
    out += (f'<div class="a" style="left:46px;top:770px;z-index:9"><span style="position:absolute;left:8px;top:-8px;font-family:Shrik;font-size:60px;color:{AC};transform:rotate(-7deg);text-shadow:0 6px 14px rgba(0,0,0,.6);white-space:nowrap;z-index:2">{D["script"]}</span>'
            f'<div class="d" style="font-size:190px;padding-top:54px;color:#fff;white-space:nowrap;text-shadow:3px 3px 0 #e8e6dc,6px 6px 0 {AC},9px 9px 0 #8a8d22,12px 14px 18px rgba(0,0,0,.6)">{D["titre"]}</div></div>')
    ch = D['champion']
    out += (f'<div class="a" style="left:52px;top:1050px;z-index:9;display:flex;align-items:center;gap:14px">'
            f'<img src="file://{SP}/logos-nat/{ch["c"].lower()}-w.png" style="height:46px">'
            f'<div class="d" style="font-size:34px;color:#fff">{ch["nom"]} <span style="color:{AC}">{ch["score"]}</span></div>'
            f'<div class="l" style="font-size:11px;color:{TX};opacity:.75;letter-spacing:.16em">{ch["txt"]}</div></div>')
    S = D['sommaire']; out += f'<div class="a" style="left:52px;right:52px;top:1124px;height:1px;background:rgba(255,255,255,.22);z-index:9"></div>'
    for i, t in enumerate(S):
        col, row = i % 3, i // 3; x = 52 + col * 330; y = 1142 + row * 46
        out += (f'<div class="a" style="left:{x}px;top:{y}px;z-index:9;display:flex;align-items:baseline;gap:12px;white-space:nowrap">'
                f'<span class="d" style="font-size:30px;color:{AC}">{i+2:02d}</span><span class="d" style="font-size:26px;color:#fff">{t}</span></div>')
    return out
def mosaique():
    J = D['xv']; cols = 5; gw = 976; gap = 8; tw = (gw - gap * (cols - 1)) / cols; th = 232; y0 = 330; out = ''
    for i, p in enumerate(J):
        c = p['c']; x = 52 + (i % cols) * (tw + gap); y = y0 + (i // cols) * (th + gap)
        out += (f'<div class="a" style="left:{x}px;top:{y}px;width:{tw}px;height:{th}px;overflow:hidden;background:linear-gradient(180deg,{NAT[c][0]},{NAT[c][2]});z-index:3;box-shadow:0 12px 20px rgba(0,0,0,.5)">'
                f'<img class="a" src="file://{SP}/logos-nat/{c.lower()}-w.png" style="right:-26px;top:-14px;height:130px;opacity:.13;transform:rotate(-10deg)">'
                f'<img class="a" src="file://{HD}/{p["img"]}.png" style="left:50%;bottom:0;width:{th*.95:.0f}px;transform:translateX(-50%);filter:contrast(1.05)">'
                f'<div class="a" style="left:0;right:0;bottom:0;height:90px;background:linear-gradient(180deg,transparent,rgba(0,0,0,.8))"></div>'
                f'<div class="a d" style="left:10px;top:8px;font-size:30px;color:#fff;text-shadow:0 2px 6px rgba(0,0,0,.6)">{p["n"]}</div>'
                f'<div class="a d" style="left:10px;right:8px;bottom:14px;font-size:{24 if len(p["nom"])<10 else 20}px;color:#fff;white-space:nowrap">{p["nom"]}</div>'
                f'<div class="a" style="left:0;right:0;bottom:0;height:5px;display:flex">' + ''.join(f'<div style="flex:1;background:{col}"></div>' for col in FLAG[c]) + '</div></div>')
    ch = D['champion']; yb = y0 + 3 * (th + gap) + 24
    out += (f'<div class="a" style="left:52px;top:{yb}px;z-index:9;display:flex;align-items:center;gap:14px">'
            f'<div class="l" style="font-size:12px;background:{AC};color:{INK};padding:4px 10px 3px">🏆 Champion</div>'
            f'<img src="file://{SP}/logos-nat/{ch["c"].lower()}-w.png" style="height:44px">'
            f'<div class="d" style="font-size:34px;color:#fff">{ch["nom"]} <span style="color:{AC}">{ch["score"]}</span></div>'
            f'<div class="l" style="font-size:11px;color:{TX};opacity:.75;letter-spacing:.16em">{ch["txt"]}</div></div>'
            f'<div class="a l" style="left:52px;top:{yb+70}px;font-size:12px;color:{TX};opacity:.8;letter-spacing:.24em;z-index:9">Le XV · Marqueurs · Plaqueurs · Réalisateurs · Perforateurs · Gratteurs</div>')
    return out
def foot():
    return (f'<div class="a" style="left:52px;right:52px;top:1288px;height:46px;display:grid;grid-template-columns:1fr 80px 1fr;align-items:center;z-index:11">'
            f'<span class="d" style="font-size:26px">Nations Championship <span style="color:{AC}">2026</span></span><img src="file://{R}/public/logo-blanc.png" style="height:44px;width:80px;object-fit:contain">'
            f'<span class="d" style="font-size:26px;text-align:right">@ambiance<span style="color:{AC}">rugby</span></span></div>')
POST = ('<div class="a" style="inset:0;background:radial-gradient(110% 80% at 50% 55%,transparent 55%,rgba(0,0,0,.6));z-index:8;pointer-events:none"></div>')
BODY = {'cartes': cards, 'barres': bars, 'podium': podium, 'pays': pays, 'cover': cover, 'affiche': affiche, 'une': une, 'mosaique': mosaique}.get(D.get('layout'), lambda: hero() + rows())()
PAGE = (f'<div class="p">{BODY}{foot()}{POST}</div>' if D.get('layout') == 'une' else f'<div class="p">{backdrop()}{ghost()}{title()}{BODY}{foot()}{POST}</div>')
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
