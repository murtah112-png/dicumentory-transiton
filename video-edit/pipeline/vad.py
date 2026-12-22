import numpy as np,wave
def rd(b):
    w=wave.open(f'a/{b}.wav');return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
for b in ['c17df274','110695cf']:
    x=rd(b);h=160;n=len(x)//h;e=np.array([np.sqrt(np.mean(x[i*h:(i+1)*h]**2)) for i in range(n)])
    db=20*np.log10(e+1e-6);thr=np.percentile(db,90)-22
    sp=db>thr
    # merge: speech regions with gaps<0.25s merged
    regs=[];i=0
    while i<n:
        if sp[i]:
            j=i
            while j<n and sp[j]:j+=1
            regs.append([i/100,j/100]);i=j
        else:i+=1
    m=[]
    for r in regs:
        if m and r[0]-m[-1][1]<0.25:m[-1][1]=r[1]
        else:m.append(r)
    m=[r for r in m if r[1]-r[0]>0.08]
    print(b,'thr',round(thr,1),'dur',len(x)/16000)
    print(' '.join(f'{a:.2f}-{c:.2f}' for a,c in m))
    gaps=[(m[k][1],m[k+1][0]) for k in range(len(m)-1) if m[k+1][0]-m[k][1]>0.45]
    print('gaps>0.45:',' '.join(f'{a:.2f}->{c:.2f}({c-a:.2f})' for a,c in gaps))
