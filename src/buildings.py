from cine import *
R=random.Random(521);un=R.uniform;pick=R.choice
white=pbr('white_plaster_02',4,(2.19,2.49,2.79),.57,.225,.62);stone=pbr('schoolwhite',3.2,(1,1,1.04),.54,.67);warm=pbr('schoolwhite',3.2,(1.04,.97,.85),.52,.55);facing=pbr('alupanel',5,(1,1,1.05),.45,.72,0,.31);red=pbr('schoolred',4,(1,.88,.85),.51,.77);local=pbr('localbrick',2.38,(1.19,.9,.78),.69,.74);tile=pbr('clay_roof_tiles_02',3.4,(1.09,.95,.83),.65,.95,.14);grey=pbr('grey_roof_tiles',3.72,(.82,1.06,1.46),.62,.78,.74);flat=pbr('concrete_floor_02',12,(.91,1.08,1.48),.68,.28,.92);granit=pbr('granite_tile_04',2.9,(1.82,2.26,2.66),.44,.33,.89);gray=pbr('grey_plaster_02',4,(1.03,1.12,1.42),.56,.36,.8);plaza=pbr('squarepave',4.8,(1.12,1.07,1.12),.45,.91);plaza2=pbr('oldpave',4.2,(1.02,1.07,1.08),.51,.86);green=pbr('leafy_grass',5,(.32,.62,.2),.78,.77);asphalt=pbr('asphalt_02',4,(.82,.91,1.06),.72,.7);al=mat('b7c0bd',.27,.56);iv=mat('e2e2db',.4,.27);sl=mat('6e7a79',.37,.63);dk=mat('282f30',.44,.44);iron=mat('35434a',.44,.61);dark=mat('252b2e',.7);charcoal=mat('444346',.57,.35);gold=mat('f2bd5e',.27,.68,.06);ruby=mat('a32817',.46,.29);lab=mat('245978',.36,.42);ash=mat('dedad0',.45,.32);fern=mat('346340');curt=mat('a8bdbc',.59)
glasses=[mat(c,.13,.65) for c in ['34575f','38515c','35424b','384854','4e6c74','3e5e6a']];teals=[mat(c,.12,.55) for c in ['236654','235a4d','358576','2a705f']];shadow=mat('303531',.72);inside=mat('262e2e',.63)
def local_text(b,t,p,h,m=gold,f='STXINGKA.TTF',angle=0,vertical=False,spacing=1,**kw):
 q=Matrix.Rotation(b.rz,3,'Z')@V(p)+b.p;return text(t,q,h,m,f,b.rz+angle,vertical=vertical,spacing=spacing,**kw)
def rails(b,x,y,z,w,metal=al,h=1.05):
 b.rod((x-w/2,y,z+h),(x+w/2,y,z+h),.038,metal,10);b.box((x,y,z+.16),(w,.042,.022),metal);b.box((x,y,z+h-.188),(w,.026,.032),metal)
 for j in range(round(w/.135)+1):
  u=x-w*.5+j*w/round(w/.135);r=.036 if j%8==0 else .016;b.box((u,y,z+h*.5),(r,r,h),metal)
def sash(b,x,y,z,w=3.06,h=2.07,div=4,sgn=-1,trim=al,frame=True,deep=False):
 t=sgn;m=pick(glasses);b.box((x,y+t*.022,z),(w+.023,.054,h+.02),dk);b.box((x,y+t*.056,z),(w-.064,.027,h-.068),m)
 for k in range(div+1):
  a=x-w*.5+k*w/div;th=.079 if k in [0,div] else .043;b.box((a,y+t*.09,z),(th,.079,h+.084),trim)
 for e in [-.5,.5,.23]:b.box((x,y+t*.087,z+h*e),(w+.09,.064,.059),trim)
 if frame:
  for k in [-1,1]:b.box((x+(w/2+.084)*k,y+t*.097,z),(.111,.219,h+.285),white)
  b.box((x,y+t*.137,z+h/2+.09),(w+.336,.299,.137),white);b.box((x,y+t*.152,z-h/2-.106),(w+.404,.327,.141),white)
 if deep:
  k=R.randrange(div);a=x-w*.5+(k+.5)*w/div;bw=w/div-.074;chance=R.random()
  if chance<.33:
   b.box((a,y+t*.076,z-.124*h),(bw,.031,h*.675),dark);b.box((a+bw*.235,y+t*.108,z-.124*h),(bw*.52,.027,h*.675),m);b.box((a,y+t*.124,z-.124*h),(.045,.033,h*.7),al)
  elif chance<.63:b.box((a,y+t*.071,z-.124*h),(bw,.024,h*.66),mat('71878a',.3,.23))
