from base import *
import json,glob
CLIP=glob.glob(U+'1eae97c4-*')[0]
NI=186; S=57; M0=(NI-S)/FPS if False else 22/FPS   # mic time at cut = 22 frames
# intro: user's CapCut clip 0-6.2s, floor cropped (1.25x, top anchored)
Z=1.25; H=int(round(1920*Z/2))*2
run(['ffmpeg','-y','-v','error','-i',CLIP,'-an','-vf',
 f"fps={FPS},scale=-2:{H}:flags=lanczos,crop=1080:1920:(iw-1080)/2:0,{GRADE},setsar=1,format=yuv420p",
 '-frames:v',str(NI),'-c:v','libx264','-crf','15','-preset','fast','seg/i0.mp4'])
# seg 00 from cam at mic 0.7333 -> 3.5, same floor-hiding ramp
m,v,a,b,z=SEG[0]; a2=M0; n=F(b)-F(a)-22; vs=a2-OFF[m][v]; R=90
zB=f"if(lt(on,{R}),1+0.36*pow(1-on/{R},2),1)"
yB="max(0,min(ih-ih/zoom,(ih-ih/zoom)*0.30*(1-pow(1-min(on/90,1),2))))"
run(['ffmpeg','-y','-v','error','-ss',f'{vs:.4f}','-i',src(v),'-an','-vf',
 f"fps={FPS},scale=2316:3840:flags=lanczos,crop=2160:3840:(iw-2160)/2:0,"
 f"zoompan=z='{zB}':d=1:x='iw/2-(iw/zoom/2)':y='{yB}':s=1080x1920:fps={FPS},{GRADE},setsar=1,format=yuv420p",
 '-frames:v',str(n),'-c:v','libx264','-crf','15','-preset','fast','seg/00.mp4'])
L=[x for x in open('seg/list.txt').read().splitlines() if x not in ("file 'h0.mp4'","file 'h1.mp4'","file 'i0.mp4'")]
open('seg/list.txt','w').write("file 'i0.mp4'\n"+'\n'.join(L)+'\n')
run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','seg/list.txt','-c','copy','base.mp4'])
t=json.load(open('tl_v10.json'))
for s in t['tl']: s['t']+=S/FPS
t['hook']=NI/FPS; t['hookframes']=NI; t['total']+=S/FPS
json.dump(t,open('tl.json','w'),indent=1)   # seg0 keeps a=0 at t=164/30 for the voice (J-cut under the jacket shot)
print(t['tl'][0])
