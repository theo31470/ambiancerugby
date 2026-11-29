"""Charte Ambiance Rugby : cadre fixe + titre signature + tuiles logos + photo héros + effets.
python3 charte.py jdm data.json out.png"""
import asyncio, json, os, sys, numpy as np
from PIL import Image, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); SP=os.path.dirname(HERE)
R='/home/claude/theo31470/ambiancerugby'; BS=f'{SP}/fonts-bs/package/files'; FN=f'{SP}/fonts-new'
MODE,D,OUT=sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3]
ACC=D.get('acc','#e9f04e'); CRE='#f4e9dc'
CSS=f'''@font-face{{font-family:"BS";src:url(file://{BS}/big-shoulders-display-latin-900-normal.woff2);font-weight:900}}
@font-face{{font-family:"Shrik";src:url(file://{R}/src/app/fonts/shrikhand.woff2)}}
@font-face{{font-family:"Bricolage";src:url(file://{R}/src/app/fonts/bricolage.woff2);font-weight:200 800}}
@font-face{{font-family:"AW";src:url(file://{FN}/fontsource-variable-archivo-5.3.0/package/files/archivo-latin-wdth-italic.woff2);font-weight:100 900;font-stretch:62% 125%;font-style:italic}}
@font-face{{font-family:"AWn";src:url(file://{FN}/fontsource-variable-archivo-5.3.0/package/files/archivo-latin-wdth-normal.woff2);font-weight:100 900;font-stretch:62% 125%}}
@font-face{{font-family:"Daf";src:url(file://{FN}/fontsource-mr-dafoe-5.3.0/package/files/mr-dafoe-latin-400-normal.woff2)}}
*{{margin:0;box-sizing:border-box}} body{{background:#000}}
.p{{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:Bricolage;background:#07080d;color:#fff}}
.a{{position:absolute}} .d{{font-family:BS;font-weight:900;text-transform:uppercase;line-height:.82}}
.l{{font-family:AWn;font-weight:700;font-stretch:115%;letter-spacing:.18em;text-transform:uppercase}}
.w{{font-family:AW;font-style:italic;font-weight:900;font-stretch:125%;text-transform:uppercase;line-height:.9;letter-spacing:-.02em}}'''
def frame():
    """éléments fixes de la charte"""
    return (f'<div class="a" style="left:46px;top:46px;display:flex;align-items:center;gap:14px">'
            f'<div style="width:6px;height:44px;background:{ACC};box-shadow:0 0 14px {ACC}"></div>'
            f'<div><div class="l" style="font-size:15px">{D["comp"]}</div><div class="l" style="font-size:12px;color:{ACC};margin-top:4px">{D["sous"]}</div></div></div>'
            f'<img class="a" src="file://{R}/public/logo-blanc.png" style="right:46px;top:34px;height:72px;filter:drop-shadow(0 4px 12px rgba(0,0,0,.6))">'
            f'<div class="a" style="left:0;right:0;bottom:34px;display:flex;justify-content:center;align-items:center;gap:16px">'
            f'<span style="width:70px;height:2px;background:linear-gradient(90deg,transparent,{ACC})"></span>'
            f'<span class="l" style="font-size:14px;color:{CRE}">@ambiancerugbyy</span>'
            f'<span style="width:70px;height:2px;background:linear-gradient(270deg,transparent,{ACC})"></span></div>')
def title(big,script,top):
    h=(f'<div class="a" style="left:0;right:0;top:{top}px;text-align:center">'
       f'<div class="w" style="font-size:{D.get("bigsize",230)}px;color:#fff;'
       f'text-shadow:-3px 0 0 rgba(255,40,80,.45),3px 0 0 rgba(40,200,255,.45),0 18px 40px rgba(0,0,0,.6)">{big}</div>')
    if D.get('goldcaps'):
        h+=(f'<div class="w" style="position:absolute;left:0;right:0;top:{D.get("stop",120)}px;font-size:{D.get("ssize",210)}px;'
            'background:linear-gradient(180deg,#f6e3a6 0%,#d1ae66 45%,#8a6a2a 60%,#e9cf8a 85%);-webkit-background-clip:text;background-clip:text;color:transparent;'
            f'filter:drop-shadow(0 6px 14px rgba(0,0,0,.7)) drop-shadow(0 0 18px rgba(209,174,102,.35))">{script}</div>')
    else:
        h+=(f'<div style="position:absolute;left:0;right:0;top:{D.get("stop",120)}px;font-family:Daf;font-size:{D.get("ssize",210)}px;line-height:1;color:{ACC};transform:rotate(-7deg);'
            f'text-shadow:0 0 26px {ACC}66,0 8px 18px rgba(0,0,0,.6)">{script}</div>')
    return h+'</div>'
def tile(img,c1,c2,side):
    rad='14px 0 0 14px' if side=='l' else '0 14px 14px 0'
    return (f'<div style="width:210px;height:210px;border-radius:{rad};background:linear-gradient(160deg,{c1},{c2});display:flex;align-items:center;justify-content:center;'
            f'box-shadow:inset 0 1px 0 rgba(255,255,255,.35),inset 0 -20px 40px rgba(0,0,0,.25)">'
            f'<img src="file://{img}" style="max-width:150px;max-height:150px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.35))"></div>')
