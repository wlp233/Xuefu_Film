# -*- coding: utf-8 -*-
import bpy,sys,os,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];test='--preview' in sys.argv;cuts=root/'post'/'cuts'
shots=[["drone",0,5.5],["gate",5.5,8],["arch",8,11.5],["swoop",11.5,14],["library",14,16.5],["courtyard",16.5,20],["hall",20,24],["desk",24,28],["room",28,32],["track",32,36],["hoop",36,39],["rise",39,44],["coda",44,48],["moon",48,51.2],["stars",51.2,56]]
labels='飞越古城 学府街 三拱校门 一峰书院 成功图书馆 梅石广场 铃响 窗边手记 纸翼 追风 空心入网 越过球场 一峰晚照 月出 星轨'.split()
s=bpy.context.scene;s.name='风过一峰   ·   4K   30p';rr=s.render;rr.fps=30;rr.fps_base=1.;rr.resolution_x=3840;rr.resolution_y=2160;rr.resolution_percentage=100;rr.use_sequencer=True;s.frame_start=1;s.frame_end=1680;s.sync_mode='AUDIO_SYNC';s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1;s.sequencer_colorspace_settings.name='sRGB';bpy.context.preferences.filepaths.save_version=0
rr.image_settings.media_type='VIDEO';rr.image_settings.file_format='FFMPEG';rr.ffmpeg.format='MPEG4';rr.ffmpeg.codec='H264';rr.ffmpeg.constant_rate_factor='PERC_LOSSLESS';rr.ffmpeg.audio_codec='AAC';rr.ffmpeg.audio_bitrate=320;rr.ffmpeg.audio_mixrate=48000;rr.ffmpeg.audio_channels='STEREO';rr.filepath=str(root/'output'/'Xuefu_recut.mp4')
for ob in list(s.objects):bpy.data.objects.remove(ob,do_unlink=True)
editor=s.sequence_editor_create();seq=editor.strips;editor.use_prefetch=True
for name,fn,ch,muted in [('成片混音 · Stereo 48k','mix_56',3,False),('音效 · 环境与拟音','ambience',1,True),('配乐 · 刺桐晨光','score_56',2,True)]:
 a=seq.new_sound(name,str(root/'audio'/(fn+'.wav')),ch,1);a.mute=muted;a.select=False;a.show_waveform=True;assert a.frame_final_duration==1680,(fn,a.frame_final_duration)
loaded=[]
for i,(n,a,b) in enumerate(shots):
 p=cuts/(n+'.mp4');begin=1+round(a*30);stop=1+round(b*30);tag='%02d  %s'%(i+1,labels[i]);s.timeline_markers.new(tag,frame=begin)
 if test and not p.exists():continue
 assert p.is_file(),p;st=seq.new_movie(tag,str(p),4+(i%2),begin);assert st.frame_final_duration==stop-begin,(n,st.frame_final_duration,stop-begin);st.select=False;st.color_tag='COLOR_%02d'%([4,4,4,4,4,4,3,3,3,1,1,1,2,6,6][i]);loaded.append(n)
for c in editor.channels:
 if c.number in range(1,6):c.name=['现场拟音','音乐分轨','终混','画面 A','画面 B'][c.number-1]
screen=bpy.context.screen;area=max(screen.areas,key=lambda a:a.height*a.width);area.type='SEQUENCE_EDITOR';ed=area.spaces.active;ed.view_type='SEQUENCER_PREVIEW';ed.show_region_toolbar=False;ed.show_region_ui=False;ed.show_region_channels=True;ed.show_seconds=True;ed.show_markers=True;ed.use_zoom_to_fit=True;ed.show_gizmo=False;s.frame_set(65)
region=next((r for r in area.regions if r.type=='WINDOW'),None)
if region:
 with bpy.context.temp_override(area=area,region=region):
  if bpy.ops.sequencer.view_all.poll():bpy.ops.sequencer.view_all()
bpy.context.workspace.name='风过一峰';note=bpy.data.texts.new('剪辑说明');note.write('原画和音频用相对路径。请保留 post/cuts、audio 与本工程的相对位置。\n3 轨为已处理的混音。1 和 2 轨是独立的拟音与配乐，默认静音。重新混音时先静音第 3 轨。\n4 和 5 轨中，15 个镜头已调色，片名、转场随镜头写入。原始图像序列在 frames 中。\n'+('试剪版本' if test else ''))
p=root/('post/timeline_test.blend' if test else '风过一峰_剪辑工程.blend');bpy.ops.wm.save_as_mainfile(filepath=str(p),relative_remap=True,compress=True);print('VSE CHECK',len(seq),loaded,flush=True)
if not test:assert len(seq)==18
for st in seq:
 if st.type in ('MOVIE','SOUND'):
  name=st.filepath if st.type=='MOVIE' else st.sound.filepath;assert Path(bpy.path.abspath(name)).is_file() and name.startswith('//'),name
if test:
 rr.image_settings.media_type='IMAGE';rr.image_settings.file_format='PNG';rr.resolution_percentage=25;rr.filepath=str(root/'post'/'VSE.png');bpy.ops.render.render(write_still=True)
