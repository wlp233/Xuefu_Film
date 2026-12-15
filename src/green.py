from base import *
sizes=[5.027,3.41,2.615,19.47,4.56,.3935]
kinds=['island_tree_01','island_tree_02','island_tree_03','jacaranda_tree','tree_small_02','shrub_01']
@functools.lru_cache(None)
def source(k,lod=1):
 n=kinds[k];file=next((A/'trees'/'polyhaven'/n).glob('*.blend'));nm=n+('_h' if k==5 else '')+'_LOD'+str(lod)
 with DB.libraries.load(str(file),link=False) as (rf,to):
  assert nm in rf.objects,(nm,rf.objects);to.objects=[nm]
 o=to.objects[0];o.location=(0,0,0);o.hide_render=False;o.hide_viewport=False
 for image in DB.images:
  if image.source=='FILE' and not image.packed_file and not Path(bpy.path.abspath(image.filepath)).exists():
   path=file.parent/'textures'/Path(image.filepath).name
   if path.exists():image.filepath=str(path)
 c=DB.collections.new('植被 · '+n);c.objects.link(o);return c
def tree(x,y,h,k=0,z=0,rz=None,width=1,lod=1,coll=None):
 s=h/sizes[k];a=rz if rz is not None else random.uniform(0,tau);return inst(source(k,lod),(x,y,z-.015),a,(s*width,s*width,s),coll)
def pot(s,x,y,z,h=.5,r=.22,m='bf6445'):
 s.cyl((x,y,z+h*.45),r*.64,h*.9,m,20,r);s.cyl((x,y,z+h*.88),r*1.03,h*.13,m);s.cyl((x,y,z+h*.957),r*.89,.012,'403327')
@functools.lru_cache(None)
def prop(n,sfx='_LOD0'):
 file=A/'props'/n/(n+'.blend')
 with DB.libraries.load(str(file),link=False) as (rf,to):to.objects=[n+sfx]
 o=to.objects[0];o.location=(0,0,0);o.hide_render=False;c=DB.collections.new('实物 · '+n+sfx);c.objects.link(o)
 for img_ in DB.images:
  if img_.source=='FILE' and not img_.packed_file and not Path(bpy.path.abspath(img_.filepath)).exists():
   p=file.parent/'textures'/Path(img_.filepath).name
   if p.exists():img_.filepath=str(p)
 return c
def flowers(b,x,y,z,count=8,dist=.286,ang=0,k=0):
 for i in range(count):
  a=x+(i-(count-1)/2)*dist*cos(ang);c=y+(i-(count-1)/2)*dist*sin(ang);r=random.uniform;pot(b,a,c,z,.197,.134,random.choice(['995732','b95f3c','886046','a47c62']))
  if k==1:inst(prop('flower_heliophila','_small_LOD1'),(a,c,z+.176),r(0,tau),r(1.04,1.52))
  else:
   for j in range(4):inst(prop('flower_gazania',random.choice(['_h_LOD0','_g_LOD0'])),(a+r(-.062,.062),c+r(-.053,.053),z+.17),r(0,tau),r(1.16,1.76))
def hedge(x,y,z,length,angle=0,width=1,h=1,style=0):
 n=max(1,int(length/(width*.488)))
 for i in range(n+1):
  a=i*length/n-length/2;u=x+cos(angle)*a;v=y+sin(angle)*a;tree(u,v,h*random.uniform(.88,1.12),5,z,width=width/h*2.76,lod=2)
def palm(x,y,h=12,z=.55,light=False):
 # Feather-shaped fronds and ringed trunk of the campus palms.
 rr=random.uniform;b=B('棕榈 · 羽叶',(x,y,z),rr(-pi,pi));trunk=grain('93765b',.69,8,.41);base=mat('77654a');leaf=[mat(c,.49) for c in ['65823d','43642c','526e2f','425620','8d983f']];height=h*.821;r=h*.0153;lean=h*.014
 b.rod((0,0,0),(lean,0,height),r*1.24,trunk,14,r*.703);b.cyl((lean,0,height-.384),r*.834,1.386,mat('74823a'),16,r*1.04)
 for i in range(int(height/.184)-3):
  q=i*.184/height;b.cyl((lean*q,0,q*height+.114),(1.26-.535*q)*r,.022,base,10)
 for j in range(19):
  a=j*2.399;u=V((cos(a),sin(a),0));v=V((-sin(a),cos(a),0));L=h*rr(.196,.266);elev=.197+j*.065;start=V((lean,0,height+rr(-.142,.147)));pts=[];tone=random.choice(leaf);count=18 if light else 29
  for i in range(count+1):
   s=i/count;pos=start+u*(L*s*(1-.21*elev))+V((0,0,L*((elev+.432)*s-(1.17-.2*elev)*s*s)));pts.append(pos)
   if i<2:continue
   for sign in (-1,1):
    ln=rr(.91,1.13)*L*.208*(sin(pi*.96*s)**.602);p=pos+sign*v*ln+V((0,0,-ln*rr(.46,.916)))+u*(.393*ln);mid=(pos+p)*.5+V((0,0,.289*ln));d=u*(L/count*.339);b.face([pos-d,mid-d,p,mid+d,pos+d],tone)
  b.line(pts,max(.011,r*.066),leaf[-1],5)
 b.done()
