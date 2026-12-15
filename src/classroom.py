from cine import *
from green import tree,pot
R=random.Random(71);uni=R.uniform;pick=R.choice
white=pbr('white_plaster_02',3,(2.25,2.42,2.65),.8,.26,.65);terraz=pbr('terrazzo_tiles',3.6,(1.15,1.65,2.04),.31,.27,.67);wood=pbr('oak_veneer_02',1.65,(.85,.72,.54),.36,.37);wood2=pbr('oak_veneer_02',1.3,(.62,.48,.34),.45,.27);wood3=pbr('oak_veneer_02',1.3,(.99,.9,.68),.34,.31);teal=grain('acccc6',.48,4,.09,3,.0006);alu=mat('d1d4cf',.25,.66);steel=mat('848f94',.34,.6);side=mat('575f62',.44,.63);rub=mat('293236',.67);ivory=mat('edece2',.38);paper=mat('fbf7e7',.65);led=mat('fffaea',.32,0,2.2);green=mat('2b6657');skin=mat('c5c4b2',.43);sunshade=mat('ede9d8',.59);blue=mat('235275',.27,.23);gold=mat('cda060',.29,.72)
def kit(k):
 c=DB.collections.new('木课桌椅 · '+str(k));b=B('榉木桌面与钢脚');oak=[wood,wood3,wood,wood2][k%4];b.box((0,0,.741),(.672,.462,.038),oak);b.box((0,.168,.761),(.377,.022,.0026),wood2);b.box((0,-.21,.716),(.62,.021,.021),side)
 for t in (-1,1):
  x=t*.262;b.rod((x,-.19,.037),(x,.19,.037),.017,steel);b.box((x,0,.627),(.026,.39,.139),steel)
  for y in [-.181,.181]:b.box((x,y,.028),(.048,.08,.054),rub)
  for y in [-.077,.077]:
   b.rod((x,y,.037),(x,y,.698),.0145,steel);b.rod((x,y,.047),(x,y,.49),.018,side);b.cyl((x,y,.492),.019,.012,rub)
   for z in [.409,.444,.473]:b.rod((x-.019,y,z),(x+.019,y,z),.003,rub,7)
 b.rod((-.264,.089,.24),(.264,.089,.24),.016,steel);b.box((0,.19,.632),(.526,.023,.161),steel);b.box((0,0,.553),(.548,.39,.02),steel)
 if k%3:
  b.box((-.06,.008,.59),(.304,.287,.045),ivory,.05);b.box((-.06,.008,.613),(.314,.287,.009),blue,.05);b.box((-.071,-.008,.633),(.31,.263,.03),paper,-.01)
 b.done(c,.006,3)
 b=B('校椅');y=-.456+.015*k;b.box((0,y,.429),(.383,.358,.028),oak);b.box((0,y-.18,.719),(.39,.032,.153),oak,(-.113,0,0))
 for t in [-1,1]:
  x=t*.15;b.rod((x,y+.164,.02),(x,y+.117,.416),.013,steel);b.rod((x,y-.172,.02),(x,y-.132,.42),.013,steel);b.rod((x,y-.132,.42),(x,y-.164,.767),.013,steel);b.rod((x,y-.148,.399),(x,y+.15,.399),.014,side);b.rod((x,y-.205,.71),(x,y-.133,.71),.009,alu)
  for a in [-1,1]:b.cyl((x,y+a*.168,.02),.016,.04,rub,8)
 b.rod((-.15,y+.125,.31),(.15,y+.125,.31),.014,steel);b.rod((-.153,y-.143,.33),(.153,y-.143,.33),.012,side);b.done(c,.005,3)
 return c
def textbook(b,x,y,z,a,i):
 w,h=.175,.237;th=.009+i*.00084;c=['488883','385072','bc7256','267382','66a1ac','4a5269'][i];b.box((x,y,z+.00065),(w+.005,h+.004,.0013),c,a);b.box((x,y,z+.0013+th/2),(w,h,th),pick([ivory,paper]),a);b.box((x,y,z+th+.0018),(w+.005,h+.004,.001),c,a);b.box((x-w*.5*cos(a),y-w*.5*sin(a),z+.5*th+.001),(.004,h+.004,th+.002),c,a);b.paper((x,y,z+.00243+th),w+.004,h+.003,decal('book%d.png'%i),a);return z+th+.0025
