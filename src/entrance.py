from buildings import *
from green import tree,pot,hedge,flowers,prop,palm
pearl=pbr('white_plaster_02',3,(1.93,2.075,2.253),.61,.38,.8);cuprum=mat('4f6c61',.4,.3);archred=pbr('rustgranite',5,(.91,.204,.196),.3,.28,.4);pch=pbr('rustgranite',6,(1.674,1.993,2.25),.5,.344,.68);sand=grain('cabdad',.68,3.4,.24,4,.004);ebony=mat('263236',.32,.4);edge=pbr('concrete_wall_004',3,(1.14,1.24,1.49),.61,.54,.72);basalt=pbr('rough_concrete',3.45,(.544,.541,.602),.61,.52,.884);metal=mat('d7ddda',.17,.81);ochre=mat('ecc169',.297,.49,.125);gnd=pbr('squarepave',5.24,(.992,1.02,1.152),.44,.59);glossy=mat('324547',.22,.57)
def arch(b,x,r,z,top,deep,m):
 for i in range(46):
  f=lambda j:(x+r*cos(pi*j/46),z+r*sin(pi*j/46));a,h=f(i);c,d=f(i+1)
  for s in (-1,1):
   y=s*deep;v=[(c,y,d),(a,y,h),(a,y,top),(c,y,top)];v=v[::-1] if s>0 else v;b.face(v,m,[(i,k) for i,j,k in v])
  b.face([(a,-deep,h),(c,-deep,d),(c,deep,d),(a,deep,h)],m,[(i*pi*r/46,0),((i+1)*pi*r/46,0),((i+1)*pi*r/46,deep*2),(i*pi*r/46,deep*2)])
def oldgate():
 b=B('旧校门 · 一峰书院石坊',(0,27,.54));x0=2.398;w=.599;x1=5.682;cent=(x1+x0)*.5;r=(x1-x0)*.5-w;top=4.447
 for x in [-x1,-x0,x0,x1]:
  h=4.247 if abs(x)>3 else 4.61;b.slab(x,0,0,1.587,1.81,.233,basalt);b.slab(x,0,.214,1.326,1.645,1.09,pch);b.slab(x,0,1.248,1.141,1.461,h-1.238,gray)
  for k in range(10):
   ll=(h-1.29)/10;b.slab(x,0,1.289+k*ll,w*2,1.547,ll-.021,sand)
   if k%2==0:
    for e in [-1,1]:b.box((x+.179*sin(k+1),.774*e,1.289+(k+.48)*ll),(.008,.006,ll-.012),gray)
  for i in range(3):b.slab(x,0,h-.13+.064*i,w*2+.079+i*.131,1.623+i*.166,.083,pearl)
  if abs(x)>3:b.slab(x,0,h-.01,w*2,.892,.27,pearl)
 arch(b,0,x0-w,2.463,4.683,.395,pearl);b.slab(0,0,4.662,6.468,2.306,.14,edge);b.slab(0,0,4.801,6.086,1.054,1.145,archred);b.slab(0,.529,4.801,6.078,.103,1.148,pearl);b.slab(0,0,5.937,6.294,1.302,.088,white);b.slab(0,0,6.016,6.447,1.507,.159,edge);b.slab(0,0,6.145,5.981,.958,.641,pearl)
 for sign in [-1,1]:
  arch(b,cent*sign,r,2.498,4.348,.357,pearl);b.slab(sign*4.915,0,4.316,3.898,2.018,.141,edge);b.slab(sign*4.685,0,4.451,3.295,.844,1.184,pearl);b.slab(sign*4.685,0,5.626,3.412,1.022,.116,white);b.slab(sign*5.615,0,5.713,1.538,1.136,.212,edge);b.slab(sign*3.932,0,5.693,1.805,1.118,.264,edge);b.slab(sign*2.385,0,6.756,1.574,1.24,.157,edge);b.slab(sign*2.363,0,6.653,1.573,1.071,.105,white)
  for yp in [-1,1]:
   xf=2.827*sign;yf=.816*yp;b.box((xf,yf,4.929),(.346,.153,.232),dk,(yp*.314,0,0));b.box((xf,yf-.078*yp,4.962),(.31,.032,.175),iv,(yp*.314,0,0));b.box((xf,yf,4.855),(.261,.144,.157),dk)
 b.slab(0,0,6.761,3.889,.983,.255,pearl);b.slab(0,0,6.912,4.037,1.284,.188,edge);b.slab(0,0,6.835,3.985,1.099,.086,stone)
 for k,ch in enumerate('泉州第一中学'):local_text(b,ch,((k-2.5)*.727,-.551,5.346),.764,ochre,'STXINGKA.TTF',depth=.033,extr=.012,wide=.91)
 for k,ch in enumerate('一峰書院'):local_text(b,ch,((k-1.5)*1.027,.589,5.376),.795,cuprum,'STKAITI.TTF',angle=pi,depth=.014,extr=.004)
 for x,txt in [(-2.631,'嘉靖八年創建'),(2.631,'一九九九年春重立')]:local_text(b,txt,(x,.594,5.336),.133 if x<0 else .112,dk,'STKAITI.TTF',angle=pi,vertical=True,spacing=1.075,depth=.003,extr=.001)
 b.done(bev=.015,segments=2)
 for sign in [-1,1]:lion(2.207*sign,25.728,sign)
