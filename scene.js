import {loadResources} from './local-resources.js'
import logge from './logge.js'
import redwing from './redwing.js'
import cascade from './cascade.js'
import hill from './hill.js'
import marches from './marches.js'
import vale from './vale.js'
import * as T from 'three'
import {OrbitControls} from './OrbitControls.js'
import {catalog,base} from './blocks.js'
export const key=(x,y,z)=>x*16777216+y*4096+z
export const world=new Map()
export let blocks,mode='day',count=0,proxies=0
const canvas=document.querySelector('#view'),renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,preserveDrawingBuffer:true})
renderer.setPixelRatio(Math.min(devicePixelRatio,1.65))
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false
const scene=new T.Scene(),camera=new T.PerspectiveCamera(36,1,.15,3600),ctl=new OrbitControls(camera,canvas)
ctl.enableDamping=true;ctl.dampingFactor=.14;ctl.maxPolarAngle=Math.PI*.53;ctl.minDistance=2;ctl.maxDistance=2250;ctl.zoomToCursor=true
ctl.mouseButtons.MIDDLE=T.MOUSE.PAN
const vec=(x,y,z)=>new T.Vector3(x,y,z)
const keyLight=new T.DirectionalLight(0xffefc9,2.3),skyLight=new T.HemisphereLight(0xfafcff,0xcbbeb6,1.6)
keyLight.castShadow=true;keyLight.shadow.mapSize.set(2048,2048)
Object.assign(keyLight.shadow.camera,{left:-46,right:46,bottom:-46,top:46,near:1,far:250})
keyLight.shadow.camera.updateProjectionMatrix()
keyLight.shadow.normalBias=.035;keyLight.shadow.bias=-.00015
scene.add(keyLight,keyLight.target,skyLight)
const settings={
 day:[0x5099e6,0xcce3f6,0xffedc9,3.3,0xe2edff,0xf3ddda,1.64,0x60aabd,0xffffff],
 gold:[0x7798c9,0xffd7a2,0xffb066,3.18,0xf4e0df,0xa690b8,1.15,0xb4a7a1,0xffedd5],
 night:[0x061633,0x49628e,0x9ac7ff,.92,0x7695dc,0x707ba0,.84,0x2f5272,0x425b85]
}
const color=c=>new T.Color(c)
const u=Object.fromEntries(['zenith','horizon','cloud'].map(k=>[k,{value:color(0xffffff)}]))
u.night={value:0};u.coast={value:0}
const noise=`
 float hash(vec2 p) {vec3 a=fract(p.xyx*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
 float noise(vec2 p){vec2 i=floor(p),w=fract(p);w=w*w*(3.-2.*w);return mix(mix(hash(i),hash(i+vec2(1.,0.)),w.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),w.x),w.y);}
 float fb(vec2 p){return .55*noise(p)+.26*noise(p*2.12)+.13*noise(p*4.25)+.06*noise(p*8.5);}
`
const vert=`varying vec3 v;void main(){vec4 p=modelMatrix*vec4(position,1.);v=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`
const sky=new T.Mesh(new T.SphereGeometry(1800,48,24),new T.ShaderMaterial({uniforms:u,side:T.BackSide,depthWrite:false,vertexShader:vert,fragmentShader:`
 varying vec3 v;uniform vec3 zenith,horizon,cloud;uniform float night,coast;${noise}
 void main(){
 vec3 n=normalize(v-cameraPosition);float h=max(0.,n.y);
 vec3 col=mix(horizon,zenith,smoothstep(-.045,.21,h));
 vec2 uv=n.xz/(h+.17)*1.7+vec2(2.4,1.);
 float f=fb(uv*1.38);
 col=mix(col,cloud,smoothstep(.52,.74,f)*smoothstep(-.02,.1,h)*.92);
 // Distant wooded hills. Keep water only where a plan actually specifies it.
 float slope=fb(n.xz*4.7+vec2(5.4,3.1))*.15-.052;
 float trees=noise(n.xz*193.)*.018;
 float nearSlope=.08*fb(n.xz*8.3)-.082+trees;
 vec3 pine=mix(vec3(.114,.226,.19),vec3(.010,.017,.043),night);
 col=mix(col,mix(horizon,pine,.21),1.-smoothstep(slope-.008,slope,n.y));
 col=mix(col,mix(horizon,pine,.56),1.-smoothstep(nearSlope-.004,nearSlope,n.y));
 col=mix(col,mix(pine,horizon,.13),1.-smoothstep(-.28,-.012,n.y));
 col=mix(col,mix(horizon,pine,.58),1.-smoothstep(-.82,-.23,n.y));
 if(coast>.5){
   float t=atan(n.x,-n.z);
   vec3 pine2=mix(vec3(.047,.185,.195),vec3(.007,.020,.043),night);
   for(int i=0;i<4;++i){
    float j=float(i);
    float ridge=.102-j*.052+.158*(fb(vec2(t*6.+11.*j,j*27.))-.52)+.043*noise(vec2(t*29.,j*3.));
    ridge+=.007*noise(vec2(t*311.,j+1.));
    float strength=(1.-smoothstep(ridge-.002,ridge,n.y));
    vec3 mountain=mix(horizon,pine2,.22+.155*j-.10*clamp((ridge-n.y)*9.,0.,1.));
    col=mix(col,mountain,strength);
   }
   vec3 bay=mix(vec3(.054,.256,.317),vec3(.009,.025,.057),night);
   if(coast<1.5)col=mix(col,bay,smoothstep(.078,.19,-n.y));
   else col=mix(col,mix(vec3(.115,.173,.065),vec3(.008,.015,.027),night)*(.83+.4*fb(n.xz*250.)),smoothstep(.038,.24,-n.y));
 }
 if(coast>2.5){
   // Fade the forest into a haze at the edge of an inland study.
   float forest=fb(n.xz*53.+vec2(2.,-.5));
   vec3 meadow=mix(vec3(.074,.124,.074),vec3(.18,.205,.110),forest);
   vec3 ground=mix(meadow*(1.-night*.84),horizon,.27+.53*smoothstep(-.54,-.01,n.y));
   col=mix(col,ground,smoothstep(.012,.087,-n.y));
 }
 col+=night*step(.9985,hash(floor(n.xy*380.)))*smoothstep(.02,.12,h);
 gl_FragColor=vec4(col,1.);
 #include <colorspace_fragment>
 }`}))
