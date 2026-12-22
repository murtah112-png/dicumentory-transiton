import subprocess,json,os
U='/root/.claude/uploads/fc32da69-0f1b-57bf-beb2-e2b66ec9ddf6/'
def src(i): return U+[f for f in os.listdir(U) if f.startswith(i)][0]
FPS=30
def F(t): return int(round(t*FPS))
GRADE="curves=master='0/0 0.25/0.29 0.5/0.56 0.8/0.84 1/1',eq=saturation=1.10:gamma=1.04,colorbalance=rm=0.04:gm=0.01:bm=-0.03:rh=0.02:bh=-0.02,vignette=PI/6"
def run(c): subprocess.run(c,check=True)
# mic offset per video: video time = mic - off
OFF={'f421':{'318f':-10.163,'f353':2.742},'d059':{'f353':-13.780,'17a1':2.608},'b9cf':{'6351':-10.663,'6d49':6.499},
     '37f9':{'5c11':-5.393,'53a1':11.676},'beb3':{'53a1':-5.316,'2fd7':5.346}}
MIC={'f421':'f421f8b6','d059':'d0597004','b9cf':'b9cf8510','37f9':'37f93891','beb3':'beb30c16'}
# (mic, video, mic_a, mic_b, zoom)
SEG=[('f421','318f',0.0,3.50,1.00),('f421','f353',3.50,7.52,1.12),
     ('d059','f353',-0.30,3.72,1.00),('d059','17a1',3.72,10.50,1.00),
     ('b9cf','6351',1.24,7.40,1.10),('b9cf','6d49',7.40,13.70,1.00),
     ('37f9','5c11',-0.30,8.09,1.00),('37f9','5c11',8.37,12.20,1.16),('37f9','53a1',12.20,14.70,1.04),
     ('beb3','53a1',1.48,6.30,1.00),('beb3','2fd7',6.30,15.30,1.10)]
if __name__=='__main__':
    os.makedirs('seg',exist_ok=True)
    lst=open('seg/list.txt','w')
    # hook: 318f 0-6 @4x, 6-HS @2x
    HS=10.163
    h1=F(6/4); h2=F((HS-6)/2)
    for k,(a,b,sp,n) in enumerate([(0,6,4,h1),(6,HS,2,h2)]):
        run(['ffmpeg','-y','-v','error','-ss',str(a),'-t',str(b-a+0.2),'-i',src('318f'),'-an','-vf',
             f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=-2:1920:flags=lanczos,crop=1080:1920,{GRADE},setsar=1,format=yuv420p",
             '-frames:v',str(n),'-c:v','libx264','-crf','15','-preset','fast',f'seg/h{k}.mp4'])
        lst.write(f"file 'h{k}.mp4'\n")
    T=(h1+h2)/FPS; tl=[]
    for i,(m,v,a,b,z) in enumerate(SEG):
        n=F(b-a); vs=a-OFF[m][v]; H=int(round(1920*z/2))*2
        run(['ffmpeg','-y','-v','error','-ss',f'{vs:.4f}','-i',src(v),'-an','-vf',
             f"fps={FPS},scale=-2:{H}:flags=lanczos,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.30,{GRADE},setsar=1,format=yuv420p",
             '-frames:v',str(n),'-c:v','libx264','-crf','15','-preset','fast',f'seg/{i:02d}.mp4'])
        lst.write(f"file '{i:02d}.mp4'\n"); tl.append(dict(mic=m,video=v,a=a,b=b,n=n,t=T)); T+=n/FPS
        print(i,m,v,round(T,2),flush=True)
    lst.close()
    run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','seg/list.txt','-c','copy','base.mp4'])
    json.dump(dict(hook=(h1+h2)/FPS,hookframes=h1+h2,tl=tl,total=T),open('tl.json','w'),indent=1)
    print('total',T)
