from buildings import *
from green import tree
shine=mat('fdf9ea',.58);darkred=grain('ad4939',.789,2.847,.282,5,.0034);trackred=grain('ae4332',.73,4.19,.27,4,.00485);rubber=grain('9a392b',.74,2.85,.27,4,.0053);strip=grain('ecede3',.74,9.239,.159,3,.0027);mark=mat('ffea92');netwhite=mat('eeede6',.61);fence=mat('1c5d50',.413,.47);metalblue=mat('1f5778',.35,.64);rimcolor=mat('d14919',.25,.376);grass=[pbr('grass_ground',5.47,(.236,.744,.168),.75,.61,.286),pbr('grass_ground',5.47,(.324,1.045,.231),.75,.61,.28)]
PX,PY=61,292.5;A0=-.164;GR=.584;radius=20.64;straight=27.676
def tr(p):return V((PX,PY,0))+Matrix.Rotation(A0,3,'Z')@V(p)
def goal(b,y,z,sgn):
 w=5.684;h=2.176;back=y+sgn*1.644
 for s in [-1,1]:
  x=s*w/2;b.cyl((x,y,z+h/2),.057,h,shine,16);b.rod((x,y,z+.045),(x,back,z+.045),.036,shine);b.rod((x,y,z+h),(x,y+sgn*.921,z+h),.035,shine);b.rod((x,y+sgn*.921,z+h),(x,back,z+.045),.037,shine)
  for j in range(12):
   d=j/11;b.rod((x,y+.915*sgn*d,h+z),(x,y+1.639*sgn*d,z+.058),.0041,netwhite,5)
  for j in range(17):
   a=j/16;yp=back-sgn*.722*a;b.rod((x,y,z+h*a),(x,yp,z+h*a),.0041,netwhite,5)
 b.rod((-w/2,y,z+h),(w/2,y,z+h),.062,shine,20);b.rod((-w/2,back,z+.04),(w/2,back,z+.04),.039,shine,12)
 for j in range(46):
  x=w*(j/45-.5);b.rod((x,y+sgn*.92,z+h),(x,back,z+.067),.0045,netwhite,5);b.rod((x,y,z+h),(x,y+sgn*.92,z+h),.0045,netwhite,5)
 for j in range(18):
  a=j/17;yp=back-sgn*.722*a;b.rod((-w/2,yp,z+h*a),(w/2,yp,z+h*a),.0041,netwhite,5)
def stripe(b,p,q,w,m):
 x,y,z=p;v=V(q)-V(p);b.box(V(p)+v*.5,(v.length,w,.003),m,atan2(v.y,v.x))
def cage(b,x,y,length,angle,z,h=4.441,net=True):
 u=V((cos(angle),sin(angle),0));a=V((x,y,z))-u*length*.5;up=V((0,0,h));n=round(length/3.296)
 for j in range(n+1):p=a+u*(j*length/n);b.rod(p,p+up,.046,fence,9)
 for t in [0,.515,1]:b.rod(a+t*up,a+u*length+t*up,.04,fence,9)
 if net:
  for j in range(int(length/.154)+1):p=a+j*.154*u;b.rod(p,p+up,.0044,fence,4)
  for j in range(int(h/.163)+1):p=a+V((0,0,.163*j));b.rod(p,p+length*u,.0044,fence,4)
