from film import *
import av, soundfile as sf, re, hashlib
from scipy import signal
def audio_metadata(p,offset=0,seconds=56):
 with av.open(p) as c:
  s=c.streams.audio[0];assert s.codec_context.name=='aac' and s.codec_context.sample_rate==48000 and s.codec_context.layout.name=='stereo';assert s.duration*s.time_base==seconds,(s.duration,s.time_base);vals=[];a=0
  for f in c.decode(s):
   assert f.pts==a,(f.pts,a);vals.append(f.to_ndarray());a+=f.samples
  actual=np.concatenate(vals,axis=1).T[:round(48000*seconds)];source=sf.read('audio/mix_56.wav',start=offset*48000,frames=48000*seconds,dtype='float32')[0]
  assert actual.shape==source.shape;L=actual[:,0];R=actual[:,1];assert np.isfinite(actual).all();assert np.max(abs(actual))<1.0;assert not np.allclose(L,R)
  delays=[];similarity=[]
  for a in range(0,seconds-1,4):
   x=actual[a*48000:(a+2)*48000,0];y=source[a*48000:(a+2)*48000,0];corr=signal.correlate(x,y,method='fft');samp=int(corr.argmax()-(len(x)-1));delays.append(samp);similarity.append(float(np.corrcoef(x,y)[0,1]))
  assert max(abs(i) for i in delays)<=1,(delays,similarity);assert min(similarity)>.957,similarity
 result=subprocess.run([FF,'-nostdin','-hide_banner','-nostats','-i',str(p),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True).stderr.decode('utf8',errors='replace');v=float(re.search(r'I: +([-0-9.]+) LUFS',result)[1]);t=float(re.search(r'Peak: +([-0-9.]+) dBFS',result)[1]);assert t<0 and -24<v<-10,(v,t)
 return dict(samples_per_channel=len(actual),sample_rate=48000,channels=2,codec='AAC-LC',max_sample_delay=max(abs(i) for i in delays),lowest_correlation=round(min(similarity),6),loudness_LUFS=v,true_peak_dBTP=t)
def video_metadata(p,width,height,offset=0,seconds=56):
 n=0;motion=[];avg=[];keyframes=[];last=None;sheet=[];selected={round((start[k]+int(count[k]/2)-1)-offset*30):k for k in names};times=[]
 with av.open(p) as c:
  assert len(c.streams.video)==1 and len(c.streams.audio)==1;s=c.streams.video[0];s.codec_context.thread_type='AUTO';s.codec_context.thread_count=9;assert s.codec_context.width==width and s.codec_context.height==height and s.average_rate==30;assert s.duration*s.time_base==seconds and s.frames==30*seconds and s.start_time==0;assert s.codec_context.name=='h264';assert s.codec_context.format.name=='yuv420p'
  for f in c.decode(s):
   assert f.pts*f.time_base*30==n,(p,n,f.pts,f.time_base);assert f.colorspace==1 and f.color_range==1;g=f.reformat(width=224,height=126,format='gray').to_ndarray();avg.append(float(g.mean()))
   if last is not None:motion.append(float(cv2.absdiff(last,g).mean()))
   if f.key_frame:keyframes.append(n)
   if n in selected:sheet.append(f.reformat(width=480,height=270,format='bgr24').to_ndarray())
   n+=1;last=g
  assert n==seconds*30,n;dark=[j for j,u in enumerate(avg) if u<5 or u>=249];flat=[j+1 for j,t in enumerate(motion) if t<.003];assert not [k for k in dark if 2<k<n-6],dark;assert len(flat)<3,flat;allkeys=sorted([m-offset*fps for m in start.values() if 0<=m-offset*fps<n]);assert set(allkeys).issubset(set(keyframes)),keyframes
 if sheet and len(sheet)%3==0:
  board=cv2.vconcat([cv2.hconcat(sheet[i:i+3]) for i in range(0,len(sheet),3)]);cv2.imwrite(str(TMP/(p.stem+'-cuts.jpg')),board,[cv2.IMWRITE_JPEG_QUALITY,92])
 return dict(frames=n,seconds=seconds,resolution=[width,height],codec='H.264 High',fps=30,colour='BT.709 limited',pixel_format='yuv420p',cuts_verified=len(allkeys),dark_frames=dark,repeated=flat,peak_changes=sorted([i+1 for i in range(len(motion)) if motion[i]>26]))
def inspect_clip(p,w,h,offset=0,length=56):
 checks={'video':video_metadata(p,w,h,offset,length),'audio':audio_metadata(p,offset,length)};checks['size_bytes']=p.stat().st_size
 with p.open('rb') as f:checks['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
 print(p.name,checks,flush=True);return checks
if __name__=='__main__':
 if '--test' in sys.argv:inspect_clip(TMP/'sequence_test.mp4',3840,2160,20,12)
 else:
  checks={p.name:inspect_clip(p,w,h) for p,w,h in [(VIDEO,3840,2160),(SMALL,1920,1080)]};(root/'logs'/'verification.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf-8')
