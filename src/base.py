from pathlib import Path
import bpy,sys,math,random,os,time,json,functools
from math import pi,tau,sin,cos,atan2,acos,sqrt,radians,exp
from mathutils import Vector as V, Matrix, Euler, Quaternion
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets'; S=A/'surfaces'; D=A/'decal'
C=bpy.context; DB=bpy.data; sc=C.scene
sc.render.engine='CYCLES'
for ob in list(sc.objects): DB.objects.remove(ob,do_unlink=True)
def col(n,parent=None):
 c=DB.collections.new(n);(parent if parent is not None else sc.collection).children.link(c);return c
def obj(n,data,collection=None):
 o=DB.objects.new(n,data);(collection if collection is not None else sc.collection).objects.link(o);return o
def inst(group,p,rz=0,s=1,coll=None,name=None):
 o=obj(name or group.name,None,coll);o.instance_type='COLLECTION';o.instance_collection=group;o.location=p;o.rotation_euler[2]=rz;o.scale=(s,s,s) if isinstance(s,(int,float)) else s;o.empty_display_size=.3;return o
def rgb(c):
 if not isinstance(c,str):return tuple(c[:3])
 return tuple(((int(c[k:k+2],16)/255+.055)/1.055)**2.4 for k in (0,2,4))
def color(c):return (*rgb(c),1)
def setv(sock,val,tree):
 if isinstance(val,bpy.types.NodeSocket):tree.links.new(val,sock)
 elif val is not None:sock.default_value=val
def node(t,typ,**kw):
 n=t.nodes.new('ShaderNode'+typ)
 for k,v in kw.items():setv(n.inputs[k.replace('_',' ')],v,t)
 return n
def img(t,file,raw=False):
 n=node(t,'TexImage');n.image=DB.images.load(str(file),check_existing=True)
 if raw:n.image.colorspace_settings.name='Non-Color'
 return n
def mix(t,op,a,b,fac=1.0):
 n=node(t,'MixRGB');n.blend_type=op
 for i,v in enumerate((fac,a,b)):setv(n.inputs[i],v,t)
 return n.outputs[0]
def calc(t,op,*args):
 n=node(t,'Math');n.operation=op
 for i,v in enumerate(args):setv(n.inputs[i],v,t)
 return n.outputs[0]
def newmat(name):
 m=DB.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();out=node(t,'OutputMaterial');out.location=(620,20);return m,t,out
def principled(t,out,base,rough=.5,metal=0,emit=0,bump=None):
 b=node(t,'BsdfPrincipled',Base_Color=base,Roughness=rough,Metallic=metal,Normal=bump);b.location=(240,20)
 if emit:setv(b.inputs['Emission Color'],base,t);b.inputs['Emission Strength'].default_value=emit
 setv(out.inputs[0],b.outputs[0],t);return b
@functools.lru_cache(None)
def mat(c,rough=.55,metal=0,emit=0,name=''):
 m,t,out=newmat(name or '色 · '+str(c));principled(t,out,color(c),rough,metal,emit);m.diffuse_color=color(c);return m
@functools.lru_cache(None)
def grain(c,rough=.62,scale=2,variation=.25,detail=4,bump=.003,metal=0):
 m,t,out=newmat('微纹理 · '+str(c));v=node(t,'TexCoord').outputs['Object'];k=node(t,'TexNoise',Vector=v,Scale=scale,Detail=detail,Roughness=.63).outputs[0]
 base=mix(t,'MIX',color(tuple(a*(1-variation) for a in rgb(c))),color(tuple(a*(1+variation) for a in rgb(c))),k)
 normal=None
 if bump:
  ns=node(t,'TexNoise',Vector=v,Scale=scale*17,Detail=2.0).outputs[0];normal=node(t,'Bump',Height=ns,Strength=.4,Distance=bump).outputs[0]
 principled(t,out,base,rough,metal,bump=normal);m.diffuse_color=color(c);return m
@functools.lru_cache(None)
def pbr(tex,meter=3,tint=(1,1,1),rough=.72,normal=.5,desat=0,metal=0):
 m,t,out=newmat('实材 · '+tex);vd=node(t,'TexCoord').outputs['UV'];vm=node(t,'VectorMath');vm.operation='MULTIPLY';setv(vm.inputs[0],vd,t);vm.inputs[1].default_value=(1/meter,1/meter,1/meter);uv=vm.outputs[0]
 def im(suf,raw):
  n=img(t,S/(tex+suf+'.jpg'),raw);setv(n.inputs[0],uv,t);return n.outputs[0]
 texcol=im('',False)
 if desat:texcol=node(t,'HueSaturation',Color=texcol,Saturation=1-desat).outputs[0]
 base=mix(t,'MULTIPLY',texcol,color(tint));bump=None
 if normal>0 and (S/(tex+'_n.jpg')).exists():bump=node(t,'NormalMap',Color=im('_n',True),Strength=normal).outputs[0]
 if (S/(tex+'_r.jpg')).exists():rough=calc(t,'MULTIPLY_ADD',im('_r',True),.28,rough-.18)
 principled(t,out,base,rough,metal,bump=bump);m.diffuse_color=(.6,.57,.51,1);return m
