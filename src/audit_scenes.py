from pathlib import Path
import bpy,sys,os,json,math
base=Path(__file__).resolve().parents[1];folder=base/'blender';checks={}
for stem in sys.argv[sys.argv.index('--')+1:]:
 p=folder/(stem+'.blend');bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False);s=bpy.context.scene;imgs=[i for i in bpy.data.images if i.source=='FILE' and i.users>0 and not i.packed_file];missing=[];absolute=[];alist=[]
 for im in imgs:
  path=Path(bpy.path.abspath(im.filepath,library=im.library)).resolve()
  if not path.is_file():missing.append(im.filepath)
  elif base in path.parents:alist.append(str(path.relative_to(base)))
  if not im.filepath.startswith('//'):absolute.append(im.filepath)
 checks[stem]=dict(camera=s.camera.name,objects=len(s.objects),frames=s.frame_end-s.frame_start+1,width=s.render.resolution_x,height=s.render.resolution_y,fps=s.render.fps,images=sorted(set(alist)),missing=missing,absolute_image_paths=absolute,engine=s.render.engine)
 assert s.camera and s.render.resolution_x==3840 and s.render.resolution_y==2160 and s.render.fps==30;print('SCENE',stem,len(s.objects),'images',len(imgs),'missing',len(missing),'absolute',len(absolute),flush=True)
(base/'logs'/'blender_audit.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf-8')
if any(c['missing'] for c in checks.values()):sys.exit(3)