def air(b,x,y,z,t=-1):
 b.box((x,y+t*.245,z),(.829,.39,.59),iv);b.rod((x+.104,y+t*.442,z),(x+.104,y+t*.451,z),.23,sl,18);b.box((x-.27,y+t*.459,z+.079),(.109,.017,.061),lab)
 for k in range(7):b.box((x+.104,y+t*.47,z+(k-3)*.059),(.484,.015,.011),iv)
 for s in [-1,1]:b.box((x+s*.274,y+t*.236,z-.318),(.045,.492,.047),iron)
def gable(b,x,y,z,w,d,h,m=red,roof=tile,edge=white,over=.38,detail=False):
 for s in (-1,1):
  yf=y+s*d/2;p=[(x-w/2,yf,z),(x+w/2,yf,z),(x,yf,z+h)]
  if s==1:p=p[::-1]
  b.face(p,m,[(i,k) for i,j,k in p]);b.box((x,yf,z),(w+.35,.302,.234),edge)
  for j in [-1,1]:b.beam((x,yf+s*over,z+h+.109),(x+j*(w/2+over),yf+s*over,z+.109-h*over/(w*.5)),.22,.233,edge)
  xf=x+s*(w/2+over);he=z-h*over/(w*.5);p=[(x,y-d*.5-over,z+h),(xf,y-d*.5-over,he),(xf,y+d*.5+over,he),(x,y+d*.5+over,z+h)]
  if s==-1:p=p[::-1]
  b.face(p,roof,[(j,-i*s) for i,j,k in p]);b.box((xf,y,he-.045),(.163,d+2*over,.185),edge)
  if detail:
   for i in range(int(d/.205)+2):
    yp=y-(d/2+.14)+i*.205;b.rod((x,yp,z+h+.037),(xf,yp,he+.037),.046,pick(['a55734','c4663b','b95631','984123']),7)
 b.rod((x,y-d*.5-over,z+h+.163),(x,y+d*.5+over,z+h+.163),.132,'a85535',12)
def terrace(b,x,y,z,w,d,plant=True):
 b.slab(x,y,z,w+.345,d+.345,.225,white);b.slab(x,y,z+.211,w-.17,d-.17,.049,flat)
 for t in [-1,1]:
  b.slab(x,y+t*(d/2-.09),z+.178,w,.193,.672,stone);b.slab(x,y+t*(d/2-.09),z+.825,w+.126,.306,.086,iv);b.slab(x+t*(w/2-.09),y,z+.196,.185,d,.643,stone);b.slab(x+t*(w/2-.09),y,z+.828,.308,d+.131,.08,iv)
 if plant:
  u=x-.28*w;v=y+.116*d;b.slab(u,v,z+.21,4.28,3.1,2.02,white);b.slab(u,v,z+2.17,4.68,3.49,.15,flat);b.box((u+1,v-1.56,z+1.189),(.98,.036,1.83),sl)
  for k in [-1,1]:
   xf=x+w*.27+k*1.1;b.cyl((xf,v,z+1.23),.834,1.795,al,18);b.cyl((xf,v,z+2.166),.843,.119,al,18,.3);b.cyl((xf,v,z+2.24),.188,.111,iron)
   for h in [.48,.98,1.48,2.01]:b.cyl((xf,v,z+h),.863,.047,sl,18)
