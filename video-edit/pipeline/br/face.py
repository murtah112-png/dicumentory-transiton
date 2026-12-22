import cv2,subprocess,numpy as np,json
W,H=360,640;fps=10
p=subprocess.Popen(['ffmpeg','-v','error','-ss','6.1','-i','/home/user/video-edit/IAC2026_edit_by_Claude_v3_music.mp4','-vf',f'fps={fps},scale={W}:{H},format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
fc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
pc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_profileface.xml')
out=[];i=0
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H:break
    g=np.frombuffer(b,np.uint8).reshape(H,W)
    f=fc.detectMultiScale(g,1.1,5,minSize=(50,50))
    if len(f)==0: f=pc.detectMultiScale(g,1.1,5,minSize=(50,50))
    if len(f)==0: f=pc.detectMultiScale(cv2.flip(g,1),1.1,5,minSize=(50,50)); f=[(W-x-w,y,w,h) for x,y,w,h in f]
    t=round(6.1+i/fps,2)
    if len(f): x,y,w,h=max(f,key=lambda r:r[2]); out.append((t,int(x),int(y),int(w)))
    else: out.append((t,None,None,None))
    i+=1
json.dump(out,open('faces.json','w'))
bad=[o for o in out if o[1] is None or o[1]<8 or o[1]+o[3]>W-8]
# merge
seg=[];
for o in bad:
    if seg and o[0]-seg[-1][1]<=0.35: seg[-1][1]=o[0]
    else: seg.append([o[0],o[0]])
for s in seg:
    if s[1]-s[0]>=0.2: print(f"{s[0]:6.1f}-{s[1]:6.1f}")