@functools.lru_cache(None)
def decal(file,rough=.64,emit=0,alpha=False):
 m,t,out=newmat('图文 · '+file);im=img(t,D/file);b=principled(t,out,im.outputs[0],rough,0,emit)
 if alpha:setv(b.inputs['Alpha'],im.outputs[1],t)
 return m
@functools.lru_cache(None)
def liteglass(tint='cee0df',f=.13,rough=.08):
 m,t,out=newmat('低铁玻璃 · '+tint);b=principled(t,out,color(tint),rough,1);tr=node(t,'BsdfTransparent',Color=color('f8fcfc'));ms=node(t,'MixShader');setv(ms.inputs[0],f,t);setv(ms.inputs[1],tr.outputs[0],t);setv(ms.inputs[2],b.outputs[0],t);setv(out.inputs[0],ms.outputs[0],t);return m
def material(m):return mat(m) if isinstance(m,str) else m
def mesh(name,v,faces,ms,inds,uv=None,smooth=False):
 me=DB.meshes.new(name);me.from_pydata(v,[],faces);me.update()
 for m in ms:me.materials.append(m)
 if len(ms)>1:me.polygons.foreach_set('material_index',inds)
 if uv:
  layer=me.uv_layers.new(name='UVMap');layer.data.foreach_set('uv',uv)
 if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
 return me
