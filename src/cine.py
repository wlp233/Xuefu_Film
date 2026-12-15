from base import *
FPS=30
shots=[['drone',0,5.5],['gate',5.5,8],['arch',8,11.5],['swoop',11.5,14],['library',14,16.5],['courtyard',16.5,20],['hall',20,24],['desk',24,28],['room',28,32],['track',32,36],['hoop',36,39],['rise',39,44],['coda',44,48]]
dur={s:int((b-a)*FPS) for s,a,b in shots}
def device():
 c=C.preferences.addons['cycles'].preferences;c.compute_device_type='OPTIX';c.get_devices()
 for d in c.devices:d.use=d.type=='OPTIX'
 assert any(d.use for d in c.devices),'No OptiX GPU'
 sc.cycles.device='GPU'
def render_settings(width,samples,interior=False,draft=False):
 device();cy=sc.cycles;rr=sc.render;rr.resolution_x=width;rr.resolution_y=round(width*9/16);rr.resolution_percentage=100;rr.fps=FPS;rr.use_persistent_data=True;rr.use_motion_blur=not draft;rr.motion_blur_shutter=.38;rr.threads_mode='AUTO';rr.image_settings.file_format='PNG';rr.image_settings.color_depth='8';rr.image_settings.color_mode='RGB';rr.image_settings.compression=15
 cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_use_gpu=True;cy.denoising_prefilter='ACCURATE';cy.denoising_quality='HIGH';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.036 if not draft else .08;cy.samples=samples;cy.adaptive_min_samples=min(samples,8);cy.max_bounces=5 if interior else 3;cy.diffuse_bounces=4 if interior else 2;cy.glossy_bounces=2;cy.transmission_bounces=3;cy.transparent_max_bounces=10;cy.blur_glossy=.65;cy.sample_clamp_indirect=6;cy.use_animated_seed=False;cy.use_light_tree=True;cy.caustics_reflective=False;cy.caustics_refractive=False
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.film_transparent=False
def sky(az=-125,alt=34,sun=6.4,amb=.95,ev=0,warm='ffe0b0',style=0,soft=1.4,haze=0):
 a=radians(az);el=radians(alt);w=DB.worlds.new('泉州 · 晴空');sc.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();out=node(t,'OutputWorld');out.location=(600,0);vec=node(t,'TexCoord').outputs['Generated'];mapping=node(t,'Mapping',Vector=vec);mapping.inputs['Rotation'].default_value[2]=-a-.626;tex=node(t,'TexEnvironment',Vector=mapping.outputs[0]);tex.image=DB.images.load(str(S/(['kloofendal_38d_partly_cloudy_puresky','citrus_orchard_road_puresky','kloppenheim_06_puresky'][style]+'.hdr')),check_existing=True)
 low=mix(t,'DARKEN',tex.outputs[0],(4,4,4,1));lp=node(t,'LightPath');high=node(t,'HueSaturation',Color=tex.outputs[0],Saturation=1.26,Value=1.34).outputs[0];v=mix(t,'MIX',low,high,lp.outputs['Is Camera Ray']);bg=node(t,'Background',Color=v,Strength=amb);setv(out.inputs[0],bg.outputs[0],t);sc.view_settings.exposure=ev
 lamp=DB.lights.new('斜阳','SUN');lamp.energy=sun;lamp.angle=radians(soft);lamp.color=rgb(warm);o=obj('阳光',lamp);o.location=(90*cos(a),90*sin(a),120);o.rotation_euler=V((-cos(a)*cos(el),-sin(a)*cos(el),-sin(el))).to_track_quat('-Z','Y').to_euler()
 if haze:
  sc.view_layers[0].use_pass_mist=True;w.mist_settings.start=8;w.mist_settings.depth=3550;w.mist_settings.falloff='LINEAR'
  ct=DB.node_groups.new('空气透视','CompositorNodeTree');sc.compositing_node_group=ct;ct.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');inp=ct.nodes.new('CompositorNodeRLayers');output=ct.nodes.new('NodeGroupOutput');mc=ct.nodes.new('ShaderNodeMixRGB');mc.blend_type='MIX';mc.inputs[2].default_value=(.562,.76,.977,1) if style==0 else (1.081,.703,.514,1);
  fade=ct.nodes.new('ShaderNodeValToRGB');ramp=fade.color_ramp;ramp.interpolation='LINEAR';ramp.elements[0].color=(0,0,0,1);ramp.elements[1].color=(0,0,0,1)
  for dist in [24,70,130,210,340,500,810,1040,1260,1550,1920,2370,2870,3150]:
   nd=ramp.elements.new(dist/3550);f=.862*(1-exp(-1.62*(dist/haze)**1.69));nd.color=(f,f,f,1)
  ct.links.new(inp.outputs['Mist'],fade.inputs[0]);ct.links.new(fade.outputs[0],mc.inputs[0]);ct.links.new(inp.outputs['Image'],mc.inputs[1]);ct.links.new(mc.outputs[0],output.inputs[0]);output.location=(640,0);mc.location=(410,0);fade.location=(138,-180)
 return o
def smooth(u):return u*u*(3-2*u)
def path(u,*points):
 if len(points)==2:return V(points[0]).lerp(V(points[1]),u)
 x=(len(points)-1)*u;i=max(0,min(len(points)-2,int(x)));k=x-i;q=V(points[i]);r=V(points[i+1]);p=V(points[i-1]) if i else q*2-r;s=V(points[i+2]) if i+2<len(points) else 2*r-q;return .5*(2*q+(-p+r)*k+(2*p-5*q+4*r-s)*k*k+(-p+3*q-3*r+s)*k**3)
def keyed(o,attr,val,f):setattr(o,attr,val);o.keyframe_insert(data_path=attr,frame=f)
def animation_frames(frames,step=3):return [-2]+list(range(1,frames+1,step))+[frames+2]
def newcam(s,fn):
 n=dur[s];sc.frame_start=1;sc.frame_end=n;camdata=DB.cameras.new(s);cam=obj('镜头 · '+s,camdata);sc.camera=cam;camdata.clip_start=.025;camdata.clip_end=4500;camdata.sensor_width=36;camdata.dof.use_dof=True;camdata.dof.aperture_blades=8;camdata.dof.aperture_ratio=1.12;cam.rotation_mode='QUATERNION';last=None
 for f in animation_frames(n,2):
  u=(f-1)/(n-1);p,target,lens,roll,stop,focus=fn(u);delta=V(target)-V(p);q=delta.to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(roll))
  if last and q.dot(last)<0:q.negate()
  last=q;keyed(cam,'location',p,f);keyed(cam,'rotation_quaternion',q,f);keyed(camdata,'lens',lens,f);keyed(camdata.dof,'focus_distance',focus or delta.length,f);keyed(camdata.dof,'aperture_fstop',stop,f)
 sc.frame_set(1);return cam
def plane(p,rz=0,s=1):
 b=B('清风 · 纸飞机',p,rz);m=mat('fbf9ed',.64,0,.035);shadow=mat('e6e8df');ink=mat('82aab7');tip=(0,.135,.032)
 for w in [-1,1]:
  a=(.0004*w,-.095,0);d=(.0067*w,-.095,.042);e=(.103*w,-.112,.055);g=(.093*w,-.111,.054);f=(.0007*w,-.095,.034);b.face([tip,a,d],shadow);b.face([tip,d,e],m);b.face([tip,e,g],ink);b.face([tip,d,f],m);b.face([a,d,f],shadow)
 o=b.done();o.scale=(s,s,s);return o
