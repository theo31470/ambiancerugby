"""Résultats de journée Top 14 (thème charte) : python3 resj.py res|class data.json out.png"""
import sys, json, os
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'charte.py')).read()
pre=SRC[:SRC.index("PAGE=f'")]
g={'__file__':os.path.abspath(__file__)}
sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2],sys.argv[3]]
exec(compile(pre,'charte_pre','exec'),g)
D=g['D']; MODE=g['MODE']; OUT=g['OUT']; SP=g['SP']; R=g['R']; ACC=g['ACC']; CRE=g['CRE']; frame=g['frame']; finish=g['finish']; CSS=g['CSS']; HERE=g['HERE']
import asyncio
CL={'ubb':('Bordeaux-Bègles','#a8336a'),'mhr':('Montpellier','#1d5aa8'),'sr':('La Rochelle','#c9a400'),'usap':('Perpignan','#d9a21c'),
 'r92':('Racing 92','#5f9bd6'),'sp':('Pau','#0d7a40'),'sfp':('Stade Français','#e5007e'),'rcv':('Vannes','#2a4aa8'),'bay':('Bayonne','#3b93cc'),
 'co':('Castres','#2a58b8'),'lou':('Lyon','#c8102e'),'st':('Toulouse','#c8102e'),'asm':('Clermont','#e8b800'),'rct':('Toulon','#c8102e')}
GOLDG='background:linear-gradient(180deg,#f6e3a6 0%,#d1ae66 45%,#8a6a2a 60%,#e9cf8a 85%);-webkit-background-clip:text;background-clip:text;color:transparent;'
def bg():
    return (f'<img class="a" src="file://{SP}/bg/twk-nuit.png" style="left:-300px;top:0;height:1350px;filter:blur(14px) brightness(.38) saturate(.9)">'
            '<div class="a" style="inset:0;background:radial-gradient(90% 40% at 50% 8%,rgba(209,174,102,.30),transparent 70%),linear-gradient(180deg,rgba(7,8,13,.35),rgba(7,8,13,.82) 40%,rgba(7,8,13,.95))"></div>'
            '<div class="a" style="inset:0;background:repeating-linear-gradient(115deg,transparent 0 46px,rgba(209,174,102,.045) 46px 48px)"></div>')
def head(big,sub,bigsize=124):
    return (f'<div class="a" style="left:0;right:0;top:122px;text-align:center">'
            f'<div class="w" style="font-size:{bigsize}px;color:#fff;text-shadow:-3px 0 0 rgba(255,40,80,.45),3px 0 0 rgba(40,200,255,.45),0 18px 40px rgba(0,0,0,.6)">{big}</div>'
            f'<div class="w" style="margin-top:14px;font-size:50px;{GOLDG}filter:drop-shadow(0 6px 14px rgba(0,0,0,.7)) drop-shadow(0 0 18px rgba(209,174,102,.35))">{sub}</div></div>')