def jdm():
    A,B=D['a'],D['b']
    hero=''.join(f'<img class="a" src="file://{h["src"]}" style="{h["css"]}">' for h in D['hero'])
    return (f'<img class="a" src="file://{D["bg"]}" style="inset:0;width:100%;height:100%;object-fit:cover;object-position:{D.get("bgpos","50% 50%")};filter:blur(5px) brightness(.55) saturate(1.1)">'
            f'<div class="a" style="inset:0;background:radial-gradient(80% 50% at 50% 30%,transparent,rgba(5,6,12,.55))"></div>'
            + hero +
            '<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(5,6,12,.75),transparent 24%,transparent 55%,rgba(5,6,12,.92) 82%)"></div>'
            + title(D['big'],D['script'],D.get('ttop',118))
            + f'<div class="a" style="left:0;right:0;top:{D.get("tiletop",960)}px;display:flex;justify-content:center;align-items:center">'
            f'<div style="position:relative;display:flex;box-shadow:0 26px 50px rgba(0,0,0,.7)">{tile(A["logo"],A["c1"],A["c2"],"l")}{tile(B["logo"],B["c1"],B["c2"],"r")}'
            f'<div class="w" style="position:absolute;left:50%;top:-34px;transform:translateX(-50%);background:#fff;color:#07080d;font-size:38px;padding:8px 20px 6px;border-radius:6px;box-shadow:0 8px 18px rgba(0,0,0,.5)">{D["heure"]}</div></div></div>'
            f'<div class="a l" style="left:0;right:0;top:{D.get("tiletop",960)+232}px;text-align:center;font-size:15px;color:{CRE}">{D["lieu"]}</div>')
def finish(p):
    im=Image.open(p).convert('RGB'); a=np.array(im).astype(np.float32)/255; H,W,_=a.shape
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)
    # aberration chromatique croissante vers les bords
    sh=(np.clip(r-.75,0,1)*9).astype(int)
    out=a.copy()
    for c,sgn in ((0,1),(2,-1)):
        xi=np.clip(xx.astype(int)+sgn*sh,0,W-1); out[...,c]=a[yy.astype(int),xi,c]
    # fuites de lumière sur les bords
    acc=np.array([int(ACC[i:i+2],16) for i in (1,3,5)],np.float32)/255
    leakL=np.exp(-((xx/W)/.10)**2)*np.exp(-((yy/H-.35)/.35)**2)*.55
    leakR=np.exp(-(((W-xx)/W)/.08)**2)*np.exp(-((yy/H-.7)/.3)**2)*.45
    out=1-(1-out)*(1-leakL[...,None]*(acc if D.get('goldleak') else np.array([1,.35,.25])))*(1-leakR[...,None]*acc)
    # lignes fines + grain + vignette
    out*=(1-.06*((yy.astype(int)%6)<2))[...,None]
    out+=np.random.default_rng(2).normal(0,.018,out.shape[:2])[...,None]
    out*=np.clip(1-.35*np.clip(r-.7,0,1),0,1)[...,None]
    Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(p)
def score():
    A,B=D['a'],D['b']; sa,sb=D['sa'],D['sb']
    hero=''.join(f'<img class="a" src="file://{h["src"]}" style="{h["css"]}">' for h in D['hero'])
    def n(v,w): return f'<span class="w" style="font-size:104px;color:{"#fff" if w else "rgba(255,255,255,.45)"};{"text-shadow:0 0 30px "+ACC+"66" if w else ""}">{v}</span>'
    T=D.get('tiletop',990)
    return (f'<img class="a" src="file://{D["bg"]}" style="{D.get("bgstyle","inset:0;width:100%;height:100%;object-fit:cover;object-position:"+D.get("bgpos","50% 50%"))};filter:{D.get("bgfilter","blur(5px) brightness(.55) saturate(1.1)")}">'
            f'<div class="a" style="inset:0;background:radial-gradient(80% 50% at 50% 30%,transparent,rgba(5,6,12,.45))"></div>'
            + hero +
            '<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(5,6,12,.8),transparent 26%,transparent 50%,rgba(5,6,12,.94) 78%)"></div>'
            + title(D['big'],D['script'],D.get('ttop',118))
            + ''.join(f'<img class="a" src="file://{h["src"]}" style="{h["css"]}">' for h in D.get('over',[]))
            + f'<div class="a" style="left:0;right:0;top:{T}px;display:flex;justify-content:center;align-items:stretch;box-shadow:none">'
            f'<div style="display:flex;box-shadow:0 26px 50px rgba(0,0,0,.7)">{tile(A["logo"],A["c1"],A["c2"],"l")}'
            f'<div style="width:400px;height:210px;background:linear-gradient(180deg,#14161f,#07080d);display:flex;align-items:center;justify-content:center;gap:18px;box-shadow:inset 0 0 0 2px {ACC}">'
            f'{n(sa,sa>=sb)}<span style="width:26px;height:9px;background:{ACC};margin-top:-8px"></span>{n(sb,sb>=sa)}</div>'
            f'{tile(B["logo"],B["c1"],B["c2"],"r")}</div></div>'
            f'<div class="a l" style="left:0;right:0;top:{T+232}px;text-align:center;font-size:15px;color:{CRE}">{D["lieu"]}</div>')
PAGE=f'<div class="p">{jdm() if MODE=="jdm" else score()}{frame()}</div>' 
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br=await p.chromium.launch(args=["--allow-file-access-from-files"]); f=f'{HERE}/charte.html'
        open(f,'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{PAGE}</body></html>')
        pg=await br.new_page(viewport={'width':1080,'height':1350},device_scale_factor=2); await pg.goto(f'file://{f}'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(600)
        await pg.screenshot(path=OUT); await br.close()
    finish(OUT)
asyncio.run(main()); print('ok',OUT)
