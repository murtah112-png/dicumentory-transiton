import numpy as np,subprocess
G=np.load('gains.npy').astype(np.float32); W,H=1080,1920; fs=W*H*3
dec=subprocess.Popen(['ffmpeg','-v','error','-i','base_unlocked.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','base_locked.mp4'],stdin=subprocess.PIPE)
i=0
while True:
    b=dec.stdout.read(fs)
    if len(b)<fs: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
    g=G[min(i,len(G)-1)]
    # apply gain mostly to mids/highs so blacks stay black
    f=f*g
    enc.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes()); i+=1
enc.stdin.close(); enc.wait(); print('frames',i)