def logo(k,s): return f'<img src="file://{SP}/clubs/{k}.png" style="width:{s}px;height:{s}px;object-fit:contain;flex:none;filter:drop-shadow(0 4px 8px rgba(0,0,0,.6))">'
def res():
    rows=''; y=352; h=114; gap=10
    for m in D['matchs']:
        a,b,sa,sb=m['a'],m['b'],m['sa'],m['sb']; ca,cb=CL[a][1],CL[b][1]
        wa=sa>sb; wb=sb>sa; dr=sa==sb
        def nm(k,w,al):
            return f'<span class="d" style="font-size:{36 if len(CL[k][0])<13 else 30}px;white-space:nowrap;color:{"#fff" if (w or dr) else "rgba(244,233,220,.5)"};text-shadow:0 3px 10px rgba(0,0,0,.6)">{CL[k][0]}</span>'
        def sc(v,w): return f'<span class="w" style="font-size:58px;color:{"#fff" if (w or dr) else "rgba(255,255,255,.4)"};{"text-shadow:0 0 26px "+ACC+"88" if w else ""}">{v}</span>'
        def fxl(k,side,c,on):
            G=h*2.2; cx=84 if side=='l' else 968-84; gx=cx-(1 if side=='l' else -1)*G*.12; ox=0 if side=='l' else 484
            return (f'<div class="a" style="left:{ox}px;top:0;width:484px;height:{h}px;overflow:hidden">'
                    f'<img class="a" src="file://{SP}/clubs/{k}.png" style="left:{gx-G/2-ox}px;top:{h/2-G/2}px;width:{G}px;height:{G}px;object-fit:contain;transform:rotate({-12 if side=="l" else 12}deg);opacity:{.2 if on else .11};filter:saturate(1.2)"></div>'
                    f'<div class="a" style="left:{cx-170}px;top:{h/2-170}px;width:340px;height:340px;background:radial-gradient(closest-side,{c}{"cc" if on else "66"},transparent);mix-blend-mode:screen;opacity:.6"></div>'
                    f'<div class="a" style="{"left" if side=="l" else "right"}:0;top:0;width:5px;height:{h}px;background:linear-gradient({c},{c}88);box-shadow:0 0 12px 2px {c}88"></div>')
        rows+=(f'<div class="a" style="left:56px;top:{y}px;width:968px;height:{h}px;border-radius:7px;overflow:hidden;background:linear-gradient(180deg,#1b1813,#0c0b09);box-shadow:0 22px 34px -12px rgba(0,0,0,.9),inset 0 0 0 1.5px rgba(209,174,102,.55),inset 0 1px 0 rgba(255,240,200,.35)">'
               f'<div class="a" style="inset:0;background:radial-gradient(60% 120% at 0% 50%,{ca},transparent 70%);opacity:{.5 if wa or dr else .22};mix-blend-mode:screen"></div>'
               f'<div class="a" style="inset:0;background:radial-gradient(60% 120% at 100% 50%,{cb},transparent 70%);opacity:{.5 if wb or dr else .22};mix-blend-mode:screen"></div>'
               f'{fxl(a,"l",ca,wa or dr)}{fxl(b,"r",cb,wb or dr)}'
               f'<div class="a" style="left:-20%;top:0;width:40%;height:100%;background:linear-gradient(100deg,transparent,rgba(255,236,190,.10) 50%,transparent);transform:skewX(-20deg)"></div>'
               f'<div class="a" style="left:22px;top:0;height:{h}px;display:flex;align-items:center;gap:16px;opacity:{1 if wa or dr else .8}">{logo(a,84)}{nm(a,wa,"l")}</div>'
               f'<div class="a" style="right:22px;top:0;height:{h}px;display:flex;align-items:center;gap:16px;flex-direction:row-reverse;opacity:{1 if wb or dr else .8}">{logo(b,84)}{nm(b,wb,"r")}</div>'
               f'<div class="a" style="left:50%;top:0;width:290px;height:{h}px;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;background:linear-gradient(180deg,rgba(20,22,31,.94),rgba(7,8,13,.96));box-shadow:inset 0 0 0 2px {ACC}">'
               f'<div style="display:flex;align-items:center;gap:12px">{sc(sa,wa)}<span style="width:14px;height:6px;background:{ACC}"></span>{sc(sb,wb)}</div>'
               f'<span class="l" style="font-size:11px;color:{ACC}">{m["quand"]}</span></div></div>')
        y+=h+gap
    return bg()+rows+head('Résultats',D['journee'].upper())