def pen(b,x,y,z,a,c,pencil=False):
 u=V((cos(a),sin(a),0));p=V((x,y,z+.004));b.rod(p-u*.071,p+u*.06,.0041,c,6 if pencil else 16);b.rod(p+u*.06,p+u*.072,.0041,wood if pencil else alu,12,.00085);b.rod(p+u*.072,p+u*.075,.00086,rub,8,.00013);b.rod(p-u*.068,p-u*.054,.00442,gold if pencil else alu);b.rod(p-u*.075,p-u*.066,.0042,'cf8076' if pencil else c,12);
 if not pencil:b.rod(p-u*.065+V((0,0,.0043)),p-u*.036+V((0,0,.0043)),.00092,alu)
def bottle(b,x,y,z):
 c=mat(pick(['537780','8eaaa9','e9e7de','2a4055','cab1a3','bcb594','dee0da','557373']),.29,.44);b.cyl((x,y,z+.087),.034,.17,c,20);b.cyl((x,y,z+.181),.034,.018,alu,20,.026);b.cyl((x,y,z+.198),.028,.022,c);b.cyl((x,y,z+.005),.033,.009,rub);b.cyl((x,y,z+.211),.027,.006,side)
def spread(b,x,y,z,a):
 b.box((x,y,z+.005),(.338,.231,.01),paper,a);b.box((x,y,z+.0009),(.345,.235,.0018),blue,a)
 for sign in (-1,1):
  prev=None;m=decal('page0.png' if sign==-1 else 'page1.png')
  for k in range(33):
   u=k/32;t=sign*u*.169;h=z+.0105+.016*sin(pi*(u**.54))*(1-u)**1.8+.002*u;pair=[(x+cos(a)*t-sin(a)*v,y+sin(a)*t+cos(a)*v,h) for v in [-.116,.116]]
   if prev:
    uv=[(abs(j-(1 if sign<0 else 0)),v) for j,v in [(u-1/32,0),(u,0),(u,1),(u-1/32,1)]];b.face([prev[0],pair[0],pair[1],prev[1]],m,uv)
    for d in [0,1]:b.face([prev[d],pair[d],(*pair[d][:2],z+.009),(*prev[d][:2],z+.009)],paper)
   prev=pair
def curtain(y,hw,phase,n):
 m,t,out=newmat('有风的窗 · 纱帘');bs=principled(t,out,color('e3ede5'),.87,0,.015);tr=node(t,'BsdfTranslucent',Color=color('d5e5db'));ms=node(t,'MixShader');setv(ms.inputs[0],.45,t);setv(ms.inputs[1],bs.outputs[0],t);setv(ms.inputs[2],tr.outputs[0],t);setv(out.inputs[0],ms.outputs[0],t)
 def point(i,j,q):
  u=i/54;v=j/26;a=u*9*pi+phase;wave=sin(v*pi*1.2+q+phase);return (-3.78+.075*cos(a+.24*sin(v*4+q))+.12*v*v+.185*wave*v**3+.09*v**3*sin(7*u+q), y+(u-.5)*hw*(1-.28*sin(v*pi)+.37*v**2)+.067*v**2*wave,3.27-2.78*v+.046*v*sin(a+q*.3)+.02*cos(q+u*2)*v)
 pts=[point(i,j,0) for j in range(27) for i in range(55)];fs=[(k,k+1,k+56,k+55) for k in range(len(pts)-55) if k%55!=54];o=obj('清风 · 白纱',mesh('布纹',pts,fs,[m],[0]*len(fs),None,True));o.shape_key_add(name='风 / 0')
 for idx in range(1,4):
  key=o.shape_key_add(name='风 / '+str(idx));coords=[v for j in range(27) for i in range(55) for v in point(i,j,idx*pi*.5)];key.data.foreach_set('co',coords)
  for f in range(-5,n+11,6):keyed(key,'value',max(0,cos(.049*f-idx*pi*.5))**2,f)