def block(name,p,w,d,floors,ang=0,body=stone,spacing=4,windowframe=False,tilecap=False,corridor=False,bands=True,brand=None):
 b=B(name,p,ang);H=3.82;h=floors*H;g=1.96 if corridor else 0;cx=round(w/spacing);step=w/cx;b.slab(0,g*.5,0,w,d-g,h,body);b.slab(0,g*.5,0,w+.13,d-g+.13,.412,granit)
 for j in range(floors):
  z=j*H
  for sign in (-1,1):
   y=sign*d*.5+(g if sign<0 else 0)
   for i in range(cx):
    x=(i+.5)*step-w/2;wid=step*(.682 if windowframe else .764);sash(b,x,y,z+1.919,wid,2.04,max(2,round(wid/.79)),sign,iv if windowframe else al,windowframe,True)
    if R.random()<.285:air(b,x+step*.163,y,z+.549,sign)
    if windowframe and sign<0:
     b.box((x,y-.365,z+.741),(wid+.527,.79,.11),white);rails(b,x,y-.684,z+.775,wid+.493,white,.436)
   if bands and not (corridor and sign<0):b.box((0,y+sign*.081,z+.125),(w+.14,.197,.237),white)
  if corridor:
   y=-d*.5;b.slab(0,y+.978,z,w+.131,2.55,.245,white);b.slab(0,y,z,.0+w,.22,1.195,body if j else white)
   for i in range(cx+1):b.slab(i*step-w/2,y+.16,z,.283,.356,H,white)
   b.box((0,y,z+1.199),(w+.072,.287,.084),iv)
  for sign in (-1,1):
   for j2 in range(max(1,round(d/4))):
    y=(j2+.5)*d/max(1,round(d/4))-d/2;xf=sign*(w/2+.037)
    if y<-d/2+g+.72:continue
    b.box((xf,y,z+1.9),(.076,2.186,1.987),pick(glasses))
    for q in [-1,0,1]:b.box((xf+sign*.053,y+q*1.079,z+1.9),(.091,.056,2.062),iv)
    for zz in [.886,2.396,2.91]:b.box((xf+sign*.062,y,z+zz),(.115,2.224,.067),iv)
 for a in (-1,1):
  for t in (-1,1):
   x=a*(w*.5-.26);y=t*d*.5;b.slab(x,y,0,.49,.353,h,white);b.rod((x-a*.297,y+t*.101,.22),(x-a*.297,y+t*.101,h+.05),.053,iv,10)
 if tilecap:
  b.slab(0,0,h,w+.591,d+.72,.255,white);i=-(d*.5+.387);gable(b,0,0,h+.24,w,d,1.84,body,tile,white,.19)
 else:terrace(b,0,0,h,w,d)
 if brand:
  x=w*.5-1.522;y=-d*.5-.432;b.slab(x,y,.12,2.314,.862,h+.77,white);b.slab(x,y-.463,h*.27,1.75,.095,h*.656,body);local_text(b,brand,(x,y-.552,h*.582),min(1.087,h*.55/len(brand)),gold,vertical=True,spacing=1.29,depth=.036,extr=.007)
 return b.done(bev=.014,segments=1)
