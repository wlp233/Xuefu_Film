from buildings import *
from green import tree,palm
L=random.Random(258);uniform=L.uniform;choice=L.choice
def torso(k):
 b=B('校服 · 肩背');skin=mat('c79273',.78);hair=mat('271f1c',.68);coat=mat(choice(['f2f1ec','e2ebea','e1e2d9','d1dcdd','dfe8ec']));sport=mat(choice(['164e76','2f5482','2d6388','27446a']));bag=mat(choice(['253849','45434b','353644','28454c','5b3f37','363851']));trim=mat('fcfaf2');sneaker=mat('e8ded0',.64);trouser=mat('243653');
 if k>=10:coat=mat('bad75e' if k%4<2 else 'e5ebec',.637);sport=mat('33586c' if k%4>=2 else '76932c',.721)
 def rings(radii,m):
  prev=None
  for j,(z,w,h,off) in enumerate(radii):
   v=[(w*cos(i*tau/16),off+h*sin(i*tau/16),z) for i in range(16)]
   if prev:
    for l in range(16):b.face([prev[l-1],prev[l],v[l],v[l-1]],m)
   else:b.face(v[::-1],m)
   prev=v
  b.face(v,m)
 rings([(.789,.153,.112,0),(.912,.17,.126,0),(1.164,.157,.11,.006),(1.301,.196,.119,.021),(1.364,.181,.097,.018),(1.421,.063,.057,.028)],coat);b.ball((0,0,.829),(.154,.102,.126),trouser,12,7);b.cyl((0,.043,1.429),.056,.147,skin);b.ball((0,.062,1.563),(.095,.108,.134),skin,14,11);b.ball((0,.046,1.625),(.105,.119,.09),hair);b.ball((0,-.017,1.571),(.1,.065,.12),hair,14,9);b.ball((0,.161,1.546),(.016,.023,.019),skin,9,6)
 if k%2==0:b.ball((0,-.073,1.594),(.041,.042,.049),hair,9,6);b.rod((0,-.098,1.597),(.024,-.154,1.351),.046,hair,9,.019)
 for s in [-1,1]:
  b.ball((s*.092,.032,1.562),(.015,.022,.033),skin,8,5);b.ball((s*.04,.156,1.581),(.012,.006,.006),hair,6,5);b.rod((s*.048,.062,1.385),(s*.011,.138,1.315),.016,sport,7);b.ball((s*.171,.019,1.326),(.063,.092,.058),sport,10,6)
  if k<7:b.line([(s*.107,-.14,1.307),(s*.119,-.029,1.417),(s*.126,.077,1.356),(s*.156,.088,1.141),(s*.161,-.039,1.062)],.022,bag,7)
 if k<7:
  b.ball((0,-.143,1.153),(.161,.102,.212),bag);b.box((0,-.151,1.091),(.296,.17,.298),bag);b.box((0,-.245,1.052),(.246,.045,.159),bag);b.box((0,-.271,1.076),(.095,.005,.024),ash)
 body=b.done(smooth=True);allp=[]
 for s in [-1,1]:
  b=B('裤腿');b.rod((0,0,0),(0,0,-.414),.089,trouser,12,.071);b.rod((s*.081,0,-.025),(s*.068,0,-.398),.0074,trim,6);b.ball((0,0,-.402),(.075,.071,.066),trouser,10,6);th=b.done(smooth=True)
  b=B('裤脚');b.rod((0,0,0),(0,0,-.37),.072,trouser,12,.049);b.rod((s*.07,0,0),(s*.049,0,-.361),.0067,trim,5);b.ball((0,.042,-.384),(.054,.116,.05),sneaker,12,6);b.ball((0,.049,-.409),(.056,.12,.023),ash,12,5);low=b.done(smooth=True)
  b=B('衣袖');b.rod((0,0,0),(s*.026,0,-.207),.064,coat,11,.061);b.rod((s*.025,0,-.181),(s*.026,0,-.205),.063,sport,11);b.rod((s*.022,0,-.203),(s*.034,0,-.299),.039,skin,11,.034);arm=b.done(smooth=True)
  b=B('手臂');b.rod((0,0,0),(-s*.012,0,-.247),.039,skin,11,.022);b.ball((-s*.012,0,-.278),(.029,.032,.064),skin,9,6);fore=b.done(smooth=True);allp.append((s,th,low,arm,fore))
 return body,allp