def room_shell(s):
 b=B('教室 · 水磨石与内墙');b.slab(0,0,-.22,8.2,11.2,.22,terraz);b.slab(.94,0,3.67,10.4,11.3,.21,white)
 for y in [-5.5,5.5]:
  b.slab(0,y,0,8.15,.2,3.67,white);b.slab(0,y,0,8.16,.219,1.1,teal);b.slab(0,y,0,8.16,.245,.112,side);b.slab(0,y,1.1,8.16,.232,.019,alu)
 for x in [-4,4]:
  b.slab(x,0,3.15,.22,11,.52,white);b.slab(x,0,0,.21,11 if x<0 else 6.86,.908,teal);b.slab(x,0,0,.236,11 if x<0 else 6.86,.112,side);b.slab(x,0,.89,.324,11 if x<0 else 6.86,.048,ivory)
 for y in [-5.26,-1.753,1.753,5.26]:b.slab(-4,y,0,.349,.392,3.67,white)
 for y in [-5.02,-3.535,3.535,5.02]:b.slab(4,y,0,.28,.56,3.67,white)
 b.slab(4,0,0,.26,.31,3.67,white);b.slab(4,0,2.47,.25,11,.69,white)
 for y in [-3.51,0,3.51]:
  for z in [.962,2.585,3.112]:b.box((-4,y,z),(.087,3.23,.064),alu)
  for j in range(-2,3):b.box((-4,y+j*.793,2.043),(.088,.051,2.18),alu)
  for j in [-1.5,-.5,.5,1.5]:
   if not (j in [-.5,.5] and y!=3.51):b.box((-4,y+j*.793,1.773),(.005,.753,1.55),liteglass('e6e8da',.066))
   b.box((-4,y+j*.793,2.846),(.006,.754,.486),liteglass('d3e3e7',.19))
  for j in [-1,1]:
   b.rod((-3.78,y-1.72,3.33),(-3.78,y+1.72,3.33),.012,steel);curtain(y+j*1.337,uni(.4,.68),uni(0,5),dur[s]);
   for k in range(-3,4):b.rod((-3.78,y+j*1.337+.068*k,3.245),(-3.78,y+j*1.337+.068*k,3.335),.005,side)
 for i in [-1,1]:
  for j in range(6):b.box((4,i*(.13+j*.63),1.71),(.072,.044,1.57),alu)
  for z in [.953,2.128,2.43]:b.box((4,i*1.71,z),(.079,3.25,.046),alu)
  b.box((4,i*1.71,1.68),(.004,3.24,1.46),liteglass('cedae4',.24))
  y=4.292*i
  for dy in [-.607,.607]:b.slab(4,y+dy,0,.26,.099,2.48,wood2)
  b.box((4,y,2.392),(.28,1.32,.122),wood2)
  if i>0:
   b.slab(4,y,0,.07,1.146,2.36,wood);b.box((4.014,y,1.715),(.1,.658,.752),wood2);b.box((4.015,y,1.715),(.102,.578,.672),mat('698083',.17,.57));b.box((4,y-.41,1.036),(.257,.046,.054),steel)
  else:
   b.slab(3.327,-4.92,0,1.1,.08,2.334,wood2);b.box((3.336,-4.92,1.693),(.681,.102,.747),side);b.box((3.336,-4.92,1.693),(.598,.109,.66),mat('698083',.17,.57));b.box((2.87,-4.92,1.025),(.059,.263,.05),steel)
 for y in [-3.3,0,3.3]:b.box((0,y,3.595),(8,.24,.237),white)
 b.done(bev=.006)
 b=B('黑板与讲桌');b.box((0,5.327,1.783),(4.91,.135,1.601),alu);b.box((0,5.249,1.783),(4.84,.031,1.551),side);b.panel((0,5.231,1.783),4.76,1.485,decal('chalk.png'));b.box((0,5.182,.987),(4.95,.149,.037),alu);b.box((0,5.113,1.012),(4.938,.017,.029),alu);b.box((1.25,5.164,1.027),(.2,.08,.038),rub);b.box((1.25,5.164,1.05),(.208,.086,.011),wood2)
 for i in range(16):
  x=uni(-2.2,2.2);b.rod((x,5.16,1.013),(x+.065,5.159+uni(-.028,.028),1.013),.0058,pick(['fcf8ee','f3c286','bbddff','f5fbfb']))
 b.box((0,5.35,3.115),(.74,.102,.512),wood2);b.panel((0,5.296,3.115),.68,.453,decal('flag.png'));b.panel((3.09,5.32,2.135),.445,.445,decal('clock.png',.48,alpha=True));b.rod((3.09,5.329,2.135),(3.09,5.376,2.135),.233,rub,52)
 for i in [-1,1]:
  b.box((i*3.22,5.223,2.983),(.332,.322,.484),mat('313333'));b.box((i*3.22,5.049,2.983),(.3,.028,.451),side)
  for j in range(12):b.box((i*3.22,5.022,2.809+j*.032),(.275,.029,.011),rub)
 b.box((0,4.636,.077),(6.09,1.495,.154),wood2);b.box((0,4.631,.163),(6.09,1.508,.029),wood);b.box((-.45,4.177,.636),(1.32,.46,.916),wood2);b.box((-.45,4.177,1.119),(1.48,.617,.057),wood);b.box((-.45,3.94,.675),(1.187,.022,.706),wood);b.box((-.45,3.925,.675),(1.112,.026,.633),wood2)
 for i in range(4):textbook(b,-.905,4.154,1.152+i*.015,3+uni(0,.17),i)
 bottle(b,.074,4.15,1.153);b.done(bev=.006)
 text('博 学  笃 志',(-1.52,5.377,3.063),.32,'9b382c',f='STKaiti.TTF',spacing=1.21);text('切 问  近 思',(1.52,5.377,3.063),.32,'9b382c',f='STKaiti.TTF',spacing=1.21)
 b=B('天花灯管');
 for i in [-1,0,1]:
  x=2.45*i
  for y in [-4.2,-1.68,1.11,3.86]:
   b.box((x,y,3.197),(1.243,.204,.076),skin)
   for sign in [-1,1]:b.rod((x+sign*.437,y,3.19),(x+sign*.437,y,3.689),.009,alu);b.rod((x-.593,y+sign*.062,3.141),(x+.593,y+sign*.062,3.141),.021,led)
 for x in [-1.26,1.26]:
  for y in [-2.562,2.516]:
   b.cyl((x,y,3.34),.021,.72,alu);b.cyl((x,y,2.99),.124,.13,skin,28,.1);b.ball((x,y,2.92),(.085,.085,.038),skin,16,8);fan=B('吊扇',(x,y,2.963))
   for i in range(3):
    a=i*tau/3;fan.box((.382*cos(a),.382*sin(a),0),(.617,.112,.011),skin,(.12,0,a))
   o=fan.done(bev=.003);keyed(o,'rotation_euler',(0,0,-.1),-1);keyed(o,'rotation_euler',(0,0,dur[s]*.11),dur[s]+2)
 b.done(bev=.004)
