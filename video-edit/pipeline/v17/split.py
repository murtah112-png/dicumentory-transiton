# First IAC insert (3.60-5.40): split screen. Top = main stage, bottom = my selfie reaction from the end of the clip (6.6-7.6 s)
import subprocess
SRC='/root/.claude/uploads/fc32da69-0f1b-57bf-beb2-e2b66ec9ddf6/287a8c53-VIDEO-2026-12-10-22-22-27.mp4'
N=54; D=N/30; H=956
half=lambda c:"fps=30,scale=1080:1920:flags=lanczos,crop=1080:%d:0:(ih-%d)*%s,eq=saturation=1.05"%(H,H,c)
fc=(f"[0:v]trim=3.6:{3.6+D},setpts=PTS-STARTPTS,{half(0.45)}[top];"
    f"[0:v]trim=6.6:7.6,setpts=(PTS-STARTPTS)*{D/1.0:.4f},{half(0.15)}[bot];"
    f"color=c=0x2DCDE6:s=1080x8:r=30:d={D}[line];"
    f"[top][line][bot]vstack=3,setsar=1,format=yuv420p[v]")
subprocess.run(['ffmpeg','-y','-v','error','-i',SRC,'-filter_complex',fc,'-map','[v]','-frames:v',str(N),
                '-c:v','libx264','-crf','14','-preset','fast','br/p_00.mp4'],check=True)