def student(x,y,z,direction,frames,k,v=1.344,scale=1):
 body,pieces=torso(k);root=obj('早读 · 同行',None);root.rotation_euler[2]=direction;root.scale=(scale,)*3;body.parent=root;phase=uniform(0,tau);cadence=uniform(.92,1.068)*v/.754*pi/30
 for s,th,low,arm,fore in pieces:
  th.parent=root;low.parent=th;low.location=(0,0,-.4);arm.parent=body;arm.location=(s*.19,.028,1.347);fore.parent=arm;fore.location=(s*.034,0,-.294)
 for f in animation_frames(frames,4):
  a=phase+f*cadence;rise=.023*cos(2*a);dt=(f-frames*.5)*v/30;keyed(root,'location',(x-dt*sin(direction),y+dt*cos(direction),z+.013+rise),f);keyed(body,'rotation_euler',(-.014,-.023*sin(a),.066*cos(a)),f)
  for s,th,low,arm,fore in pieces:
   p=a+(pi if s<0 else 0);swing=.372*sin(p);lift=.104+.665*max(0,cos(p-.32));keyed(th,'location',(s*.081,0,.828),f);keyed(th,'rotation_euler',(.094+swing,.021*s,.006),f);keyed(low,'rotation_euler',(-lift,0,0),f);keyed(arm,'rotation_euler',(-.116-.67*swing,-s*.091,.0),f);keyed(fore,'rotation_euler',(.331+.142*sin(p),0,0),f)
def animate(s):
 group=[]
 if s in ['gate','arch','swoop','drone','coda']:
  group+=[(7.124,44.215,.554,-.12),(6.002,43.903,.554,-.127),(-4.524,60.043,.552,.056),(-5.245,59.674,.552,.089)]
 if s in ['courtyard','drone','rise','coda']:
  group+=[(-1.076,126.146,.552,-.232),(.117,125.746,.552,-.211),(12.767,121.271,.552,.079),(13.823,122.023,.552,.097),(7.231,144.567,.548,-.091),(2.029,134.279,.549,-1.608)]
 if s in ['drone','rise','coda']:
  group+=[(1.3,73,.554,-.154),(2.31,73.587,.554,-.144),(-2.45,164.08,.552,pi/2),(-2.85,165.08,.552,pi/2),(30.866,168.041,.555,1.571),(-11.41,202.18,.551,-1.533),(7.678,196.19,.549,-1.61),(48.471,151.34,.552,pi),(49.37,150.22,.553,pi)]
 if s in ['track','rise','drone']:group+=[(41.268,243.369,.551,-1.501),(41.6,242.136,.551,-1.518),(56.233,238.625,.55,1.368)]
 for j,(x,y,z,a) in enumerate(group):student(x,y,z,a,dur[s],j%9,uniform(1.17,1.461),uniform(.944,1.023))
 if s in ('track','rise','coda'):
  from sport import tr,GR,A0
  for j,(x,y,a,speed) in enumerate([(8,-9,1.982,1.02),(-2,-12,-.46,1.38),(-7,4,-1.84,1.437),(11,2,1.919,1.503),(-2,6,2.661,1.741),(1,-3,.304,1.326),(15,-18,.863,1.123),(-11,-9,-.945,1.077),(-4,-23,-.026,1.06),(5,11,3.177,1.196),(-16,10,-1.761,1.117)]):
   p=tr((x,y,GR));student(p.x,p.y,GR,A0+a,dur[s],j+10,speed,uniform(.941,1.041))
  b=B('操场 · 足球');b.ball((0,0,0),.113,ash,20,14)
  for j in range(12):
   c=2*(j+.5)/12-1;ts=sqrt(1-c*c);d=(2.4*j);b.ball((.105*ts*cos(d),.105*ts*sin(d),.105*c),.031,iron,6,5)
  o=b.done(smooth=True)
  for f in animation_frames(dur[s]):
   u=(f-1)/(dur[s]-1);po=path(u,(-1.411,3.61,0),(.843,-2.861,0),(7.371,-8.1,0),(9.847,-1.459,0),(3.114,.822,0));po.z=GR+.113+.459*abs(sin(u*4*pi))**1.4;keyed(o,'location',tr(po),f);keyed(o,'rotation_euler',(f*.63,3*sin(4*u),f*.213),f)
def car(b,x,y,z,rot):
 # Compact car for the background street.
 c=B('学府街 · 车流',(x,y,z),rot);paint=mat(choice(['faf7ed','c6c9c7','3d5156','b6b6aa','43536a','262635','ecebdd']),.27,.36);glass=mat('202c36',.141,.535);rubber=mat('222326',.73);c.box((0,0,.583),(1.788,4.597,.555),paint);c.box((0,-.087,.938),(1.768,3.082,.221),paint);c.box((0,-.144,1.202),(1.692,2.384,.492),glass);c.box((0,-.1,1.463),(1.668,2.137,.088),paint)
 for i in (-1,1):
  c.box((0,i*1.381-.093,1.192),(1.677,.137,.818),glass,(i*.877,0,0));c.box((0,i*2.297,.566),(1.512,.08,.268),dk);c.box((0,i*2.341,.61),(.481,.069,.166),lab);c.box((i*.849,-.144,1.2),(.053,.092,.586),iron);c.box((i*.91,1.022,1.068),(.207,.146,.119),paint)
  for j in [-1,1]:
   c.rod((i*.76,j*1.513,.313),(i*.943,j*1.513,.313),.314,rubber,14);c.rod((i*.941,j*1.513,.313),(i*.952,j*1.513,.313),.19,al,12);c.box((i*.661,j*2.303,.77),(.36,.107,.125),shine if j==1 else ruby)
 return c.done(bev=.047,segments=2)
