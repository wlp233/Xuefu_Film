"""Wind over Yifeng. 56 s stereo, 48 kHz. Render from the project root."""
from pathlib import Path
import os,sys,math,json,re
from fractions import Fraction
import numpy as np, soundfile as sf
from scipy import signal as sig
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from functools import lru_cache
root=Path(__file__).resolve().parents[1];au=root/'audio';S=48000;N=S*56;ts=np.arange(N)/S;pi=np.pi;R=np.random.default_rng(1529)
def db(x):return 10**(x/20)
def level(x):return 20*np.log10(max(np.sqrt(np.mean(x*x)),1e-12))
def peak(x):return 20*np.log10(max(abs(x).max(),1e-12))
def scale(x,v):return x*db(v-peak(x))
def sam(d):return np.arange(round(d*S))/S
def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def window(t,a=.016,r=.045):return ease(t/max(a,.00001))*ease((t[-1]-t)/max(r,.00001))
def filt(x,band,mode='bandpass',k=3):return sig.sosfilt(sig.butter(k,band,mode,fs=S,output='sos'),x,axis=0)
def noise(t,a=192,b=1800):
 n=filt(R.normal(size=len(t)),[a,b]);return n/(1e-12+n.std())
def sin(f,t,phase=0):return np.sin(2*pi*f*t+phase)
def osc(hz):return np.sin(np.cumsum(hz)*(2*pi/S))
def envelope(t,pts):return np.interp(t,*zip(*pts))
def pan(x,p):return np.stack([x*np.cos((1+p)*pi/4),x*np.sin((1+p)*pi/4)],1)
fx=np.zeros((N,2));send=np.zeros((N,2));inside=np.zeros((S*6,2));music=np.zeros((N,2));score,sr=sf.read(au/'music/music.wav');assert sr==S and score.shape==(S*48,2);music[:len(score)]=score;log=[]
def add(t,x,v,p=0,reverb=.16,tag='',room=False):
 i=round(t*S);d=min(len(x),N-i);p=np.clip(p,-1,1);src=pan(scale(x,v),p)[:d];fx[i:i+d]+=src;send[i:i+d]+=src*reverb
 if room:inside[i-20*S:i-20*S+d]+=src*.58
 if tag:log.append([round(t,4),tag,round(v,1)])
def room_ir(rt,lo,hi,delay,refs):
 t=sam(rt*1.14);env=np.exp(-6.91*t/rt)*ease((t-delay)/.014);out=[]
 for ch in range(2):
  ir=noise(t,lo,hi)*env;ir*=.84/np.sqrt(np.sum(ir*ir))
  for dt,g in refs:ir[max(0,round((dt+R.uniform(-.0018,.0018))*S))]+=g
  out.append(ir)
 return np.array(out).T
def verb(x,rt=1.7,lo=150,hi=5000,delay=.032,refs=((.028,.31),(.071,.21),(.123,.15))):
 ir=room_ir(rt,lo,hi,delay,refs);return np.stack([sig.oaconvolve(x[:,k]*.73+x[:,1-k]*.27,ir[:,k])[:len(x)] for k in range(2)],1)
# Wind on the two microphones and a slower, separate layer of rustling leaves.
for ch in range(2):
 for j,(lo,hi,rms) in enumerate([(68,389,-41),(271,2350,-45),(2423,8030,-49)]):
  air=noise(ts,lo,hi);amp=np.interp(ts,np.linspace(0,56,88+61*j),R.uniform(.53,1.4,88+61*j));amp=uniform_filter1d(amp,7515)
  gain=envelope(ts,[(0,.34),(.78,1.25),(3.5,.82),(5.25,1.7),(5.8,.65),(8,.66),(11,.75),(13,.98),(14.4,1.19),(16,.8),(18,.94),(19.78,.76),(20.21,.22),(22,.077),(24.5,.082),(26,.13),(27.92,.45),(30.9,.23),(32,1.21),(33.8,1.84),(36,.532),(37,.241),(38.5,.33),(39.6,1.42),(42.8,1.73),(44.4,.88),(47,.7),(49,.4),(53,.191),(56,0)])
  fx[:,ch]+=db(rms)*air*amp*gain
