import os,sys,time,argparse,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cine import *
parser=argparse.ArgumentParser();parser.add_argument('shot');parser.add_argument('--width',type=int,default=1152);parser.add_argument('--samples',type=int,default=8);parser.add_argument('--frames',default='mid');parser.add_argument('--final',action='store_true');parser.add_argument('--save',action='store_true');parser.add_argument('--tag',default='');args=parser.parse_args(sys.argv[sys.argv.index('--')+1:]);start=time.monotonic();s=args.shot
random.seed(632);render_settings(args.width,args.samples,s in ['room','desk','hall'],not args.final)
if s=='smoke':
 from green import *
 sky(haze=400);b=B();b.box((0,0,-.11),(40,40,.2),pbr('pavement_03'));b.box((0,0,.5),(3,1,1),pbr('white_plaster_02'));b.done(bev=.02);tree(2,1,5,0);tree(-2,2,5,1);text('泉州第一中学',(0,-.52,.52),.46,mat('dfa956',.25,.76));dur[s]=3;newcam(s,lambda u:((1,-7,2),(0,0,1.35),32,0,4,0))
elif s in ['room','hall','desk']:
 from classroom import build
 build(s)
else:
 from outside import build
 build(s)
print('BUILD',s,len(sc.objects),'objects',round(time.monotonic()-start,2),'seconds',flush=True)
if args.save:
 folder=ROOT/'blender';folder.mkdir(exist_ok=True);C.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(folder/(s+'.blend')),compress=True,relative_remap=True)
if args.frames!='none':
 target=ROOT/('frames' if args.final else 'test')/(args.tag+s);target.mkdir(exist_ok=True,parents=True)
 frames=range(1,dur[s]+1) if args.frames=='all' else [round(dur[s]*.5)] if args.frames=='mid' else [1,round(dur[s]*.5),dur[s]] if args.frames=='check' else [int(i) for i in args.frames.split(',')]
 for f in frames:
  path=target/f'{f:04d}.png'
  if args.frames=='all' and path.exists() and path.stat().st_size>30000:continue
  t=time.monotonic();sc.frame_set(f);sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);print('FRAME',s,f,'%.3f'%(time.monotonic()-t),flush=True)
print('FINISH',s,'%.2f'%(time.monotonic()-start),flush=True)