def lion(x,y,ss):
 b=B('石狮 · 护门',(x,y,.54),ss*.084);m=grain('595753',.54,8,.43,5,.003);b.slab(0,0,0,.68,.802,.219,basalt);b.slab(0,0,.219,.594,.725,.092,m);b.ball((0,.089,.533),(.238,.266,.269),m);b.ball((0,.01,.693),(.218,.212,.347),m);b.ball((0,-.096,.969),(.243,.226,.219),m)
 for sign in [-1,1]:
  b.ball((sign*.17,-.117,.55),(.061,.072,.259),m);b.ball((sign*.18,-.164,.342),(.098,.116,.056),m);b.ball((sign*.096,-.262,.991),(.072,.06,.053),m);b.ball((sign*.096,-.31,.993),.016,dark);b.ball((sign*.069,-.288,.924),(.086,.054,.053),m);b.ball((sign*.169,-.035,1.124),(.079,.068,.054),m)
 b.ball((0,-.28,.878),(.112,.063,.035),dk);b.ball((0,-.257,.836),(.131,.066,.053),m)
 for i in range(17):
  a=i*tau/17;b.ball((.254*cos(a),-.021,.977+.226*sin(a)),(.062,.089,.069),m,9,7)
 b.done(smooth=True)
def engraved_rock():
 c=prop('rock_07');stone_mesh=list(c.objects)[0];m=stone_mesh.data.materials[0];t=m.node_tree;bs=next((nd for nd in t.nodes if nd.type=='BSDF_PRINCIPLED'),None)
 if bs and bs.inputs['Base Color'].is_linked:
  base=bs.inputs['Base Color'].links[0].from_socket;v=node(t,'HueSaturation',Color=base,Saturation=.344,Value=1.942).outputs[0];setv(bs.inputs['Base Color'],v,t)
 o=inst(c,(-.069,33.139,.79),1.668,(15.83,15.677,16.86));b=B('景石基座 · 菊花');b.slab(0,33.292,.55,6.972,3.916,.131,basalt);b.slab(0,33.291,.677,6.711,3.599,.139,granit);b.slab(0,33.302,.811,6.153,3.26,.059,'65543d');flowers(b,0,35.085,.682,26,.254);flowers(b,0,34.778,.808,22,.264);flowers(b,0,31.429,.683,24,.251,0,1)
 for s in [-1,1]:
  flowers(b,3.052*s,33.204,.705,12,.282,pi/2);pot(b,4.881*s,32.039,.54,.614,.396,'985c48');tree(4.881*s,32.039,1.346,2,1.087,width=.732);flowers(b,4.241*s,35.056,.543,5,.313,0,0)
 b.done(bev=.012)
 # Project the calligraphy against the scan along the viewing direction.
 C.view_layer.update();ref=list(c.objects)[0];matr=o.matrix_world@ref.matrix_world;invm=matr.inverted();vdir=invm.to_3x3()@V((0,-1,0));vdir.normalize()
 for i,words in enumerate(['神龍臥一峰','鍾聚八方靈','復甦氣日醒','文昌在此中']):
  for j,ch in enumerate(words):
   x=-1.12+.249*i;z=2.037-.202*j;hit,pt,normal,face=ref.ray_cast(invm@V((x,41,z)),vdir)
   if hit:
    p=matr@pt;local=matr.to_3x3().inverted().transposed()@normal;local.normalize();q=text(ch,p+local*.019,.196,mat('253e3c',.64),'STKAITI.TTF',pi,.006,.001);q.rotation_euler=(pi/2-.172,0,pi)
