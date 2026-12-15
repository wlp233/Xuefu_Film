from pathlib import Path
from PIL import Image
import subprocess,sys,json,os,time,shutil,datetime
root=Path(__file__).resolve().parents[1];os.chdir(root)
(root/'logs').mkdir(exist_ok=True)
bin=Path(sys.argv[1]) if len(sys.argv)>1 else Path(r'D:/Program Files/Blender Foundation/Blender 5.2/blender.exe')
queue=[["drone",27],["gate",34],["arch",36],["swoop",34],["library",31],["courtyard",37],["track",31],["hoop",42],["rise",29],["coda",36]]
shots=[["drone",0,5.5],["gate",5.5,8],["arch",8,11.5],["swoop",11.5,14],["library",14,16.5],["courtyard",16.5,20],["hall",20,24],["desk",24,28],["room",28,32],["track",32,36],["hoop",36,39],["rise",39,44],["coda",44,48]]
expected={n:round((e-a)*30) for n,a,e in shots}
if len(sys.argv)>2:queue=[v for v in queue if v[0] in sys.argv[2:]]
def note(s):
 text=datetime.datetime.now().strftime('%H:%M:%S')+'  '+s;print(text,flush=True)
 with open(root/'logs'/'production.log','a',encoding='utf8') as f:f.write(text+'\n')
for scene,samples in queue:
 if shutil.disk_usage(str(root)).free<20*1024**3:raise RuntimeError('Space too low')
 args=[str(bin),'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P','src/render.py','--',scene,'--frames','all','--final','--width','3840','--samples',str(samples),'--save']
 note('Begin '+scene+' '+str(samples)+'spp');start=time.monotonic()
 with open(root/'logs'/(scene+'.log'),'ab') as log:
  rc=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT).returncode
 if rc:note('FAILED '+scene+' '+str(rc));sys.exit(rc)
 for f in range(1,expected[scene]+1):
  with Image.open(root/'frames'/scene/('%04d.png'%f)) as pic:
   assert pic.size==(3840,2160);pic.verify()
 note('Verified '+scene+' '+str(expected[scene])+' frames; %.1fs'%(time.monotonic()-start))
note('Render queue complete')
