import numpy as np, wave, sys
sys.path.insert(0,'.')
from make import TL, SCENES, INS, END, TOTAL, RM
SR=48000; DUR=TOTAL/30; N=int(SR*DUR)
out=np.zeros((N,2),np.float32)
rng=np.random.default_rng(3)
def db(x): return 10**(x/20)
def place(sig,t,g,pan=0.0):
    i=int(t*SR); s=sig[:max(0,min(len(sig),N-i))]
    l=np.cos((pan+1)*np.pi/4); r=np.sin((pan+1)*np.pi/4)
    out[i:i+len(s),0]+=s*g*l*1.414; out[i:i+len(s),1]+=s*g*r*1.414
def norm(x): return x/np.max(np.abs(x))
def bp_noise(n,f0,f1,q=3):
    # sweeping band-pass via FFT-free state variable filter
    x=rng.standard_normal(n).astype(np.float32); y=np.zeros(n,np.float32)
    low=band=0.0
    for k in range(n):
        f=f0*(f1/f0)**(k/n); F=2*np.sin(np.pi*f/SR); hi=x[k]-low-band/q; band+=F*hi; low+=F*band; y[k]=band
    return y
def whoosh(d=0.45,up=True):
    n=int(d*SR); t=np.linspace(0,1,n)
    s=bp_noise(n,300,4000) if up else bp_noise(n,3500,300)
    env=np.sin(np.pi*t**0.7)**2
    return norm(s*env)
def pop():
    n=int(0.09*SR); t=np.arange(n)/SR
    f=900*np.exp(-t*40)+220; ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)*np.exp(-t*45)
    s[:200]+=rng.standard_normal(200)*np.linspace(1,0,200)*0.5
    return norm(s)
def click():
    n=int(0.12*SR); s=np.zeros(n)
    for st,ln,a in ((0,700,1.0),(int(0.055*SR),500,0.7)):
        s[st:st+ln]+=rng.standard_normal(ln)*np.exp(-np.arange(ln)/120)*a
    return norm(s)
def quindar():
    n=int(0.25*SR); t=np.arange(n)/SR
    s=np.sin(2*np.pi*2525*t); e=np.minimum(1,np.minimum(t/0.005,(0.25-t)/0.01))
    return s*e
def rocket(d):
    n=int(d*SR); t=np.linspace(0,1,n)
    x=rng.standard_normal(n).astype(np.float32)
    # rumble: low-pass
    y=np.zeros(n,np.float32); a=0.02; acc=0
    for k in range(n): acc+=a*(x[k]-acc); y[k]=acc
    crack=(rng.random(n)<0.004)*rng.standard_normal(n)*0.6
    hiss=bp_noise(n,800,2500,1.5)*0.25
    env=np.minimum(1,t/0.15)*np.minimum(1,(1-t)/0.35)
    return norm((norm(y)+crack+hiss)*env)
W=whoosh(); Wd=whoosh(0.35,False); Pp=pop(); Ck=click(); Q=quindar()
starts=[a for a,b,f in TL]
logos={a for a,b,k,*_ in INS if k=='logo'}
for a in starts:
    if a in logos: continue
    place(W,a-0.18,db(-17))
for a in logos:
    place(Q,a,db(-26)); place(Pp,a+0.02,db(-15))
k=0
for sc in SCENES:
    for id_,at in sc[4]:
        place(Pp if k%2==0 else Ck, at+0.03, db(-16 if k%2==0 else -18), pan=(-0.3 if k%2 else 0.3)); k+=1
place(rocket(1.5),RM(20.10),db(-14))
place(rocket(1.8),END[1]-0.05,db(-15))
# whoosh back to face after long collage blocks
for b in [sc[2] for sc in SCENES if sc[0] in (2,3,4,6)]: place(Wd,b-0.12,db(-22))
pk=np.max(np.abs(out)); print('peak dBFS',20*np.log10(pk))
o=(np.clip(out,-1,1)*32767).astype('<i2')
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(o.tobytes()); w.close()