sky.renderOrder=-10;scene.add(sky)
// Extend the water outside the harbour only for the Cloudfall presentation.
const tide=new T.Mesh(new T.PlaneGeometry(2400,2400),new T.ShaderMaterial({transparent:true,depthWrite:false,
 uniforms:u,vertexShader:'varying vec3 v;void main(){v=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(v,1.);}',
 fragmentShader:`varying vec3 v;uniform vec3 horizon;uniform float night;${noise}
 void main(){
  float rip=fb(v.xz*vec2(.089,.44));
  float shimmer=pow(smoothstep(.49,.84,fb(v.xz*vec2(.11,.64))),4.);
  vec3 c=mix(vec3(.009,.19,.238),vec3(.002,.021,.043),night)*(.58+.84*rip)+shimmer*mix(vec3(.36,.46,.48),vec3(.04,.053,.061),night);
  float d=length(v.xz);
  c=mix(c,horizon,.39*smoothstep(320.,960.,d));
  gl_FragColor=vec4(c,1.-smoothstep(515.,1065.,d));
  #include <colorspace_fragment>
 }`
}))
tide.rotation.x=-Math.PI/2;tide.position.y=.98;tide.visible=false;scene.add(tide)
scene.fog=new T.Fog(0xe6efff,110,250)
const sunset={value:0},solar={dir:-32,level:38,power:1,shadow:true}
let indoors=false
let localSun=null,extent=46,mat,mesh,glows,faceIndex=[],ordered=[],dirty=true,center=vec(0,15,0),dist=105,top=Infinity,lastTime=0
export function invalidate(){dirty=true}
ctl.addEventListener('change',invalidate)
function resize(){
 const w=canvas.clientWidth,h=canvas.clientHeight
 renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();invalidate()
}
new ResizeObserver(resize).observe(canvas)
function frame(){
 requestAnimationFrame(frame);ctl.update()
 if(dirty){
  sky.position.copy(camera.position)
  renderer.render(scene,camera);dirty=false
 }
}
export function light(type=mode,opts={}){
 mode=type;Object.assign(solar,opts)
 const [a,b,c,d,e,f,g,h,i]=settings[type]
 u.zenith.value.set(a);u.horizon.value.set(b);u.cloud.value.set(i)
 u.night.value=type==='night'?1:0;sunset.value=type==='night'?1:type==='gold'?.5:0
 keyLight.color.set(c);skyLight.color.set(e);skyLight.groundColor.set(f)
 keyLight.intensity=d*solar.power;skyLight.intensity=g*solar.power
 const az=solar.dir*Math.PI/180,alt=(type==='gold'?Math.max(7,solar.level-29):solar.level)*Math.PI/180
 const source=localSun||center,radius=localSun?58:extent,sc=keyLight.shadow.camera
 if(sc.right!==radius){
  Object.assign(sc,{left:-radius,right:radius,bottom:-radius,top:radius,far:Math.max(250,4*radius)})
  sc.updateProjectionMatrix()
 }
 keyLight.position.set(-Math.sin(az)*Math.cos(alt),Math.sin(alt),Math.cos(az)*Math.cos(alt)).multiplyScalar(Math.max(115,radius*2)).add(source)
 keyLight.target.position.copy(source);keyLight.castShadow=solar.shadow
 if(mat)mat.needsUpdate=true
 if(indoors){skyLight.intensity=(type==='night'?.58:type==='gold'?1.15:1.48)*solar.power;skyLight.color.set(type==='night'?0x9da9df:0xfff0df);skyLight.groundColor.set(0xd8aa8a)}
 if(glows)glows.material.opacity=indoors?(type==='night'?.25:.13):type==='night'?.83:type==='gold'?.49:.15
 renderer.shadowMap.needsUpdate=true;scene.fog.color.set(b);invalidate()
}
export async function init(){
 const {data,atlas}=await loadResources()
 blocks=catalog(data,atlas)
 const tex=new T.Texture(atlas);tex.colorSpace=T.SRGBColorSpace;tex.magFilter=T.NearestFilter;tex.minFilter=T.NearestMipmapLinearFilter;tex.anisotropy=4;tex.needsUpdate=true
 mat=new T.MeshLambertMaterial({map:tex,alphaTest:.22,vertexColors:true,side:T.DoubleSide})
 mat.onBeforeCompile=shader=>{
  shader.uniforms.sunset=sunset;shader.uniforms.coast=u.coast
  shader.vertexShader='attribute vec2 glow; varying vec2 lamp; varying vec3 atWorld;varying float isTop;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n lamp=glow;atWorld=position;isTop=normal.y;')
  shader.fragmentShader='uniform float sunset,coast; varying vec2 lamp;varying vec3 atWorld;varying float isTop;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
    outgoingLight += step(.8,lamp.x)*diffuseColor.rgb*vec3(1.35,.98,.64)*(1.+sunset*1.65)*(coast>1.5?.65:1.);
    outgoingLight += lamp.y*diffuseColor.rgb*vec3(1.,.43,.12)*(.2+sunset*1.7);
    if(coast>.5){
      if(lamp.x>.46&&lamp.x<.55){
        vec3 q=atWorld;
        float whitewater=clamp(q.y/5.,0.,1.);
        float foam=sin(q.x*3.8+q.z*.79+sin(q.y*.11))*sin(q.x*1.6+q.z*.17+q.y*.07);
        vec3 tint=mix(vec3(.014,.178,.225),vec3(.038,.43,.56),whitewater);
        if(isTop<.1)tint=mix(vec3(.033,.315,.421),vec3(.57,.8,.89),smoothstep(-.84,1.06,foam));
        else if(whitewater>.1)tint+=vec3(.16,.21,.23)*smoothstep(.42,.89,foam);
        if(coast>1.5)tint=vec3(.025,.176,.194)*(.91+.09*foam)+vec3(.16,.22,.24)*smoothstep(.8,.97,foam);
        outgoingLight=tint*(1.-sunset*.84)*(.76+.32*diffuseColor.b);
      }else{
        float luma=dot(outgoingLight,vec3(.26,.60,.14));
        outgoingLight=mix(vec3(luma),outgoingLight,1.105);
        outgoingLight*=vec3(1.035,1.015,1.)*(.96+.06*smoothstep(0.,121.,atWorld.y));
      }
    }
    #include <opaque_fragment>`)
 }
 resize();light();frame()
}
const entry=k=>world.get(k)?.m
export function place(x,y,z,id){
 let k=key(x,y,z)
 if(!id||base(id)==='minecraft:air')world.delete(k)
 else world.set(k,{x,y,z,id,m:blocks.get(id)})
}
function dispose(o){if(o){scene.remove(o);o.geometry.dispose()}}
const glowCanvas=document.createElement('canvas');glowCanvas.width=glowCanvas.height=64
const ctx=glowCanvas.getContext('2d'),rad=ctx.createRadialGradient(32,32,0,32,32,32)
rad.addColorStop(0,'#ffcb77dd');rad.addColorStop(.25,'#ff9c412a');rad.addColorStop(1,'#ff9c4100');ctx.fillStyle=rad;ctx.fillRect(0,0,64,64)
const glowMap=new T.CanvasTexture(glowCanvas)
export function rebuild(limit=top){
 top=limit;dispose(mesh);dispose(glows);if(glows)glows.material.dispose()
 const vox=new Map(),lamps=[],warm=new Map()
 ordered=[];faceIndex=[];proxies=0
 for(let [k,b] of world)if(b.y<=top){vox.set(k,b.m);ordered.push(b);if(b.m.special)proxies++
  if(b.m.lit){
   lamps.push(b.x+.5,b.y+.5,b.z+.5)
   for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++)for(let t=-3;t<=3;t++){
    let a=key(b.x+i,b.y+j,b.z+t),l=1-Math.sqrt(i*i+j*j+t*t)/4
    if(l>0)warm.set(a,Math.max(warm.get(a)||0,l))
   }
  }
 }
 const visible=[],large=ordered.length>65000
 const baseY=new Map()
 if(large) for(const {x,y,z} of ordered){
  const k=x*4096+z
  if(y<(baseY.get(k)??Infinity))baseY.set(k,y)
 }
 for(let i=0;i<ordered.length;i++){
  const {x,y,z,m}=ordered[i]
  for(let f of m.faces){
   if(large&&f.cull?.[1]===-1&&y===baseY.get(x*4096+z))continue
   if(f.cull){
    const near=vox.get(key(x+f.cull[0],y+f.cull[1],z+f.cull[2]))
    if(near&&(near.full||near===m&&/leaves|glass|water|ice/.test(m.id)))continue
   }
   visible.push(f);faceIndex.push(i)
  }
 }
 const size=visible.length,geo=new T.BufferGeometry(),idx=new Uint32Array(size*6)
 const attr=(name,n,Type=Float32Array)=>{let arr=new Type(size*4*n);geo.setAttribute(name,new T.BufferAttribute(arr,n,Type!==Float32Array));return arr}
 const pos=attr('position',3),norm=attr('normal',3,Int8Array),uv=attr('uv',2),col=attr('color',3,Uint8Array),glow=attr('glow',2,Uint8Array)
 for(let i=0;i<size;i++){
  const {x,y,z,m}=ordered[faceIndex[i]],f=visible[i],n=f.normal,t=f.tint,k=key(x,y,z)
  const step=key(Math.round(n[0]),Math.round(n[1]),Math.round(n[2])),outer=k+step
  for(let j=0;j<4;j++){
   let vi=4*i+j,a=vi*3,d=vi*2,q=f.coords[j]
   pos[a]=x+q[0];pos[a+1]=y+q[1];pos[a+2]=z+q[2]
   norm[a]=Math.round(127*n[0]);norm[a+1]=Math.round(127*n[1]);norm[a+2]=Math.round(127*n[2]);uv.set(f.uv[j],d)
   let ao=1
   if(f.cull&&m.full){
    const u=n[0]?4096:16777216,v=n[2]?4096:1
    const du=q[n[0]?1:0]<.5?-u:u,dv=q[n[2]?1:2]<.5?-v:v
    ao-=.16*((vox.get(outer+du)?.full?1:0)+(vox.get(outer+dv)?.full?1:0)+(vox.get(outer+du+dv)?.full?1:0))
   }
   if(n[1]<-.2)ao*=.78
   col[a]=Math.min(255,t[0]*ao*255);col[a+1]=Math.min(255,t[1]*ao*255);col[a+2]=Math.min(255,t[2]*ao*255)
   glow[d]=m.lit?255:m.id==='minecraft:water'?128:0;let lightSum=0
   if(warm.has(k)){
    const x0=x+Math.round(q[0]),y0=y+Math.round(q[1]),z0=z+Math.round(q[2])
    for(let b=0;b<8;b++)lightSum+=warm.get(key(x0-(b&1),y0-(b>>1&1),z0-(b>>2)))||0
   }
   glow[d+1]=lightSum*255/8
  }
  let a=i*4;idx.set([a,a+1,a+2,a,a+2,a+3],i*6)
 }
 geo.setIndex(new T.BufferAttribute(idx,1));geo.computeBoundingSphere()
 mesh=new T.Mesh(geo,mat);mesh.castShadow=true;mesh.receiveShadow=true;scene.add(mesh)
 let lg=new T.BufferGeometry();lg.setAttribute('position',new T.Float32BufferAttribute(lamps,3))
 glows=new T.Points(lg,new T.PointsMaterial({map:glowMap,size:6,color:0xffb86d,transparent:true,depthWrite:false,blending:T.AdditiveBlending}))
 scene.add(glows);count=ordered.length;light()
}
function frameStudy(direction){
 const n=direction.clone().normalize(),up=vec(0,1,0).projectOnPlane(n).normalize(),right=up.clone().cross(n)
 const ui=document.querySelector('header').getBoundingClientRect().height>0
 const fy=1/Math.tan(camera.fov*Math.PI/360), hi=fy/.91,lo=fy/(ui?.67:.91),fx=fy/(.89*camera.aspect)
 let a=-Infinity,b=-Infinity,c=-Infinity
 for(const {x,y,z} of world.values()){
  const depth=(x+.5)*n.x+(y+.5)*n.y+(z+.5)*n.z
  const v=(x+.5)*up.x+(y+.5)*up.y+(z+.5)*up.z
  const h=(x+.5)*right.x+(y+.5)*right.y+(z+.5)*right.z
  a=Math.max(a,depth+hi*v);b=Math.max(b,depth-lo*v);c=Math.max(c,depth+fx*Math.abs(h))
 }
 const dy=(a-b)/(hi+lo),distance=Math.max(a-hi*dy,c)+3
 ctl.target.copy(up).multiplyScalar(dy)
 camera.position.copy(ctl.target).addScaledVector(n,distance)
 scene.fog.near=distance+extent;scene.fog.far=distance+2.4*extent+90
}
const streets={
 A1:[-3,10,-6, 5,5,18],A2:[0,8,-5, 3,5,18],A3:[-9,6,-6, -1,5,19],
 B1:[0,10,-6, -3,5,14],B2:[0,8,-4, -1,5,21],B3:[12,6,-5, 0,4,13],
 C1:[0,10,-2, 1,4,18],C2:[0,6,-4, 0,4,14],C3:[-1,7,-8, 9,5,15]
}
export function interior(h,level=0,angle=0){
 const {a,b,x,y,z,r,flip,high,type,levels}=h
 const point=(u,v,w)=>{
  u*=flip
  return vec(x+.5+[u,-w,-u,w][r],y+level*5+v,z+.5+[w,u,-w,-u][r])
 }
 const tall=high&&!level, loft=high&&level===1, sleep=levels[level]==='卧房'
 let eye=point(.48,2.65,b-.28),target=point(-.32,tall?3.64:2.36,-1.7)
 if(tall){eye=point(.25,2.78,4.85);target=point(0,3.72,-2.55)}
 if(sleep){eye=point(.65,2.65,b-1.35);target=point(-a+1.5,2.12,-b+1)}
 if(loft){eye=point(.35,2.62,5.3);target=point(0,0,-1)}
 if(angle===1){
  eye=point(a-1.52,2.65,b-1.13)
  target=point(-a+1.1,tall?3.12:2.13,-b+1.4)
  if(tall){eye=point(1.04,2.75,4.62);target=point(-.95,3.68,-2.75)}
  if(loft){eye=point(-2.25,2.72,2.64);target=point(.8,-1.42,-2.56)}
 }else if(angle===2){
  eye=point(.55,2.63,-b+(level?2.02:tall?4.25:2.68));target=point(.24,tall?3.3:2.3,b-1)
  if(loft){eye=point(2.32,2.68,-2.35);target=point(-.8,-1.12,2.2)}
 }
 const pose=h.views?.[level]?.[angle]
 if(pose){eye=point(...pose.slice(0,3));target=point(...pose.slice(3,6))}
 indoors=true
 camera.fov=(pose?.[6]??(tall?83:72))+(camera.aspect<1?15:0);camera.updateProjectionMatrix()
 scene.fog.near=41;scene.fog.far=100;localSun=target.clone()
 ctl.target.copy(target);camera.position.copy(eye);ctl.update();light();invalidate()
}
export function streetView(code,idx=0,above=false){
 indoors=false
 const plan=[...vale,...marches,hill,cascade,redwing,logge].find(a=>a.code===code)
 const v=plan?.views[idx]?.[above?2:1]||streets[code];if(!v)return
 const headroom=plan?.region && !above && ((idx===0 && /^(F3|G3|H3)$/.test(code)) || (code==='F3' && plan.views[idx]?.[0]?.includes('学院')))
 camera.fov=plan?(above?59:plan.views[idx]?.[0]==='北关驮站'?80:headroom&&idx!==0?72:64):60
 if(plan?.fov)camera.fov=plan.fov[idx]||64
 if(plan?.region && camera.aspect<1.1)camera.fov=Math.min(95,camera.fov+16)
 camera.updateProjectionMatrix()
 scene.fog.near=above?95:64;scene.fog.far=above?260:190
 if(code===hill.code){scene.fog.near=idx===0?520:107;scene.fog.far=idx===0?810:295}
 const broad=code===logge.code?[1,2,3].includes(idx):(code===cascade.code||code===redwing.code)&&[0,8,9].includes(idx)
 if(code===logge.code){scene.fog.near=broad?240:74;scene.fog.far=broad?955:340}
 if(code===cascade.code||code===redwing.code){
  scene.fog.near=broad?454:120;scene.fog.far=broad?1340:567
 }
 const nearStreet=plan&&code.endsWith('3')&&(idx<2||idx>=plan.views.length-12)
 ctl.target.set(...v.slice(0,3))
 localSun=!broad&&!(code===hill.code&&idx===0)&&!above&&(nearStreet||(plan?.region&&idx<2))?ctl.target.clone():null
 light();camera.position.set(...v.slice(3));ctl.update();invalidate()
}
let village=false
export function home(which='perspective',fit=false,study=village){
 indoors=false
 camera.fov=36;camera.updateProjectionMatrix();village=study;u.coast.value=study===logge.code?3:study===cascade.code?1:study===redwing.code?2:0;tide.visible=u.coast.value===1
 if(localSun){localSun=null;light()}
 if(fit){
  let b=new T.Box3()
  for(let {x,y,z} of world.values())b.expandByPoint(vec(x,y,z))
  if(!world.size)b.set(vec(-2,0,-2),vec(2,3,2))
  center=b.getCenter(vec(0,0,0));let size=b.getSize(vec())
  center.y-=size.y*.07
  dist=Math.max(12,Math.max(size.y*1.03+size.z*.26,size.x*1.28/camera.aspect)*1.68)
  if(size.y>45&&size.x<70){dist=Math.max(136,121/camera.aspect)*(canvas.clientHeight<680?1.08:1);center.set(0,19,1)}
  if(size.x>85&&size.y>40){dist=Math.max(130,124/camera.aspect);center.set(0,22,2)}
  if(village){dist=Math.max(116,147/camera.aspect)*(size.x<72?.92:1);center.set(0,4,0)}
  extent=Math.max(46,Math.ceil(.68*Math.max(size.x,size.z)))
  const e=extent,sc=keyLight.shadow.camera
  Object.assign(sc,{left:-e,right:e,bottom:-e,top:e,far:Math.max(250,4*e)})
  sc.updateProjectionMatrix()
  scene.fog.near=village?144:110
  localSun=null
  light()
 }
 ctl.target.copy(center)
 let p={perspective:[-.42,.175,1],front:[0,.06,1],side:[1,.1,0],top:[0,1,.001],detail:[-.4,.03,1]}[which]
 if(village&&which==='perspective')p=extent>115?[-.28,1.26,1]:[-.43,.81,1]
 if(village==='L3'&&which==='perspective')p=[-.37,.59,1]
 if(village==='K3'&&which==='perspective')p=[.18,.51,1]
 if(village==='J3'&&which==='perspective')p=[.38,.45,1]
 if(village&&which==='detail')ctl.target.set(0,7,0)
 if(which==='detail'&&center.y>10){ctl.target.set(-2,14,7)}
 camera.position.copy(ctl.target).addScaledVector(vec(...p).normalize(),which==='detail'?(village?48:Math.min(35,dist*.66)):village&&which==='top'?dist*1.15:dist)
 if(village&&which!=='detail'){if(extent>115&&camera.aspect<.85){camera.fov=65;camera.updateProjectionMatrix()}frameStudy(vec(...p))}
 ctl.update();invalidate()
}
const line=new T.LineSegments(new T.EdgesGeometry(new T.BoxGeometry(1.02,1.02,1.02)),new T.LineBasicMaterial({color:0xfff1b3,transparent:true,opacity:.98,depthTest:false}))
line.visible=false;line.renderOrder=10;scene.add(line)
const ray=new T.Raycaster()
export function hit(e){
 let b=canvas.getBoundingClientRect();ray.setFromCamera({x:(e.clientX-b.x)/b.width*2-1,y:1-2*(e.clientY-b.y)/b.height},camera)
 const res=mesh&&ray.intersectObject(mesh,false)[0]
 if(!res)return null
 let v=ordered[faceIndex[Math.floor(res.faceIndex/2)]],n=res.face.normal.clone()
 if(n.dot(ray.ray.direction)>0)n.negate()
 let max=Math.max(...n.toArray().map(Math.abs)),axis=n.toArray().findIndex(a=>Math.abs(a)===max)
 let d=[0,0,0];d[axis]=Math.sign(n.getComponent(axis))
 return {...v,d}
}
export function highlight(b){
 line.visible=!!b;if(b)line.position.set(b.x+.5,b.y+.5,b.z+.5);invalidate()
}
export function snapshot(){
 highlight(null);renderer.render(scene,camera);return canvas.toDataURL()
}
export function layer(){return top}
export function orbit(on){ctl.enableRotate=on;ctl.mouseButtons.LEFT=on?T.MOUSE.ROTATE:null}
export function azimuth(){return ctl.getAzimuthalAngle()}
export function grid(show){
 if(!scene.userData.grid){
  let grid=new T.GridHelper(100,100,0x0d5552,0x39777d);grid.position.y=1.016;grid.material.transparent=true;grid.material.opacity=.28
  scene.userData.grid=grid;scene.add(grid)
 }
 scene.userData.grid.visible=show;invalidate()
}


