# -*- coding: utf-8 -*-
"""Finish in display space. All times are based on the same 30 fps clock as Blender."""
import sys,math,json,os,time,subprocess,functools,shlex,hashlib,contextlib
from pathlib import Path
from math import exp,sin,cos,pi
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import cv2, numpy as np
from functools import lru_cache
root=Path(__file__).resolve().parents[1];os.chdir(root);fps=30;W,H=3840,2160;cv2.setNumThreads(4);cv2.ocl.setUseOpenCL(False)
shots=[["drone",0,5.5],["gate",5.5,8],["arch",8,11.5],["swoop",11.5,14],["library",14,16.5],["courtyard",16.5,20],["hall",20,24],["desk",24,28],["room",28,32],["track",32,36],["hoop",36,39],["rise",39,44],["coda",44,48],["moon",48,51.2],["stars",51.2,56]]
names=[x[0] for x in shots];count={n:round((b-a)*fps) for n,a,b in shots};start={n:round(a*fps) for n,a,b in shots};N=sum(count.values());assert N==1680
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe();OUT=root/'output';OUT.mkdir(exist_ok=True);VIDEO=OUT/'风过一峰_泉州一中学府校区_4K.mp4';SMALL=OUT/'风过一峰_泉州一中学府校区_1080p.mp4';TMP=root/'post';TMP.mkdir(exist_ok=True);D=root/'assets/decal';credit='Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0, https://creativecommons.org/licenses/by/3.0/) via https://github.com/sfzinstruments/SalamanderGrandPiano. Samples trimmed, resampled, processed and mixed. VSCO 2 CE (CC0).';title='风过一峰 · 福建省泉州第一中学学府校区';mk=functools.partial(ImageFont.truetype);fonts=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
def font(fn,pt):return ImageFont.truetype(str(fonts/fn),pt)
def sat(a):return np.clip(a,0.,1.)
def smooth(a):a=sat(a);return a*a*(3-2*a)
def rgb8(a):return np.clip(a,0,255).astype(np.uint8)
def imfile(n,f):return root/'frames'/n/('%04d.png'%f)
def read(n,f,preview=False):
 p=imfile(n,f);fallback=False
 if preview and not p.is_file():
  for pref in ['P_','E7_','E6_','E5_','E4_','E3_','E2_','v3_','']:
   paths=list((root/'test'/(pref+n)).glob('*.png'))
   if paths:p=min(paths,key=lambda t:abs(int(t.stem)-f));fallback=True;break
 a=cv2.imread(str(p),cv2.IMREAD_COLOR)
 if a is None:raise RuntimeError(str(p))
 if a.shape[:2]!=(H,W):
  if not preview:raise RuntimeError((p,a.shape))
  a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4)
 return a
def spaced(draw,xy,words,ft,gap,ink,anchor='l',sw=0):
 w=sum(ft.getlength(ch) for ch in words)+gap*(len(words)-1);x,y=xy;x-=w/2 if anchor=='c' else w if anchor=='r' else 0
 for c in words:
  draw.text((x,y),c,fill=ink,font=ft,anchor='lm',stroke_width=sw,stroke_fill=ink);x+=ft.getlength(c)+gap
 return w
def seal():
 tile=Image.new('RGBA',(105,205),(0,0,0,0));d=ImageDraw.Draw(tile);d.rounded_rectangle((1,2,102,203),radius=12,fill=(179,46,28,249));d.rounded_rectangle((7,8,96,197),radius=9,outline=(255,221,179,238),width=3)
 for j,word in enumerate('学府'):d.text((52,50+91*j),word,font=font('STLITI.TTF',86),anchor='mm',fill=(255,237,205,255),stroke_width=1)
 a=np.array(tile);rng=np.random.default_rng(5632);a[:,:,3]=rgb8(a[:,:,3].astype('float32')-rng.exponential(5.16,(205,105)));return Image.fromarray(a).rotate(-2.5,Image.Resampling.BICUBIC,expand=True)
