import sys,json
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8')
out={}
for b in sys.argv[1:]:
    segs,info=m.transcribe((__import__('numpy').frombuffer(__import__('subprocess').run(['ffmpeg','-v','error','-i',f'a/{b}.wav','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,dtype='float32')),word_timestamps=True,language='en',vad_filter=False)
    S=[]
    for s in segs: S.append({'s':round(s.start,2),'e':round(s.end,2),'t':s.text,'w':[(round(w.start,2),round(w.end,2),w.word) for w in s.words]})
    out[b]=S
    print('==',b);[print(f"{x['s']:6.2f}-{x['e']:6.2f} {x['t']}") for x in S]
json.dump(out,open('tr.json','w'))
