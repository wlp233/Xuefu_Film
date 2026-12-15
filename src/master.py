from film import *
from concurrent.futures import ThreadPoolExecutor
from collections import deque
import csv
segments=TMP/'cuts';segments.mkdir(exist_ok=True);timing=TMP/'timing.csv'
def one_path(n):return segments/(n+'.mp4')
def source_complete(n):
 required=[imfile(n,f) for f in range(1,count[n]+1)]
 if n=='coda':required.append(imfile('moon',1))
 if n=='moon':required.extend([imfile('coda',count['coda']),imfile('stars',1)])
 if n=='stars':required.append(imfile('moon',count['moon']))
 return all(f.is_file() and f.stat().st_size>30000 for f in required)
def frames_ok(p,num):
 v=cv2.VideoCapture(str(p));ok=v.isOpened() and int(v.get(cv2.CAP_PROP_FRAME_COUNT))==num and round(v.get(cv2.CAP_PROP_FPS),4)==fps and v.get(cv2.CAP_PROP_FRAME_WIDTH)==W and v.get(cv2.CAP_PROP_FRAME_HEIGHT)==H;v.release();return ok
def grade_raw(n,f):
 a=finish(n,f);g=cv2.cvtColor(cv2.resize(a,(192,108),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY);return a,g
def encode(n,force=False):
 output=one_path(n);short=segments/(n+'.part.mp4');num=count[n]
 if not force and output.exists() and frames_ok(output,num) and output.stat().st_mtime>max([p.stat().st_mtime for p in [root/'src/film.py',*(imfile(n,i) for i in range(1,num+1))]]):print('Keep',output.name,flush=True);return
 assert source_complete(n),f'{n} has pending frames'
 # Each cut starts with a closed GOP and ends exactly on its own final presentation frame.
 args=[FF,'-y','-hide_banner','-nostdin','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s:v','3840x2160','-framerate',str(fps),'-i','pipe:0','-an','-filter_threads','3','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p','-c:v','libx264','-threads:v','12','-preset','medium','-crf','15.5','-maxrate','96M','-bufsize','130M','-profile:v','high','-level:v','5.1','-g','60','-bf','3','-x264-params','open-gop=0:aq-mode=3:aq-strength=0.82:scenecut=0:deblock=-1,-1:colorprim=bt709:transfer=bt709:colormatrix=bt709','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-video_track_timescale','30000','-movflags','+faststart',str(short)]
 t0=time.monotonic();print('Grade and encode',n,flush=True);stat=[];before=None;todo=deque();proc=subprocess.Popen(args,stdin=subprocess.PIPE,bufsize=2**26);threads=3 if n!='drone' else 2
 try:
  with ThreadPoolExecutor(max_workers=threads) as ex:
   for f in range(1,num+1):
    while len(todo)<5 and f+len(todo)<=num:todo.append(ex.submit(grade_raw,n,f+len(todo)))
    img,g=todo.popleft().result();assert img.nbytes==W*H*3;proc.stdin.write(memoryview(img).cast('B'));diff=float(cv2.absdiff(g,before).mean()) if before is not None else 0;stat.append([f,float(g.mean()),float(g.std()),diff]);before=g
    if f%45==0:print(n,f,num,round(time.monotonic()-t0,2),flush=True)
 finally:
  proc.stdin.close();rc=proc.wait()
 if rc!=0:raise RuntimeError((n,rc))
 if not frames_ok(short,num):raise RuntimeError('Unexpected frame count in '+n)
 subprocess.run([FF,'-v','error','-nostdin','-xerror','-threads','5','-i',str(short),'-an','-f','null','-'],check=True)
 assert short.resolve().parent==output.resolve().parent==segments.resolve() and short.stem==n+'.part' and output.stem==n and n in names;os.replace(short,output)
 (segments/(n+'.json')).write_text(json.dumps(stat),encoding='utf8');print('Verified',n,round(time.monotonic()-t0,2),'s',round(output.stat().st_size/2**20,1),'MiB',flush=True)
def metadata():return ['-metadata','title='+title,'-metadata','artist=风过一峰','-metadata','album=学府校区','-metadata','comment=3D campus reconstruction and animated night photography. Original music Zayton Morning Light at Xuefu. '+credit,'-metadata:s:a:0','language=zho','-metadata:s:a:0','title=刺桐晨光 · 学府 / 校园环境声']
def mux(ns=names,target=VIDEO):
 assert all(frames_ok(one_path(n),count[n]) for n in ns);todo=TMP/'edit.ffconcat';todo.write_text('ffconcat version 1.0\n'+''.join("file 'cuts/"+n+".mp4'\nduration "+'%.09f'%(count[n]/fps)+'\n' for n in ns),encoding='utf8');length=sum(count[n] for n in ns)/fps;print('Mux',len(ns),length)
 subprocess.run([FF,'-y','-v','warning','-nostdin','-f','concat','-safe','1','-i',str(todo),'-ss',str(start[ns[0]]/fps),'-i','audio/mix_56.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-t',str(length),'-video_track_timescale','30000','-movflags','+faststart']+metadata()+[str(target)],check=True)
 assert frames_ok(target,round(length*fps));print('Muxed',target.stat().st_size)
def mobile():
 subprocess.run([FF,'-y','-hide_banner','-v','warning','-nostdin','-i',str(VIDEO),'-map','0:v:0','-map','0:a:0','-map_metadata','0','-vf','scale=1920:1080:flags=lanczos+accurate_rnd:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads:v','20','-profile:v','high','-level:v','4.1','-preset','slow','-crf','17','-maxrate','14M','-bufsize','24M','-g','60','-force_key_frames',','.join('%.6f'%(start[k]/fps) for k in names),'-c:a','copy','-video_track_timescale','30000','-movflags','+faststart',str(SMALL)],check=True);print('Mobile',SMALL.stat().st_size)
if __name__=='__main__':
 cmd=sys.argv[1];ns=[k for k in sys.argv[2:] if k in names]
 if cmd=='encode':
  for n in ns or names:encode(n,'--force' in sys.argv)
 elif cmd=='ready':
  for n in names:
   if source_complete(n):encode(n)
 elif cmd=='master':
  for n in names:encode(n)
  mux();mobile()
 elif cmd=='test':mux(ns,TMP/'sequence_test.mp4')
 elif cmd=='mux':mux();mobile()
 elif cmd=='mobile':mobile()