def yifeng():
 b=B('一峰楼 · 教学主楼',(7,143,.54));H=3.84;h=H*5;w=63.8;front=-6.42;back=5.86;m=stone;yg=-4.069
 for s in (-1,1):
  x=s*20.6;b.slab(x,.92,0,22.61,9.915,h,m);b.slab(s*29.64,-.1,0,3.39,12.264,h+.37,m);b.slab(s*7.792,-.065,0,3.625,12.01,h,m)
  for k in range(5):
   z=k*H;xc=s*19.51;b.slab(xc,-5.18,z,20.947,2.85,.209,m);b.slab(xc,front+.113,z,20.881,.251,1.357 if k>0 else .231,m);b.box((xc,front-.064,z+(1.334 if k else .247)),(20.84,.14,.069),white)
   for j in range(6):
    xf=s*(9.727+(j+.5)*3.173);b.slab(xf-s*1.589,front+.486,z,.329,.472,H,m);b.slab(xf-s*1.589,-4.253,z,.292,.391,H,m);name=iv if j%3 else al
    if j%3==0:
     b.box((xf,yg,z+1.384),(1.453,.146,2.681),shadow);b.box((xf+.158*s,yg-.096,z+1.354),(.999,.096,2.55),mat('74958c',.57));b.box((xf,yg-.16,z+2.289),(.927,.071,.513),dark);b.box((xf+s*1.025,yg-.062,z+2.481),(.372,.06,.552),lab)
    else:
     sash(b,xf,yg,z+1.926,2.742,2.06,4,-1,al,False,True)
     for q in range(11):b.box((xf-1.34+q*.266,-4.246,z+1.84),(.017,.016,2.076),iron)
    sash(b,xf,back,z+1.84,2.633,2.042,4,1,al,False,True)
    if j%3==1:air(b,xf,back,z+.493,1)
    b.box((xf,-5.219,z+3.659),(1.02,.184,.082),ash)
   b.slab(s*30.225,front+.169,z,3.178,.54,3.94,m)
   for yi in [-4.33,.15,3.723]:
    b.box((s*31.44,yi,z+2.033),(.194,1.925,1.843),pick(glasses));b.box((s*31.56,yi,z+2.032),(.092,.072,1.88),al);b.box((s*31.563,yi,z+1.054),(.18,2.051,.127),white)
   for zz in [.124,1.36]:b.box((s*30.79,front+1.731,z+zz),(2.39,4.041,.332),m)
  b.slab(s*20.381,front+.148,h-.21,22.8,.499,1.398,m);b.slab(s*30.55,front+.271,.187,2.16,.682,h+1.029,m)
  for t,j in zip((4,2),(['以德立校','以人为本'] if s<0 else ['振兴中华','立志成才'])):
   for k,ch in enumerate(j):local_text(b,ch,(s*19.38+(k-1.5)*4.625,front-.155,H*t+.667),.942,ruby,'msyhbd.ttc',depth=.022,extr=.006)
  local_text(b,'一峰樓' if s>0 else '',(s*30.44,front-.141,13.4),1.42,gold,'STKAITI.TTF',vertical=True,spacing=1.68,depth=.031,extr=.009)
  b.slab(s*7.876,front+.248,.021,3.584,.682,15.49,m);b.slab(s*6.213,front+.336,.13,.34,.696,15.52,white);b.slab(s*9.498,front+.336,.13,.34,.696,15.52,white)
  for j,txt in enumerate(['面向世界　面向未来','教育要面向现代化'] if s<0 else ['学而不厌　诲人不倦','有教无类　因材施教']):local_text(b,txt,(s*7.878+.396*(j*2-1),front-.131,10.71),.572,gold,'STXINGKA.TTF',vertical=True,spacing=1.54,depth=.011)
  terrace(b,s*20.35,-.2,h,22.28,12.61,False)
  roofparts=B('赭瓦屋坡',(7+s*20.35,142.77,h+.85),pi/2);gable(roofparts,0,0,.1,11.296,21.27,1.74,white,tile,white,.0);roofparts.done()
  b.box((s*6.101,-4.804,8.627),(.727,3.04,1.238),white);b.box((s*6.11,-4.804,12.431),(.746,3.04,1.241),white)
 b.slab(0,-.2,H*3-.07,19.513,12.28,H*2+.554,m);sash(b,0,5.955,13.889,10.736,2.082,13,1,al,False,True);sash(b,0,5.958,17.496,13.721,2.167,14,1,al,False,True);b.slab(0,front+.436,H*3-.194,12.361,.783,.685,m);b.box((0,front+.773,13.509),(11.662,1.316,2.713),inside);sash(b,0,front-.051,13.516,11.668,1.974,13,-1,al,False,True);b.box((0,front-.061,12.228),(12.052,.302,.738),m)
 for s in [-1,1]:sash(b,s*5.625,front+.032,17.637,7.996,2.134,8,-1,al,False,True)
 b.slab(0,-.24,7.44,12.608,2.33,.242,flat);b.slab(0,-4.604,7.467,12.905,2.991,.319,flat);rails(b,0,-5.98,7.786,12.163,iron);rails(b,0,-3.19,7.786,12.163,iron)
 for i in range(9):
  x=-6+i*1.334;b.beam((x,-5.967,7.449),(x+1.33,-5.967,6.72),.088,.095,iron);b.beam((x+1.33,-5.967,6.72),(x+1.33,-5.967,7.449),.089,.09,iron)
 b.box((0,-5.969,6.671),(12.267,.19,.144),iron);b.box((0,-5.969,7.405),(12.296,.187,.12),iron)
 for yp in [front-.006,5.964]:
  pts=[(-9.797,yp,19.29),(9.797,yp,19.29),(9.797,yp,20.495),(0,yp,23.219),(-9.797,yp,20.495)];b.face(pts,m,[(x,z) for x,y,z in pts]);b.slab(0,yp,18.85,19.541,.211,1.538,m)
  for s in (-1,1):b.beam((0,yp,23.216),(s*9.814,yp,20.462),.117,.254,white)
 for s in (-1,1):
  pts=[(0,front,23.196),(s*9.82,front,20.45),(s*9.82,5.98,20.45),(0,5.98,23.196)];b.face(pts,tile,[(x,y) for x,y,z in pts])
 b.rod((0,-6.59,20.494),(0,-6.373,20.494),.844,iron,8);b.panel((0,-6.606,20.494),1.513,1.513,decal('clock.png',.52,.04,True))
 for s in [-1,1]:
  a=.537*s;pts=[(2.16*cos(k*tau/96)*cos(a)-.855*sin(k*tau/96)*sin(a),-6.756,20.494+2.16*cos(k*tau/96)*sin(a)+.855*sin(k*tau/96)*cos(a)) for k in range(97)];b.line(pts,.044,iron,7)
 b.done(bev=.012,segments=1)
