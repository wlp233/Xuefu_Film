import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from base import *
for file in (A/'props').glob('*/*.blend'):
 with DB.libraries.load(str(file),link=False) as (lib,dst):
  print('FILE',file.stem,lib.collections);dst.objects=lib.objects
 for o in [v for v in dst.objects if v.name.endswith('LOD0')][:9]:print(o.name,tuple(round(i,4) for i in o.scale),list(round(j,2) for j in o.dimensions),list(round(j,2) for j in o.location),o.parent and o.parent.name,len(o.data.polygons) if o.type=='MESH' else 0)
