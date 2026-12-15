from grounds import *
G=random.Random(373);ran=G.uniform
def leaves():
 b=B('雨后 · 落叶');tints=['8c6d32','846535','6b6335','bb9151','bb863f','9f562f','667625','ac6836','806334']
 for x,y,r,count,z in [(-8,6,6,180,.003),(9,7,8,230,.004),(-15,-3,9,162,.005),(6,-.5,4,150,.005),(-6,13,6,224,.004),(8,15,7,240,.005),(-3,21,2,21,.005),(6,21,2,17,.005),(-6,32,8,134,.544),(11,39,8,75,.544),(-8,47,6,136,.544),(-4,85,11,150,.546),(17,87,12,199,.546)]:
  for _ in range(count):
   a=ran(0,tau);rad=r*ran(.18,1.0);p=V((x+rad*cos(a),y+rad*sin(a),z+ran(.001,.004)));a=ran(0,tau);v=V((cos(a),sin(a),0))*ran(.016,.067);k=V((v.y,-v.x,0))*ran(.32,.485);c=G.choice(tints);up=V((0,0,ran(.003,.009)));l=p-v*1.01;h=p+v;mid=p-v*.226+up*.391
   for sign in [-1,1]:b.face([l+up,mid+sign*k,h+up*.5,p+up],c)
 b.done()
def ivy():
 b=B('图书馆 · 藤蔓与新叶');leaf=[mat(c,.52) for c in ['476c25','567431','5b7129','7e8e3a','32481b','24391b','2c552a','3d5e34']];stem=mat('514a28');darkgreen=mat('183914')
 for y0 in [54.392,63.762]:
  for j in range(22):
   y=y0+ran(-.736,.736);top=22.38;length=ran(2.3,17.3)*(1-.45*abs(y-y0));x=-14.028+ran(-.066,.18);pts=[];steps=int(length*9)
   for k in range(steps):
    t=k/steps;loc=V((x+.127*sin(k*.102+j),y+.094*sin(k*.21+j)+.18*sin(.142*k),top-length*t));pts.append(loc)
    for jj in range(4):
     p=loc+V((ran(-.04,.164),ran(-.152,.154),ran(-.054,.054)));a=ran(-2.02,2.02);v=V((ran(-.19,.15),cos(a),sin(a)))*ran(.058,.137);w=V((ran(-.48,.53),-v.z,v.y));w.x*=v.length;w*=.74;m=G.choice(leaf);b.face([p-v,p-w*.967,p+v*1.285,p+w],m)
   b.line(pts,.008,stem,5)
 b.done()
def vines():
 b=B('三角梅 · 学府街');C=['cb3e57','e4416e','e65676','ac1a4d','e58ba0','9c1f52'];L=['4f702d','415c2b','617a31','324627'];wood=grain('684733',.69,7,.52)
 for i in range(23):
  x=ran(-17.45,-12.204);y=ran(-1.32,-.926);z=ran(4.471,6.836);a=ran(0,tau);start=V((-15.267,-.83,3.777));center=V((x,y,z));b.rod(start,center,.03,wood,7,.008)
  for j in range(21):
   p=center+V((ran(-1.467,1.183),ran(-1.263,.237),ran(-.706,.775)));b.rod(center,p,.01,wood,6,.003)
   for k in range(15):
    point=p+V((ran(-.265,.266),ran(-.263,.26),ran(-.197,.198)));a=ran(0,tau);u=V((cos(a),sin(a),ran(-1,1)))*ran(.045,.09);v=V((-u.y,u.x,u.z*.5))*.59;b.face([point-u,point-v,point+u,point+v],G.choice(L))
   if G.random()<.79:
    for k in range(17):
     point=p+V((ran(-.159,.156),ran(-.17,.13),ran(-.134,.122)));a=ran(0,tau);g=G.choice(C)
     for e in range(3):
      u=V((cos(a),sin(a),ran(-.9,.98)))*.054;v=V((-u.y,u.x,u.z*.22))*.48;b.face([point,point+u*.4-v,point+u,point+u*.5+v],g);a+=tau/3
 b.done()