def library():
 b=B('成功图书馆 · 曲面绿玻璃',(-27,59,.54),pi/2);b.slab(0,0,0,34.25,21.618,15.74,stone);terrace(b,0,0,15.74,34.26,21.62,False);b.slab(0,.15,15.78,11.41,13.9,7.67,stone);terrace(b,0,.15,23.396,11.5,13.99,False)
 for k in range(4):
  z=3.888*k
  for j in [-4,-3,-2,2,3,4]:
   u=j*3.65;sash(b,u,-10.81,z+2.153,2.8,2.143,3,-1,al,False,True);b.box((u,-11.126,z+3.38),(3.55,.756,.415),stone)
   if k in (1,2):rails(b,u,-11.48,z+.76,3.339,sl,.774)
  for sign in [-1,1]:
   for j in range(-2,3):
    x=sign*17.128;y=4.083*j;b.box((x+sign*.06,y,z+1.999),(.139,3.026,2.184),pick(glasses))
    for a in [-1.5,-.5,.5,1.5]:b.box((x+sign*.151,y+a,z+2.012),(.101,.057,2.236),al)
    b.box((x+sign*.161,y,z+2.598),(.192,3.125,.059),iv)
 for sign in [-1,1]:
  b.slab(sign*4.625,-9.099,0,1.872,6.94,22.33,facing);b.slab(sign*4.61,-12.67,0,1.336,.628,5.331,facing)
 for i in range(7):
  x=(i-3)*1.083;y=-13.57+x*x*.088
  for j in range(9):b.box((x,y,5.09+(j+.5)*1.915),(1.077*sqrt(1+.176**2*x*x),.249,1.89),pick(teals),atan2(.176*x,1))
 b.slab(0,-11.55,5.08,8.191,2.015,17.191,dark);b.slab(0,-10.167,22.183,8.798,6.785,.223,flat);b.slab(0,-12.147,4.872,11.574,4.256,.252,white);b.slab(0,-10.88,0,8.077,.41,4.914,dk);sash(b,0,-11.065,2.071,7.966,4.05,8,-1,al,False,True);local_text(b,'成功圖書館',(0,-13.798,14.296),1.438,gold,'STKAITI.TTF',vertical=True,spacing=1.469,depth=.048)
 b.cyl((0,1,24.278),4.283,1.166,facing,48);b.ball((0,1,24.395),(4.192,4.192,3.74),mat('95a1a0',.341,.663),72,46)
 for j in range(28):
  t=tau*j/28;b.line([(4.204*cos(t)*cos(a*pi/42),1+4.204*sin(t)*cos(a*pi/42),24.411+3.763*sin(a*pi/42)) for a in range(22)],.038,al,7)
 for t in [-1,1]:b.line([(t*.864,1+4.18*cos(a*pi/38),24.45+3.843*sin(a*pi/38)) for a in range(39)],.094,ash)
 def slit(x,i):return (x,1+4.22*cos(i*pi/48),24.462+3.853*sin(i*pi/48))
 for i in range(43):
  b.face([slit(-.849,i),slit(-.849,i+1),slit(.849,i+1),slit(.849,i)],sl)
  for s in [-1,1]:b.face([slit(s*.843,i),slit(s*.843,i+1),(s*.843,1+4.002*cos((i+1)*pi/48),24.315+3.621*sin((i+1)*pi/48)),(s*.843,1+4.002*cos(i*pi/48),24.315+3.621*sin(i*pi/48))],iv)
 for s in (-1,1):
  for i in range(5):
   x=s*5.756;z=3.838*i+2.067;b.box((x,-7.929,z),(.137,3.472,1.843),glasses[2]);b.box((x+.106*s,-7.931,z),(.105,.077,1.831),iv);b.box((x+.103*s,-7.927,z+.358),(.111,3.483,.071),iv)
   if i in (1,3):air(b,8.629*s,-10.828,z-1.497,-1)
 for s in [-1,1]:
  for i in range(3):
   y=-.875+i*3.927;b.box((s*5.744,y,17.911),(.101,2.667,1.915),glasses[3]);b.box((s*5.811,y,17.911),(.122,.064,1.952),iv);b.box((s*5.819,y,18.412),(.144,2.695,.062),iv)
 for t in [-1,1]:
  for j in [-1,0,1]:sash(b,j*3.58,-6.802,17.65+3.9*(t+1)/2,2.472,1.899,3,-1,al,False)
 b.done(bev=.015,segments=1)
