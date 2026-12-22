from plan import *
import numpy as np,wave
SR=48000
out=np.zeros(int(TOTAL/FPS*SR)+SR,np.float32); fd=int(.012*SR)
for p in L:
    if p['clip']=='HOLD': continue
    n=int(round(p['n']/FPS*SR))
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f"{p['a']:.4f}",'-i',src(p['clip']),'-map','0:a:0','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)[:n].copy()
    x[:fd]*=np.linspace(0,1,fd); x[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))
    i=int(round(p['f0']/FPS*SR)); out[i:i+len(x)]+=x
o=(np.clip(out,-1,1)*32767).astype('<i2')
w=wave.open('vo_raw.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(o.tobytes());w.close()
# words
d=json.load(open('../n2/tr_n2.json')); words=[]
FIX={'vortazla':'Murtaza','wandering':'volunteering','226':'2026','tupitak':'TÜBİTAK','interest':'interested'}
for p in L:
    if p['clip']=='HOLD': continue
    W=[x for s in d[p['clip']] for x in s['w']]
    for k,(ws,we,t) in enumerate(W):
        if not (p['a']-0.2<=ws<p['b']): continue
        ws=max(ws,p['a'])
        core=t.strip().strip('.,').lower()
        if core in FIX: t=' '+FIX[core]+(t.strip()[-1] if t.strip()[-1] in ',.' else '')
        words.append([round(T(p['clip'],ws),3),round(min(T(p['clip'],we),p['f0']/FPS+p['n']/FPS),3),t])
# script fixes: "that my so many" -> "done by so many"; "see that experiences" -> "see the experiences"
for i in range(len(words)-2):
    if words[i][2].strip()=='that' and words[i+1][2].strip()=='my' and words[i+2][2].strip()=='so': words[i][2]=' done'; words[i+1][2]=' by'
    if words[i][2].strip()=='see' and words[i+1][2].strip()=='that' and words[i+2][2].strip().startswith('experiences'): words[i+1][2]=' the'
for w in words:
    if w[2].strip()=='year': w[2]=' year.'
words=[w for w in words if w[2].strip().lower() not in ('okay,','not','bad')]
json.dump(dict(final=[dict(s=words[0][0],e=words[-1][1],t='',w=words)]),open('tr_final.json','w'))
print(len(words)); print(' '.join('%s@%.2f'%(w[2].strip(),w[0]) for w in words))