# Short dawn bird phrases with distinct stereo perspectives.
def birds(start,key,p,volume,shape):
 for j,(dt,d,curve) in enumerate(shape):
  t=sam(d);a=t/d;f0=key*R.uniform(.95,1.052);f=f0*np.interp(a,np.linspace(0,1,len(curve)),curve)*(1+.009*sin(38,t)+.004*sin(57,t));tone=.93*osc(f)+.082*osc(f*2)+noise(t,3400,6400)*.022;env=window(t,.021,.038)*(.894+.106*sin(13,t))
  add(start+dt,tone*env,volume+R.uniform(-3,1),p,.51,'林间鸟鸣' if not j else '')
phrases=[[(0,.122,[.69,1.02,1.19,.95]),(.162,.217,[1.12,1.08,.968,.68,.77]),(.47,.115,[.97,1.23,1.07])],[(0,.128,[.84,1.051,1.16]),(.187,.09,[.898,1,.937]),(.325,.184,[1,.85,1.02,.89]),(.63,.183,[.844,.962,.799])]]
for i,(start,f,p,v) in enumerate([(.493,2668,-.57,-26),(1.569,3084,.67,-32),(3.41,2371,-.37,-29.5),(6.05,2917,.54,-26.3),(8.37,2506,-.71,-31),(12.273,2644,.4,-30.4),(14.79,2134,.65,-29),(17.537,2611,-.69,-31),(23.566,2700,.71,-37),(30.301,2768,-.63,-32),(43.354,2186,.29,-32),(45.249,2315,-.78,-26),(46.637,2670,.63,-34)]):birds(start,f,p,v,phrases[i%2])
# A passing car at the street and slow Doppler motion at each camera cut.
def passby(at,span,v,x1,x2,tag='掠风',style=0):
 t=sam(span);u=t/span;mid=.549 if style!=2 else .43;dist=((u-mid)/(.173 if style==0 else .232))**2;env=window(t,span*.361,span*.385)/(1+dist*.91);freq=251+283*np.exp(-dist*1.15)-136*u;wind=.662*noise(t,68,289)+.62*noise(t,339,1111)+.264*noise(t,1689,4892)+.17*osc(freq)
 if style==1:wind=.635*noise(t,114,281)+.61*noise(t,738,2066)+.538*noise(t,2600,6857)+.181*osc(672-201*np.tanh((u-.5)*8))
 if style==2:wind=.542*noise(t,67,187)+.723*noise(t,876,2797)+.291*osc(151-33*np.tanh((u-.44)*5))+.254*osc(303-62*np.tanh((u-.48)*5))
 add(at-span*mid,env*wind,v,x1+(x2-x1)*ease((u-.2)/.6),.163,tag)
for cue in [(5.43,1.31,-18,-.61,.55),(6.091,2.14,-25.3,.67,-.81,'车轮与街道',2),(7.999,.68,-22.4,.59,-.36),(11.492,.69,-23.7,-.318,.46),(13.982,1.045,-20.7,.53,-.524),(16.49,.73,-22.4,.42,-.711),(19.976,.74,-21.8,-.52,.392),(23.961,.436,-26,.19,-.35),(27.948,.904,-19,.52,-.64,'纸翼起飞',1),(29.23,.879,-23.6,-.088,-.545,'教室滑翔',1),(31.172,.92,-21.3,.25,-.714,'风过窗框',1),(31.98,1.23,-16.7,-.393,.549),(33.329,.542,-25.1,.271,-.611,'纸翼转弯',1),(35.879,.943,-18.7,.685,-.62),(36.734,1.224,-22.1,-.49,.34,'篮球飞行',1),(38.97,1.65,-17.8,-.49,.41),(41.166,2.831,-22.3,.36,-.352),(43.91,1.44,-23.6,-.51,.37),(47.955,2.634,-25.8,.445,-.365)]:passby(*cue)
# Four-note campus bell. Short inharmonic partials ring into the corridor.
for k,(t0,note) in enumerate([(18.497,81),(18.998,78),(19.48,76),(20,74)]):
 t=sam(2.185);f=440*2**((note-69)/12);a=sum(sin(f*h,t)*np.exp(-t/tau)*g for h,g,tau in [(1,1,.598),(1.004,.289,.381),(2.016,.365,.202),(2.744,.143,.137),(4.064,.111,.083),(5.37,.043,.052)]);add(t0,a*window(t,.004,.125),-25.8+(1.7 if k==3 else 0),.281-k*.091,.81,'换课铃')