def redhall(n,x,y,z,w=39,d=13.4):
 b=B(n,(x,y,z),-pi/2);h=19.27;H=3.824;w2=w*.5;dy=-d*.5
 b.slab(0,1.36,0,w,d-2.72,h,red);b.slab(0,1.36,h-.19,w+.37,d-2.15,.389,white)
 for j in range(5):
  z1=j*H;b.slab(0,dy+1.319,z1,w+.22,3.081,.25,white);b.slab(0,dy+.05,z1,w,.259,1.385 if j else .26,red);b.box((0,dy-.032,z1+1.394 if j else z1+.241),(w+.16,.39,.091),white)
  for i in range(8):
   u=(i-3.5)*w/8;sash(b,u,dy+2.711,z1+1.999,w/8*.684,2.08,4,-1,iv,True,True);sash(b,u,-dy,z1+1.892,w/8*.664,2.03,4,1,iv,True,True);b.slab(u-w/16,dy+.255,z1,.39,.536,H,white)
   if j==4:b.box((u,dy+.09,z1+3.036),(w/8,.51,1.145),red)
   if i%2==0:air(b,u+.194,-dy,z1+.526,1)
  for sign in [-1,1]:
   for u in [-.08,3.968]:
    b.box((sign*(w2+.075),u,z1+1.89),(.187,2.851,2.063),pick(glasses))
    for k in [-1.5,-.5,.5,1.5]:b.box((sign*(w2+.192),u+.929*k,z1+1.89),(.093,.081,2.148),iv)
    for k in [-1,1,.39]:b.box((sign*(w2+.178),u,z1+1.89+k),(.176,2.973,.105),white)
    b.box((sign*(w2+.292),u,z1+.799),(.694,3.206,.145),white)
    for k in range(15):b.box((sign*(w2+.562),u+(k-7)*.205,z1+.993),(.071,.061,.326),white)
    b.box((sign*(w2+.562),u,z1+1.168),(.148,3.016,.094),white)
 for sign in [-1,1]:
  u=sign*(w2-4.546);b.slab(u,dy+2.02,0,9.131,6.46,h+1.34,red);b.slab(u,dy+2.032,0,9.271,6.629,5.244,pbr('rustgranite',4.7,(1.46,1.59,1.74),.65,.61,.66));b.slab(u,dy+2.012,5.221,9.513,6.931,.252,white);b.slab(u,dy+2.012,h-2.087,9.305,6.762,3.015,facing);b.slab(u,dy+2.04,h-2.19,9.562,6.926,.223,white);b.slab(u,dy+2.012,h+.898,10.273,7.53,.345,white);b.slab(u,dy+2.02,h+1.19,9.496,6.998,.28,red);b.slab(u,dy+2.02,h+1.437,9.572,7.029,.117,white)
  y1=dy-1.231;xf=u-sign*2.688
  for j in range(4):
   z1=2.153+j*3.811;b.box((xf,y1-.026,z1),(1.932,.063,2.649),white);b.box((xf,y1-.096,z1),(1.626,.094,2.411),dark)
   for a in range(7):
    for k in range(10):
     x1=xf+(a-3)*.213;z2=z1+(k-4.5)*.229;b.box((x1,y1-.199,z2),(.171,.168,.176),red,(0,.7854,0))
   b.box((xf,y1-.267,z1-1.361),(2.222,.716,.131),white);b.box((xf,y1-.551,z1-1.004),(2.031,.143,.135),white)
   for k in range(9):b.cyl((xf+(k-4)*.222,y1-.562,z1-1.165),.058,.34,white,7)
  b.box((u,dy-1.412,18.719),(6.486,.097,1.875),dk)
  for k in range(8):b.box((u,dy-1.546,17.927+k*.218),(6.504,.16,.074),iv)
  for e in [-1,1]:b.slab(u+e*3.431,dy-1.423,17.29,.298,.338,2.862,white)
  if sign<0:
   local_text(b,'吕清治',(u-.186,dy-1.283,13.29),1.265,gold,vertical=True,spacing=1.237,depth=.048);local_text(b,'教学楼',(u-1.704,dy-1.283,11.407),1.21,gold,vertical=True,spacing=1.27,depth=.048);local_text(b,'学府校区',(u-3.364,dy-1.278,11.389),.365,gold,vertical=True,spacing=1.136)
  else:
   b.slab(u+.767,dy-1.303,6.096,2.456,.224,10.323,white);b.slab(u+.767,dy-1.416,6.338,2.076,.073,9.814,gray);local_text(b,'陈守仁大礼堂',(u+.767,dy-1.51,11.21),1.11,gold,vertical=True,spacing=1.239)
 b.slab(0,dy-1.986,.079,10.702,4.152,.226,granit);b.slab(0,dy-1.893,.313,10.413,3.856,.201,granit)
 for u in [-4.197,-3.084,3.084,4.197]:
  b.cyl((u,dy-3.119,4.575),.384,8.197,white,24,.321);b.slab(u,dy-3.119,.491,1.08,1.08,.522,granit)
  for k in range(4):b.cyl((u,dy-3.119,8.116+.142*k),.38+k*.068,.158,white,24)
 b.slab(0,dy-1.61,8.564,10.751,4.654,.719,white);gable(b,0,dy-1.698,9.266,10.677,4.624,2.528,white,tile,white,.269,True);b.slab(0,dy-1.587,9.081,11.418,5.617,.268,white)
 for xx in [-7.65,-6.032,-4.26,-2.24,0,2.24,4.26,6.032,7.65]:b.slab(xx,dy+.078,h,.073,.133,.992,sl)
 b.box((0,dy+.669,h+.995),(16.105,2.571,.102),mat('6d8384',.178,.45));b.done(bev=.015,segments=1)