@lru_cache(None)
def artwork():
 canvas=Image.new('RGBA',(1776,817));d=ImageDraw.Draw(canvas);ink=(255,250,230,255)
 for ch,x,y,sz,rot in [('风',301,330,414,4),('过',609,327,390,-1),('一',928,293,381,-4),('峰',1256,299,445,4)]:
  inkmap=Image.new('L',(600,600));glyph=ImageDraw.Draw(inkmap);glyph.text((300,278),ch,font=font('STXINGKA.TTF',sz),fill=255,anchor='mm',stroke_width=2,stroke_fill=255);inkmap=inkmap.rotate(rot,Image.Resampling.BICUBIC);t=Image.new('RGBA',(600,600),ink);t.putalpha(inkmap);canvas.alpha_composite(t,(x-300,y-300))
 canvas.alpha_composite(seal(),(1486,216));d=ImageDraw.Draw(canvas);w=spaced(d,(173,606),'福建省泉州第一中学  ·  学府校区',font('STZHONGS.TTF',73),15,(255,247,227,255),sw=1)
 alpha=canvas.getchannel('A');back=Image.new('RGBA',canvas.size,(0,0,0,0))
 for rad,dy,gain in [(44,9,.83),(11,5,.8),(4,2,.4)]:
  lay=Image.new('RGBA',canvas.size,(12,25,39,0));lay.putalpha(alpha.filter(ImageFilter.GaussianBlur(rad)).point(lambda i:int(i*gain)));back.alpha_composite(lay,(0,dy))
 back.alpha_composite(canvas);return cv2.cvtColor(np.asarray(back),cv2.COLOR_RGBA2BGRA)
@lru_cache(None)
def print_credit():
 c=Image.new('RGBA',(2080,174));d=ImageDraw.Draw(c);spaced(d,(35,43),'配乐  ·  刺桐晨光',font('STZHONGS.TTF',46),7,(244,238,218,247));spaced(d,(34,117),'Piano   ·   Salamander Grand Piano V3   /   Alexander Holm   /   CC BY 3.0',font('calibri.ttf',42),2,(243,242,232,234));a=c.getchannel('A');b=Image.new('RGBA',c.size,(0,8,17,0));b.putalpha(a.filter(ImageFilter.GaussianBlur(7)).point(lambda x:min(255,x*3)));b.alpha_composite(c);return cv2.cvtColor(np.asarray(b),cv2.COLOR_RGBA2BGRA)
def paste(a,b,x,y,amt=1):
 h,w=b.shape[:2];tile=a[y:y+h,x:x+w];f=b[:,:,3].astype(np.float32)*np.float32(amt/255);mix=cv2.blendLinear(tile,b[:,:,:3].copy(),1-f,f);a[y:y+h,x:x+w]=mix;return a
@lru_cache(None)
def spotlight(end):
 y,x=np.mgrid[0:270,0:480].astype('float32');u=x/480;v=y/270;amt=.485*np.exp(-1.4*((u-.187)**2/.133+(v-.73)**2/.13)) if not end else .411*np.exp(-1.2*((u-.199)**2/.136+(v-.313)**2/.138))+.385*np.exp(-1.04*((u-.172)**2/.138+(v-.911)**2/.011));return cv2.resize(amt,(W,H),interpolation=cv2.INTER_CUBIC)
def overlay(a,n,t,poster=False):
 end=n=='stars';amp=1 if poster else smooth((t-.087)/.701)*(1-smooth((t-3.659)/.864)) if not end else smooth((t-.428)/.754);art=artwork();u=1 if poster else smooth((t-.102)/1.79)
 if amp<=0:return a
 vig=cv2.merge([rgb8(255-spotlight(end)*amp*b) for b in (186,219,246)]);a=cv2.multiply(a,vig,scale=1/255)
 if end:
  res=cv2.resize(art,None,fx=.805,fy=.805,interpolation=cv2.INTER_AREA);paste(a,res,152,round(280+33*(1-u)-4.5*t),amp)
  if not poster:paste(a,print_credit(),220,1826,smooth((t-1.022)/.688))
 else:
  if u<1:
   tt=art.copy();y,x=np.ogrid[:tt.shape[0],:tt.shape[1]];f=smooth((t-.129-.00049*x-.118*(y>=528))/.616);tt[:,:,3]=rgb8(tt[:,:,3]*f);art=tt
  paste(a,art,121,round(1169+71*(1-u)-t*6.5),amp)
 return a
@lru_cache(None)
def curve(group):
 # BGR channel curves protect detail in bright classroom windows and leave the lights warm.
 anchors=[0,15,39,68,107,151,195,227,255];values=[5,15,37,68,110,158,201,231,254];tint=np.array([[4,2,-1],[3,2,-1],[2,2,-1],[1,1,0],[0,0,0],[-2,0,1],[-2,0,1],[-2,-1,.5],[-2,-1,0]])
 if group=='air':values=[4,12,28,54,101,155,204,234,255]
 if group=='interior':values=[6,16,41,72,113,156,201,230,254]
 if group=='coda':values=[4,13,32,64,109,159,205,233,255];tint=tint*1.22
 if group=='night':values=[4,13,35,67,111,156,198,229,253];tint=tint*.47
 return rgb8(np.stack([np.interp(np.arange(256),anchors,np.array(values)+tint[:,i])+.5 for i in range(3)],axis=-1))[None,:,:]
