import numpy as np,wave
sr=48000;bpm=100;beat=60/bpm;bar=4*beat
TOTAL=1877/30-45/30+0.5
nb=int(np.ceil(TOTAL/bar))+1
N=int(sr*nb*bar);L=np.zeros(N);R=np.zeros(N);rng=np.random.default_rng(3)
def mtof(m):return 440*2**((m-69)/12)
def add(buf,start,sig,gain=1.0):
    i=int(start*sr)
    if i>=N:return
    j=min(N,i+len(sig));buf[i:j]+=sig[:j-i]*gain
def env(n,a,d,s,rl,dur):
    t=np.arange(n)/sr;e=np.minimum(1,t/a) if a>0 else np.ones(n)
    e=e*np.where(t<a,1,s+(1-s)*np.exp(-(t-a)/d))
    rel=t>dur;e[rel]*=np.exp(-(t[rel]-dur)/rl);return e
def keys(m,dur):
    n=int(sr*(dur+1.2));t=np.arange(n)/sr;f=mtof(m)
    s=sum(a*np.sin(2*np.pi*f*h*t*(1+0.0007*k)) for k,(h,a) in enumerate([(1,1),(2,.35),(3,.12),(4,.05)]))
    s+=0.6*np.sin(2*np.pi*f*1.003*t)
    trem=1+0.12*np.sin(2*np.pi*4.5*t)
    return s*env(n,.02,.9,.35,.35,dur)*trem*0.18
def pluck(m,dur=.4):
    n=int(sr*(dur+.3));t=np.arange(n)/sr;f=mtof(m)
    s=(2/np.pi)*np.arcsin(np.sin(2*np.pi*f*t))+.3*np.sin(4*np.pi*f*t)
    return s*np.exp(-t*7)*np.minimum(1,t/.004)*0.11
def bass(m,dur):
    n=int(sr*(dur+.15));t=np.arange(n)/sr;f=mtof(m)
    s=np.tanh(1.6*np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))
    return s*env(n,.008,.5,.7,.06,dur)*0.32
def kick():
    n=int(sr*.45);t=np.arange(n)/sr;ph=2*np.pi*(48*t+(110/22)*(1-np.exp(-22*t)))
    return np.sin(ph)*np.exp(-t*7)*0.9
def snare():
    n=int(sr*.3);t=np.arange(n)/sr;nz=rng.standard_normal(n);nz=nz-np.convolve(nz,np.ones(6)/6,'same')
    return (nz*np.exp(-t*20)*.35+np.sin(2*np.pi*185*t)*np.exp(-t*28)*.3)
def hat():
    n=int(sr*.08);t=np.arange(n)/sr;nz=rng.standard_normal(n);nz=nz-np.convolve(nz,np.ones(3)/3,'same')
    return nz*np.exp(-t*60)*.12
# progression: Cmaj7 Am7 Fmaj7 G6 -> voicings (midi)
chords=[[48,[60,64,67,71]],[45,[60,64,67,69]],[41,[57,60,64,65]],[43,[59,62,64,67]]]
arp_pat=[0,2,1,3,2,1,3,2]
K,S,H=kick(),snare(),hat()
for b in range(nb):
    t0=b*bar;root,v=chords[b%4]
    last=b>=nb-2;intro=b<1
    for m in v:
        sig=keys(m,bar*.95);add(L,t0,sig,1.0 if m%2 else .85);add(R,t0,sig,.85 if m%2 else 1.0)
    if not intro and not last:
        # bass: 1, 2.5(8th), 3
        for pos,dur,mm in [(0,beat*1.4,root),(beat*1.5,beat*.45,root),(beat*2,beat*1.4,root),(beat*3.5,beat*.45,root+7)]:
            s=bass(mm,dur);add(L,t0+pos,s);add(R,t0+pos,s)
        for k in range(8):
            sw=0.06*beat if k%2 else 0
            p=pluck(v[arp_pat[k]]+12);pan=.35+.3*(k%2)
            add(L,t0+k*beat/2+sw,p,1-pan+.3);add(R,t0+k*beat/2+sw,p,pan+.3)
        for k in (0,2.5) if b%2 else (0,2):
            add(L,t0+k*beat,K);add(R,t0+k*beat,K)
        for k in (1,3):
            add(L,t0+k*beat,S,.9);add(R,t0+k*beat,S,1)
        for k in range(8):
            sw=0.06*beat if k%2 else 0;g=1 if k%2==0 else .6
            add(L,t0+k*beat/2+sw,H,g*.7);add(R,t0+k*beat/2+sw,H,g)
    elif last and b==nb-2:
        s=bass(root,bar);add(L,t0,s);add(R,t0,s)
# simple warmth: lowpass-ish by one-pole, and soft reverb-ish echoes
def lp(x,a=.35):
    y=np.empty_like(x);acc=0.0
    # vectorized one-pole via scipy-free cumulative approach is hard; use FFT filter
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);X*=1/np.sqrt(1+(f/7000)**4);return np.fft.irfft(X,len(x))
L,R=lp(L),lp(R)
for d,g in [(.083,.18),(.137,.14),(.211,.1),(.29,.07)]:
    k=int(d*sr);L[k:]+=g*R[:-k];R[k:]+=g*L[:-k]
out=np.stack([L,R],1)[:int(TOTAL*sr)]
fo=int(3*sr);out[-fo:]*=np.linspace(1,0,fo)[:,None]
fi=int(.05*sr);out[:fi]*=np.linspace(0,1,fi)[:,None]
out/=np.max(np.abs(out))*1.05
w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out*32767).astype(np.int16).tobytes());w.close()
print('music',round(len(out)/sr,2),'s, bars',nb)