def mingzhi():
 b=B('明治楼 · 闽南山墙',(-27.4,19.4,.02),pi/2);w=32.5;d=19.2;H=3.737;h=H*5;b.slab(0,0,0,w,d,h,stone)
 for s in [-1,1]:
  x=10.807*s;b.slab(x,-1.175,0,10.931,18.22,h+.163,white);b.slab(x,-1.257,0,10.961,18.45,.798,granit);b.slab(x,-1.193,h,11.295,18.972,.379,white);gable(b,x,-.93,h+.353,10.76,19.01,2.516,red,tile,white,.402,True)
  for j in [-1,1]:b.slab(x+j*4.739,-10.39,0,1.379,.652,h,red)
  for k in range(5):
   z=k*H
   for sign in (-1,1):sash(b,x+sign*2.108,-10.327,z+1.932,3.083,2.138,4,-1,iv,False,True)
   for q in range(5):
    y=-7.916+q*3.763;b.box((s*16.33,y,z+1.923),(.152,2.649,2.186),pick(glasses))
    for ii in [-1.5,-.5,.5,1.5]:b.box((s*16.464,y+ii*.87,z+1.939),(.112,.07,2.206),ash)
    for zz in [.814,2.441,3.04]:b.box((s*16.419,y,z+zz),(.249,2.86,.098),iv)
    if not k:b.slab(s*16.44,y-1.806,0,.379,.77,h,red)
   b.box((0,-9.74,z+.27),(10.708,.525,.391),white);sash(b,3.528*s,-9.631,z+1.971,2.021,2.107,3,-1,al,False,True)
 b.slab(0,-9.971,.33,4.563,1.267,h+.479,white);b.slab(0,-10.603,4.006,2.496,.152,12.706,iron);b.slab(0,-10.693,4.128,2.33,.121,12.452,white);local_text(b,'明治楼',(0,-10.779,10.387),1.208,gold,vertical=True,spacing=1.844,depth=.03)
 for e in [-1,1]:b.slab(e*2.461,-10.433,0,.909,.456,h+.22,red)
 terrace(b,0,0,h,10.218,19.452);b.slab(0,-9.81,h+.173,10.432,2.358,1.291,white);b.done(bev=.021,segments=1)
