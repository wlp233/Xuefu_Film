from film import *
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
import hashlib
p=OUT/'风过一峰_可移植剪辑工程.zip';prefix='风过一峰/';paths=[root/'风过一峰_剪辑工程.blend',root/'剪辑说明.md',OUT/'制作说明.md',*[root/'audio'/(s+'.wav') for s in ['mix_56','score_56','ambience']],root/'audio/cues.json',*[TMP/'cuts'/(n+'.mp4') for n in names],root/'audio/music/LICENSES/ATTRIBUTION.md',root/'audio/music/LICENSES/SalamanderGrandPianoV3_CC-BY-3.0.txt',root/'audio/music/LICENSES/VSCO2CE_CC0-1.0.txt']
assert all(q.is_file() for q in paths),[str(q) for q in paths if not q.is_file()]
with ZipFile(p,'w',allowZip64=True) as z:
 for q in paths:z.write(q,prefix+q.relative_to(root).as_posix(),compress_type=ZIP_STORED if q.suffix in ('.mp4','.wav') else ZIP_DEFLATED)
with ZipFile(p) as z:
 assert z.testzip() is None;assert len(z.infolist())==len(paths);print(p.name,len(z.infolist()),p.stat().st_size)
with (root/'logs/SHA256SUMS.txt').open('w',encoding='utf8') as out:
 for f in sorted(OUT.iterdir()):
  if f.is_file():
   with f.open('rb') as b:sig=hashlib.file_digest(b,'sha256').hexdigest()
   out.write(sig+'  '+f.name+'\n')
