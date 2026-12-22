import json,numpy as np,os
from PIL import Image,ImageFilter
from base import SEG,OFF,src,FPS,F,run
FC=json.load(open('faces.json'))
T=380
def frame(i):
    m,v,a,b,z=SEG[i]; f=FC[i]
    k=max(1.0,T/f['w']) if i!=7 else 1.06
    W=int(round(1158*k/2))*2; H=int(round(1920*k/2))*2
    cx=(f['x']+f['w']/2)*k; x=int(min(max(cx-540,0),W-1080))
    fy=(f['y']+f['w']*0.55)*k   # face centre y in scaled
    y=0
    return k,W,H,x,y,cx-x,fy-y,f['w']*k
def mask(i):
    k,W,H,x,y,mx,my,fw=frame(i)
    yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32)
    r=fw*1.15
    d=np.sqrt(((xx-mx)/r)**2+((yy-my-fw*0.35)/(r*1.35))**2)
    m=np.clip(1.25-d,0,1)**1.4
    Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40)).save(f'mask/m{i:02d}.png')
os.makedirs('mask',exist_ok=True)
BASE_GRADE="colorbalance=rs=0.03:bs=-0.04:rm=0.06:gm=0.01:bm=-0.06:rh=0.03:bh=-0.04,curves=master='0/0 0.3/0.27 0.6/0.58 0.85/0.85 1/1',eq=saturation=1.08:contrast=1.04"
LIFT="eq=brightness=0.035:gamma=1.12,colorbalance=rm=0.04:bm=-0.03"
VIG="vignette=PI/4.2"
def vf(i,head=''):
    k,W,H,x,y,*_=frame(i)
    return (f"[0:v]{head}fps={FPS},scale={W}:{H}:flags=lanczos,crop=1080:1920:{x}:{y},{BASE_GRADE},split[g][g2];"
            f"[g2]{LIFT}[b];[1:v]format=gray,scale=1080:1920[mk];[g]format=gbrp[ga];[b]format=gbrp[gb];[mk]format=gray[mg];"
            f"[ga][gb][mg]maskedmerge,{VIG},setsar=1,format=yuv420p[v]")
if __name__=='__main__':
    for i in range(len(SEG)):
        mask(i); print(i,['%.2f'%frame(i)[0],frame(i)[3]])