shine=mat('ebe9da',.29,.38)
def transport(s):
 for k in range(21):
  v=choice([-1,1]);x=k*17.79-170+uniform(-3,3);y=-19.977+v*choice([2.42,6.56]);speed=uniform(5.832,9.857);o=car(None,x,y,-.04,pi/2*v)
  for f in [0,dur[s]+1]:keyed(o,'location',(x-speed*v*(f-dur[s]/2)/30,y,-.058),f)
def landscape(s):
 if s in ['drone','coda','rise','library','track','hoop']:
  # Tree belts, arcades and stone paths defining the true scale of the city blocks.
  b=B('校园内街 · 园林');planted=pbr('leafy_grass',6.74,(.227,.526,.102),.791,.446);
  def alley(x,y,dx,dy,n,z=.55,a=8,h=15,w=1.12):
   for j in range(n):
    xf=x+j*dx+uniform(-.67,.67);yf=y+j*dy+uniform(-1.142,1.142);tree(xf,yf,uniform(a,h),choice([0,0,1,2,4]),z,width=w*uniform(.798,1.078))
  for x,y,w,d in [(-50.5,37.28,16.6,67.48),(-30,106.24,8.21,51.703),(-33.073,163.82,11.293,46.872),(8.488,161.86,41.794,8.627),(15.325,202.416,69.73,7.813),(-51.387,204.951,9.432,37.821),(56.9,135.226,29.38,7.85),(80.493,152.99,5.577,56.037),(68.331,39.523,14.686,48.788),(36.03,24.562,17.339,3.54),(13.216,253.32,24.085,12.63)]:
   b.slab(x,y,.51 if x>-42 else -.196,w+.53,d+.56,.202,granit);b.slab(x,y,.708 if x>-42 else .002,w,d,.078,planted)
  for i in range(2):
   alley(-54+9.15*i,3.276,0,7.028,11,.0,10.13,16.512);alley(-33+5*i,79.77,-.124,8.143,13,.751,8.645,13.778);alley(-82.18+i*38.548,191.481,0,7.152,6,.574,8.319,15.229);alley(67.528+i*5,6.984,0,6.372,9,.548);alley(-27.5,198.991+5.671*i,8.026,.427,10,.711,7.624,13.127);alley(-16.234,158.17+i*7.215,7.513,.043,9,.713,6.83,12.371);alley(39.992,131.57+i*7.475,6.435,.11,6,.613,7.12,13.252);alley(33.75+4.89*i,82.057,0,7.587,7,.694,8.69,13.27)
  alley(84.037,137.619,-.074,8.161,10);alley(94.6,72.044,0,6.92,10);alley(-15.861,251.07,5.764,.143,9);alley(-34.15,233.937,7.348,.31,9);alley(72.577,242.822,6.325,-.365,4,.561,6.28,11.449);alley(12.176,320.162,4.621,2.997,8);alley(27.99,342.506,4.603,2.324,11);alley(29.057,30.015,7.998,.064,4);alley(-32.245,-4.781,5.933,0,4,.13);alley(26.493,-4.165,8.471,0,6,.042);alley(-110.22,-34.3,8.252,0,32,.099);alley(23.162,64.383,5.44,.035,4,.551,5.7,8.15)
  for yy in [161.54,202.076]:
   b.slab(5.081,yy,.872,62.523,2.637,.241,ash);b.slab(5.081,yy,.753,64.998,2.983,.151,gray)
   for x in [-20.949,-14.081,19.774,27.646]:
    for j in range(5):b.slab(x+j*1.385,yy,1.113,.212,.198,3.163,white)
    b.slab(x+2.824,yy,4.137,7.762,2.486,.227,red);b.slab(x+2.824,yy,4.338,7.841,2.541,.156,tile)
  for x,y in [(9.296,201.69),(50.893,154.94),(-26.226,118.67)]:
   b.cyl((x,y,.885),4.185,.349,stone,40);b.cyl((x,y,1.072),3.865,.121,planted,40);tree(x,y,12.67,0,1.061,width=.856)
  for x in [36,39.71,43.42,47.14,50.865,54.571,58.28,61.992,65.714]:b.box((x,73.271,.563),(.078,5.634,.031),ash)
  b.slab(4,141,.541,9.3,48.2,.012,plaza2);b.slab(9.119,204.172,.543,7.389,38,.019,plaza);b.slab(-20.114,221.655,.546,8,31,.017,plaza2)
  b.done();transport(s)
 animate(s)
