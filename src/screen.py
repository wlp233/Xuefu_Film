from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base import *
from cine import *
import bpy_extras.object_utils as extras
import sport
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100;sport.sky=lambda *args,**kw:0
fn=sport.track_cam('track');newcam('track',fn);paper=[o for o in sc.objects if '纸飞机' in o.name][0]
for f in range(1,121,5):
 sc.frame_set(f);C.view_layer.update();uvs=[extras.world_to_camera_view(sc,sc.camera,paper.matrix_world@V(k)) for k in paper.bound_box];mid=extras.world_to_camera_view(sc,sc.camera,paper.matrix_world.translation);print('UV',f,'xy',round(mid.x,3),round(1-mid.y,3),'width',round(max(u.x for u in uvs)-min(u.x for u in uvs),3),'dist',round(mid.z,2),'cam_z',round(sc.camera.location.z,3),'plane_z',round(paper.location.z,3),flush=True)
