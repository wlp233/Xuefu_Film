# The final two camera moves are made from the photographer's moonlit campus and star-trail exposures.
from pathlib import Path
import math,cv2,numpy as np,sys,time
from math import sin,cos,pi,exp
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'reference'/'user';cv2.setNumThreads(7)
def sat(x):return np.clip(x,0,1)
def ease(t):t=sat(t);return t*t*(3-2*t)
def load(name):return cv2.imread(str(R/(name+'.jpg')))
def coords(a):return np.arange(a.shape[0],dtype=np.float32)[:,None],np.arange(a.shape[1],dtype=np.float32)[None,:]
def alpha(a,pts,rad=2.1):
 g=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(g,[np.array(pts,np.int32)],255);return cv2.GaussianBlur(g,(0,0),rad).astype('float32')/255
def res(img,w,h):return cv2.resize(img,(w,h),interpolation=cv2.INTER_LANCZOS4)
def f8(a):return np.clip(a,0,255).astype('uint8')
def metalpic(pic):
 g=cv2.bilateralFilter(pic,7,26,4);return cv2.addWeighted(g,1.28,cv2.GaussianBlur(g,(0,0),1.91),-.28,0)
def warp(a,w,h,cx,cy,vw,ang=0):
 k=w/vw;q=cos(ang)*k;u=sin(ang)*k;mt=np.array([[q,-u,w/2-q*cx+u*cy],[u,q,h/2-u*cx-q*cy]],np.float64);return cv2.warpAffine(a,mt,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
def rotate(a,ang,center):return cv2.warpAffine(a,cv2.getRotationMatrix2D(center,ang,1),a.shape[1::-1],flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def blend(a,b,f):return cv2.addWeighted(a,1-f,b,f,0) if np.isscalar(f) else f8(a.astype('float32')+(b.astype('float32')-a)*f[:,:,None])
def luma(a):return cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
def cloudfield(seed,size):
 r=np.random.default_rng(seed);h,w=size;out=np.zeros((h,w),np.float32)
 for k,amp in [(3,3.08),(7,1.08),(13,.569),(28,.28),(68,.193),(119,.094)]:out+=cv2.resize(r.normal(0,amp,(k,int(k*.71)+1)).astype('float32'),(w,h),interpolation=cv2.INTER_CUBIC)
 return out
def blur(a,r):return cv2.GaussianBlur(a,(0,0),r)
class Moon:
 length=96
 def __init__(self):
  pic=load('moon');a=metalpic(pic);self.a=a;y,x=coords(a);self.h,self.w=pic.shape[:2];self.y,self.x=y,x
  self.sky=alpha(a,[(0,0),(1458,0),(1462,304),(1505,636),(1530,777),(1533,856),(1412,816),(1326,795),(1211,733),(1160,663),(1127,629),(1109,602),(1037,586),(977,592),(949,602),(908,631),(735,544),(628,494),(575,519),(483,585),(427,655),(385,734),(291,1066),(243,1151),(0,1224)],11.2)
  self.soft=blur(self.sky,7.1);self.noise=cloudfield(338,self.sky.shape);self.r=((x-1148)**2+(y-614)**2)**.5;self.glow=np.exp(-self.r*.0031)*.53+np.exp(-self.r*.013)*.6;self.stars=np.zeros((self.h,self.w),np.uint8);rng=np.random.default_rng(43856)
  for i in range(1529):
   sx,sy=rng.uniform(0,self.w),rng.uniform(0,self.h);cv2.circle(self.stars,(round(sx),round(sy)),int(rng.random()>.965),int(np.clip(rng.exponential(18),3,131)),-1,lineType=cv2.LINE_AA)
  self.stars=blur(self.stars, .386);self.near=alpha(a,[(0,1779),(0,1198),(88,1223),(116,1176),(202,1244),(255,1356),(266,1472),(391,1462),(507,1531),(663,1552),(726,1485),(811,1414),(863,1510),(1054,1539),(1253,1480),(1431,1462),(1568,1482),(1659,1192),(1726,1178),(1839,1371),(2037,1428),(2214,1629),(2262,1540),(2357,1386),(2357,1779)],11.4)
  self.base=blend(a,cv2.merge([f8(.95*a[:,:,0]+17),f8(.91*a[:,:,1]+7),f8(.896*a[:,:,2]+1.4)]),blur(self.sky,19.2));self.moving=(self.soft*sat((self.r-30)/85));self.stripe=np.exp(-np.abs(y-619-.117*(x-1148))*.096)*np.exp(-np.abs(x-1148)*.00342)
 def frame(self,t,w,h):
  a=self.a;u=.531*t+.469*ease(t);clouds=(np.roll(self.noise,round(93*u),axis=1)-.45*self.noise);fl=.479+.467*ease((t-.058)*1.3);flare=self.glow*(4.212+6.3*fl+1.396*sin(.921*t*pi))+(7.5+8.42*t)*self.stripe;stars=rotate(self.stars,-.84*t,(-3360,-1580));sky=(.915*clouds+stars*.587)*self.moving
  img=self.base.astype('float32');img+=(sky[:,:,None]+flare[:,:,None])*np.array([1.228,1.019,.834],np.float32);shifted=cv2.warpAffine(a,np.array([[1,0,22*(u-.42)],[0,1,14*(u-.42)]],np.float32),(self.w,self.h),borderMode=cv2.BORDER_REFLECT_101);img=blend(f8(img),shifted,self.near)
  return warp(img,w,h,1171-116*u,1008-248*u,2238-331*u,.0025-.009*u)
class StarDome:
 length=144
 def __init__(self):
  a=load('observatory');self.h,self.w=a.shape[:2];y,x=coords(a);self.y,self.x=y,x;self.color=a;self.near=alpha(a,[(710,1773),(751,1656),(780,1571),(813,1497),(851,1439),(899,1384),(957,1339),(1013,1303),(1114,1267),(1199,1238),(1298,1199),(1361,1179),(1412,1163),(1463,1172),(1502,1186),(1541,1217),(1613,1258),(1697,1283),(1778,1311),(1859,1351),(1941,1402),(2019,1463),(2087,1534),(2165,1641),(2248,1615),(2364,1591),(2364,1773)],8.6)
  self.glow=np.exp(-np.hypot(x-893,y-1601)*.0047)*.56+np.exp(-np.hypot(x-1102,y-1507)*.0061)*.79;self.sun=np.exp(-np.hypot(x-814,y-1617)*.0034);self.sm=blur(self.near,11.92);self.orig=metalpic(a)
  # Separate thin trails from the smooth sky with a local bright-feature filter.
  gray=luma(a);mid=cv2.medianBlur(gray,9);mask=(np.maximum(gray.astype(np.int16)-mid,0)>15).astype(np.uint8)*255;mask=cv2.dilate(mask,np.ones((3,3),np.uint8));mask[blur(self.near,10)>.015]=0;clean=cv2.medianBlur(a,13);clean=blur(clean,1.91);clean=blend(clean,self.orig,sat(blur(self.near,20)*3.9));self.sky=clean.astype(np.float32);self.trails=cv2.subtract(a,clean);self.trails=f8(self.trails.astype('float32')*sat((gray.astype('float32')-mid-4)*.052)[:,:,None]);self.photoglow=blur(self.trails,2.7);self.clouds=cloudfield(89122,a.shape[:2]);rng=np.random.default_rng(2020);self.rng=rng
  self.dots=[(rng.uniform(-100,2450),rng.uniform(-200,1560),rng.random()**4*96+8,rng.uniform(0,6.283),rng.uniform(.36,1.8),rng.choice([0,1,2])) for k in range(1223)];
  self.mask0=blur(self.near,16.5);self.skyfade=1-sat(self.mask0*1.67);self.sky[:,:,0]+=(6-.076*self.sky[:,:,0])*self.skyfade;self.sky[:,:,1]*=1-.104*self.skyfade;self.sky[:,:,2]*=1-.157*self.skyfade;self.nebula=blur(self.skyfade,5)
 def frame(self,t,w,h):
  u=.583*t+.417*ease(t);cl=1-sat(self.mask0*2.45);sky=self.sky.copy();hue=4.22*sin(t*pi);sky+=((np.roll(self.clouds,round(33*u),axis=1)*.754+.237*hue)*cl)[:,:,None]*np.array([1.124,1,.628],np.float32);ph=.085+ease(.962*t+.013)*.918;trails=rotate(self.trails,.814*u,(-3703,-2246));sky+=cl[:,:,None]*(ph*1.027*trails.astype('float32')+.25*ph*blur(trails,2.5));dots=np.zeros((self.h,self.w,3),np.uint8);L=.024+.976*ease(t*.986)
  for x,y,bright,phase,r,color in self.dots:
   # Apparent movement follows the direction of the photographed stars.
   dx=(y+2270)*.0195;dy=-(x+3761)*.0195;sx=x+dx*u;sy=y+dy*u;f=bright*(.853+.147*sin(phase+t*9.71));rgb=((1.18,1.03,.857),(1.07,1.083,1.091),(.788,1.02,1.126))[color];c=tuple(int(tn*f) for tn in rgb);pt=(int(sx*16),int(sy*16));pt0=(int((sx-dx*L*1.361)*16),int((sy-dy*L*1.361)*16));cv2.line(dots,pt0,pt,tuple(round(v*.422) for v in c),1,cv2.LINE_AA,4);cv2.circle(dots,pt,max(3,round(r*9)),c,-1,cv2.LINE_AA,4)
  sky+=cl[:,:,None]*(dots.astype('float32')+.557*blur(dots,1.677));flare=self.glow*(12.34+8.159*ease(t*1.25));near=self.orig.astype('float32')+flare[:,:,None]*np.array([.162,.629,1.04],np.float32);img=blend(f8(sky),f8(near),self.sm);return warp(img,w,h,1194+35*u,1129-245*u,2043+176*u,-.006+.007*u)
def build(cls,key,width=3840,select=False):
 shot=cls();frames=[1,shot.length//2,shot.length] if select else range(1,shot.length+1);out=ROOT/('test' if select else 'frames')/key;out.mkdir(exist_ok=True,parents=True);t0=time.monotonic()
 for f in frames:
  img=shot.frame((f-1)/(shot.length-1),width,width*9//16);p=out/('%04d.png'%f);cv2.imwrite(str(p),img,[cv2.IMWRITE_PNG_COMPRESSION,1]);
  if f%24==0 or f==1:print(key,f,round(time.monotonic()-t0,2),flush=True)
if __name__=='__main__':
 for cls,key in [(Moon,'moon'),(StarDome,'stars')]:build(cls,key,1152 if '--test' in sys.argv else 3840,'--test' in sys.argv)