def track(s):
 b=B('后操场 · 环形跑道',(PX,PY,0),A0);r=radius;st=straight;w=1.14;z=GR;lw=.062;ext=r+6*w+.596;b.slab(0,0,z-.063,ext*2,st*2,.063,trackred)
 for sign in [-1,1]:
  b.cyl((0,sign*st,z-.061),ext,.057,darkred,144);a=0 if sign>0 else pi
  for i in range(6):
   rr=r+(i+.5)*w;col=trackred if i%2 else darkred;b.arc((0,sign*st,z+.001),rr,w+.003,a,a+pi,col,112);b.box((rr*sign,0,z+.005),(w,st*2,.008),col)
  for i in range(7):
   b.arc((0,sign*st,z+.0023),r+i*w,lw,a,a+pi,strip,112);b.box((sign*(r+i*w),0,z+.011),(lw,st*2,.009),strip)
   if i<6:
    rr=r+(i+.5)*w;ang=(i+.5)*w*tau/rr+pi/2*(1-sign);p=V((0,sign*st,z+.0035));u=V((cos(ang),sin(ang),0));stripe(b,p+(rr-w*.5)*u,p+(rr+w*.5)*u,.058,strip);stripe(b,(sign*(rr-w*.5),sign*(st-1.12),z+.016),(sign*(rr+w*.5),sign*(st-1.12),z+.016),.059,shine)
    pt=tr((sign*rr,sign*(st-1.977),z+.021));o=text(str(i+1),pt,1.038,strip,'arialbd.ttf',A0+pi/2*(1-sign),.001,.001,lie=True);o.scale.y=1.486
  b.box((sign*(r-.129),0,z+.018),(.259,st*2,.018),sl);b.box((sign*(r-.291),0,z+.026),(.047,st*2,.045),iv)
  for j in range(300):b.box((sign*(r-.135),-st+.181*j,z+.037),(.195,.049,.004),dk)
  b.arc((0,sign*st,z+.027),r-.137,.23,a,a+pi,sl,112);b.arc((0,sign*st,z+.042),r-.254,.047,a,a+pi,iv,112)
  for j in range(28):
   x=sign*(r+w*(j%6+.5));y=-25.997+j*1.948;b.box((x,y,z+.019),(.448,.072,.004),mark if j%2==0 else lab)
 b.slab(0,0,z+.002,2*r-.68,st*2,.028,grass[0]);cap=r-.35
 for sign in [-1,1]:b.cyl((0,sign*st,z+.017),cap,.032,grass[1],137)
 for j in range(18):
  y=(j-8.5)*4.596;sw=2*min(20.279,sqrt(max(0,cap**2-max(0,abs(y)+2.29-st)**2)));b.slab(0,y,z+.028,sw,4.597,.012,grass[j%2])
 fz=z+.052;line=.092;fw=16.168;fl=33.667
 for t in [-1,1]:
  b.box((t*fw,0,fz),(line,fl*2,.006),strip);b.box((0,t*fl,fz),(2*fw,line,.006),strip);b.box((0,t*(fl-9.834),fz),(21.565,line,.007),strip);b.box((0,t*(fl-3.931),fz),(9.534,line,.009),strip)
  for sign in [-1,1]:
   b.box((sign*10.764,t*(fl-4.916),fz),(line,9.832,.006),strip);b.box((sign*4.732,t*(fl-1.96),fz),(line,3.942,.006),strip)
  b.cyl((0,t*(fl-6.746),fz),.135,.009,strip);b.arc((0,t*(fl-6.746),fz),4.781,.085,(-pi+.693 if t==1 else .693),(-.693 if t==1 else pi-.693),strip,32);goal(b,t*fl,z+.046,t)
  if t<0:cage(b,t*29.037,0,76.673,pi/2,z-.045,4.246,s=='track')
  if t>0:
   b.slab(29.751,0,z-.121,.338,81.561,3.161,pbr('granite_wall',5.334,(1.46,1.631,1.843),.634,.6,.56));b.slab(29.745,0,z+3.029,.424,81.606,.152,granit)
   for j in range(16):b.slab(29.635,(j-7.5)*5.321,z-.097,.631,.4,3.218,granit)
  for i in range(2):
   p=[(t*28.781,-st,z+.188+i*.608),(t*28.781,st,z+.188+i*.608)];b.rod(*p,.024,iv,7);b.line([(t*28.781*cos(j*pi/67),t*st+t*28.781*sin(j*pi/67),z+.188+i*.608) for j in range(68)],.022,iv,8)
  for k in range(337):
   a=pi*k/337;b.cyl((t*28.781*cos(a),t*st+t*28.781*sin(a),z+.482),.018 if k%10==0 else .01,.632 if k%10 else .847,iv,6)
  for k in range(207):b.cyl((t*28.781,-st+2*st*k/206,z+.463),.019 if k%10==0 else .011,.635 if k%10 else .88,iv,6)
  for j in range(3):
   x=t*29.78;y=36.61*(j-1);b.cyl((x,y,z+7.467),.133,14.937,ash,12,.079);b.box((x,y,z+14.728),(.221,3.619,.141),sl)
   for k in range(5):b.box((x-t*.191,y+(k-2)*.732,z+15.069),(.246,.678,.511),dk,(0,-t*.437,0));b.box((x-t*.31,y+(k-2)*.732,z+15.011),(.035,.637,.44),iv,(0,-t*.437,0))
  for j in range(14):
   xx=t*31.437;yy=-52.186+7.992*j;pt=tr((xx,yy,z));
   if (t>0 or abs(yy)>27.5) and yy>-43:tree(pt.x,pt.y,un(8.83,14.72),pick([0,1,4]),.21,width=.927)
 b.arc((0,0,fz),6.124,.089,0,tau,strip,90);b.cyl((0,0,fz),.186,.016,strip);b.box((0,0,fz),(fw*2,line,.008),strip)
 for j in range(6):b.slab(-31.782-j*.755,1.591,z-.059,.806,49.753,.31*(j+1),granit);b.slab(-31.778-j*.755,1.597,z+.31*(j+1)-.061,.804,49.76,.079,iv)
 for k in range(6):
  for j in range(46):
   x=-31.78-.756*k;y=-22.169+j*1.042;z1=z+.31*(k+1)+.188;m=mat('3c8899' if (j//8)%2==0 else 'bec5b0',.4);b.box((x,y,z1),(.557,.518,.066),m);b.box((x-.255,y,z1+.208),(.081,.534,.411),m,(0,-.126,0))
 b.done()
def hoop(b,x,y,z,sign,hero=False):
 rimy=y-sign*1.589;back=y-sign*1.18;matte=metalblue;support=mat('38614f',.47,.33)
 b.slab(x,y+sign*.968,z,1.086,1.916,.297,support);b.slab(x,y+sign*1.42,z,.397,.417,2.484,support);b.box((x,y+sign*1.188,z+1.027),(.604,.367,1.773),mat('2f7d8a',.79));b.beam((x,y+sign*1.42,z+2.25),(x,back+sign*.046,z+3.419),.159,.186,support);b.beam((x,y+sign*1.42,z+1.56),(x,back+sign*.061,z+3.159),.099,.112,support)
 for t in [-1,1]:
  b.rod((x,y+sign*.818,z+2.585),(x+t*.701,back+sign*.047,z+3.627),.033,support,9);b.rod((x,y+sign*1.411,z+.658),(x+t*.463,y+sign*.044,z+.275),.045,support,9);b.box((x+t*.872,back,z+3.472),(.056,.062,1.137),support);b.box((x+t*.297,back-sign*.029,z+3.284),(.042,.025,.459),shine)
 for h in [2.924,4.038]:b.box((x,back,z+h),(1.812,.078,.071),support)
 for h in [3.048,3.51]:b.box((x,back-sign*.039,z+h),(.642,.026,.048),shine)
 b.box((x,back,z+3.479),(1.705,.019,1.057),liteglass('d0e3d9',.178));b.box((x,back-sign*.052,z+3.041),(.178,.137,.177),rimcolor);b.box((x,back-sign*.117,z+3.048),(.104,.225,.025),rimcolor);b.line([(x+.235*cos(tau*j/60),rimy+.235*sin(tau*j/60),z+3.05) for j in range(61)],.012,rimcolor,9)
 for t in [-1,1]:
  for i in range(12):
   pts=[]
   for k in range(9):
    h=k/8;rad=.231-.119*sin(h*1.964);a=tau*(i/12+t*k/24);pts.append((x+rad*cos(a),rimy+rad*sin(a),z+3.041-.399*h))
   if not hero:b.line(pts,.0039,netwhite,5)
 if hero:net(x,rimy,z+3.041)
def net(x,y,z):
 def shape(i,j,t,u):
  h=j/10;hit=exp(-((u-.563)/.104)**2);rad=.231-.119*sin(h*1.998)+.071*hit*h;ang=tau*(i/12+t*j/24);return V((x+rad*cos(ang)+.022*h*sin(23*u)*hit,y+rad*sin(ang)+.103*h*hit+.028*h*sin(32*u)*exp(-((u-.754)/.128)**2),z-h*(.406+.129*hit)))
 for i in range(12):
  for t in [-1,1]:
   o=curve([shape(i,j,t,0) for j in range(11)],netwhite,.00311,name='编织球网');ku=o.data;ku.bevel_resolution=1
   for f in [1,27,33,37,41,44,47,50,54,57,60,64,68,73,79,85,90]:
    for j,p in enumerate(ku.splines[0].points):p.co=(*shape(i,j,t,(f-1)/89),1);p.keyframe_insert(data_path='co',frame=f)
def courts(s):
 x,y=48.79,103.095;z=.627;terr=grain('bc6749',.742,4.642,.222,4,.0033);deck=grain('407671',.774,3.674,.215,4,.004);line=.057;b=B('球场 · 篮架与场线');b.slab(x+1.791,y,.541,36.183,35.569,.076,deck)
 for ctr in (x,x+16.541):
  b.slab(ctr,y,z-.018,15.051,28.075,.019,terr);b.box((ctr,y,z+.006),(15,.055,.009),strip);b.arc((ctr,y,z+.011),1.829,.045,0,tau,strip,48)
  for t in [-1,1]:
   y1=y+14*t;stripe(b,(ctr-7.5,y1,z+.008),(ctr+7.5,y1,z+.008),line,strip);stripe(b,(ctr+t*7.5,y-14,z+.008),(ctr+t*7.5,y+14,z+.008),line,strip);b.slab(ctr,y1-t*2.921,z+.002,4.878,5.817,.003,deck)
   for a in [-1,1]:
    b.box((ctr+a*2.439,y1-t*2.906,z+.009),(line,5.799,.004),strip);b.box((ctr+a*6.606,y1-t*1.534,z+.009),(line,3.067,.008),strip)
   b.box((ctr,y1-t*5.799,z+.008),(4.896,line,.005),strip);b.arc((ctr,y1-t*5.799,z+.012),1.819,.053,0,tau,strip,38);b.arc((ctr,y1-t*1.589,z+.011),6.757,.055,(-pi+.217 if t==1 else .217),(-.217 if t==1 else pi-.217),strip,70);hoop(b,ctr,y1,z,t,s=='hoop' and ctr==x and t==1)
 cage(b,56.953,y+17.042,34.13,0,z,4.778,s=='hoop');cage(b,x-8.057,y,32.923,pi/2,z,3.729,s=='hoop');b.done()
 if s=='hoop':ball(x,y+12.411,z+3.05)
def ball(x,y,z):
 m=grain('c05a24',.591,39,.319,3,.00162);b=B('旋转 · 篮球');r=.121;b.ball((0,0,0),r,m,64,36);o=b.done(smooth=True);darkline=mat('261c18',.59)
 for k in range(4):
  pts=[]
  for i in range(99):
   a=tau*i/98
   if k==0:v=V((cos(a),0,sin(a)))
   elif k==1:v=V((cos(a),sin(a),0))
   else:v=V(((1 if k==2 else -1)*(.088+.656*sin(a)**2),cos(a),sin(a))).normalized()
   pts.append(v*r)
  v=curve(pts,darkline,.00199,cyclic=True);v.parent=o
 for f in range(-2,94):
  t=(f-1)/89;dt=(t-.51)*1.67;h=z-3.96*dt-4.905*dt*dt;v=y+dt*1.571;u=x+dt*.878
  if dt>.032:
   v=y+.049+.088*(dt-.032);u=x+.028+.238*(dt-.032);h=z-.131-(dt-.032)*2.88-4.905*(dt-.032)**2
  if h<.749:
   impact=.032+(sqrt(2.88**2+19.62*(z-.131-.749))-2.88)/9.81;k=dt-impact;h=.749+k*4.997-4.905*k*k;v=y+.049+.088*(impact-.032)-k*.246;u=x+.028+.238*(impact-.032)+.221*k
  keyed(o,'location',(u,v,h),f);keyed(o,'rotation_euler',(dt*9.739,.848+dt*.484,dt*1.575),f)
def sport(s):track(s);courts(s)
def track_cam(s):
 if s=='track':
  sky(az=-38,alt=34.7,sun=8.11,amb=1.18,ev=.172,warm='ffdfaf',soft=1.394,haze=0)
  def pos(t,off=0):
   a=-.467+2.12*t;rad=24.73-2.078*t+off;return tr((rad*cos(a),straight+rad*sin(a),GR+.396+.388*t+.049*cos(t*pi*2)+1.054*t**4)) if a>=0 else tr((rad,straight+a*rad,GR+.396+.388*t+.049*cos(t*pi*2)+1.054*t**4))
  def cam(t):
   a=pos(t);b=pos(t+.247,-.354);b.z=GR+.816+1.945*t**2.036 if t>=0 else GR+.678;return a,b,22.7+3.4*t,-3.684-7.24*sin(pi*t),5.1,2.28+.85*t+5.26*t**4
  paper=plane((0,0,0),0,1.784)
  for slot in paper.material_slots:
   slot.material=slot.material.copy();bs=next(nd for nd in slot.material.node_tree.nodes if nd.type=='BSDF_PRINCIPLED');bs.inputs['Emission Color'].default_value=(.955,.986,1,1);bs.inputs['Emission Strength'].default_value=.344
  for f in animation_frames(dur[s]):
   u=(f-1)/119;v=u+.042+.014*u+.102*u**4;p=pos(v,.471*sin(8*u-.17)-1.1*u**2);p.z=GR+.434+.109*sin(6*u)+2.506*u**2+.116*cos(4*u);v1=pos(v+.002,.471*sin(8*u-.17)-1.1*u**2);keyed(paper,'location',p,f);keyed(paper,'rotation_euler',(.218+.036*sin(6.94*u),.552*cos(7*u),atan2(p.x-v1.x,v1.y-p.y)),f)
 elif s=='hoop':
  sky(az=-134,alt=33.879,sun=7.747,amb=1.212,ev=.07,warm='ffdcad',soft=1.259,haze=0)
  def cam(t):
   a=path(t,(46.52,112.829,2.023),(47.105,113.624,2.382),(48.824,113.609,2.977),(50.76,113.163,3.531));b=path(t,(48.346,114.854,3.943),(48.697,115.594,4.224),(48.797,115.494,3.384),(48.801,115.267,2.584))
   # Follow the ball after the rim, easing the tilt just before the bounce.
   f=1+t*89;weight=smooth(max(0,min(1,(f-45)/15)))
   if weight>0:
    z=path((f-45)/45,(3.92,0),(3.246,0),(2.572,0),(1.746,0),(1.229,0),(1.253,0),(1.707,0)).x
    b.z+=(z-b.z)*weight;b.x+=.167*weight;b.y+=.293*weight
   return a,b,27.326+2.16*sin(pi*t)-1.925*weight,-7.891+12.73*t,4.5,0
 else:
  if s=='drone':
   sky(-42,33,7.92,1.149,.146,'ffe2bc',soft=1.539,haze=1884)
   def cam(t):
    u=t*.73+.27*smooth(t);a=path(u,(-177,-61,227),(-125,-56,187),(-72,-61,131),(-26,-45,73));b=path(u,(9,142,6),(11,114,5),(13,84,6),(9,51,4));return a,b,26.021+3.781*u,-2.291+3.364*u,8,0
  elif s=='rise':
   sky(-141,21,9.21,1.17,.19,'ffce91',soft=1.583,haze=1417)
   def cam(t):
    u=t*.77+.23*smooth(t);a=path(u,(80.499,347.609,15.891),(106.977,344.755,43.478),(148.326,303.663,88.443),(180.118,251.878,156.664));b=path(u,(62.47,303.467,4.391),(53.66,283.54,4.605),(39.447,246.415,7),(28.29,191,7));return a,b,25.175+2.511*t,7.63*cos(.86*pi*t),8,0
  else:
   sky(17,14.859,11.631,.596,-.068,'ffb16c',style=1,soft=1.641,haze=958)
   def cam(t):
    u=t*.414+.586*smooth(t);a=path(u,(-32.254,52,27),(-29.243,36.76,42),(-15.748,14.308,54.497));b=path(u,(14.715,143.25,14.477),(15,155,19.279),(25.277,167,29.186));return a,b,29.137-2.934*t,-.876+.971*t,7,0
 return cam
