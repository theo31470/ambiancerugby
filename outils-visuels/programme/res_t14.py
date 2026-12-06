import json,sys
d=json.load(open('t14-j11.json'))
S=json.load(open(sys.argv[1]))   # [[jour, dom,sd,se,ext,ed,ee],...]  ed/ee peuvent être null
key={c['nom']:k for k,c in d['clubs'].items()}
def m(r):
    _,a,sd,se,b,ed,ee=r
    tv=f'{ed} essai{"s" if ed>1 else ""} à {ee}' if ed is not None and ee is not None else ''
    return dict(dom=key[a],ext=key[b],heure='',score=[sd,se] if sd is not None else None,tv=tv)
d['titre']='Résultats'; d['script']='Les'; d['row_h']=118
d['photo']='/home/claude/atelier/prod2/split-res.jpg'; d['split']=True
jours={}
for r in S: jours.setdefault(r[0],[]).append(m(r))
d['jours']=[dict(jour=j,matchs=ms) for j,ms in jours.items()]
json.dump(d,open('res-t14-j11.json','w'),ensure_ascii=False,indent=1)
