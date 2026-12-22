import subprocess,math,os
U='/root/.claude/uploads/fc32da69-0f1b-57bf-beb2-e2b66ec9ddf6/'
FPS=30
GRADE='eq=contrast=1.06:saturation=1.12:gamma=0.98,colorbalance=rm=0.03:bm=-0.03:rh=0.02:bh=-0.02,vignette=PI/5'
def run(c):
    r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode: print(' '.join(c)); print(r.stderr[-2000:]); raise SystemExit
def fr(x): return round(x*FPS)/FPS
# memo-time -> video sources (file, offset)
PARTS={
 'A':dict(memo='c17df274-ScreenRecording_12-09-2026_01-54-44_1.mov',start=1.935,end=64.1,
   src=[('76c2e5dd-IMG_2828.mov',1.935,22.353),('d68e21f1-IMG_2828.mov',21.779,42.0),('33358771-IMG_2828.mov',40.328,52.74),('a1a4d7b9-IMG_2828.mov',51.518,70.9)],
   gaps=[(11.49,11.95),(19.86,20.47),(22.19,22.76),(26.09,26.75),(40.08,40.85),(51.94,52.88),(54.74,55.71)],switch=[22.31,42.0,52.06]),
 'B':dict(memo='110695cf-ScreenRecording_12-10-2026_01-21-31_1.mp4',start=0.9,end=21.35,
   src=[('58ff3e4f-IMG_2828.mov',-2.291,12.317),('38bef373-IMG_2828.mov',8.081,23.826)],gaps=[(11.29,11.76)],switch=[11.41])}
pieces=[];zi=0
for name,p in PARTS.items():
    keep=[];s=p['start']
    for a,b in p['gaps']:keep.append((s,a+.12));s=b-.1
    keep.append((s,p['end']))
    for ka,kb in keep:
        # split at switch points
        cuts=[ka]+[w for w in p['switch'] if ka+0.05<w<kb-0.05]+[kb]
        zoom=1.0 if zi%2==0 else 1.14; zi+=1
        for a,b in zip(cuts,cuts[1:]):
            mid=(a+b)/2;f=[s for s in p['src'] if s[1]<=a+1e-3 and b<=s[2]+1e-3]
            if not f: f=[s for s in p['src'] if s[1]<=mid<=s[2]]
            pieces.append(dict(part=name,memo=p['memo'],file=f[0][0],vs=a-f[0][1],ms=a,d=b-a,zoom=zoom))
print(len(pieces),'pieces')
lst=open('seg/list.txt','w');T=0
# hook
H=3.67;Hf=fr(H)
run(['ffmpeg','-y','-v','error','-i',U+'1950cde0-IMG_2770.mov','-f','lavfi','-t',str(Hf),'-i','anullsrc=r=48000:cl=stereo','-t',str(Hf),
 '-filter_complex',f"[0:v]fps={FPS},scale=2160:3840,zoompan=z='1+0.18*(on/{int(Hf*FPS)})+0.25*pow(on/{int(Hf*FPS)},6)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps={FPS},{GRADE},setsar=1,format=yuv420p[v]",
 '-map','[v]','-map','1:a','-c:v','libx264','-crf','17','-preset','medium','-r',str(FPS),'-c:a','aac','-ar','48000','-b:a','192k','seg/000.mp4'])
lst.write("file '000.mp4'\n");T+=Hf
for i,pc in enumerate(pieces,1):
    d=fr(pc['d']);z=pc['zoom']
    W=math.ceil(1080*z/2)*2;Hh=math.ceil(1920*z/2)*2
    vf=f"fps={FPS},scale={W}:-2:flags=lanczos,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.40,{GRADE},setsar=1,format=yuv420p"
    # scale to cover: talking clips are 1080x1426 -> width must give height>=1920
    if True:
        vf=f"fps={FPS},scale=-2:{Hh}:flags=lanczos,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.35,{GRADE},setsar=1,format=yuv420p"
    out=f'seg/{i:03d}.mp4'
    run(['ffmpeg','-y','-v','error','-ss',f"{pc['vs']:.4f}",'-i',U+pc['file'],'-ss',f"{max(0,pc['ms']):.4f}",'-i',U+pc['memo'],'-t',f'{d:.4f}',
      '-map','0:v','-map','1:a','-vf',vf,'-af','aresample=48000,pan=stereo|c0=c0|c1=c0' ,'-c:v','libx264','-crf','17','-preset','medium','-r',str(FPS),
      '-c:a','aac','-ar','48000','-b:a','192k',out])
    lst.write(f"file '{i:03d}.mp4'\n");pc['t']=T;T+=d
lst.close()
print('total',round(T,2))
import json;json.dump(dict(pieces=pieces,hook=Hf,total=T),open('cuts.json','w'),indent=1)
