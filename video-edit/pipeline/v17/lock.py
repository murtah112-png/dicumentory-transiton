import numpy as np,subprocess
from scipy.ndimage import median_filter,uniform_filter1d
a=np.load('frames_small.npy')               # (N,192,108,3)
N=len(a); W=[]
for f in a:
    p=f.reshape(-1,3); mx=p.max(1); mn=p.min(1); lum=p.mean(1)
    sel=(mx-mn<28)&(lum>110)                 # bright, near-neutral pixels = wall
    W.append(np.median(p[sel],0) if sel.sum()>200 else np.array([np.nan]*3))
W=np.array(W)
cuts=[0,45,906,915,1335,N]                   # intro | first take | hold | thanks | leaving
S=np.zeros_like(W)
for s,e in zip(cuts,cuts[1:]):
    w=W[s:e].copy()
    for c in range(3):
        x=w[:,c]; bad=np.isnan(x)
        if bad.all(): x[:]=np.nanmedian(W[:,c])
        elif bad.any(): x[bad]=np.interp(np.flatnonzero(bad),np.flatnonzero(~bad),x[~bad])
        x=median_filter(x,size=min(15,len(x)),mode='nearest'); x=uniform_filter1d(x,size=min(21,len(x)),mode='nearest'); w[:,c]=x
    S[s:e]=w
S[906:915]=S[905]                            # freeze-frame hold keeps previous value
target=np.sqrt(np.median(S[45:906],0)*np.median(S[915:],0))   # halfway between first take and user's graded takes
G=np.clip(target/S,0.75,1.35)
np.save('gains.npy',G)
print('target wall RGB',target.round(1))
for s in range(0,62,3): i=s*30; print('%2ds measured %s gain %s'%(s,S[i].round(0),G[i].round(3)))
