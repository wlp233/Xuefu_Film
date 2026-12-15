from pathlib import Path
import os,sys,subprocess,argparse
root=Path(__file__).resolve().parents[1]
os.chdir(root)
env=dict(os.environ,PYTHONPATH=str(root/'tools/lib'),PYTHONUTF8='1')
(root/'logs').mkdir(exist_ok=True)
import shutil
p=argparse.ArgumentParser();p.add_argument('stage',choices=['Check','Timeline','Post','All','Package'],nargs='?',default='Check');p.add_argument('--blender',default=shutil.which('blender') or 'blender');a=p.parse_args()
def script(n,*args):subprocess.run([sys.executable,'src/'+n+'.py',*args],env=env,check=True)
def blender(n,*args):subprocess.run([a.blender,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P','src/'+n+'.py','--',*args],env=env,check=True)
if a.stage=='All':
 script('plaque')
 for name,samples in [('hall',40),('desk',44),('room',48)]:blender('render',name,'--frames','all','--final','--width','3840','--samples',str(samples),'--save')
 script('render_queue',a.blender);script('night')
if a.stage in ('All','Post'):
 script('soundtrack');script('cover');script('master','master')
if a.stage in ('All','Post','Timeline'):blender('timeline','--final')
if a.stage in ('Check','All','Post'):script('inspect_film')
if a.stage=='Package':script('pack_edit');blender('check_archive')