# Footstep scrape, heel strike and toe, with short hard reflections.
for k,t0 in enumerate([20.162,20.642,21.069,21.487,21.89,22.298,22.75,23.228,23.751]):
 t=sam(.352);v=R.uniform(.857,1.186);b=(.91*noise(t,78,324)+.225*noise(t,429,1140)+.177*noise(t,1261,4413)+.344*sin(139*v,t))*np.exp(-33*t);b+=.53*noise(t,131,642)*np.exp(-54*abs(t-.064*v))+.103*noise(t,1636,6246)*np.exp(-21*abs(t-.093));add(t0,b*window(t,.002,.052),-18.3+R.uniform(-2,.5),.29*(-1)**k,.073,'走廊脚步',True)
# Paper and graphite are separate layers. Clean break at the launch.
def paper(at,span,v,pan0):
 t=sam(span);u=t/span;crush=noise(t,729,3928)*.691+noise(t,2136,10322)*.54;grain=np.interp(u,np.linspace(0,1,round(span*168)),R.random(round(span*168))**3);env=window(t,span*.122,span*.268);src=(crush+.427*noise(t,230,566))*(.161+.89*grain);src+=noise(t,100,931)*np.exp(-33*abs(t-span*.58))*.83;add(at,env*src,v,pan0,.128,'纸张')
for t0,d,v,p in [(23.914,.34,-24.4,-.16),(24.235,.52,-20.3,.17),(25.479,.381,-24.1,.214),(26.622,.184,-27,-.235),(27.417,.52,-18.5,-.061),(28.034,.225,-21.43,.31),(28.652,.155,-27.86,.119),(30.861,.264,-28.1,-.284),(32.308,.241,-24.4,-.18)]:paper(t0,d,v,p)
for k in range(8):
 t=sam(R.uniform(.046,.153));add(24.771+k*.173,noise(t,R.uniform(1900,3300),6777)*(.63+.327*sin(41.83,t))*window(t,.02,.021),R.uniform(-32.3,-26.6),.115+k*.027,.107,'铅笔轻擦' if k==0 else '')
# Passing sneakers, rim net, then the bounce of an inflated ball.
for at,v,p in [(35.882,-28.7,-.41),(36.189,-22.4,.51),(38.662,-25.1,-.564)]:
 t=sam(.169);f=1249+443*np.sin(t*14)+411*t+46*sin(39,t);add(at,(osc(f)+.254*osc(f*2)+.264*noise(t,689,2155))*(.68+.32*sin(38,t))*window(t,.068,.078),v,p,.391,'球鞋')
def bounce(t0,v,p):
 t=sam(.553);a=(1.2*osc(101+54*np.exp(-108*t))+.379*sin(171,t)+.24*sin(207,t))*np.exp(-21*t)+(.53*noise(t,188,1049)+.278*noise(t,1484,6122))*np.exp(-73*t)+.22*sin(268,t)*np.exp(-13.43*t);add(t0,a*window(t,.0019,.122),v,p,.506,'篮球触地')
bounce(35.379,-26.5,-.39);bounce(35.903,-24,.219)
hit=36+.51*89/30;impact=.032+(math.sqrt(2.88**2+19.62*(3.677-.131-.749))-2.88)/9.81;touch=hit+impact*89/30/1.67
t=sam(.646);swipe=(.49*noise(t,303,1522)+.742*noise(t,1621,6307)+.461*noise(t,4403,9453));swipe*=np.exp(-32*abs(t-.174))*.711+np.exp(-12*abs(t-.28))*.837;swipe*=.763+.214*sin(42,t)+.142*sin(31.74,t);add(hit-.076,swipe*window(t,.049,.164),-15.75,.054,.36,'空心入网')
for k in range(31):
 t=sam(.116);a=noise(t,533,3711)*np.exp(-102*t)+.781*osc(441+298*np.exp(-47*t))*np.exp(-49*t);add(hit+.074+R.uniform(.03,.246),a*window(t,.0011,.032),R.uniform(-31,-23.3),R.uniform(-.159,.16),.27)
