from pathlib import Path
import bpy,tempfile,zipfile,os
base=Path(__file__).resolve().parents[1]
p=base/'output'/'风过一峰_可移植剪辑工程.zip'
with tempfile.TemporaryDirectory(prefix='unpack_',dir=base/'post') as td:
 root=Path(td).resolve()
 with zipfile.ZipFile(p) as z:
  assert all((root/m.filename).resolve().is_relative_to(root) for m in z.infolist())
  z.extractall(root)
 timeline=next(root.rglob('*.blend'));bpy.ops.wm.open_mainfile(filepath=str(timeline),load_ui=False,use_scripts=False)
 sc=bpy.context.scene;strips=sc.sequence_editor.strips;movies=[s for s in strips if s.type=='MOVIE'];music=[s for s in strips if s.type=='SOUND'];assert len(movies)==15 and len(music)==3 and sc.frame_end==1680 and sc.render.fps==30
 for s in strips:
  fp=bpy.path.abspath(s.filepath if s.type=='MOVIE' else s.sound.filepath);dest=Path(fp).resolve();assert dest.is_relative_to(root) and dest.is_file(),dest
 sc.render.image_settings.media_type='IMAGE';sc.render.image_settings.file_format='PNG';sc.render.resolution_percentage=25
 for fr in (65,1130,1600):
  sc.frame_set(fr);sc.render.filepath=str(root/('preview_%d.png'%fr));bpy.ops.render.render(write_still=True);assert Path(sc.render.filepath).stat().st_size>30000
 print('PORTABLE EDIT VERIFIED:',len(movies),'shots;',len(music),'tracks, 3 previews, 1680 frames',flush=True);bpy.ops.wm.read_factory_settings(use_empty=True)
