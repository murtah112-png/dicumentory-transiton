from base import *
import json
# Part A: jacket on wall, source 0.3-6.0 -> 107 frames, floor cropped (zoom>=1.32, top-anchored), accelerating push-in
N=107; A0,A1=0.3,6.0; sp=(A1-A0)/(N/FPS)
zA=f"1.32*(1+0.16*(on/{N})+0.20*pow(on/{N},6))"
yA=f"max(0,min(ih-ih/zoom,0.36*ih-ih/zoom/2))"
run(['ffmpeg','-y','-v','error','-ss',str(A0),'-t',str(A1-A0+0.3),'-i',src('318f'),'-an','-vf',
 f"setpts=(PTS-STARTPTS)/{sp:.5f},fps={FPS},scale=2316:3840:flags=lanczos,crop=2160:3840,"
 f"zoompan=z='{zA}':d=1:x='iw/2-(iw/zoom/2)':y='{yA}':s=1080x1920:fps={FPS},{GRADE},setsar=1,format=yuv420p",
 '-frames:v',str(N),'-c:v','libx264','-crf','15','-preset','fast','seg/h0.mp4'])
# Part B: walk-in (segment 00) with zoom easing 1.36 -> 1.0 over first 2.0s so the floor stays out
m,v,a,b,z=SEG[0]; n=F(b-a); vs=a-OFF[m][v]; R=90
zB=f"if(lt(on,{R}),1+0.36*pow(1-on/{R},2),1)"
yB="max(0,min(ih-ih/zoom,(ih-ih/zoom)*0.30*(1-pow(1-min(on/90,1),2))))"
run(['ffmpeg','-y','-v','error','-ss',f'{vs:.4f}','-i',src(v),'-an','-vf',
 f"fps={FPS},scale=2316:3840:flags=lanczos,crop=2160:3840:(iw-2160)/2:0,"
 f"zoompan=z='{zB}':d=1:x='iw/2-(iw/zoom/2)':y='{yB}':s=1080x1920:fps={FPS},{GRADE},setsar=1,format=yuv420p",
 '-frames:v',str(n),'-c:v','libx264','-crf','15','-preset','fast','seg/00.mp4'])
L=open('seg/list.txt').read().splitlines(); L=[x for x in L if x!="file 'h1.mp4'"]
open('seg/list.txt','w').write('\n'.join(L)+'\n')
run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','seg/list.txt','-c','copy','base.mp4'])
