import glob,subprocess,os,json
U='/root/.claude/uploads/fc32da69-0f1b-57bf-beb2-e2b66ec9ddf6/'
def src(i): return glob.glob(U+i+'-*')[0]
FPS=30
def run(c): subprocess.run(c,check=True)
V17='/tmp/claude-0/s/606798749270/scratchpad/edit/v17/'
GRADE="eq=saturation=1.07:contrast=1.03,colorbalance=rm=0.02:gm=0.0:bm=-0.02:rh=0.01:bh=-0.01"
# talking pieces: (clip, in, out, zoom, cx_frac, timeline_start_frame)
NI=45
PIECES=[('e6c11e34',6.2,34.9,1.0,0.5),('HOLD',0,0.3,0,0),('7611a787',0.0,14.0,1.10,0.5),('477a555b',0.95,19.0,1.10,0.5)]
def frames(a,b): return int(round((b-a)*FPS))
def layout():
    t=NI; out=[]
    for p in PIECES:
        n=frames(p[1],p[2]); out.append(dict(clip=p[0],a=p[1],b=p[2],z=p[3],cx=p[4],f0=t,n=n)); t+=n
    return out,t
L,TOTAL=layout()
def T(clip,t):
    for p in L:
        if p['clip']==clip: return (p['f0']+ (t-p['a'])*FPS)/FPS
