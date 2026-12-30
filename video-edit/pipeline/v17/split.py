# First IAC insert (3.60-5.40): conference main stage only, full screen (no split, no selfie; floor intro of clip skipped)
import subprocess
SRC='/root/.claude/uploads/fc32da69-0f1b-57bf-beb2-e2b66ec9ddf6/287a8c53-VIDEO-2026-12-10-22-22-27.mp4'
N=54
subprocess.run(['ffmpeg','-y','-v','error','-ss','3.6','-i',SRC,'-an','-vf',
  'fps=30,scale=1080:1920:flags=lanczos,eq=saturation=1.05,setsar=1,format=yuv420p',
  '-frames:v',str(N),'-c:v','libx264','-crf','14','-preset','fast','br/p_00.mp4'],check=True)
