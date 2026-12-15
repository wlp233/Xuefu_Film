from pathlib import Path
import sys,requests,hashlib,concurrent.futures as futures,time,json
root=Path(__file__).resolve().parents[1]/'assets'
dest=root/'surfaces';dest.mkdir(exist_ok=True)
maps='white_plaster_02 grey_plaster_02 granite_tile_02 granite_tile_04 granite_wall concrete_pavement_02 pavement_03 pavement_05 terrazzo_tiles red_brick_03 brick_wall_003 clay_roof_tiles_02 grey_roof_tiles grass_ground leafy_grass asphalt_02 rough_concrete concrete_floor_02 gravel_floor_02 oak_veneer_02 wood_table_001 red_bricks_04 concrete_tile_facade brown_floor_tiles concrete_wall_004 square_tiles_02 large_grey_tiles anti_skid_tiles'.split()
sky='kloofendal_38d_partly_cloudy_puresky citrus_orchard_road_puresky kloppenheim_06_puresky'.split()
def get(url):
 for attempt in range(3):
  try:
   r=requests.get(url,timeout=(12,60), headers={'User-Agent':'XuefuFilm/1.0 Blender 3D art'})
   r.raise_for_status();return r.content
  except requests.RequestException:
   if attempt==2:raise
   time.sleep(1+attempt)
def fetch(k):
 try:
  d=json.loads(get('https://api.polyhaven.com/files/'+k))
  for tag,code in ([('hdri','.hdr')] if k in sky else [('Diffuse','.jpg'),('nor_gl','_n.jpg'),('Rough','_r.jpg')]):
   if tag not in d:continue
   m=d[tag]['4k' if k in sky else '2k' if tag=='Diffuse' else '1k']['hdr' if k in sky else 'jpg']
   f=dest/(k+code)
   if f.exists() and hashlib.md5(f.read_bytes()).hexdigest()==m['md5']:continue
   b=get(m['url']);assert hashlib.md5(b).hexdigest()==m['md5'], 'checksum';f.write_bytes(b)
  print(k,'done',flush=True)
 except Exception as e:print('failed',k,e,flush=True)
if __name__=='__main__':
 with futures.ThreadPoolExecutor(5) as ex:list(ex.map(fetch,sys.argv[1:] or sky+maps))
