from pathlib import Path
from PIL import Image
import cv2,sys,os,numpy as np,json,shutil,concurrent.futures
root=Path(__file__).resolve().parents[1];n=sys.argv[1];assert n in ('rise','drone','coda');fd=root/'post'/('edge_'+n);records=json.loads((fd/'regions.json').read_text());frames=root/'frames'/n;preview='--test' in sys.argv;cv2.setNumThreads(1)
def correct(pair):
 f,region=pair;f=int(f);x0,y0,x1,y1=region;fname=('%04d.png'%f);file=frames/fname;raw=fd/'original'/fname;raw.parent.mkdir(exist_ok=True);a=cv2.imread(str(raw if raw.exists() else file));patch=cv2.imread(str(fd/fname));p=a[y0:y1,x0:x1];assert patch.shape==p.shape,(f,patch.shape,p.shape)
 h,w=p.shape[:2]
 # A 55-pixel overscan region is rendered around the footprint. Once its full height is less, the green is offscreen.
 if min(h,w)<=55:return f,0.0
 y,x=np.mgrid[0:h,0:w].astype('float32');u=np.minimum(x,w-x-1);v=np.minimum(y,h-y-1);d=np.minimum(u,v);m=np.clip((d-8)/38,0,1);m=m*m*(3-2*m);diff=cv2.absdiff(p,patch);border=float(diff[(d>=12)&(d<28)].mean());assert border<13,(n,f,border);a[y0:y1,x0:x1]=cv2.blendLinear(p,patch,1-m,m)
 if not preview:
  if not raw.exists():shutil.copy2(file,raw)
  new=fd/('staged_'+fname);assert cv2.imwrite(str(new),a,[cv2.IMWRITE_PNG_COMPRESSION,1])
  with Image.open(new) as r:assert r.size==(3840,2160);r.verify()
  assert new.resolve().parent==fd.resolve() and file.resolve().parent==frames.resolve() and file.name==fname;os.replace(new,file)
 return f,round(border,3)
with concurrent.futures.ThreadPoolExecutor(5) as pool:result=list(pool.map(correct,records.items()))
print('Frames:',len(result),'Mean border error:',np.mean([b for j,b in result]),'Worst:',max(result,key=lambda r:r[1]))
