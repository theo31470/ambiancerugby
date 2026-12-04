import json,sys
d=json.load(open('prog2-j13.json'))
S=json.load(open(sys.argv[1]))   # [[dom,sd,se,ext,ed,ee],...]
key={c['nom']:k for k,c in d['clubs'].items()}
def m(r):
    k1,k2=key[r[0]],key[r[3]]
    return dict(dom=k1,ext=k2,heure='',score=[r[1],r[2]],tv=f'{r[4]} essai{"s" if r[4]>1 else ""} à {r[5]}')
d['titre']='Résultats'; d['script']='Les'; d['row_h']=105
d['jours']=[dict(jour='Jeudi 3 décembre',matchs=[m(S[0])]),dict(jour='Vendredi 4 décembre',matchs=[m(r) for r in S[1:]])]
json.dump(d,open('res-j13.json','w'),ensure_ascii=False,indent=1)
