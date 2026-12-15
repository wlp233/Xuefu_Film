from buildings import *
from green import tree
T=random.Random(131);rr=T.uniform;choose=T.choice
tones=['c1ab92','aaa89b','dfcfb8','b5ae99','c4b29d','cbbea8','cdb6a3','aca797','ded2be','b8b1a8','dcd8ca','c7c2b5','c5baab','c0ad99','9d9d95'];roofmat=['9e4d31','b76a4a','ae5733','cb7851','9f4d34'];cityglass=[mat(c,.31,.32) for c in ['425154','667071','374546','5d655e','3e5253','647272','48565d']]
@functools.lru_cache(None)
def urban(k,tall=0):
 r=random.Random(31729+k+417*tall);w,d=r.uniform(9,16.6),r.uniform(10.8,15.717);H=3.287;floors=r.choice([3,3,4,5,6,4,4,5]) if not tall else r.randrange(8,19);h=floors*H;c=DB.collections.new('古城街坊 · '+str(k));m=grain(r.choice(tones),.67,.43,.24,3,0);m2=r.choice([red,local,m,m,white,gray,m]);wtrim=r.choice(['c8bcac','9c8f7a','eddfc7','886150','d1c1b3']);b=B('街巷住宅');b.slab(0,0,-.4,w,d,h+.37,m2);b.slab(0,0,-.15,w+.04,d+.04,H,gray);cols=max(2,round(w/3.162));g=w/cols;balcony=r.choice([0,1,2]);
 for z1 in range(floors):
  z=z1*H;
  if tall or r.random()<.81:b.slab(0,0,z,w+.201,d+.23,.188,wtrim)
  for sign in [-1,1]:
   y=sign*d/2
   for i in range(cols):
    x=(i+.5)*g-w*.5;w1=g*(.646+.152*(i%2));isentry=z1==0;mw=w1*1.162 if isentry else w1;mh=2.795 if isentry else 1.856;zf=z+(1.392 if isentry else 1.789);b.box((x,y+sign*.036,zf),(mw+.128,.098,mh+.127),wtrim);b.box((x,y+sign*.098,zf),(mw,.083,mh),r.choice(cityglass));b.box((x,y+sign*.16,zf),(.062,.08,mh),wtrim)
    if not tall:
     b.box((x,y+sign*.164,zf+.308),(mw,.079,.069),wtrim);b.box((x,y+sign*.178,zf+mh/2),(mw+.298,.353,.134),wtrim)
     if z1 and i%2==balcony:
      b.slab(x,y+sign*.427,z,mw+.435,1.22,.166,white);b.slab(x,y+sign*.936,z,mw+.432,.191,.891,m);b.slab(x,y+sign*.936,z+.882,mw+.493,.273,.106,ash)
      for s in [-1,1]:b.slab(x+s*(mw/2+.138),y+sign*.464,z,.156,1.057,1.086,white)
     elif not isentry and r.random()<.356:
      b.box((x+.387,y+sign*.244,z+.443),(.687,.463,.567),iv);b.box((x+.451,y+sign*.486,z+.441),(.399,.049,.369),sl)
    if isentry and not tall:
     b.box((x,y+sign*.217,z+2.797),(g-.142,.514,.493),r.choice(['90392d','41614e','687788','965140','984421','dbbe98']));b.box((x,y+sign*.296,z+2.398),(g-.124,.727,.191),wtrim)
   x=w/2*sign
   for i in [-1,0,1]:
    if i==0 and k%3==0:continue
    b.box((x+sign*.055,d*.32*i,z+1.864),(.124,1.845,1.691),r.choice(cityglass));b.box((x+sign*.122,d*.32*i,z+1.86),(.073,.074,1.719),wtrim);b.box((x+sign*.152,d*.32*i,z+2.813),(.296,2.132,.131),wtrim)
 b.slab(0,0,h,w+.6,d+.5,.19,wtrim)
 if not tall and k%4 in [0,1]:
  gable(b,0,0,h+.19,w,d,r.uniform(1.81,3.267),r.choice([m,red,local]),r.choice([tile,tile,grey,tile]),wtrim,.4)
  if k%2==1:
   for j in range(3):b.slab(-w*.321,-3.51+j*3.27,h+.244,.863,1.044,1.627,white);b.slab(-w*.321,-3.51+j*3.27,h+1.832,1.166,1.381,.188,'a45937')
 else:
  b.slab(0,0,h+.193,w,d,.043,flat)
  for s in [-1,1]:b.slab(s*w*.492,0,h+.171,.187,d,.698,wtrim);b.slab(0,s*d*.49,h+.174,w,.267,.679,wtrim)
  x,y=r.uniform(-2,2),r.uniform(-2,1);b.slab(x,y,h+.237,4.39,4.231,2.24,m);b.slab(x,y,h+2.448,4.891,4.731,.193,r.choice([m2,flat,tile]));b.box((x,y-2.169,h+1.242),(.986,.101,1.952),dk)
  for i in range(2):
   x=r.uniform(-w*.293,w*.293);b.cyl((x,d*.33,h+1.004),.666,1.575,al,12);b.cyl((x,d*.33,h+1.826),.677,.176,sl,12,.294);b.rod((x,d*.32,h+.364),(x+1.558,d*.32,h+.228),.076,iv,6)
  if k%3:
   for j in range(2):b.box((w*.243,-d*.327+j*1.61,h+.634),(4.3,1.526,.086),mat('354452',.33,.33),(.323,0,0))
 b.done(c);return c,w,d,h
