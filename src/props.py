from fetch import *
def prop(k):
 out=root/'props'/k;out.mkdir(parents=True,exist_ok=True);d=json.loads(get('https://api.polyhaven.com/files/'+k))['blend']['2k']['blend'];files={k+'.blend':d,**d['include']}
 for key,file in files.items():
  assert '..' not in key and not Path(key).is_absolute() and ':' not in key
  p=out/key;p.parent.mkdir(exist_ok=True,parents=True)
  if p.exists() and hashlib.md5(p.read_bytes()).hexdigest()==file['md5']:continue
  data=get(file['url']);assert hashlib.md5(data).hexdigest()==file['md5'];p.write_bytes(data)
 print(k,'done',flush=True)
with futures.ThreadPoolExecutor(4) as ex:list(ex.map(prop,sys.argv[1:]))