export function portrait(item,pose='front'){
 if(item.poses){
  const [x,y,z,dx,dy,dz,fov=42]=item.poses[pose]||item.poses.front
  const scale=Math.max(1,1.04/camera.aspect)
  ctl.target.set(x,y,z)
  const dir=vec(dx,dy,dz)
  camera.position.copy(ctl.target).addScaledVector(dir,scale)
  camera.fov=fov;camera.updateProjectionMatrix()
  scene.fog.near=dir.length()*scale+42;scene.fog.far=scene.fog.near+150
  ctl.update();invalidate();return
 }
 if(item.file){
  const close=pose==='eaves',rear=pose==='rear'
  const scale=Math.max(1,.94/camera.aspect)*(close?1:rear?1.16:1.1)
  ctl.target.set(...(close?[0,16,8]:[0,24,2]))
  const dir=close?vec(-19,-9,26):rear?vec(42,21,-75):vec(-34,11,77)
  camera.position.copy(ctl.target).addScaledVector(dir,scale)
  camera.fov=close?54:46;camera.updateProjectionMatrix()
  scene.fog.near=dir.length()*scale+34;scene.fog.far=scene.fog.near+150
  ctl.update();invalidate();return
 }
 if(pose!=='front'){
  const s=item.side,rot=item.rot*Math.PI/2,h=item.levels*5+1
  const at=(x,y,z)=>vec(.5+x*Math.cos(rot)-z*Math.sin(rot),y,.5+x*Math.sin(rot)+z*Math.cos(rot))
  const corner=pose==='eaves',side=corner&&[1,2,3,4,5,11,14].includes(item.type)?-s:s
  ctl.target.copy(corner?at(3.6*side,h,4.7):at(0,item.top*.48,0))
  camera.position.copy(corner?at(12.5*side,Math.max(2,h-5.2),15.4):at(-side*item.top*.92,item.top*.82,-item.top*1.27-5))
  camera.fov=corner?51:47;camera.updateProjectionMatrix();ctl.update();invalidate();return
 }

 const d=Math.max(33,item.top*1.29+7,25/camera.aspect)
 const dy=Math.max(1,d*.095)
 ctl.target.set(.5,item.top*.48,.5)
 camera.fov=50;camera.updateProjectionMatrix()
 camera.position.copy(ctl.target).add(vec(-Math.sin(item.rot*Math.PI/2-.48*item.side)*d,dy,Math.cos(item.rot*Math.PI/2-.48*item.side)*d))
 scene.fog.near=d+30;scene.fog.far=d+160
 ctl.update();invalidate()
}




