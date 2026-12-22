import json
W=[list(w) for s in json.load(open('tr_final.json'))['final'] for w in s['w']]
fix={'murtozla':'MURTAZA','vortaza':'MURTAZA','tupitak':'TÜBİTAK','dubitak':'TÜBİTAK'}
out=[]
for i,(a,b,t) in enumerate(W):
    t=t.strip()
    core=t.strip('.,?!').lower()
    if core=='poland' and out and out[-1][2].startswith('POLAND'):  # duplicated word from recognizer
        out[-1][2]='POZNAŃ'; out[-1][3]=False
        out.append([a,b,'POLAND',True]); continue
    T=fix.get(core, t.strip('.?!').upper().replace('I','I'))
    if core in fix and t[-1] in ',.': T+=t[-1] if t[-1]==',' else ''
    out.append([a,b,T,t[-1] in '.,?!'])
M=[]
for w in out:
    if M and (w[2].startswith('-') or (M[-1][2]=='IAC' and w[2][:2]=='20')):
        M[-1][2]+=('' if w[2].startswith('-') else ' ')+w[2]; M[-1][1]=w[1]; M[-1][3]=w[3]
    else: M.append(w)
for w in M: w[2]=w[2].rstrip(',')
out=M
chunks=[];cur=[]
for w in out:
    if cur and (len(cur)==3 or len(' '.join(x[2] for x in cur+[w]))>16 or w[0]-cur[-1][1]>0.35 or cur[-1][3]): chunks.append(cur);cur=[]
    cur.append(w)
chunks.append(cur)
def ts(x):
    h=int(x//3600);m=int(x%3600//60);s=x%60;return f"{h}:{m:02d}:{s:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,2,60,60,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[]
for ci,c in enumerate(chunks):
    nxt=chunks[ci+1][0][0] if ci+1<len(chunks) else c[-1][1]+0.6
    end=min(c[-1][1]+0.3,nxt)
    for k,w in enumerate(c):
        a=w[0] if k else c[0][0]
        b=c[k+1][0] if k+1<len(c) else end
        txt=' '.join((r'{\c&HE6CD2D&}'+x[2]+r'{\c&HFFFFFF&}') if j==k else x[2] for j,x in enumerate(c))
        pop=r'{\fscx88\fscy88\t(0,90,\fscx100\fscy100)}' if k==0 else ''
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{pop}{txt}")
open('caps.ass','w').write(hdr+'\n'.join(ev)+'\n')
for c in chunks: print(f"{c[0][0]:6.2f} "+' '.join(x[2] for x in c))
