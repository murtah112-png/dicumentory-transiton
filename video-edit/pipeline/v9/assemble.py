import subprocess,sys
from make import TL,TOTAL
def F(t): return int(round(t*30))
ins=[];parts=[];cur=0;base_trims=[]
for a,b,f in TL:
    if F(a)>cur: parts.append(('b',cur,F(a)))
    parts.append(('i',len(ins)+1,F(b)-F(a))); ins.append(f); cur=F(b)
if cur<TOTAL: parts.append(('b',cur,TOTAL))
nb=sum(1 for p in parts if p[0]=='b')
g=[f"[0:v]split={nb}"+''.join(f'[r{i}]' for i in range(nb))+';']
lab=[];k=0
for j,p in enumerate(parts):
    if p[0]=='b': g.append(f"[r{k}]trim=start_frame={p[1]}:end_frame={p[2]},setpts=PTS-STARTPTS[s{j}];"); k+=1
    else: g.append(f"[{p[1]}:v]trim=end_frame={p[2]},setpts=PTS-STARTPTS,settb=1/30,fps=30,format=yuv420p,setsar=1[s{j}];")
    lab.append(f'[s{j}]')
g.append(''.join(lab)+f"concat=n={len(parts)}:v=1:a=0,subtitles=caps.ass[v]")
open('assemble.txt','w').write('\n'.join(g))
out=sys.argv[1]
cmd=['ffmpeg','-y','-v','error','-i','base.mp4']+sum([['-i',f] for f in ins],[])+['-i','mix.wav','-filter_complex_script','assemble.txt',
 '-map','[v]','-map',f'{len(ins)+1}:a','-frames:v',str(TOTAL),'-c:v','libx264','-crf','16','-preset','medium','-profile:v','high','-pix_fmt','yuv420p',
 '-c:a','aac','-b:a','192k','-movflags','+faststart',out]
subprocess.run(cmd,check=True)
