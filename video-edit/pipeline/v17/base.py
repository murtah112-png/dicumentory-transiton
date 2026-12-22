from plan import *
SH="unsharp=5:5:0.35"
lst=[]
# intro: daylight walk-in to the jacket (IMG_2937, HDR->SDR), 2.1-6.1 s at ~2.67x, floor cropped + accelerating push-in
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
zA=f"1.5*(1+0.10*(on/{NI})+0.28*pow(on/{NI},4))"
run(['ffmpeg','-y','-v','error','-ss','2.1','-t','4.0','-i',src('ca5d6cb8'),'-an','-vf',
 f"{TM},setpts=(PTS-STARTPTS)/2.6667,fps={FPS},scale=2160:3840:flags=lanczos,"
 f"zoompan=z='{zA}':d=1:x='max(0,min(iw-iw/zoom,0.48*iw-iw/zoom/2))':y='max(0,min(ih-ih/zoom,0.31*ih-ih/zoom/2))':s=1080x1920:fps={FPS},{GRADE},{SH},setsar=1,format=yuv420p",
 '-frames:v',str(NI),'-c:v','libx264','-crf','15','-preset','fast','seg/i0.mp4']); lst.append('i0.mp4')
SUB={'7611a787':('29a350a1',-0.595),'477a555b':('88cf350d',-0.833)}   # user's re-exported takes (same audio, offset measured)
for k,p in enumerate(L):
    if p['clip']=='HOLD': continue
    clip,a=p['clip'],p['a']; pre=''
    if clip in SUB:
        clip,o=SUB[clip]; a=a+o
        if a<0: pre=f'tpad=start_mode=clone:start_duration={-a:.4f},'; a=0.0
    n=p['n']+(9 if p['clip']=='e6c11e34' else 0)
    if p['clip']=='e6c11e34':
        geo="scale=1536:1920:flags=lanczos,crop=1080:1920,eq=gamma=1.45:saturation=0.97"   # 720x900 -> cover 9:16, matched to IMG_2955 brightness
        extra=f",{SH},tpad=stop_mode=clone:stop_duration=1"
    else:
        z=p['z']; W=int(round(1080*z/2))*2; H=int(round(1920*z/2))*2
        geo=f"scale={W}:{H}:flags=lanczos,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.25"; extra=",unsharp=5:5:0.2"
    run(['ffmpeg','-y','-v','error','-ss',f"{a:.4f}",'-i',src(clip),'-an','-vf',
         f"fps={FPS},{pre}{geo},{GRADE}{extra},setsar=1,format=yuv420p",'-frames:v',str(n),'-c:v','libx264','-crf','15','-preset','fast',f'seg/{k}.mp4'])
    lst.append(f'{k}.mp4'); print(k,flush=True)
open('seg/list.txt','w').write(''.join(f"file '{x}'\n" for x in lst))
run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','seg/list.txt','-c','copy','base.mp4'])