def classe():
    rows=''; y0=330; h=60; gap=4
    zc=lambda r:'#d1ae66' if r<=2 else ('#b9c2d6' if r<=6 else 'transparent')
    rows+=(f'<div class="a l" style="left:56px;width:968px;top:{y0-28}px;font-size:11px;color:rgba(244,233,220,.6)">'
           '<span class="a" style="left:130px">Club</span><span class="a" style="left:468px;width:50px;text-align:center">J</span><span class="a" style="left:538px;width:70px;text-align:center">Diff.</span>'
           f'<span class="a" style="left:628px;width:90px;text-align:center">Pts</span><span class="a" style="left:752px">Forme</span></div>')
    for i,t in enumerate(D['classement']):
        r=t['rank']; y=y0+i*(h+gap); k=t['k']; diff=t['pf']-t['pa']
        pills=''.join(f'<span style="width:30px;height:30px;border-radius:5px;display:inline-flex;align-items:center;justify-content:center;font-family:BS;font-weight:900;font-size:19px;padding-top:2px;'
              +(f'background:linear-gradient(#f6e3a6,#d1ae66);color:#14100a' if c=='V' else ('background:#e9e9ee;color:#14100a' if c=='N' else 'background:#2a2d3a;color:rgba(244,233,220,.55)'))+f'">{c}</span>' for c in t['form'])
        hl=t.get('hl')
        cc=CL[k][1]
        rows+=(f'<div class="a" style="left:56px;top:{y}px;width:968px;height:{h}px;border-radius:7px;overflow:hidden;background:linear-gradient(180deg,#1b1813,#0c0b09);box-shadow:0 14px 22px -10px rgba(0,0,0,.85),inset 0 0 0 1.5px rgba(209,174,102,{.8 if r<=2 else .5}),inset 0 1px 0 rgba(255,240,200,.3)">'
               f'<div class="a" style="inset:0;background:radial-gradient(45% 160% at 4% 50%,{cc},transparent 70%);opacity:.5;mix-blend-mode:screen"></div>'
               f'<img class="a" src="file://{SP}/clubs/{k}.png" style="left:620px;top:{-h*.6}px;width:{h*2.2}px;height:{h*2.2}px;object-fit:contain;transform:rotate(12deg);opacity:.13;filter:saturate(1.2)">'
               f'<div class="a" style="left:-10%;top:0;width:30%;height:100%;background:linear-gradient(100deg,transparent,rgba(255,236,190,.09) 50%,transparent);transform:skewX(-20deg)"></div>'
               f'<div class="a" style="left:0;top:0;width:7px;height:{h}px;background:{zc(r) if r<=6 else cc};box-shadow:0 0 12px 2px {(zc(r) if r<=6 else cc)}88"></div>'
               f'<div class="a w" style="left:18px;top:0;width:64px;height:{h}px;display:flex;align-items:center;justify-content:center;font-size:34px;{GOLDG if r<=2 else "color:#fff;"}">{r}</div>'
               f'<div class="a" style="left:92px;top:0;height:{h}px;display:flex;align-items:center;gap:16px">{logo(k,44)}<span class="d" style="font-size:33px;white-space:nowrap;color:#fff">{CL[k][0]}</span></div>'
               f'<div class="a d" style="left:468px;width:50px;top:0;height:{h}px;display:flex;align-items:center;justify-content:center;font-size:30px;color:rgba(244,233,220,.75)">{t["played"]}</div>'
               f'<div class="a d" style="left:538px;width:70px;top:0;height:{h}px;display:flex;align-items:center;justify-content:center;font-size:30px;color:{"#f6e3a6" if diff>0 else "rgba(244,233,220,.6)"}">{"+" if diff>0 else ""}{diff}</div>'
               f'<div class="a w" style="left:628px;width:90px;top:0;height:{h}px;display:flex;align-items:center;justify-content:center;font-size:38px;color:#fff;text-shadow:0 0 18px {ACC}66">{t["points"]}</div>'
               f'<div class="a" style="left:752px;top:0;height:{h}px;display:flex;align-items:center;gap:6px">{pills}</div></div>')
    ly=y0+14*(h+gap)+10
    rows+=(f'<div class="a l" style="left:56px;right:56px;top:{ly}px;display:flex;gap:30px;justify-content:center;font-size:11px;color:rgba(244,233,220,.75)">'
           f'<span><i style="display:inline-block;width:12px;height:12px;border-radius:3px;background:#d1ae66;margin-right:8px;vertical-align:-2px"></i>1er–2e · demi-finales</span>'
           f'<span><i style="display:inline-block;width:12px;height:12px;border-radius:3px;background:#b9c2d6;margin-right:8px;vertical-align:-2px"></i>3e–6e · barrages</span></div>')
    return bg()+rows+head('Classement',D['apres'].upper(),97)
PAGE=f'<div class="p">{res() if MODE=="res" else classe()}{frame()}</div>'
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br=await p.chromium.launch(args=["--allow-file-access-from-files"]); f=f'{HERE}/resj-{MODE}.html'
        open(f,'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{PAGE}</body></html>')
        pg=await br.new_page(viewport={'width':1080,'height':1350},device_scale_factor=2); await pg.goto(f'file://{f}'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(600)
        await pg.screenshot(path=OUT); await br.close()
    finish(OUT)
asyncio.run(main()); print('ok',OUT)
