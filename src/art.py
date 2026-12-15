from pathlib import Path
from PIL import Image,ImageDraw as Draw,ImageFont,ImageFilter,ImageOps
import numpy as np, random as r,math,cv2
from math import sin,cos,pi,tau
out=Path(__file__).resolve().parents[1]/'assets'/'decal';out.mkdir(exist_ok=True)
r.seed(2106);rng=np.random.default_rng(4209)
def ff(sz,f='STXINGKA.TTF'):return ImageFont.truetype('C:/Windows/Fonts/'+f,sz)
def save(im,name):im.save(out/name)
def texture(im,noise=3):
 w,h=im.size;a=np.asarray(im).astype('float32');a+=rng.normal(0,noise,(h,w,1));return Image.fromarray(a.clip(0,255).astype('uint8'))
def wr(x,y,txt,sz,c,hand=True,font='STXINGKA.TTF'):
 f=ff(sz,font)
 if hand:
  for a in txt:
   d.text((x+r.randrange(-2,3),y+r.randrange(-4,4)),a,c,font=f,anchor='lm');x+=int(sz*.98) if ord(a)>128 else f.getlength(a)
 else:d.text((x,y),txt,c,font=f,anchor='lm')
def chalk():
 global d
 w,h=3600,1152;cloud=np.zeros((h,w),np.float32)
 for n,k in [(4,6),(24,4),(72,5),(300,2)]:cloud+=cv2.resize(rng.normal(0,k,(n,n*3)),(w,h),interpolation=cv2.INTER_CUBIC)
 paper=Image.fromarray(np.clip(cloud[:,:,None]+np.array([35,64,61]),0,255).astype('uint8'));d=Draw.Draw(paper,'RGBA')
 for _ in range(750):
  x=r.randrange(w);y=r.randrange(h);d.line((x,y,x+r.randrange(50,520),y+r.randrange(-35,35)),(200,222,205,r.randrange(1,10)),r.randrange(1,8))
 for i in range(3):d.line((1110+8*i,54,1104+i*6,1095),(204,217,201,36),2)
 ice='#dfecdf';yellow='#fae4a0';sky='#afd7df';pink='#ffb09f'
 wr(104,135,'一   课 前 小 记',69,yellow)
 for i,t in enumerate(['东风随春归，','发我枝上花。']):wr(151,340+138*i,t,105,ice)
 wr(545,625,'— 李白《落日忆山中》',42,sky)
 wr(1370,155,'记 叙 文 写 作',92,ice);d.line((1348,218,2030,212),yellow,4)
 wr(1240,348,'从一处熟悉的景物写起',62,yellow);wr(1240,492,'观察',68,ice);wr(1240,672,'联想',68,ice);wr(1240,852,'表达',68,ice)
 for i,t in enumerate(['光影、色彩、声音','时间的流动','属于自己的校园记忆']):
  y=496+180*i;d.line((1430,y,1570,y-8),ice,4);d.line((1540,y-28,1570,y-8,1541,y+11),ice,4);wr(1610,y,t,58,sky if i!=1 else pink)
 d.line((2468,72,2478,1090),(177,224,212,83),3);wr(2600,160,'课后练笔',72,yellow);wr(2580,351,'《 风 过 一 峰 》',76,ice);wr(2600,537,'借景抒情 · 动静结合',49,sky)
 for x,y,sz in [(150,907,1),(2600,922,.9)]:
  for c in [((0,10),(463,-166),(275,76),(175,4),(463,-166)),((175,4),(145,82),(219,35)),((0,10),(175,4))]:d.line([(x+u*sz,y+v*sz) for u,v in c],ice,4)
  for i in range(110):
   if i%9<5:d.point((x+480+i*3,y-144-65*sin(i/29)),yellow)
 wr(3340,953,'值日',43,ice);d.line((3270,988,3526,988),yellow,3)
 a=np.array(paper);erased=(a[:,:,0]>120)&(rng.random((h,w))>.85);a[erased]=(a[erased]*.72);save(texture(Image.fromarray(a),6),'chalk.png')
