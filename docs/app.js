import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const $ = (s) => document.querySelector(s);
const stage = $('#stage');
const canvasHost = stage;
const canvas = document.createElement('canvas');
const touchDevice = matchMedia('(pointer:coarse)').matches;

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, touchDevice ? 1.65 : 1.8));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
renderer.shadowMap.enabled = true;
renderer.shadowMap.autoUpdate = false;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
canvasHost.appendChild(renderer.domElement);
const maxAniso = renderer.capabilities.getMaxAnisotropy();

const scene = new THREE.Scene();
const HORIZON = new THREE.Color('#cdd8dd');
scene.fog = new THREE.Fog(HORIZON, 300, 1700);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 5200);
camera.position.set(-250, 400, 230);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.rotateSpeed = 0.62;
controls.zoomSpeed = 0.85;
controls.panSpeed = 0.6;
controls.minDistance = 1.5;
controls.maxDistance = 830;
controls.maxPolarAngle = Math.PI * 0.499;
controls.target.set(9, 4, -51);

// --- sky -------------------------------------------------------------
const SUN = new THREE.Vector3(0.445, 0.799, 0.401).normalize();
const sky = new THREE.Mesh(
  new THREE.SphereGeometry(2600, 40, 24),
  new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uTop: { value: new THREE.Vector3(0.36, 0.56, 0.74) }, uHorizon: { value: new THREE.Vector3(0.86, 0.90, 0.92) }, uSun: { value: SUN } },
    vertexShader: ['varying vec3 vD;','void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }'].join('\n'),
    fragmentShader: ['varying vec3 vD;','uniform vec3 uTop; uniform vec3 uHorizon; uniform vec3 uSun;','void main(){','  float h = clamp(vD.y, 0.0, 1.0);','  vec3 c = mix(uHorizon, uTop, pow(h, 0.62));','  float d = max(dot(normalize(vD), uSun), 0.0);','  c += vec3(1.0,0.88,0.70) * pow(d, 260.0) * 1.6;','  c += vec3(1.0,0.84,0.62) * pow(d, 9.0) * 0.10;','  gl_FragColor = vec4(c, 1.0);','}'].join('\n')
  })
);
sky.frustumCulled = false;
scene.add(sky);

// --- light ------------------------------------------------------------
const hemi = new THREE.HemisphereLight(0xd6e6f2, 0xab9a85, 1.95);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffead1, 2.5);
sun.position.copy(SUN).multiplyScalar(700);
scene.add(sun, sun.target);
sun.castShadow = true;
const mapWidth = Math.min(renderer.capabilities.maxTextureSize, touchDevice ? 2048 : 4096);
sun.shadow.mapSize.set(mapWidth, mapWidth);
sun.shadow.intensity = .77;
function configureSun(inside){
  const extent = inside ? 16 : 221;
  sun.target.position.set(inside ? 0 : 12, 0, inside ? 0 : -166);
  sun.position.copy(inside ? new THREE.Vector3(-1,.45,.22).normalize() : SUN).multiplyScalar(extent * 2).add(sun.target.position);
  const shadow = sun.shadow;
  Object.assign(shadow.camera, {left:-extent, right:extent, top:extent, bottom:-extent, near:.05, far:extent*4});
  shadow.camera.updateProjectionMatrix();
  shadow.normalBias = inside ? .008 : .1;
  shadow.bias = -.00015;
  hemi.intensity = inside ? 2.65 : 1.9;
  sun.intensity = inside ? 2.15 : 2.4;
  renderer.shadowMap.needsUpdate = true;
}
const fill = new THREE.DirectionalLight(0xbfd6e8, 0.55);
fill.position.set(-0.5, 0.32, -0.7).multiplyScalar(400);
scene.add(fill);

// --- geometry decoding ------------------------------------------------
function half(h){
  const s = (h & 0x8000) ? -1 : 1, e = (h >> 10) & 0x1f, f = h & 0x3ff;
  if (e === 0) return s * f * 5.960464477539063e-8;
  if (e === 31) return f ? NaN : s * Infinity;
  return s * Math.pow(2, e - 15) * (1 + f / 1024);
}

