from film import *
from night import load,metalpic,cloudfield
A,B=2160,3240;scale=A/2357;top=B-round(scale*1779);rng=np.random.default_rng(1946)
def gradient(y,levels):return np.stack([np.interp(y,[a for a,_ in levels],[b[i] for _,b in levels]) for i in range(3)],-1).astype('float32')
def feather(x,y,x0,y0,r1,r2):return np.exp(-((x-x0)/r1)**2-((y-y0)/r2)**2)
def stars():
 y=np.arange(B,dtype='float32')[:,None];x=np.arange(A,dtype='float32')[None,:];orig=load('observatory');a=cv2.resize(orig[:1120],(A,1382),interpolation=cv2.INTER_LANCZOS4);g=(a.astype('float32')-cv2.GaussianBlur(a,(0,0),18).astype('float32'));c=gradient(y,[(0,[50,29,11]),(510,[83,53,16]),(923,[119,82,37]),(1371,[146,121,75]),(1640,[171,175,171]),(1911,[175,194,242]),(2250,[136,174,241]),(2890,[71,71,85])]);c=np.broadcast_to(c,(B,A,3)).copy();c[:len(a)]+=g*smooth((1380-y[:1382])/571)[:,:,None]*.81;c[:len(a)]+=(cv2.GaussianBlur(a,(0,0),13).astype('float32')-np.mean(a,axis=1,keepdims=True))*.391*smooth((1380-y[:1382])/329)[:,:,None]
 for i in range(3740):
  ax=int(rng.uniform(0,A));ay=int(rng.uniform(-35,1675));z=rng.random()**3;strength=(27+z*148)*float(smooth((1800-ay)/691));d=rng.uniform(.5,3.18);xy=(ax,ay);cv2.circle(c,xy,round(.3+z*.49),tuple(float(k) for k in c[max(ay,0),ax]+strength*RATIO),-1,cv2.LINE_AA)
 low=cloudfield(147,(B,A));c+=(low*(.964+np.sqrt(np.sin(y/1350)**2)*1.696))[:,:,None]*np.array([1.907,1.744,1.477],np.float32);c+=feather(x,y,1702,1692,598,325)[:,:,None]*np.array([0,25,49],np.float32)
 return c
RATIO=np.array([1,.958,.86],np.float32)
def school(c):
 pic=load('yifeng');h,w=pic.shape[:2];x=np.arange(w,dtype=np.float32)[None,:];y=np.arange(h,dtype=np.float32)[:,None]
 # The observer's view from Meishi Square. Preserve the contours of the lit windows and the clock.
 roof=[(0,501),(95,505),(95.1,523),(751,553),(762,550),(770,535),(1131,450),(1464,568),(1465,584),(1647,595),(2048,612),(2050,599),(2278,606),(2283,750),(2298,753),(2306,790),(2356,840)];line=np.interp(x,*zip(*roof));m=smooth((y-line+1.61)/3.2);pole=1158-y*.0195;flag=((np.abs(x-pole)<9.358)&(y<1086)).astype(np.uint8);cl=pic[496:620,1085:1107][:,::-1].copy();pic=cv2.inpaint(pic,flag,4,cv2.INPAINT_TELEA);pic[496:620,1138:1160]=cl;pic=cv2.bilateralFilter(pic,5,14,3);pic=cv2.addWeighted(pic,1.19,cv2.GaussianBlur(pic,(0,0),2.41),-.19,0);pic=pic.astype('float32');lum=np.mean(pic,axis=2);side=feather(x,y,1686,688,495,379)
 pic=pic*np.array([.944,.973,1.133],np.float32)+np.array([13,5,1],np.float32);pic+=np.array([1,21,38],np.float32)*side[:,:,None];pic+=np.array([8,1,-1],np.float32)*smooth((179-lum)/148)[:,:,None];f=smooth((y-1315)/472);pic=pic*(1-.844*f[:,:,None])+np.array([21,16,6],np.float32)*f[:,:,None];p=cv2.resize(pic,(A,B-top),interpolation=cv2.INTER_AREA);m=cv2.resize(m.astype('float32'),(A,B-top),interpolation=cv2.INTER_AREA);c[top:]=c[top:]*(1-m[:,:,None])+p*m[:,:,None];return c