def desks(s):
 desks=[kit(i) for i in range(4)];b=B('课本、铅笔与水杯');hero=(-2.968,-1.235)
 for j in range(7):
  for i,x in enumerate([-2.968,-2.26,-1.134,-.425,.646,1.353,2.459,3.167]):
   y=-3.765+j*1.265;flag=(i==0 and j==2);x+=0 if flag else uni(-.016,.016);y+=0 if flag else uni(-.036,.036);inst(pick(desks),(x,y,0),0 if flag else uni(-.029,.029))
   if flag:continue
   if R.random()<.76:
    h=.761;ax=pick([-.181,.178]);a=uni(-.18,.18)
    for k in range(R.randint(1,5)):h=textbook(b,x+ax+uni(-.01,.01),y+.073+uni(-.02,.02),h,a+uni(-.107,.107),R.randrange(6))
    if R.random()<.56:textbook(b,x-ax,y-.061,.761,uni(-.246,.228),R.randrange(6))
    if R.random()<.36:pen(b,x+.02,y-.078,.762,uni(-1.78,-1.25),pick([rub,blue,'de6443']))
    if R.random()<.145:bottle(b,x-ax*1.41,y+.14,.761)
   elif R.random()<.6:spread(b,x,y,.761,uni(-.27,.27))
 x,y=hero;spread(b,x-.053,y-.033,.761,.069);pen(b,x+.127,y-.119,.762,1.547,blue);pen(b,x+.174,y-.129,.762,1.149,'f3b043',True);h=.761
 for i in [1,4,0]:h=textbook(b,x+.237,y+.106,h,-.1+uni(-.048,.05),i)
 b.box((x-.269,y-.108,.769),(.026,.055,.014),ivory,.195);b.box((x-.269,y-.105,.77),(.027,.025,.014),blue,.195);b.done();o=plane((x-.212,y+.134,.778),.84,.842);o.hide_render=s=='room'
 if s=='desk':
  area('窗边反光',(-3.324,-.778,1.342),(-3.05,-1.16,.76),1.9,.389,'ffdeb6',.79)
  for f in animation_frames(120):
   u=max(0,(f-89)/31);keyed(o,'location',(x-.212-.032*u*u,y+.134+.036*u*u,.777+.043*u**2),f);keyed(o,'rotation_euler',(.16*u,.015*sin(f*.08)+.204*u,.84+.183*u*u),f)
 return hero