def street_gate():
 b=B('学府街 · 校名石柱与伸缩门');x=-7.353;y=0;m=grain('d8c8ae',.49,4,.27,6,.004);b.slab(x,y,0,1.98,2.117,.223,basalt);b.slab(x,y,.219,1.79,1.932,.926,edge);b.slab(x,y,1.1,1.757,1.88,.201,pch);b.slab(x,y,1.294,1.512,1.723,5.586,m)
 for i in range(6):b.slab(x,y,1.25+.054*i,1.92-i*.069,2.046-i*.061,.061,pch if i%2 else sand)
 for zz in [1.619,6.49]:b.slab(x,y,zz,1.551,1.765,.072,pch)
 b.slab(x,y,6.74,1.7,1.897,.228,m);b.slab(x,y,6.963,1.823,2.04,.142,edge);b.slab(x,y,7.087,1.647,1.88,.124,m)
 for k in range(13):
  u=x+(k-6)*.12;b.box((u,-.888,6.626),(.079,.058,.126),gray,(0,.66,0))
 for j,ch in enumerate('泉州第一中学'):text(ch,(x,-.881,6.058-j*.731),.663,mat('ad6f23',.298,.71,.061),'STXINGKA.TTF',depth=.021,extr=.009)
 b.slab(-13.231,1.075,0,8.725,4.055,3.46,pch);b.slab(-13.558,1.072,3.412,9.279,4.452,.478,edge);b.slab(-13.357,1.068,3.875,9.317,4.573,.179,sand);b.slab(-13.25,-1.034,2.958,8.678,.142,.491,cuprum);b.slab(-13.247,-1.077,.281,8.829,.263,.258,edge);sash(b,-13.136,-1.079,1.808,4.351,1.659,4,-1,al,True);b.box((-9.663,-1.126,2.591),(.751,.071,.409),lab);text('314',(-9.663,-1.177,2.578),.32,iv,'arialbd.ttf',depth=.003,extr=.001)
 for j in range(32):
  x1=-17.395+j*.269;b.box((x1,-1.126,3.206),(.179,.037,.182),sl,(0,.784,0))
 b.slab(10.982,.413,0,7.28,1.483,2.564,pch);b.slab(10.982,.41,1.238,7.32,1.514,.571,cuprum);b.slab(10.982,.411,2.486,7.48,1.618,.155,sand);b.slab(7.66,.32,0,.759,1.931,2.749,pch);b.slab(7.658,.321,2.718,.862,2.055,.137,sand)
 for j in range(24):b.box((7.989+j*.272,-.372,1.528),(.18,.03,.179),al,(0,.787,0))
 # Retracted concertina gate on school days.
 for k in range(16):
  u=5.071+.142*k;b.rod((u,-.294,.225),(u,-.294,1.848),.029,metal);b.rod((u,.284,.225),(u,.284,1.849),.029,metal);b.rod((u,-.299,1.856),(u,.297,1.856),.03,metal)
  for sy in [-1,1]:
   b.rod((u,sy*.355,.142),(u,sy*.205,.142),.106,rub_m,10)
   for s in [-1,1]:b.rod((u+.12*s,sy*.307,.418),(u-.12*s,sy*.307,1.63),.018,al)
 b.slab(4.857,0,.069,.395,.821,1.898,iron);b.box((4.857,-.425,1.241),(.295,.031,.75),lab)
 for i in range(2):b.slab(13.477+3.463*i,.81,0,.392,.388,4.609,sl)
 b.box((15.301,.148,5.308),(6.632,.424,3.725),al,-.239);b.panel((15.24,-.102,5.308),6.413,3.483,decal('display.png',.41,.429),-.239)
 for xx in [-19.67,18.06]:
  b.cyl((xx,1.951,5.91),.092,11.821,iv,12,.058);b.box((xx,1.951,11.536),(2.38,.157,.136),iv)
  for i in [-1,0,1]:b.box((xx+i*.866,1.93,11.823),(.506,.127,.361),dk,(-.35,0,0));b.box((xx+i*.866,1.848,11.802),(.471,.086,.318),white,(-.35,0,0))
 for i in range(-6,7):
  x=i*2.18;b.cyl((x,-6.692,.105),.171,.229,gray,16,.12);b.ball((x,-6.692,.316),(.226,.226,.216),basalt,24,14)
 for s in [-1,1]:
  for k in range(10):
   x=s*(18.657+k*3.282);b.slab(x,1.43,0,.462,.516,2.662,pch);b.slab(x,1.437,2.637,.596,.672,.127,basalt);b.slab(x+1.623*s,1.435,0,3.248,.362,.683,granit);rails(b,x+1.623*s,1.436,.641,3.276,iron,1.454)
 b.done(bev=.014,segments=2)
rub_m=mat('252324')
def entry():street_gate();oldgate();engraved_rock()