def paper(c):
 x,y=np.arange(A,dtype='float32')[None,:],np.arange(B,dtype='float32')[:,None];glow=feather(x,y,1611,1216,413,192)[:,:,None];c+=glow*np.array([2,8,12],np.float32);p=np.array([[237,1776],[763,1679],[1063,1493],[1093,1367],[922,1355],[849,1497],[1048,1528],[1286,1347],[1394,1271]],np.float32);from scipy.interpolate import splprep,splev;sp,_=splprep(p.T,s=0,k=3);q=np.array(splev(np.linspace(0,1,390),sp)).T;trail=np.zeros((B,A),np.uint8)
 for i in range(len(q)-1):
  a,b=q[i:i+2];v=i/(len(q)-1);alpha=int((164+49*sin(v*24))*v**.69);cv2.line(trail,tuple(np.rint(a*8).astype(int)),tuple(np.rint(b*8).astype(int)),alpha,1+int(v>.64),cv2.LINE_AA,3)
 c+=(trail*.392+cv2.GaussianBlur(trail,(0,0),3.45)*1.35)[:,:,None]*np.array([.694,.905,1.0],np.float32)
 p1=(1780,1041);p2=(1312,1198);p3=(1413,1252);p4=(1455,1367);p5=(1508,1297);p6=(1681,1355);p7=(1468,1266);mask=np.zeros((B,A),np.uint8);cv2.fillPoly(mask,[np.array([p1,p2,p3,p4,p5,p6],np.int32)],201,cv2.LINE_AA);c+=cv2.GaussianBlur(mask,(0,0),25)[:,:,None]*np.array([.048,.105,.113],np.float32)
 for pts,clr,delta in [([p1,p3,p4],(114,126,134),19),([p1,p4,p5],(196,201,199),-33),([p1,p2,p3],(240,251,253),-17),([p1,p7,p4],(124,141,149),24),([p1,p7,p6],(217,239,251),-16),([p1,(1665,1349),p6],(194,211,221),-22)]:
  mask2=np.zeros((B,A),np.uint8);cv2.fillPoly(mask2,[np.array(pts,np.int32)],255,cv2.LINE_AA);yy,xx=np.nonzero(mask2);al=(mask2[yy,xx]/255)[:,None];fac=((xx-1553)/456)[:,None];c[yy,xx]=c[yy,xx]*(1-al)+(clr+delta*fac)*al
 cv2.line(c,p1,p7,(240,253,255),2,cv2.LINE_AA);return c
def cover():
 c=paper(school(stars()));y=np.arange(B,dtype='float32')[:,None];x=np.arange(A,dtype='float32')[None,:];star=feather(x,y,1504,1652,468,254);c+=star[:,:,None]*np.array([13,23,32],np.float32);c+=rng.normal(size=(B,A,1)).astype('float32')*1.223;im=Image.fromarray(cv2.cvtColor(rgb8(c),cv2.COLOR_BGR2RGB)).convert('RGBA');d=ImageDraw.Draw(im);ivory=(251,239,213,232);sea=(216,222,212,255);a=artwork();a=Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA));im.alpha_composite(a,(186,233));spaced(d,(1080,186),'WIND OVER YIFENG',font('GARA.TTF',43),17,ivory,'c');d.line((295,189,593,189),fill=(238,232,211,159),width=2);d.line((1569,189,1867,189),fill=(238,232,211,159),width=2);spaced(d,(1080,3026),'风从学府街来',font('STZHONGS.TTF',62),29,ivory,'c');spaced(d,(1080,3144),'QUANZHOU    /    XUEFU CAMPUS',font('GARA.TTF',36),10,sea,'c');im.convert('RGB').save(OUT/'风过一峰_竖版海报.jpg',quality=96,subsampling=0,dpi=(300,300))
if __name__=='__main__':cover()