function parseModel(raw){
  const dv = new DataView(raw);
  const hdrLen = dv.getUint32(0, true);
  const hdr = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 4, hdrLen)));
  let off = 4 + hdrLen;
  const scale = 1 / hdr.scale;
  const chunks = [];
  for (const [key, nv, ni] of hdr.chunks){
    const q = new Int32Array(raw, off, nv * 3); off += nv * 12;
    const pos = new Float32Array(nv * 3);
    let ax = 0, ay = 0, az = 0;
    for (let i = 0; i < nv; i++){
      ax += q[i]; ay += q[nv + i]; az += q[nv * 2 + i];
      pos[i * 3] = ax * scale; pos[i * 3 + 1] = az * scale; pos[i * 3 + 2] = -ay * scale;
    }
    const cb = new Uint8Array(raw, off, nv * 4); off += nv * 4;
    const col = new Float32Array(nv * 3);
    for (let i = 0; i < nv; i++){
      const r = cb[i * 4] / 127.5, g = cb[i * 4 + 1] / 127.5, b = cb[i * 4 + 2] / 127.5;
      const a = cb[i * 4 + 3], ao = (a & 63) / 61, fl = a >> 6;
      const f = fl === 3 ? Math.max(ao, 1.0) : ao;
      col[i * 3] = r * r * f; col[i * 3 + 1] = g * g * f; col[i * 3 + 2] = b * b * f;
    }
    let uv = null;
    if (key){
      const hh = new Uint16Array(raw, off, nv * 2); off += nv * 4;
      uv = new Float32Array(nv * 2);
      for (let i = 0; i < nv * 2; i++) uv[i] = half(hh[i]);
    }
    const dl = new Int32Array(raw, off, ni); off += ni * 4;
    const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
    let acc = 0;
    for (let i = 0; i < ni; i++){ acc += dl[i]; idx[i] = acc; }
    chunks.push({ key, nv, idx, pos, col, uv });
  }
  return { hdr, chunks };
}

async function fetchRaw(url, onProgress){
  const res = await fetch(url, { cache: 'force-cache' });
  if (!res.ok) throw new Error(url + ' ' + res.status);
  const total = Number(res.headers.get('content-length') || 0);
  const reader = res.body.getReader();
  const parts = [];
  let got = 0;
  for (;;){
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value); got += value.length;
    if (total && onProgress) onProgress(got / total);
  }
  const buf = new Uint8Array(got);
  let p = 0;
  for (const part of parts){ buf.set(part, p); p += part.length; }
  const stream = new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'));
  return await new Response(stream).arrayBuffer();
}

async function withRetry(load){
  try{return await load()}
  catch{await new Promise(resolve=>setTimeout(resolve,450));return load()}
}
const texLoader = new THREE.TextureLoader();
const textures = new Map();
function texture(name){
  if (!textures.has(name)){
    const item = withRetry(()=>texLoader.loadAsync('./models/' + name + '.webp')).then(tex => {
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.anisotropy = Math.min(maxAniso, touchDevice ? 4 : 8);
      if (name !== 'canopy') tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
      return tex;
    });
    textures.set(name, item);
  }
  return textures.get(name);
}
const matCache = new Map();
function materialFor(key, tex){
  if (matCache.has(key)) return matCache.get(key);
  let m;
  if (key && key !== 'glass'){

    m = new THREE.MeshLambertMaterial({ map: tex, vertexColors: true, side: THREE.DoubleSide, alphaTest: 0.28 });
  } else if (key === 'glass'){
    m = new THREE.MeshPhongMaterial({ vertexColors:true, side:THREE.DoubleSide, shininess:60, specular:0xb7dcee, transparent:true, opacity:.18, depthWrite:false });
  } else {
    m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  }
  matCache.set(key, m);
  return m;
}

