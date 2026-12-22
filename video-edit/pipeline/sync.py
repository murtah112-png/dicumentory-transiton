import numpy as np,wave,sys
def rd(b):
    w=wave.open(f'a/{b}.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32);return x/32768
def gcc(seg,ref,sr=16000):
    n=1<<int(np.ceil(np.log2(len(seg)+len(ref))))
    A=np.fft.rfft(ref,n);B=np.fft.rfft(seg,n);R=A*np.conj(B);R/=np.abs(R)+1e-9
    c=np.fft.irfft(R,n);k=np.argmax(c);peak=c[k];conf=peak/(np.std(c)+1e-12)
    lag=k if k<n//2 else k-n
    return lag/sr,conf
refs=['c17df274','110695cf']
for s in ['58ff3e4f','38bef373','76c2e5dd','d68e21f1','33358771','a1a4d7b9','1950cde0']:
    x=rd(s);print(s,f'{len(x)/16000:5.1f}s',' | '.join(f'{r}: off {o:7.3f}s conf {c:5.1f}' for r in refs for o,c in [gcc(x,rd(r))]))
