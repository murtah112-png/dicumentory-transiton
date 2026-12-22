import numpy as np,subprocess,json,wave,os
from base import SEG,MIC,F,FPS,src
SR=48000
def load(i):
    r=subprocess.run(['ffmpeg','-v','error','-i',src(i),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True)
    return np.frombuffer(r.stdout,np.float32)
A={m:load(f) for m,f in MIC.items()}
tl=json.load(open('tl.json'))
N=int(round(tl['total']*SR))+SR*3
out=np.zeros(N,np.float32); fd=int(.008*SR)
for s,(m,v,a,b,z) in zip(tl['tl'],SEG):
    n=int(round(s['n']/FPS*SR)); i0=int(round(a*SR)); x=np.concatenate([np.zeros(max(0,-i0),np.float32),A[m][max(0,i0):max(0,i0)+n+min(0,i0)]])[:n].copy()
    if len(x)<n: x=np.pad(x,(0,n-len(x)))
    x[:fd]*=np.linspace(0,1,fd); x[-fd:]*=np.linspace(1,0,fd)
    i=int(round(s['t']*SR)); out[i:i+n]+=x
o=(np.clip(out,-1,1)*32767).astype('<i2')
w=wave.open('vo_raw.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(o.tobytes());w.close()
# word timeline
d=json.load(open('../n/tr_new.json')); words=[]
for s,(m,v,a,b,z) in zip(tl['tl'],SEG):
    W=d[MIC[m]]; W=W['words'] if isinstance(W,dict) else W
    flat=[tuple(x) for seg in W for x in seg['w']]
    for ws,we,t in flat:
        mid=(ws+we)/2
        if a<=mid<b: words.append([round(s['t']+ws-a,3),round(s['t']+we-a,3),t])
json.dump(dict(final=[dict(s=words[0][0],e=words[-1][1],t='',w=words)]),open('words.json','w'))
print(len(words),'words'); print(' '.join(w[2] for w in words))