class B:
 def __init__(self,n='Scene',p=(0,0,0),rz=0):
  self.n=n;self.v=[];self.fs=[];self.ms={};self.ids=[];self.uv=[];self.p=V(p);self.rz=rz
 def face(self,vs,m,uv=None):
  vs=list(vs);k=len(self.v);self.v.extend(vs);self.fs.append(tuple(range(k,k+len(vs))));mi=self.ms.setdefault(m,len(self.ms));self.ids.append(mi)
  if uv is not None:
   for u,w in uv:self.uv.extend((u,w))
  else:
   for x,y,z in vs:self.uv.extend((x,y))
 def box(self,p,s,m,r=0,rotateuv=False):
  x,y,z=p;w,d,h=(a*.5 for a in s)
  pts=[(-w,-d,-h),(w,-d,-h),(w,d,-h),(-w,d,-h),(-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h)]
  if r:
   rot=Matrix.Rotation(r,3,'Z') if isinstance(r,(int,float)) else (Euler(r).to_matrix() if isinstance(r,tuple) else r)
   v=[tuple(rot@V(a)+V(p)) for a in pts]
  else:v=[(i+x,j+y,k+z) for i,j,k in pts]
  k=len(self.v);self.v.extend(v);self.ids.extend([self.ms.setdefault(m,len(self.ms))]*6)
  for i,inds in enumerate(((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))):
   self.fs.append(tuple(k+j for j in inds));a=(w if i in (0,1,2,4) else d);b=d if i<2 else h;cx=x if i in (0,1,2,4) else y;cy=y if i<2 else z
   if rotateuv:self.uv.extend([cy-b,cx+a,cy-b,cx-a,cy+b,cx-a,cy+b,cx+a])
   else:self.uv.extend([cx-a,cy-b,cx+a,cy-b,cx+a,cy+b,cx-a,cy+b])
 def slab(self,x,y,z,w,d,h,m,r=0):self.box((x,y,z+h*.5),(w,d,h),m,r)
 def beam(self,a,b,w,d,m):
  v=V(b)-V(a);self.box((V(a)+V(b))*.5,(w,d,v.length),m,v.to_track_quat('Z','Y').to_matrix())
 def rod(self,a,b,rad,m,n=12,top=None,ends=True):
  v=V(b)-V(a);l=v.length
  if l<1e-6:return
  if top is None:top=rad
  v.normalize();u=v.cross(V((1,0,0)) if abs(v.x)<.8 else V((0,1,0))).normalized();w=v.cross(u);a=V(a);b=V(b)
  rim=[cos(tau*i/n)*u+sin(tau*i/n)*w for i in range(n)];bot=[a+rad*q for q in rim];high=[b+top*q for q in rim]
  k=len(self.v);self.v.extend(bot+high);self.ids.extend([self.ms.setdefault(m,len(self.ms))]*n);cw=tau*rad/n
  for i in range(n):
   j=(i+1)%n;self.fs.append((k+i,k+j,k+j+n,k+i+n));self.uv.extend((cw*i,0,cw*(i+1),0,cw*(i+1),l,cw*i,l))
  if ends:self.face(bot[::-1],m);self.face(high,m)
 def cyl(self,p,r,h,m,n=20,r2=None):
  x,y,z=p;self.rod((x,y,z-h/2),(x,y,z+h/2),r,m,n,r2)
 def line(self,pts,r,m,n=8):
  for a,b in zip(pts,pts[1:]):self.rod(a,b,r,m,n,ends=False)
 def arc(self,p,r,w,ang1,ang2,m,steps=48):
  x,y,z=p;prev=None
  for i in range(steps+1):
   a=ang1+(ang2-ang1)*i/steps;u=[(x+cos(a)*s,y+sin(a)*s,z) for s in (r-w*.5,r+w*.5)]
   if prev:self.face([prev[0],prev[1],u[1],u[0]],m)
   prev=u
 def ball(self,p,s,m,n=14,nz=8,twist=None):
  if isinstance(s,(int,float)):s=(s,s,s)
  x,y,z=p;rx,ry,rz=s;v=[]
  for j in range(nz+1):
   a=pi*j/nz-pi/2;v.append([(x+rx*cos(a)*cos(tau*i/n),y+ry*cos(a)*sin(tau*i/n),z+rz*sin(a)) for i in range(n)])
  for j in range(nz):
   for i in range(n):
    k=(i+1)%n;vs=[v[j][i],v[j][k],v[j+1][k],v[j+1][i]];uv=[(i/n,j/nz),((i+1)/n,j/nz),((i+1)/n,(j+1)/nz),(i/n,(j+1)/nz)]
    if j==0:vs.pop(1);uv.pop(1)
    if j==nz-1:vs.pop(3);uv.pop(3)
    self.face(vs,m,uv)
 def panel(self,p,w,h,m,angle=0):
  x,y,z=p;u=cos(angle)*w/2;v=sin(angle)*w/2;self.face([(x-u,y-v,z-h/2),(x+u,y+v,z-h/2),(x+u,y+v,z+h/2),(x-u,y-v,z+h/2)],m,[(0,0),(1,0),(1,1),(0,1)])
 def paper(self,p,w,h,m,angle=0):
  x,y,z=p;c=cos(angle);s=sin(angle);self.face([(x+i*w*c-j*h*s,y+i*w*s+j*h*c,z) for i,j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],m,[(0,0),(1,0),(1,1),(0,1)])
 def done(self,coll=None,bev=0,segments=2,smooth=False):
  if not self.v:return None
  me=mesh(self.n,self.v,self.fs,[material(m) for m in self.ms],self.ids,self.uv,smooth);o=obj(self.n,me,coll);o.location=self.p;o.rotation_euler[2]=self.rz
  if bev:
   mod=o.modifiers.new('实物倒角','BEVEL');mod.width=bev;mod.segments=segments;mod.limit_method='ANGLE';mod.use_clamp_overlap=True;mod.harden_normals=True
  return o
@functools.lru_cache(None)
def font(f):return DB.fonts.load(str(Path('C:/Windows/Fonts')/f))
def text(txt,p,h,m,f='STXINGKA.TTF',ang=0,depth=.009,extr=.003,coll=None,wide=1,spacing=1,vertical=False,lie=False):
 cu=DB.curves.new(txt,'FONT');cu.body='\n'.join(txt) if vertical else txt;cu.font=font(f);cu.space_character=spacing;cu.space_line=spacing;cu.size=h;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=depth;cu.bevel_depth=extr;cu.bevel_resolution=1;cu.resolution_u=6;cu.materials.append(material(m));o=obj(txt,cu,coll);o.location=p;o.rotation_euler=(0 if lie else pi/2,0,ang);o.scale.x=wide;return o
def curve(pts,m,r=.01,coll=None,cyclic=False,name='弧线'):
 cu=DB.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=2;cu.bevel_depth=r;cu.bevel_resolution=2;cu.resolution_u=3;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for a,p in zip(sp.points,pts):a.co=(*p,1)
 sp.use_cyclic_u=cyclic;cu.materials.append(material(m));return obj(name,cu,coll)
def area(n,p,target,pow,size,clr='ffffef',sizey=None):
 l=DB.lights.new(n,'AREA');l.energy=pow;l.shape='RECTANGLE' if sizey else 'DISK';l.size=size;l.color=rgb(clr)
 if sizey:l.size_y=sizey
 o=obj(n,l);o.location=p;o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler();return o