def yard():
 b=B('窗外 · 对面楼与绿荫');b.slab(-17,0,-8.39,79,80,.16,pbr('pavement_03',3));b.slab(-36,0,-8.2,10,58,17,white);b.slab(35,0,-8.2,10,62,20,white)
 for z in [-8,-4,0,4,8]:
  for x in [-30,29]:
   b.slab(x,0,z,2.4,60,.31,white);b.slab(x+(.97 if x<0 else -.97),0,z,.2,60,1.19,white)
   for j in range(-6,7):
    b.slab(x,4.26*j,z,.31,.4,4,white);b.box((x+(-.99 if x<0 else .99),4.26*j,z+1.94),(.12,3.23,2.229),mat('44616a',.21,.57))
    for i in [-1,0,1]:b.box((x+(-.92 if x<0 else .92),4.26*j+i*.82,z+1.94),(.069,.051,2.23),alu)
 b.done()
 for x,y,h,k in [(-10.2,-8.1,11.74,0),(-12.95,6.82,15.4,1),(-7,13,13,4),(-14,-15,15.6,0),(14,-4,14,0),(13,7,13.7,4),(17,16,19,1),(13,25,17,0),(14,-14,11,4)]:tree(x,y,h,k,-8.1,width=.79)
def hallway(s):
 b=B('长廊 · 水磨石与栏杆');b.slab(5.32,2,-.24,2.54,55,.239,terraz);b.slab(5.31,2,3.675,2.66,55,.232,white);b.slab(6.444,2,0,.192,55,.84,white);b.slab(6.44,2,.81,.226,55,.053,side);b.rod((6.44,-25.4,1.059),(6.44,29.4,1.059),.04,alu,16)
 for j in range(-26,30):b.cyl((6.44,j, .95),.016,.165,alu,10)
 for j in range(-6,8):
  y=j*3.68+1.84;b.slab(6.435,y,0,.354,.36,3.72,white);b.box((5.247,y,3.54),(2.26,.342,.29),white);b.box((5.26,y-1.82,3.62),(.289,1.31,.091),led);b.slab(6.22,y,.008,.048,.46,1.08,teal)
  if abs(y)>5.6:
   b.slab(4,y,0,.24,3.685,3.68,white);b.slab(4,y,0,.257,3.68,1.07,teal);b.slab(4,y,0,.289,3.68,.112,rub);b.box((4.135,y,1.785),(.045,3.15,1.518),mat('3a535a',.17,.65))
   for k in [-2,-1,0,1,2]:b.box((4.165,y+k*.765,1.785),(.069,.056,1.548),alu)
   for k in [1.036,2.181,2.511]:b.box((4.165,y,k),(.072,3.147,.044),alu)
 b.box((5.342,23.6,1.8),(4,.34,3.7),white);b.panel((5.381,23.407,1.76),1.7,.856,decal('news.png'))
 for k,y in enumerate([-15.4,-4.89,5.06,15.66]):
  b.box((4.41,y,2.732),(.603,.053,.291),blue);b.box((4.41,y,2.735),(.578,.058,.261),ivory);b.box((4.41,y,2.735),(.564,.063,.25),blue);text('初二（%d）班'%(k+2),(4.41,y-.036,2.742),.084,'fffefd','msyhbd.ttc',depth=.001,extr=.0003)
 for y in [-9.23,1.53,8.93,16.51]:pot(b,6.09,y,.009,.445,.197,'835a42');tree(6.09,y,.75,5,.424,width=1.56)
 b.done(bev=.005)
