import sys,os
sys.path.insert(0,'../br')
import build, collage as C
V9='/tmp/claude-0/s/606798749270/scratchpad/edit/v9/'
B=V9+'br/'
build.B=B; C.B=B; build.R=V9+'base.mp4'; C.R=V9+'base.mp4'
import json as _j
_O=_j.load(open(V9+'tl_v10.json'))['tl']; _N=_j.load(open(V9+'tl.json'))
TOTAL=round(_N['total']*30); _N=_N['tl']
def RM(t):
    i=max(k for k in range(len(_O)) if _O[k]['t']<=t+1e-6)
    mic=_O[i]['a']+(t-_O[i]['t'])
    return round(round((_N[i]['t']+mic-_N[i]['a'])*30)/30,4)
# single inserts: (a,b,kind,id,inpoint)
INS=[(6.30,8.20,'video','287a8c53',3.1),     # for the IAC 2026
     (11.00,12.00,'video','782c42c7',2.0),   # Seeing groundbreaking
     (15.30,16.60,'video','a5f18550',3.6),   # senior professionals
     (36.30,37.30,'logo','e71f6899',None),   # TUBITAK
     (37.30,38.40,'logo','12ddad9a',None),   # T3
     (38.40,40.00,'logo','4c87e865',None),   # IAF
     (47.87,49.90,'video','259b03c6',9.0),   # Leaving IAC 2026
     (52.57,54.60,'photo','e7f7f26c',None)]  # passionate about aerospace
SCENES=[(1,12.00,15.30,'EXHIBITION FLOOR',[('006663fd',12.0),('c74a229d',12.7),('ebc69aa6',13.5),('5a731bf9',14.3)],None),
        (2,18.20,21.47,'TO THE STARS',[('839e3ba5',18.2),('7dd77061',19.0),('ee8ac003',19.8)],(20.15,1.3,150,2000,950,-350,-20)),
        (3,24.20,27.50,'NETWORKING',[('bc730f4d',24.2),('7781f123',25.2),('97c6b292',26.3)],None),
        (4,28.60,32.40,'ASTRONAUTS I MET',[('b357b678',28.6),('7e621a7f',29.5),('8906a027',30.3),('6514d47e',31.2)],None),
        (5,43.60,47.87,'MY CREW',[('84762bb2',43.6),('cd3f2fcf',44.45),('fdd46ed0',45.4),('436eb3a0',46.25),('7b388b3e',47.0)],None),
        (6,56.40,58.80,'SEE YOU AT IAC 2027',[('89692240',56.4),('55ce650f',57.05),('9f7826b4',57.75)],None)]
INS=[(RM(a),RM(b),*r) for a,b,*r in INS]
SCENES=[(i,RM(a),RM(b),l,[(k,RM(t)) for k,t in it],(None if r is None else (RM(r[0]),)+r[1:])) for i,a,b,l,it,r in SCENES]
END=(7,RM(59.80),TOTAL/30)
TL=sorted([(a,b,f'{B}p_{i:02d}.mp4') for i,(a,b,*_) in enumerate(INS)]+[(s[1],s[2],f'{B}c_{s[0]:02d}.mp4') for s in SCENES]+[(END[1],END[2],f'{B}c_07.mp4')])
if __name__=='__main__':
    only=sys.argv[1:]
    for i,(a,b,k,id_,x) in enumerate(INS):
        if only and 'p%d'%i not in only: continue
        {'photo':lambda:build.piece_photo(i,a,b,id_),'video':lambda:build.piece_video(i,a,b,id_,x),'logo':lambda:build.piece_logo(i,a,b,id_)}[k]()
        print('p',i,flush=True)
    for s in SCENES:
        if only and 'c%d'%s[0] not in only: continue
        C.scene(*s); print('c',s[0],flush=True)
    if not only or 'c7' in only: C.end_rocket(*END); print('end',flush=True)
