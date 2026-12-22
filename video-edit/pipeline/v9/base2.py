import json,glob,os,numpy as np
from PIL import Image,ImageFilter
from base import SEG,OFF,src,FPS,F,run,U
CLIP=glob.glob(U+'1eae97c4-*')[0]
# per segment: (k_start,k_end, head centre x in 1158-wide cover frame, face centre y in output)
P={1:(1.0,1.15,575),2:(1.0,1.0,440),3:(1.0,1.0,520),4:(1.0,1.0,480),5:(1.0,1.0,465),6:(1.0,1.0,540),
   7:(1.06,1.06,545),8:(1.0,1.0,440),9:(1.12,1.12,560),10:(1.12,1.12,520)}
WARM="colorbalance=rs=0.03:bs=-0.04:rm=0.06:gm=0.01:bm=-0.06:rh=0.03:bh=-0.04,curves=master='0/0 0.25/0.22 0.6/0.6 0.85/0.87 1/1',eq=saturation=1.08:contrast=1.04"
LIFT="eq=brightness=0.025:gamma=1.07:contrast=1.04,colorbalance=rm=0.04:gm=0.01:bm=-0.03"
VIG="vignette=PI/4.3"
os.makedirs('seg2',exist_ok=True); os.makedirs('mask',exist_ok=True)
def mask(name,mx,my):
    yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32)
    d=np.sqrt(((xx-mx)/360)**2+((yy-my)/520)**2); m=np.clip(1.3-d,0,1)**1.3
    Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(50)).save(name)
def relight(i,geom,mx,out,vs,n,dur=None):
    mk=f'mask/n{i:02d}.png'; mask(mk,mx,330)
    g=f"[0:v]{geom},colorbalance=rs=0.02:bs=-0.02:rm=0.04:gm=0.01:bm=-0.04:rh=0.02:bh=-0.02,curves=master='0/0.02 0.25/0.30 0.6/0.67 0.85/0.90 1/1',eq=saturation=1.12:contrast=1.02:brightness=0.02,unsharp=5:5:0.4,vignette=PI/7,setsar=1,format=yuv420p[v]"
    run(['ffmpeg','-y','-v','error','-ss',f'{vs:.4f}']+(['-t',str(dur)] if dur else [])+['-i',src(SEG[i][1]) if i>=0 else CLIP,'-loop','1','-i',mk,
         '-filter_complex',g,'-map','[v]','-frames:v',str(n),'-c:v','libx264','-crf','15','-preset','fast',out])
# intro: user's clip 3.2-6.2 at 2x = 45 frames, floor cropped + accelerating push-in, hard cut after
NI=45; A0=3.2
zA=f"1.25*(1+0.12*(on/{NI})+0.30*pow(on/{NI},4))"
geomI=(f"setpts=(PTS-STARTPTS)/2,fps={FPS},scale=2160:3840:flags=lanczos,"
       f"zoompan=z='{zA}':d=1:x='iw/2-(iw/zoom/2)':y='max(0,min(ih-ih/zoom,0.36*ih-ih/zoom/2))':s=1080x1920:fps={FPS}")
run(['ffmpeg','-y','-v','error','-ss',str(A0),'-t','3.3','-i',CLIP,'-an','-vf',geomI+",colorbalance=rs=0.02:bs=-0.02:rm=0.04:gm=0.01:bm=-0.04:rh=0.02:bh=-0.02,curves=master='0/0.02 0.25/0.30 0.6/0.67 0.85/0.90 1/1',eq=saturation=1.12:contrast=1.02:brightness=0.02,unsharp=5:5:0.4,vignette=PI/7,setsar=1,format=yuv420p",
     '-frames:v',str(NI),'-c:v','libx264','-crf','15','-preset','fast','seg2/i0.mp4'])
lst=["file 'i0.mp4'"]
for i,(m,v,a,b,z) in enumerate(SEG):
    if i==0:
        a2=22/FPS; n=F(b)-F(a)-22; vs=a2-OFF[m][v]; R=90
        geom=(f"fps={FPS},scale=2316:3840:flags=lanczos,crop=2160:3840:(iw-2160)/2:0,"
              f"zoompan=z='if(lt(on,{R}),1+0.36*pow(1-on/{R},2),1)':d=1:x='iw/2-(iw/zoom/2)':"
              f"y='max(0,min(ih-ih/zoom,(ih-ih/zoom)*0.30*(1-pow(1-min(on/90,1),2))))':s=1080x1920:fps={FPS}")
        mx=540
    else:
        n=F(b-a); vs=a-OFF[m][v]; k0,k1,cx=P[i]
        X0=int(min(max(2*cx-1080,0),156)); hx=2*cx-X0
        zexpr=f"{k0}+({k1}-{k0})*on/{n}"
        geom=(f"fps={FPS},scale=2316:3840:flags=lanczos,crop=2160:3840:{X0}:0,"
              f"zoompan=z='{zexpr}':d=1:x='max(0,min(iw-iw/zoom,{hx}-iw/zoom/2))':y='0':s=1080x1920:fps={FPS}")
        xx=min(max(hx-1080/k0,0),2160-2160/k0); mx=(hx-xx)*k0/2
    out=f'seg2/{i:02d}.mp4'; relight(i,geom,mx,out,vs,n)
    lst.append(f"file '{i:02d}.mp4'"); print(i,flush=True)
open('seg2/list.txt','w').write('\n'.join(lst)+'\n')
run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','seg2/list.txt','-c','copy','base.mp4'])
tl=[];T=23/FPS
for i,(m,v,a_,b_,z) in enumerate(SEG):
    n=F(b_)-F(a_) if i==0 else F(b_-a_)
    tl.append(dict(mic=m,video=v,a=a_,b=b_,n=n,t=T)); T+=n/FPS
json.dump(dict(hook=NI/FPS,hookframes=NI,tl=tl,total=T),open('tl.json','w'),indent=1)
print('total frames',round(T*FPS))