const MODELS = { campus: './models/campus.bin', classroom: './models/classroom.bin' };
const groups = {};
const loaded = {};

async function loadScene(name, onProgress){
  if (loaded[name]) return groups[name];
  const raw = await withRetry(()=>fetchRaw(MODELS[name], v => onProgress(.65 * v)));
  const { hdr, chunks } = parseModel(raw);
  const g = new THREE.Group();
  g.visible = false;
  const maps = new Map();
  const names = [...new Set(['canopy', ...chunks.map(c => c.key).filter(k => k && k !== 'glass')])];
  let complete = 0;
  await Promise.all(names.map(async key => {
    maps.set(key, await texture(key));
    onProgress(.68 + .30 * ++complete / names.length);
  }));
  for (const c of chunks){

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(c.pos, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(c.col, 3));
    if (c.uv && c.key !== 'glass') geo.setAttribute('uv', new THREE.BufferAttribute(c.uv, 2));
    geo.setIndex(new THREE.BufferAttribute(c.idx, 1));
    geo.computeVertexNormals();
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(geo, materialFor(c.key, maps.get(c.key)));
    mesh.castShadow = c.key !== 'glass';
    mesh.receiveShadow = true;
    g.add(mesh);
  }
  if (name === 'campus'){
    g.add(buildCity(hdr.blocks));

    const ground = new THREE.Mesh(new THREE.CircleGeometry(2400, 64), new THREE.MeshLambertMaterial({ color: new THREE.Color('#7a7366') }));
    ground.rotation.x = -Math.PI / 2; ground.position.y = -1.32;
    ground.receiveShadow = true;
    g.add(ground);
  }
  g.add(buildTrees(hdr.trees, maps.get('canopy')));
  scene.add(g);
  groups[name] = g; loaded[name] = true;
  return g;
}

function buildCity(blocks){
  const geo = new THREE.BoxGeometry(1, 1, 1);
  const mat = new THREE.MeshLambertMaterial();
  const im = new THREE.InstancedMesh(geo, mat, blocks.length);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3();
  const palette = ['#cfc3ad', '#c2b49c', '#d8cdb8', '#b9ab95', '#c9b49b', '#dfd3bd', '#b0a390'];
  const c = new THREE.Color();
  blocks.forEach((b, i) => {
    p.set(b[0], b[2]*.77-.13, -b[1]);
    s.set(b[3], b[5]*.77, b[4]);
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), b[6]);
    m4.compose(p, q, s);
    im.setMatrixAt(i, m4);
    c.set(palette[i % palette.length]).multiplyScalar(0.82 + ((i * 37) % 11) / 42);
    im.setColorAt(i, c);
  });
  im.castShadow = im.receiveShadow = true;
  im.instanceMatrix.needsUpdate = true;
  if (im.instanceColor) im.instanceColor.needsUpdate = true;
  return im;
}

