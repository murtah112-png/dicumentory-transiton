from plan import *
import numpy as np,wave
SR=48000
MIC={'e6c11e34':('01e27c91',5.304),'7611a787':('7df74609',-0.666),'477a555b':('e1670a72',0.0215)}  # video = mic + off
out=np.zeros(int(TOTAL/FPS*SR)+SR,np.float32); fd=int(.012*SR)
for p in L:
    if p['clip']=='HOLD': continue
    m,off=MIC[p['clip']]; ms=p['a']-off
    n=int(round((p['n']+(9 if p['clip']=='e6c11e34' else 0))/FPS*SR))
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{ms:.4f}','-i',src(m),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)[:n].copy()
    x[:fd]*=np.linspace(0,1,fd); x[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))
    i=int(round(p['f0']/FPS*SR)); out[i:i+len(x)]+=x
o=(np.clip(out,-1,1)*32767).astype('<i2')
w=wave.open('vo_mic.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(o.tobytes());w.close()
# sync check vs camera voice track
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
a=rd('vo_mic.wav'); b=rd('vo_raw.wav')
for s in (3,15,27,35,42,50,58):
    x=a[s*16000:(s+3)*16000]; y=b[s*16000:(s+3)*16000]; N=len(x)*2
    X=np.fft.rfft(x,N);Y=np.fft.rfft(y,N);R=X*np.conj(Y);c=np.fft.irfft(R/(np.abs(R)+1e-9),N); c=np.concatenate([c[-800:],c[:800]])
    print('t=%d lag %.1f ms'%(s,(np.argmax(c)-800)/16))