def lvfront():
 b=B('学府街 · 红墙漏窗',(30,15.817,.013));w=26.2;d=22.67;h=16.71;y=-11.336;b.slab(0,0,0,w,d,h,red);b.slab(0,0,0,w+.291,d+.187,4.242,pbr('rustgranite',5,(1.43,1.48,1.53),.54,.4,.42));b.slab(0,0,4.171,w+.41,d+.447,.266,white);terrace(b,0,0,h,w,d,False)
 for rot in [0,-pi/2]:
  a=B('镂空砖墙',(30,15.817,.016),rot);yf=y if rot==0 else -13.106;wid=w if rot==0 else d
  a.slab(0,yf-.096,14.263,wid+.15,.279,2.449,facing);a.slab(0,yf-.224,14.071,wid+.38,.342,.247,white);a.slab(0,yf-.185,h,wid+.414,.474,.291,white)
  for s in [-1,1]:
   xf=s*wid*.31;a.box((xf,yf-.28,15.526),(wid*.345,.12,1.997),dark)
   for k in range(10):a.box((xf,yf-.376,14.598+k*.199),(wid*.346,.19,.07),iv)
   for j in [-1,1]:a.box((xf+j*wid*.114,yf-.411,15.534),(.207,.25,2.128),white)
   for k in range(2):
    z1=k*4.041+6.938;a.box((xf,yf-.194,z1),(2.902,.38,3.353),white);a.box((xf,yf-.399,z1),(2.473,.092,3.114),dark)
    for u in range(-5,6):
     for v in range(-6,7):a.box((xf+.217*u,yf-.48,z1+.234*v),(.149,.21,.162),red,(0,.7854,0))
    a.box((xf,yf-.428,z1-1.862),(3.512,.944,.265),white);a.box((xf,yf-.843,z1-1.323),(3.113,.221,.16),white)
    for j in range(-7,8):a.cyl((xf+j*.206,yf-.845,z1-1.542),.077,.389,white,10)
   for xf2 in [xf-wid*.118,xf+wid*.118]:a.slab(xf2,yf-.195,.08,.288,.398,14.21,white)
   sash(a,xf,yf-.114,2.18,3.521,2.646,5,-1,iron,True)
  a.slab(0,yf-.232,4.026,4.209,.342,9.073,white);a.slab(0,yf-.419,4.224,3.734,.12,8.694,dark)
  for j in range(8):
   for i in range(-1,2):
    xp=i*1.208;zp=4.789+j*1.032;u=[(-.41,-.347),(-.41,.348),(.399,.348),(.399,-.332),(-.088,-.332),(-.088,.051),(.086,.051)]
    for (xa,za),(xb,zb) in zip(u,u[1:]):a.beam((xp+xa,yf-.542,zp+za),(xp+xb,yf-.542,zp+zb),.157,.148,white)
  a.done(bev=.012,segments=1)
 gable(b,0,-8.994,h+.16,7.327,5.188,2.226,red,tile,white,.334);b.slab(0,-11.672,13.473,7.34,.43,3.441,red);b.slab(0,-11.87,13.389,7.501,.391,.221,white);b.done(bev=.025)
def school_set():
 yifeng();library();mingzhi();redhall('吕清治教学楼',26.55,45.363,.56,35.201);lvfront();block('吕清治楼北翼',(48.084,61.5,.54),31.26,13.35,5,0,red,4.465,True,False,True,True);block('陈伟利文化艺术中心',(82.81,95.3,.54),31.675,17.03,5,-pi/2,red,4.03,True,False,False,True,'陈伟利文化艺术中心');block('校友楼',(66.06,156.92,.54),24,12.31,4,-pi/2,white,4,True,True,False,True,'校友楼');block('梅石楼',(4.118,184.502,.54),51.906,11.968,5,radians(8),warm,4.04,False,False,True,True,'梅石楼');block('梅石楼东翼',(39.85,182.662,.54),20.563,10.18,5,radians(8),warm,4,False,True,True,True);block('科学技术楼',(15.131,221.897,.54),97.77,18.646,6,radians(-7),stone,4.12,False,False,True,True,'科学技术楼');block('科学技术楼东翼',(65.799,201.265,.54),39.83,14.742,6,-pi*.564,stone,4.4,False,False,True,False);block('学生宿舍',(4,282.61,.54),28.621,14.533,6,radians(-9),warm,3.681,False,False,False,True);block('学校食堂',(9.39,307.36,.54),27.238,19.766,5,radians(-9),stone,4,False,False,False,True,'学生餐厅');block('体育训练馆',(-68,205,.54),51.92,22.36,3,-.131,white,5.56,False,True,False,True,'体育训练馆')
 roof=B('梅石楼 · 闽南红瓦屋面',(4.118,184.502,20.465),pi/2+radians(8));gable(roof,0,0,.064,11.545,51.499,1.922,white,tile,white,.2);roof.done()
