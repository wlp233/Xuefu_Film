# Re-light the trackside patch only. Pixel coordinates are taken from each evaluated Blender camera.
import bpy,bpy_extras.object_utils as ex,sys,time,os,math,json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1];s=bpy.context.scene;rr=s.render;stem=Path(bpy.data.filepath).stem;assert stem in ['rise','drone','coda'];folder=root/'post'/('edge_'+stem);folder.mkdir(exist_ok=True);test='--test' in sys.argv
o=next(ob for ob in s.objects if ob.name=='校园内街 · 园林');vs=[v for v in o.data.vertices if 32.55<v.co.x<33.01 and 246<v.co.y<260.5];print('Gardening',len(vs),flush=True);assert len(vs)==8
for v in vs:v.co.x-=7.4
o.data.update();bpy.context.view_layer.update();c=bpy.context.preferences.addons['cycles'].preferences;c.compute_device_type='OPTIX';c.get_devices()
for d in c.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
if not test:
 import shutil
 shot=root/'blender'/(stem+'.blend');assert shot.resolve()==Path(bpy.data.filepath).resolve();backup=folder/('original_'+stem+'.blend')
 if not backup.exists():shutil.copy2(shot,backup)
 bpy.ops.wm.save_as_mainfile(filepath=str(shot),relative_remap=True,compress=True)
rr.use_border=True;rr.use_crop_to_border=True;w,h=rr.resolution_x,rr.resolution_y;assert (w,h)==(3840,2160);out={};t0=time.monotonic()
for f in ([12,95,140] if test else range(1,s.frame_end+1)):
 s.frame_set(f);pts=[ex.world_to_camera_view(s,s.camera,Vector((x,y,z))) for x in [24.01,34.7] for y in [245.94,260.98] for z in [.15,1.17]]
 x0=max(0,math.floor(min(v.x*w for v in pts))-55);x1=min(w,math.ceil(max(v.x*w for v in pts))+55);y0=max(0,math.floor(min(v.y*h for v in pts))-55);y1=min(h,math.ceil(max(v.y*h for v in pts))+55)
 if max(p.z for p in pts)<0 or x1-x0<8 or y1-y0<8:continue
 rr.border_min_x=(x0+.117)/w;rr.border_max_x=(x1+.117)/w;rr.border_min_y=(y0+.117)/h;rr.border_max_y=(y1+.117)/h;rr.filepath=str(folder/('%04d.png'%f));bpy.ops.render.render(write_still=True);out[str(f)]=[x0,h-y1,x1,h-y0]
 if f%25==0 or test:print('Region',f,x1-x0,y1-y0,round(time.monotonic()-t0,2),flush=True)
(folder/'regions.json').write_text(json.dumps(out),encoding='utf8')
