import numpy as np,wave
sr=48000;L=113/30;tail=2.0;N=int(sr*(L+tail));t=np.arange(N)/sr;x=np.zeros(N)
rng=np.random.default_rng(7)
m=t<L;u=np.clip(t/L,0,1)
# rising dark drone
f=50*2**(2.0*u**1.6);ph=2*np.pi*np.cumsum(f)/sr
drone=(np.sin(ph)+.5*np.sin(2.01*ph)+.25*np.sin(3.02*ph))*(0.15+0.85*u**2)*m
# noise swell (lowpassed, opening up)
n=rng.standard_normal(N);lp=np.zeros(N);a=0
for i in range(N):
    k=.01+.25*min(1,t[i]/L)**2;a+=(n[i]-a)*k;lp[i]=a
swell=lp*(u**3)*m*1.4
# heartbeat accelerating
hb=np.zeros(N);tt=0.15;gap=.62
while tt<L-.1:
    for d,amp in ((0,1),(.16,.7)):
        s=tt+d;i=int(s*sr);seg=np.arange(int(.18*sr));env=np.exp(-seg/sr*28)
        w=np.sin(2*np.pi*(55+40*np.exp(-seg/sr*40))*seg/sr)*env*amp*(0.5+0.5*tt/L)
        hb[i:i+len(w)]+=w[:N-i]
    tt+=gap;gap=max(.24,gap*.8)
# impact at L
it=np.clip(t-L,0,None);im=t>=L
boom=np.sin(2*np.pi*(38+70*np.exp(-it*6))*it)*np.exp(-it*3.2)*im
hit=rng.standard_normal(N)*np.exp(-it*14)*im*.5
x=drone*.55+swell*.45+hb*.9+boom*1.1+hit
x/=np.max(np.abs(x))*1.12
x[-int(.05*sr):]*=np.linspace(1,0,int(.05*sr))
st=np.stack([x,x],1)
w=wave.open('riser.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((st*32767).astype(np.int16).tobytes());w.close()
print('ok',N/sr)