// The route is surveyed on the surface blocks. Smooth look-ahead separately from eye height.
export function onRoad(line,index,spring){
 if(indoors){indoors=false;localSun=null}
 const at=i=>line[Math.min(line.length-1,Math.max(0,i))]
 const [x,y,z]=at(index), eye=(y*2+at(index-1)[1]+at(index+1)[1])/4+3.15
 const [a,b,c]=at(index+9)
 const t=Math.min(1,(line.length-index-1)/11)
 camera.fov=camera.aspect<1?83:69;camera.updateProjectionMatrix()
 camera.position.set(x+.5,eye,z+.5)
 ctl.target.set(a*t+spring[0]*(1-t)+.5,(b+3.5)*t+(spring[1]+4)*(1-t),c*t+spring[2]*(1-t)+.5)
 if(!localSun||localSun.distanceToSquared(ctl.target)>576){localSun=ctl.target.clone();light()}
 scene.fog.near=58;scene.fog.far=165;ctl.update();invalidate()
}
// A free camera for local concept models, independent of the published town catalogue.
export function composeStudy(v,mode='day',opts={}){
 indoors=false;localSun=null
 const [x,y,z,ex,ey,ez,fov=44,near=100,far=640]=v
 camera.fov=fov*(camera.aspect<.96?1.19:1)
 camera.updateProjectionMatrix()
 ctl.target.set(x,y,z);camera.position.set(ex,ey,ez);ctl.update()
 u.coast.value=3;tide.visible=false
 scene.fog.near=near;scene.fog.far=far
 light(mode,opts);invalidate()
}
