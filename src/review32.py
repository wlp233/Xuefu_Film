from master import *
from inspect_film import inspect_clip
encode('courtyard');p=TMP/'first32_4k.mp4';q=TMP/'first32.mp4';mux(names[:9],p)
subprocess.run([FF,'-y','-v','error','-nostdin','-i',str(p),'-vf','scale=1280:720:flags=lanczos+accurate_rnd:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','18','-threads','12','-c:a','copy','-movflags','+faststart','-metadata','title=风过一峰 · 前32秒工作样片',str(q)],check=True)
inspect_clip(q,1280,720,0,32)