bounce(touch,-13.9,.132);bounce(touch+.81,-22.6,.412);print('net / first contact',hit,touch)
# Cricket clusters emerge behind the low night coda.
for k in range(3):
 f=R.uniform(3411,4597);t0=R.uniform(46.83,48.865);p=[-.62,.58,.08][k]
 while t0<55.47:
  t=sam(R.uniform(.213,.494));r=R.uniform(23,39);carrier=osc(f*(1+.003*sin(62,t)+.0013*sin(113,t)));src=(carrier+noise(t,f-491,f+414)*.281)*np.maximum(sin(r,t),0)**1.5*window(t,.047,.092);add(t0,src,R.uniform(-45.6,-39.3),p,.321,'暮虫' if t0<49 else '');t0+=R.uniform(.375,1.169)
fx[20*S:26*S]+=verb(inside,.813,103,5327,.014,((.014,.449),(.031,.328),(.052,.211)));fx+=verb(send,1.274,192,6528,.026);fx=filt(fx,42,'highpass');fx*=window(ts,.328,.987)[:,None]
# Coda for the photographer's extra eight seconds: E(add9), Amaj7 and E6/9.
piano=np.zeros((S*11,2));vsrc=au/'music/_sources/salamander'
@lru_cache(None)
def key(n):
 src=min([51,60,63,66,69,72,75,78],key=lambda k:abs(k-n));name={0:'C',3:'D#',6:'F#',9:'A'}[src%12]+str(src//12-1);a,sr=sf.read(vsrc/(name+('v5.flac' if src<=69 else 'v9.flac')));idx=np.flatnonzero(abs(a).max(1)>abs(a).max()*.0118)[0];a=a[max(0,idx-96):idx+S*6];frac=Fraction(S/sr*2**((src-n)/12)).limit_denominator(440);a=sig.resample_poly(a,frac.numerator,frac.denominator,axis=0);return a*db(-16-level(a[:S//4]))
for at,n,v,d in [(46.527,52,-28.4,3.348),(46.906,59,-29.3,2.762),(47.021,68,-26.6,2.755),(47.505,71,-24.2,2.418),(48.018,76,-22.86,2.278),(48.507,78,-24.754,1.753),(49.006,71,-26.332,1.471),(49.522,69,-28.513,1.53),(49.998,57,-29.721,1.964),(50.08,64,-29.511,1.59),(50.496,68,-25.32,1.891),(51.007,73,-24.481,1.977),(51.493,71,-27.54,2.663),(51.965,52,-29.502,3.933),(52.058,59,-31.31,3.539),(52.212,66,-30.392,3.136),(52.427,68,-27.81,3.065),(52.917,76,-24,2.863),(53.509,83,-35.7,2.338)]:
 i=round((at-45)*S);key1=key(n);k=min(len(key1),round(d*S),len(piano)-i);t=np.arange(k)/S;piano[i:i+k]+=key1[:k]*db(v+16)*window(t,.002,min(1.3,d*.476))[:,None]
piano=filt(piano,[41,7647]);piano+=.477*verb(piano,3.323,124,5795,.034);piano*=window(np.arange(len(piano))/S,.133,1.105)[:,None];music[-len(piano):]+=piano
# Soft lookahead limiting with intact stereo balance. Leave headroom for AAC.
duck=np.ones(N);
for at,width,dbu in [(5.512,.237,.89),(18.961,1.14,2.12),(21.48,1.218,1.17),(24.209,.783,1.301),(27.887,.45,1.794),(31.972,.386,1.587),(37.576,.349,2.731),(38.486,.23,1.73),(45.542,.559,.72)]:duck*=db(-dbu*np.exp(-.5*((ts-at)/width)**2))
def limit(x,threshold):
 a=maximum_filter1d(np.max(abs(x),axis=1),size=1811);gain=np.minimum(1,db(threshold)/np.maximum(.00000001,a));gain=uniform_filter1d(gain,size=1253);return x*gain[:,None]
master=limit((music*duck[:,None]+fx*1.084)*db(.37),-1.87);master*=window(ts,.06,.658)[:,None]
for nm,wave in [('ambience',fx),('score_56',music),('mix_56',master)]:
 print(nm,'peak',round(peak(wave),2),'rms',round(level(wave),2),'2s rms',[round(level(w)) for w in np.split(wave,28)]);assert np.isfinite(wave).all() and abs(wave).max()<1;sf.write(au/(nm+'.wav'),wave,S,'PCM_24')
(au/'cues.json').write_text(json.dumps(sorted(log),ensure_ascii=False,indent=2),encoding='utf-8')