def build(s):
 sky(az=-161,alt=21,sun=14.8,amb=.74,ev=.21 if s=='room' else -.18,warm='ffdcab',soft=1.27) if s!='hall' else sky(az=-34,alt=25,sun=8.4,amb=1.1,ev=.32,warm='ffe7bf',soft=1.6)
 room_shell(s);hero=desks(s);yard();hallway(s)
 area('天空漫射',(-3.45,-1.4,2.4),(1,.8,1.15),86,5.7,'e3f4ff',1.76);area('顶灯反射',(0,.1,3.47),(0,.1,0),64,5.5,'fff8eb',6.7)
 if s=='desk':
  x,y=hero
  def cam(u):
   t=.35*u+.65*smooth(u);a=path(t,(x-.113,y-.149,1.069),(x-.038,y-.232,1.041),(x+.027,y-.302,.956));b=path(t,(x-.126,y+.011,.775),(x-.138,y+.061,.781),(x-.204,y+.13,.805));return a,b,51+6*t,-2+4.5*t,8.2-3.7*t,0
 elif s=='room':
  airplane=plane((0,0,0),0,1.23)
  def flight(t):return path(t,(1.61,-3.749,1.21),(.989,-2.693,1.69),(-.635,-1.756,1.33),(-2.372,-.405,1.58),(-3.995,.397,1.867),(-6.578,1.761,1.419))
  for f in animation_frames(dur[s],2):
   u=(f-1)/119;p=flight(u);d=flight(u+.001)-p;keyed(airplane,'location',p,f);keyed(airplane,'rotation_euler',(.093+.138*cos(10*u),.45*sin(8.7*u-.3),atan2(-d.x,d.y)),f)
  def cam(u):
   t=.71*u+.29*smooth(u);a=path(t,(2.184,-4.623,1.288),(1.13,-4.496,1.476),(-.18,-4.218,1.694),(-1.469,-3.227,1.484));b=path(t,(.57,-.26,1.404),(-.46,2.104,1.477),(-1.88,1.18,1.522),(-4.707,.269,1.543));return a,b,24.5+2.3*t,-1.78+4.27*t,3.34,min(4.8,(flight(u)-a).length+.18)
 else:
  def cam(u):
   t=u*.65+smooth(u)*.35;a=path(t,(5.814,-14.393,1.383),(5.395,-10.17,1.48),(5.402,-6.319,1.508),(4.766,-4.495,1.557),(2.493,-4.417,1.496));b=path(t,(5.72,-4.14,1.44),(5.263,-3.164,1.571),(4.265,-3.9,1.715),(1.807,-3.945,1.606),(-1.761,.672,1.265));return a,b,22.5,-2.1+4*sin(pi*t),4.2,5.4
 newcam(s,cam)