def bushes():
 # Clipped shrubs built from thousands of individually oriented leaves.
 def build(k):
  c=DB.collections.new('绿篱 · '+str(k));b=B('叶簇');mats=[mat(val,.64) for val in (['476124','677f29','859734','758a2e','9da941','546d28'] if k<2 else ['345732','3d6326','496d24','60732d','264521'])];b.ball((0,0,.336),(.479,.459,.373),mats[0],14,8)
  for i in range(1130):
   a=ran(0,tau);t=ran(-.83,1.538);u=V((cos(a)*cos(t),sin(a)*cos(t),sin(t)));p=V((0,0,.359))+u*ran(.434,.586);h=ran(0,tau);v=V((cos(h),sin(h),ran(-.498,.949)))*ran(.045,.094);w=V((-v.y,v.x,v.z*.6))*.498;b.face([p-v,p-w,p+v,p+w],G.choice(mats))
  b.done(c);return c
 cc=[build(i) for i in range(3)]
 def line(x,y,z,dx,dy,n,sz=1):
  for j in range(n):inst(G.choice(cc),(x+dx*j,y+j*dy,z),ran(0,tau),sz*ran(.819,1.124))
 for s in [-1,1]:
  line(7+s*8.592,84.913,.755,0,.684,68,.956);line(7+s*9.523,83.475,.751,.718*s,0,20,1.151);line(7+s*13.32,86.324,.765,0,5.616,8,2.384);line(s*12.984,6.03,.026,0,.676,18,1.048)
  for x,y,z in [(-9.1,7.51,.226),(9.03,7.79,.231),(-10.428,15.08,.232),(10.491,15.01,.23)]:
   for j in range(10):inst(G.choice(cc),(x+1.832*cos(pi*j/10)*s,y+1.862*sin(pi*j/10)*s,z),ran(0,tau),ran(.717,1.076))
 for x in [-11.197,-9.268]:line(x,43.597,.545,0,.654,46,.967)
 line(-15.827,-1.882,.004,.621,0,8,1.175)
def birds(s,count=8,dist=0):
 flights={'drone':((-49,82,68),(37,124,86)),'swoop':((-19,16,9),(4,17,12)),'arch':((-16,47,8),(19,49,11)),'courtyard':((-13,115,15),(22,117,20)),'track':((73,325,11),(41,346,17)),'rise':((19,142,30),(55,195,65)),'coda':((-6,164,53),(69,167,62)),'library':((-26,45,31),(-17,67,22))}
 if s not in flights:return
 p0,p1=[V(i) for i in flights[s]];d=p1-p0;speed=d.length/(dur[s]/FPS)
 for j in range(count):
  scl=ran(.78,1.21)*(1.5 if s in ['drone','coda','rise'] else 1);offset=V((ran(-6,6),ran(-6,6),ran(-1.537,1.532)));b=B('飞越 · 白羽');plume=mat('dedad0',.653);wing=mat('b3b8b9',.576);black=mat('43473f');b.ball((0,0,0),(.037,.146,.049),plume,10,6);b.ball((0,.137,.032),(.036,.055,.044),black,10,6);b.rod((0,.155,.033),(0,.209,.024),.023,mat('ac7249'),8,.001);b.face([(-.028,-.097,.018),(-.062,-.238,0),(.064,-.228,0),(.034,-.113,.021)],wing);root=b.done();root.scale=(scl,)*3;speed=ran(.78,1.24);phase=ran(0,tau);offset*=.64
  for sign in [-1,1]:
   f=B('翼');f.face([(0,.091,.016),(.182*sign,.097,.021),(.169*sign,-.061,.036),(0,-.081,.016)],plume);f.face([(.182*sign,.097,.021),(.364*sign,-.002,-.053),(.271*sign,-.079,-.033),(.169*sign,-.061,.036)],wing);f.face([(.344*sign,.015,-.041),(.41*sign,-.068,-.095),(.25*sign,-.091,-.031)],black);wingobj=f.done();wingobj.parent=root
   for fr in range(-1,dur[s]+4,2):keyed(wingobj,'rotation_euler',(0,sign*(.498*sin(.873*fr*speed+phase)-.168),0),fr)
  for fr in animation_frames(dur[s],6):
   t=(fr-1)/(dur[s]-1);p=p0+d*(t*speed+.084*phases(j))+offset;p.z+=.876*sin(3.024*t+phase);keyed(root,'location',p,fr);keyed(root,'rotation_euler',(.024,.237*sin(t*5+phase),atan2(-d.x,d.y)),fr)
def phases(j):return sin(j*1.528)
def fine(s):
 if s in ['gate','arch','swoop','courtyard','library']:leaves();ivy();vines();bushes()
 birds(s,9 if s in ['drone','rise','coda'] else 4)