@lru_cache(None)
def vignette(group):
 y,x=np.mgrid[-1:1:270j,-1:1:480j].astype('float32');r=.52*x*x+.48*y*y;f=.157 if group!='night' else .123;v=cv2.resize(255*(1-f*r**1.589),(W,H),interpolation=cv2.INTER_CUBIC);return cv2.merge([rgb8(v+.45)]*3)
@lru_cache(None)
def colormat(s):
 saturation=1.084 if s in ('drone','rise','library','courtyard','coda') else 1.013 if s in ('moon','stars') else 1.041;return (np.eye(3)*saturation+np.array([[.082,.704,.214]]*3)*(1-saturation)).astype('float32')
def bloom(a,strength):
 small=cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA);hot=cv2.subtract(small,(176,175,169,0));g=cv2.GaussianBlur(hot,(0,0),2.24);h=cv2.GaussianBlur(hot,(0,0),12.64);glow=cv2.addWeighted(g,.51,h,.49,0);return cv2.addWeighted(a,1,cv2.resize(glow,(W,H),interpolation=cv2.INTER_LINEAR),strength,0)
def look(a,n):
 group='coda' if n=='coda' else 'night' if n in ('moon','stars') else 'air' if n in ('drone','rise') else 'interior' if n in ('hall','desk','room') else 'main';a=cv2.LUT(a,curve(group));a=cv2.transform(a,colormat(n));a=bloom(a,.169 if group in ('night','interior') else .121);a=cv2.multiply(a,vignette(group),scale=1/255)
 if group!='night':a=cv2.addWeighted(a,1.123,cv2.GaussianBlur(a,(5,5),1.37),-.123,0)
 return a
def uplift(a,amp):
 if amp<=.0001:return a
 return cv2.addWeighted(a,1-amp*.69,np.broadcast_to(np.array([173,213,255],np.uint8),(H,W,3)),amp*.76,0)
def zoom(a,amt,dir=1):
 if amt<.001:return a
 fix=(W*.505,H*.486);scale=1+.066*amt;img=cv2.warpAffine(a,cv2.getRotationMatrix2D(fix,dir*.572*amt,scale),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101);sub=cv2.resize(img,(1920,1080),interpolation=cv2.INTER_AREA);q=sub.astype('float32');
 for k in range(4):
  t=(k-1.5)*amt;q+=cv2.warpAffine(sub,cv2.getRotationMatrix2D((fix[0]*.5,fix[1]*.5),0,1+t*.025),(1920,1080),borderMode=cv2.BORDER_REFLECT_101)
 return cv2.addWeighted(img,1-amt*.786,cv2.resize(rgb8(q*.2),(W,H)),amt*.786,0)
def finish(n,f,preview=False):
 a=look(read(n,f,preview),n);t=(f-1)/30;dur=count[n];j=dur-f;k=f-1;glob=start[n]+k
 if n=='drone':a=overlay(a,n,t)
 if n=='stars':a=overlay(a,n,t)
 if glob<14:a=cv2.convertScaleAbs(a,alpha=.064+.936*smooth(glob/14))
 if glob>=N-24:a=cv2.convertScaleAbs(a,alpha=smooth((N-1-glob)/23))
 for hit,span,strength in [(165,6,.832),(345,4,.683),(420,5,.51),(600,5,.67),(840,4,.65),(960,7,1.),(1080,4,.44),(1170,6,.812)]:
  d=glob+.5-hit
  if abs(d)<span:
   gain=strength*smooth(1-abs(d)/span);a=zoom(a,gain,np.sign(d));a=uplift(a,gain*(.292 if hit in (960,1170) else .106))
 # Warm-to-cool dissolve and a short optical transition on the matching dome.
 for first,second,r in [('coda','moon',10),('moon','stars',9)]:
  if n==first and j<r:
   b=look(read(second,1,preview),second);u=.5*smooth(1-(j+.5)/r);a=cv2.addWeighted(a,1-u,b,u,0)
  elif n==second and k<r:
   b=look(read(first,count[first],preview),first);u=.5*smooth(1-(k+.5)/r);a=cv2.addWeighted(a,1-u,b,u,0)
 return np.ascontiguousarray(a)
def snap(n,f,w=1280):
 a=finish(n,f,True);tiny=cv2.resize(a,(w,w*9//16),interpolation=cv2.INTER_AREA);p=TMP/('%s_%04d.jpg'%(n,f));cv2.imwrite(str(p),tiny,[cv2.IMWRITE_JPEG_QUALITY,95]);print(p.name,flush=True)
if __name__=='__main__' and sys.argv[1]=='test':
 for pair in sys.argv[2:]:
  n,f=pair.split(',');snap(n,int(f))
