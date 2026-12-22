import cv2,subprocess,numpy as np,json
from base import SEG,OFF,src
fc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
W,H=579,960  # cover-scaled (1158x1920)/2
res=[]
for i,(m,v,a,b,z) in enumerate(SEG):
    vs=a-OFF[m][v]
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(vs),'-t',str(b-a),'-i',src(v),'-vf',f'fps=4,scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True).stdout
    fr=np.frombuffer(r,np.uint8).reshape(-1,H,W); F=[]
    for g in fr:
        f=fc.detectMultiScale(g,1.1,5,minSize=(60,60))
        if len(f): x,y,w,h=max(f,key=lambda q:q[2]); F.append((x*2,y*2,w*2))
    F=np.array(F)
    if len(F): 
        med=np.median(F,0); res.append(dict(i=i,n=len(F),x=float(med[0]),y=float(med[1]),w=float(med[2])))
        print(i,v,len(fr),len(F),'face x%.0f y%.0f w%.0f (w %d-%d, ymin %d)'%(med[0],med[1],med[2],F[:,2].min(),F[:,2].max(),F[:,1].min()))
    else: print(i,v,'no face'); res.append(dict(i=i,n=0))
json.dump(res,open('faces.json','w'))