// Crossed side views and crown from the three original orthographic renders.
function buildTrees(list, atlas){
  const sides = [5.028,4.194,2.973,4.565,.394];
  const centers = [[.033,.175,2.493],[.051,-.917,1.687],[.674,-.213,1.294],[.15,-.763,2.258],[.004,-.003,.189]];
  const xyz = [], uv = [], idx = [], colors = [];
  for (const [kind,x,y,z,sx,sz,angle] of list){
    const type = Math.min(4,kind);
    const [cx,cy,cz] = centers[type];
    const cs = Math.cos(angle), sn = Math.sin(angle);
    const w = sides[type]*1.05, f = .91+.09*cs;
    for(let j=0;j<3;j++){
      const offset = xyz.length/3;
      for(const [u,v] of [[0,0],[1,0],[1,1],[0,1]]){
        const a = (u-.5)*w, b = (v-.5)*w;
        const dx = (cx+(j===1 ? 0 : a))*sx;
        const dy = (cy+(j===0 ? 0 : j===1 ? a : b))*sx;
        const dz = (cz+(j===2 ? w*.14 : b))*sz;
        xyz.push(x+dx*cs-dy*sn,z+dz,-y-dx*sn-dy*cs);
        uv.push((u+j)/3,(v+4-type)/5);
        colors.push(.90*f,1.06*f,.90*f);
      }
      idx.push(offset,offset+1,offset+2, offset,offset+2,offset+3);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position',new THREE.Float32BufferAttribute(xyz,3));
  geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
  geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
  geo.setIndex(idx);
  const mat = new THREE.MeshBasicMaterial({map:atlas,side:THREE.DoubleSide,alphaTest:.31,vertexColors:true});
  const mesh = new THREE.Mesh(geo,mat);
  mesh.castShadow = true;
  return mesh;
}

const campus = [
  {id:'aerial',label:'全景'},
  {id:'gate',label:'校门',pos:[.6,3.25,9.8],look:[0,3.15,-13],point:[0,7,0]},
  {id:'library',label:'图书馆',pos:[12,17,-35],look:[-16,12,-57],point:[-20,26,-57]},
  {id:'yifeng',label:'一峰楼',pos:[11,13,-85],look:[7,10,-137],point:[7,25,-138]},
  {id:'track',label:'操场',pos:[94,54,-361],look:[62,2,-294],point:[61,5,-292]},
  {id:'room',label:'进入教室',portal:true,point:[27,25,-49]}
];
const room = [
  {id:'back',label:'后排',pos:[1.84,1.48,4.68],look:[.27,1.39,-.8],fov:52},
  {id:'lectern',label:'讲台',pos:[1.76,1.77,-4.75],look:[-.18,1.26,1.28],fov:60},
  {id:'diary',label:'窗边手记',pos:[-2.88,1.22,1.61],look:[-3,.76,1.219],fov:46},
  {id:'hall',label:'走廊',pos:[5.62,1.58,9.62],look:[5.15,1.58,-5.7],fov:64},
  {id:'return',label:'返回校园',portal:true}
];
const vec = (a) => new THREE.Vector3(...a);
const clamp = THREE.MathUtils.clamp;
function aerial(){
  const aspect = camera.aspect;
  if(aspect < .93) return {pos:[41,323,87],look:[9,4,-142],fov:64};
  const d = clamp(1.55/aspect, .82, 1.38);
  return {pos:[12-221*d, 246*d, -146+127*d],look:[12,4,-146],fov:45};
}
let inside = false, ready = false, dirty = true, stop = 0, tween = null;
let tour = false, nextTime = 0, pinVisible = true, lastCampus = null, hintTimer;
let yaw = 0, pitch = 0;
const pressed = new Set(), touches = new Map();
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const nav = $('#stops'), veil = $('#veil');
const entries = () => inside ? room : campus;
function hint(text, ms=4500){
  clearTimeout(hintTimer);
  $('#hint').textContent=text;$('#hint').classList.remove('off');
  hintTimer=setTimeout(()=>$('#hint').classList.add('off'),ms);
}
function markStop(){
  [...nav.children].forEach((button,i)=>{
    button.classList.toggle('on',i===stop);
    if(i===stop) button.setAttribute('aria-current','location');else button.removeAttribute('aria-current');
  });
  document.body.dataset.view=entries()[stop]?.id || 'free';
}
// An immediate tap after a drag can be delivered without a compatibility click.
let buttonTouch;
document.addEventListener('touchstart',e=>{
  const button=e.target.closest('button');
  buttonTouch=button&&e.touches.length===1?{button,x:e.touches[0].clientX,y:e.touches[0].clientY}:null;
},{passive:true});
document.addEventListener('touchend',e=>{
  const tap=buttonTouch;buttonTouch=null;
  const point=e.changedTouches[0];
  if(!tap||e.touches.length||!e.cancelable||Math.hypot(point.clientX-tap.x,point.clientY-tap.y)>10)return;
  if(tap.button.contains(document.elementFromPoint(point.clientX,point.clientY))){e.preventDefault();tap.button.click();}
},{passive:false});
document.addEventListener('touchcancel',()=>{buttonTouch=null});

function buildNav(){
  nav.replaceChildren();
  entries().forEach((entry,i)=>{
    const button=document.createElement('button');button.type='button';button.textContent=entry.label;
    button.dataset.to=entry.id;if(entry.portal) button.className='portal';
    button.onclick=()=>navigate(i);nav.appendChild(button);
  });
  $('#pins').hidden=inside;$('#labels').hidden=inside;
  $('header p').textContent=inside?'教室 · 影片场景还原':'泉州一中 · 学府校区';
}
const pins=campus.map((st,i)=>{
  if(!st.point) return null;
  const el=document.createElement('button');el.type='button';el.textContent=st.label;el.className='pin'+(st.portal?' portal':'');
  el.onclick=()=>navigate(i);el.hidden=true;$('#labels').appendChild(el);
  return {el,point:vec(st.point),id:st.id};
}).filter(Boolean).reverse();
function projectPins(){
  if(inside) return;
  const occupied=[];
  for(const {el,point,id} of pins){
    const ndc=point.clone().project(camera);
    const x=Math.round((1+ndc.x)*innerWidth/2),y=Math.round((1-ndc.y)*innerHeight/2)-20;
    const near = camera.position.y < 33 || camera.position.distanceTo(point)<48;
    const w = id==='room'?49:44;
    el.hidden=!pinVisible||near||Math.abs(ndc.z)>1||x<w+5||x>innerWidth-w-5||y<112||y>innerHeight-96||
      (x>innerWidth-95&&y>innerHeight-340)||occupied.some(o=>Math.abs(o.x-x)<o.w+w+6 && Math.abs(o.y-y)<56);
    if(!el.hidden){el.style.left=x+'px';el.style.top=y+'px';occupied.push({x,y,w});}
  }
}
function render(){
  sky.position.copy(camera.position);renderer.render(scene,camera);projectPins();dirty=false;
}

function setFov(v){camera.fov=v;camera.updateProjectionMatrix();dirty=true;}
function aim(){camera.rotation.set(pitch,yaw,0,'YXZ');dirty=true;}
function getAngles(){
  const rotation=new THREE.Euler().setFromQuaternion(camera.quaternion,'YXZ');
  pitch=rotation.x;yaw=rotation.y;
}
function stopMotion(){
  tween=null;document.body.removeAttribute('data-moving');
  tour=false;$('#tour').setAttribute('aria-pressed','false');$('#tour span').textContent='自动巡游';
}
function free(){
  stopMotion();if(stop!==-1){stop=-1;markStop();}
  $('#hint').classList.add('off');dirty=true;
}
function place(i, immediate=false, restore=null){
  const st=entries()[i];stop=i;markStop();
  const preset=restore || (st?.id==='aerial'?aerial():st);
  const eye=vec(preset.pos),target=vec(preset.look);
  let fov=preset.fov || 46;
  if(camera.aspect<.95 && !restore && i>0 && !inside) fov=66;
  if(camera.aspect<.95 && inside) fov=Math.min(87,fov+25);
  nextTime=performance.now()+6600;
  if(inside || immediate || reduced){
    tween=null;delete document.body.dataset.moving;
    camera.position.copy(eye);controls.target.copy(target);camera.lookAt(target);setFov(fov);
    if(inside)getAngles();else controls.update();
  }else{
    tween={start:performance.now(),from:camera.position.clone(),to:eye,old:controls.target.clone(),target,oldFov:camera.fov,fov,arc:Math.min(78,eye.distanceTo(camera.position)*.26)};
    document.body.dataset.moving='true';
  }
  dirty=true;
}
function navigate(i,automatic=false){
  if(!ready)return;
  if(!automatic)stopMotion();
  if(entries()[i].portal){
    if(inside) location.hash='campus';else location.hash='room';
  }else place(i);
}
function fail(err){
  console.error(err);ready=false;veil.classList.remove('gone');
  $('.pct').textContent='场景加载中断，请检查网络和浏览器的 WebGL 2 支持。';
  $('#retry').hidden=false;$('#retry').onclick=()=>location.reload();
}
async function changeScene(){
  const next=location.hash==='#room';
  if(ready && next===inside) return;
  if(!inside && ready)lastCampus={pos:camera.position.toArray(),look:controls.target.toArray(),fov:camera.fov,stop};
  ready=false;delete document.body.dataset.ready;stopMotion();pressed.clear();touches.clear();
  controls.enabled=false;veil.classList.remove('gone');
  const progress=v=>{
    $('.bar i').style.width=Math.round(v*100)+'%';
    $('.pct').textContent=(next?'走进教室':'飞往学府校区')+' · '+Math.round(v*100)+'%';
  };
  progress(0);
  const name=next?'classroom':'campus';
  await loadScene(name,progress);
  if(next!==(location.hash==='#room'))return changeScene();
  inside=next;
  for(const [key,obj] of Object.entries(groups))obj.visible=key===name;
  controls.enabled=!inside;controls.enableDamping=false;
  camera.near=inside ? .018 : .14;camera.far=inside ? 3500 : 5200;
  scene.fog=inside?null:new THREE.Fog(HORIZON,285,870);
  configureSun(inside);buildNav();
  if(inside || !lastCampus)place(0,true);else place(lastCampus.stop,true,lastCampus);
  controls.enableDamping=true;
  progress(1);render();ready=true;document.body.dataset.ready=name;
  veil.classList.add('gone');
  hint(inside?(touchDevice?'拖动环视 · 双指缩放 · 轻点下方换位置':'拖动环视 · 滚轮缩放 · W A S D 移动'):(touchDevice?'拖动旋转 · 双指缩放或平移 · 轻点标记':'拖动旋转 · 滚轮缩放 · 右键平移 · 双击移近'));
}
window.addEventListener('hashchange',()=>{if(ready)changeScene().catch(fail)});
function zoom(factor){
  if(!ready) return;free();
  if(inside)setFov(clamp(camera.fov*factor,24,95));
  else{camera.position.sub(controls.target).multiplyScalar(factor).add(controls.target);controls.update();}
}
function distance(){const [a,b]=touches.values();return Math.hypot(a.x-b.x,a.y-b.y);}
canvas.addEventListener('pointerdown',e=>{
  if(!ready)return;free();
  if(inside){canvas.setPointerCapture(e.pointerId);touches.set(e.pointerId,{x:e.clientX,y:e.clientY});}
});
canvas.addEventListener('pointermove',e=>{
  if(!ready||!inside||!touches.has(e.pointerId))return;
  const prev=touches.get(e.pointerId),d=touches.size===2?distance():0;
  touches.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(touches.size===1){
    const scale=THREE.MathUtils.degToRad(camera.fov)/innerHeight;
    yaw+=scale*(e.clientX-prev.x);pitch=clamp(pitch+scale*(e.clientY-prev.y),-1.45,1.45);aim();
  }else if(d>0)zoom(d/Math.max(1,distance()));
});
for(const ev of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(ev,e=>touches.delete(e.pointerId));
canvas.addEventListener('wheel',e=>{
  if(!ready)return;free();
  if(inside){e.preventDefault();zoom(Math.exp(clamp(e.deltaY,-200,200)*.0015));}
},{passive:false});
canvas.addEventListener('dblclick',e=>{
  if(inside||!ready)return;
  const ray=new THREE.Raycaster();
  ray.setFromCamera({x:e.clientX/innerWidth*2-1,y:1-e.clientY/innerHeight*2},camera);
  const hit=ray.intersectObjects(groups.campus.children,false)[0];
  if(!hit)return;
  const goal=hit.point;const eye=camera.position.clone().lerp(goal,.57);eye.y=Math.max(eye.y,goal.y+1.2);
  place(-1,false,{pos:eye.toArray(),look:goal.toArray(),fov:camera.fov});
});
const keys=['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'];
window.addEventListener('keydown',e=>{
  if(!ready||$('#guide').open||e.metaKey||e.ctrlKey||e.altKey)return;
  if(e.code==='Escape'&&inside)location.hash='campus';
  if(e.code==='Home'){e.preventDefault();navigate(0);}
  if(inside&&keys.includes(e.code)){e.preventDefault();pressed.add(e.code);free();}
});
window.addEventListener('keyup',e=>pressed.delete(e.code));
window.addEventListener('blur',()=>{pressed.clear();touches.clear();});
function walk(dt){
  const down=(a,b)=>Number(pressed.has(a)||pressed.has(b));
  const forward=down('KeyW','ArrowUp')-down('KeyS','ArrowDown');
  const right=down('KeyD','ArrowRight')-down('KeyA','ArrowLeft');
  const p=camera.position,v=dt*1.95;
  const x=p.x+v*(right*Math.cos(yaw)-forward*Math.sin(yaw));
  const z=p.z-v*(right*Math.sin(yaw)+forward*Math.cos(yaw));
  const door=z>3.84&&z<4.74;
  if(p.x>4){p.x=clamp(x,door?3.72:4.34,6.15);p.z=clamp(z,-21,23);}
  else{p.x=clamp(x,-3.62,door?4.3:3.68);p.z=clamp(z,-5.03,5.03);}
  dirty=true;
}
$('#tour').onclick=()=>{
  if(!ready)return;
  if(tour){stopMotion();return;}
  tour=true;$('#tour').setAttribute('aria-pressed','true');$('#tour span').textContent='暂停巡游';
  navigate((stop+1)%(entries().length-1),true);
};
$('#help').onclick=()=>{stopMotion();pressed.clear();$('#guide').showModal();};
$('#close').onclick=()=>$('#guide').close();
$('#guide').onclick=e=>{if(e.target===$('#guide')&&e.clientX<e.target.getBoundingClientRect().left)$('#guide').close()};
$('#full').hidden=!document.fullscreenEnabled;
$('#full').onclick=async()=>{
  try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}
  catch{hint('当前浏览器不支持全屏');}
};
document.addEventListener('fullscreenchange',()=>{const title=document.fullscreenElement?'退出全屏':'进入全屏';$('#full').title=title;$('#full').setAttribute('aria-label',title);});
$('#pins').onclick=()=>{pinVisible=!pinVisible;$('#pins').setAttribute('aria-pressed',String(!pinVisible));dirty=true;};
$('#reset').onclick=()=>navigate(0);$('#zoomin').onclick=()=>zoom(.78);$('#zoomout').onclick=()=>zoom(1.28);
window.addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);
  if(ready&&stop>=0)place(stop,true);dirty=true;
});
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail(new Error('WebGL context lost'));});
controls.addEventListener('change',()=>{dirty=true;});
let tLast=0;
function tick(now){
  requestAnimationFrame(tick);
  const dt=Math.min(.1,(now-tLast)*.001);tLast=now;
  if(!ready||document.hidden)return;
  if(tour&&now>nextTime)navigate((stop+1)%(entries().length-1),true);
  if(inside){if(pressed.size)walk(dt);}
  else{
    if(tween){
      const p=clamp((now-tween.start)/1380,0,1),u=p*p*(3-2*p);
      camera.position.lerpVectors(tween.from,tween.to,u);camera.position.y+=4*u*(1-u)*tween.arc;
      controls.target.lerpVectors(tween.old,tween.target,u);setFov(THREE.MathUtils.lerp(tween.oldFov,tween.fov,u));
      if(p>=1){tween=null;delete document.body.dataset.moving;}
    }
    controls.update();
  }
  if(dirty)render();
}
changeScene().catch(fail);requestAnimationFrame(tick);