def skyline(close=False):
 b=B('古城 · 街道与里巷');b.slab(0,150,-1.283,3400,3200,.979,mat('746f61',.79));b.slab(0,-13,-.32,800,12.04,.124,asphalt)
 # Blocks leave one continuous irregular void for the school grounds.
 def occupied(x,y):
  if y<-29 or y>374:return False
  if y<76:return -68<x<71
  if y<142:return -41<x<107
  if y<181:return -41<x<84
  if y<242:return -106<x<91
  if y<318:return -24<x<108
  if y<355:return 21<x<116
  return 32<x<114
 def addrow(x0,x1,y,tall=0,angle=0):
  x=x0
  while x<x1:
   k=T.randrange(21 if not tall else 6);c,w,d,h=urban(k,tall);x+=w*.5;yy=y+rr(-1.72,1.72)
   if not (occupied(x,yy) or occupied(x-6,yy) or occupied(x+5,yy)):
    inst(c,(x,yy,-.106),angle+rr(-.027,.027), (1,rr(.848,1.032),rr(.86,1.097)))
   x+=w*.5+rr(.364,2.682)+(4 if tall else 0)
 if close:
  addrow(-118,142,-50.727,0,pi);addrow(-130,126,-68.323,0,pi)
  for y in [13,30,47,64,81,98,115,132,149]:addrow(-118,134,y)
 else:
  for j in range(-11,24):
   y=-50.445+j*19.2 if j<=0 else -9.827+j*19.2;addrow(-301+rr(-7,7),306,y,0,pi if j<=0 else 0)
   if j%4==0 and j!=0:b.slab(0,y-9.61,-.297,719,4.799,.123,asphalt)
  for j in range(6):
   y=484.177+j*24.583;addrow(-398,416,y,0 if j<2 else 1);addrow(-417,417,-282.3-j*30.2,1 if j>1 else 0)
  for sign in [-1,1]:
   for j in range(71):
    x=sign*rr(351,641);y=rr(-230,672);c,w,d,h=urban(T.randrange(4),1);inst(c,(x,y,0),rr(-.25,.25),(1.4,1.4,rr(.7,1.5)))
  for j in range(728):
   x=rr(-281,281);y=rr(-202,458)
   if not occupied(x,y) and abs(y+18)>10:tree(x,y,rr(6,13),choose([0,1,4]),-.209,width=rr(.68,1.02))
  for k in range(19):tree(110.71-k*.159,128+k*11.89,rr(7.64,11.19),choose([0,1,4]),-.14)
  for ix in [-1,1]:
   for j in range(22):
    for k in range(6):
     x=ix*(314+k*17.646)+rr(-2.16,2.16);y=j*19.2-24.531;c,w,d,h=urban(T.randrange(17));inst(c,(x,y,-.15),rr(-.136,.127), (1.01,1.11,rr(.93,1.68)))
  hills()
 b.done()
def hills():
 from mathutils.noise import fractal
 for k in range(4):
  vs=[];fs=[];cols=624;rows=28;ms=[mat(c,.81) for c in ('465741','3d574a','3c5347','355153','52624a')];inds=[]
  for j in range(rows):
   for i in range(cols):
    a=i/(cols-1)*tau;r=579+k*349+j*23;x=r*cos(a);y=90+r*sin(a);h=141+69*k+54*sin(a*5+k)+53*sin(a*10+1.251*k)+107*fractal(V((x*.0044,y*.0044,k+.114)),1.08,2.144,6)+12*fractal(V((x*.026,y*.026,k-.147)),1.08,2.191,6);z=h*(j/(rows-1))**.748-36;vs.append((x,y,z))
    if i and j:
     v=j*cols+i;fs.append((v-1-cols,v-cols,v,v-1));inds.append(2 if k<2 else 3)
  obj('清源山 · 远岫',mesh('山脊',vs,fs,ms,inds,None,True))
