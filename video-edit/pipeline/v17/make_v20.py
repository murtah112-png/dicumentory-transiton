import sys,os
sys.path.insert(0,'/tmp/claude-0/s/606798749270/scratchpad/edit/br')
import build, collage as C
from plan import TOTAL,V17
B=V17+'br/'
build.B=B; C.B=B; build.R=V17+'base.mp4'; C.R=V17+'base.mp4'
INS=[(3.60,5.40,'video','287a8c53',3.1),     # volunteering for the IAC 2026
     (8.40,9.30,'video','782c42c7',2.0),     # Seeing all these different
     (31.97,32.97,'logo','e71f6899',None),   # TUBITAK
     (32.97,33.97,'logo','12ddad9a',None),   # T3
     (33.97,35.40,'logo','4c87e865',None),   # IAF
     (44.50,46.43,'video','259b03c6',9.0),   # I'm leaving IAC 2026
     (48.73,50.80,'photo','e7f7f26c',None),  # if you're passionate about aerospace
     (53.50,55.00,'photo','b4f158de',None)]  # see the experiences
SCENES=[(1,9.30,12.80,'EXHIBITION FLOOR',[('006663fd',9.30),('c74a229d',10.0),('ebc69aa6',10.8),('5a731bf9',11.6)],None),
        (2,15.30,18.50,'TO THE STARS',[('839e3ba5',15.30),('7dd77061',16.1),('ee8ac003',16.9)],(17.35,1.3,150,2000,950,-350,-20)),
        (3,21.50,24.60,'NETWORKING',[('bc730f4d',21.5),('7781f123',22.4),('97c6b292',23.4)],None),
        (4,26.90,30.50,'ASTRONAUTS I MET',[('b357b678',26.95),('7e621a7f',27.7),('8906a027',28.45),('6514d47e',29.2)],None),
        (5,40.80,44.50,'MY CREW',[('84762bb2',40.8),('cd3f2fcf',41.55),('fdd46ed0',42.3),('436eb3a0',43.05),('7b388b3e',43.8)],None),
        (6,57.40,60.30,'SEE YOU AT IAC 2027',[('89692240',57.4),('55ce650f',58.1),('9f7826b4',58.8)],None)]
END=(7,60.40,TOTAL/30)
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