def notebook():
 global d
 for k in range(2):
  pic=Image.new('RGB',(1140,1560),'#f3eedb');d=Draw.Draw(pic)
  d.line((74,132,1060,132),'#64878e',4);d.line((74,143,1060,143),'#64878e',1)
  wr(82,84,'随 笔   /   校 园',31,'#678e90',False,'simfang.ttf');wr(818,81,'____月____日',32,'#678e90',False,'simfang.ttf')
  for i in range(20):d.line((72,222+64*i,1060,222+64*i),'#9eb3b6',2)
  c='#334876';ink='#465573'
  if k==0:
   wr(350,177,'风 过 一 峰',60,c)
   for i,t in enumerate(['    风从学府街来。','    它掠过旧校门的树梢，穿过回廊，把','一教室的日光吹得微微发亮。','','    钟声刚停。窗外，操场上红色的跑道','绕了一个很大的弯，又回到起点。','    课本翻到下一页，我在页角折了一只','小小的纸飞机。','','    如果让它飞，会落在哪里？']):wr(94,255+i*64,t,47,c)
   for _ in range(4):
    d.line([(140+u*4,1240-v*3+r.random()*5) for u,v in [(0,0),(118,55),(80,-21),(42,2),(118,55)]],ink,2);d.line([(140+u*4,1240-v*3+r.random()*4) for u,v in [(0,0),(42,2),(34,-24),(57,-9)]],ink,2)
   for i in range(130):
    if i%9<6:d.ellipse((670+i*2,1100+65*sin(i*.06),674+i*2,1104+65*sin(i*.06)),ink)
  else:
   wr(375,180,'一峰书院',55,c);wr(95,256,'嘉靖八年，公元一五二九年。',47,c);wr(95,322,'梅石，状元，一座城市的书声。',47,c)
   for x in [215,393,755,933]:d.rectangle((x-32,828,x+32,1160),outline=ink,width=3)
   for x,rad in [(302,57),(574,150),(846,57)]:d.arc((x-rad,857,x+rad,857+2*rad),180,360,ink,4)
   d.line([(146,823),(146,730),(328,730),(328,613),(823,613),(823,730),(1002,730),(1002,823),(146,823)],ink,4);wr(409,721,'院 書 峰 一',49,c);d.line((115,1161,1046,1161),ink,4)
  save(texture(pic,3),f'page{k}.png')
 for i,(title,c1,c2) in enumerate([('语文','#eeecda','#207b80'),('物理','#e7edef','#405985'),('数学','#f1e4bd','#ad5437'),('英语','#d6e4ee','#294b74'),('练习本','#cadad3','#376761'),('课堂笔记','#b7bfcf','#343e57')]):
  pic=Image.new('RGB',(760,1050),c1);d=Draw.Draw(pic);d.rectangle((0,0,26,1050),c2);wr(99,90,'泉 州 · 学 府',24,c2,False,'simfang.ttf');wr(97,260,' '.join(title),109,c2,False,'STZHONGS.TTF');d.line((89,350,645,350),c2,2)
  for j in range(55):d.line([(u,700+j*8+38*sin(u*.014+j*.075)+u*.08) for u in range(27,760,5)],c2,3)
  for j,t in enumerate(['班 级','姓 名']):wr(400,424+52*j,t,23,c2,False,'simfang.ttf');d.line((480,443+j*52,642,443+j*52),c2,1)
  save(texture(pic),f'book{i}.png')
def graphics():
 global d
 pic=Image.new('RGB',(1200,800),'#e51c23');d=Draw.Draw(pic)
 for x,y,rad in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
  a=-pi/2 if rad==3 else math.atan2(5-y,5-x);d.polygon([(40*(x+rad*cos(a+.8*pi*i)),40*(y+rad*sin(a+.8*pi*i))) for i in range(5)],fill='#ffdf32');d.polygon([(40*(x+rad*cos(a+.8*pi*i)*.46),40*(y+rad*sin(a+.8*pi*i)*.46)) for i in range(5)],fill='#ffdf32')
 save(pic,'flag.png')
 for i in [0,1]:
  pic=Image.new('RGB',(1024,1024),'#faf8f1');d=Draw.Draw(pic)
  for j in range(60):
   a=j*tau/60;w=8 if j%5==0 else 3;rr=418 if j%5==0 else 444;d.line((512+rr*sin(a),512-rr*cos(a),512+469*sin(a),512-469*cos(a)),'#13212b',w)
  for j in range(1,13):d.text((512+340*sin(j*pi/6),512-340*cos(j*pi/6)),str(j),'#17232d',font=ff(95,'arialbd.ttf'),anchor='mm')
  for a,w,l,c in [((7+52/60)*tau/12,25,235,'#1a2835'),(52*tau/60,18,395,'#17232d'),(16*tau/60,5,434,'#b93128')]:d.line((512-56*sin(a),512+56*cos(a),512+l*sin(a),512-l*cos(a)),c,w)
  d.ellipse((483,483,541,541),'#b93731');a=Image.new('L',(1024,1024));Draw.Draw(a).ellipse((1,1,1022,1022),fill=255);pic.putalpha(a);save(pic,'clock.png')
 pic=Image.new('RGB',(2400,1120),'#f0ecdf');d=Draw.Draw(pic);d.rectangle((0,0,2399,210),'#157c7e');wr(140,100,'泉 州 第 一 中 学    ·    学 府 校 区',78,'#fffde9',False,'msyhbd.ttc')
 for k,t in enumerate(['校园风采','梅石书香','社团活动']):
  x=90+k*780;wr(x,306,t,65,'#32536e');d.line((x,383,x+650,383),'#387476',5)
  for j in range(15):d.line((x,430+40*j,x+r.randrange(470,650),430+40*j),'#667882',7)
 save(pic,'news.png')
 pic=Image.new('RGB',(1200,640),'#8e1722');d=Draw.Draw(pic)
 for i in range(45):d.line([(x,545-i+56*sin(x*.005+i*.031)) for x in range(0,1200,6)],'#ce6747',2)
 d.text((600,247),'梅 石 书 香','#ffe8b2',font=ff(167),anchor='mm');d.text((600,406),'福 建 省 泉 州 第 一 中 学','#fff7e1',font=ff(42,'STZHONGS.TTF'),anchor='mm');save(pic,'display.png')
chalk();notebook();graphics()
