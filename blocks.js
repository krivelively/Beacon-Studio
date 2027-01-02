import * as T from 'three'
export const ns=id=>id.includes(':')?id:'minecraft:'+id
export const base=id=>ns(id.split('[')[0])
export function props(s){return Object.fromEntries([...s.matchAll(/([a-zA-Z_0-9]+)=([a-zA-Z_0-9-]+)/g)].map(m=>[m[1],m[2]]))}
const dirs={east:[1,0,0],west:[-1,0,0],up:[0,1,0],down:[0,-1,0],south:[0,0,1],north:[0,0,-1]}
const corners={south:[4,5,7,6],north:[1,0,2,3],west:[0,4,6,2],east:[5,1,3,7],up:[6,7,3,2],down:[0,1,5,4]}
const vec=a=>new T.Vector3(...a)
const v3=(x,y,z)=>new T.Vector3(x,y,z)
const isGlow=id=>/:(lantern|torch|wall_torch|shroomlight|glowstone|sea_lantern|ochre_froglight|jack_o_lantern|lava|end_rod|soul_lantern)$/.test(id)||/(lantern|sconce|candle_holder|palace_lantern|streetlight|medieval_lamp|oriental_lantern)$/.test(id)
const center=v3(.5,.5,.5)
const test=(q,s)=>!q||Object.entries(q).every(([k,v])=>k==='OR'?v.some(x=>test(x,s)):k==='AND'?v.every(x=>test(x,s)):String(v).split('|').some(x=>x[0]==='!'?s[k]!==x.slice(1):s[k]===x))
function uvAuto(d,a,b){
 let [x,y,z]=a,[X,Y,Z]=b
 return {south:[x,16-Y,X,16-y],north:[16-X,16-Y,16-x,16-y],east:[16-Z,16-Y,16-z,16-y],west:[z,16-Y,Z,16-y],up:[x,z,X,Z],down:[x,16-Z,X,16-z]}[d]
}
export function catalog(data,atlas){
 const {states,tiles,models,registry,icons}=data
 const rows=new Map(registry.map(row=>[row[0],row]))
 const cache=new Map(),modelCache=new Map()
 function merge(id){
  if(modelCache.has(id))return modelCache.get(id)
  let m=models[id]||{},p=m.parent?merge(ns(m.parent)):{}
  let o={...p,...m,textures:{...p.textures,...m.textures}}
  modelCache.set(id,o);return o
 }
 // Plain pots are block entities. Our plans only carry the state, so show the unpatterned clay vessel.
 const clay=(from,to,t='terracotta')=>({from,to,faces:Object.fromEntries(Object.keys(dirs).map(k=>[k,{texture:'block/'+t}]))})
 const pot=[clay([1,0,1],[15,12,15]),clay([2,12,2],[14,13,14],'red_terracotta'),
  clay([5,13,5],[11,15,11]),clay([4,15,4],[12,16,6],'red_terracotta'),
  clay([4,15,10],[12,16,12],'red_terracotta'),clay([4,15,6],[6,16,10],'red_terracotta'),
  clay([10,15,6],[12,16,10],'red_terracotta'),clay([6,15,6],[10,15.05,10],'brown_terracotta')]
 function get(s){
  if(cache.has(s))return cache.get(s)
  let id=base(s),state={...props(rows.get(id)?.[2]||''),...props(s)}, def=states[id]
  let list=[],faces=[],full=false,icon=null,lit=isGlow(id)||state.lit==='true'&&/(smoker|blast_furnace|candle|campfire)$/.test(id),special=false
  if(def?.variants)for(const [k,v] of Object.entries(def.variants))if(test(props(k),state)){list.push(v);break}
  if(def?.multipart) for(const part of def.multipart)if(test(part.when,state))list.push(part.apply)
  if(/_bed$/.test(id)){
   // Vanilla beds are entity-rendered. Fit a paired frame, blanket and pillow from the user's local block atlas.
   const dye=id.slice(10,-4),head=state.part==='head'
   const elements=[clay([0,3,0],[16,5,16],'oak_planks'),clay([0,5,0],[16,9,16],dye+'_wool')]
   for(const x of [0,13])elements.push(clay([x,0,head?0:13],[x+3,3,head?3:16],'spruce_planks'))
   if(head)elements.push(clay([1,9,1],[15,10,7],'white_wool'))
   list=[{model:'block/bed',bed:elements,y:['north','east','south','west'].indexOf(state.facing)*90}]
  }
  if(id==='minecraft:decorated_pot'&&!list.length)list.push({model:'block/decorated_pot'})
  for(let variant of list){
   if(Array.isArray(variant))variant=variant[0]
   if(!variant?.model)continue
   let model=merge(ns(variant.model))
   if(variant.bed)model={textures:{},elements:variant.bed}
   if(id==='minecraft:decorated_pot'&&!model.elements?.length)model={...model,elements:pot}
   function tex(t){
    for(let i=0;i<12&&t?.startsWith('#');i++)t=model.textures[t.slice(1)]
    if(!t)return null
    const keyed=t.includes(':')?t:(id.includes(':')?id.split(':')[0]+':'+t.replace(/^block\//,'block/'):ns(t))
    if(tiles[keyed])return keyed
    if(tiles[ns(t)])return ns(t)
    return null
   }
   icon=icon||tex('#side')||tex('#all')||tex('#particle')
   const rot=new T.Euler(-(variant.x||0)*Math.PI/180,-(variant.y||0)*Math.PI/180,0,'YXZ')
   for(const el of model.elements||[]){
    if(el.from.join()==='0,0,0'&&el.to.join()==='16,16,16'&&!el.rotation&&Object.keys(el.faces).length===6)full=true
    const points=Array.from({length:8},(_,i)=>{
     let p=vec(el.from.map((a,j)=>(i&(1<<j)?el.to[j]:a)/16))
     if(el.rotation){
      let r=el.rotation,origin=vec(r.origin).divideScalar(16),axis=vec(dirs[{x:'east',y:'up',z:'south'}[r.axis]]),angle=r.angle*Math.PI/180
      p.sub(origin).applyAxisAngle(axis,angle)
      if(r.rescale)for(let key of ['x','y','z'])if(key!==r.axis)p[key]/=Math.cos(angle)
      p.add(origin)
     }
     return p.sub(center).applyEuler(rot).add(center).toArray()
    })
    for(const [d,f] of Object.entries(el.faces)){
     let tile=tex(f.texture)
     if(!tile)continue
     if(!icon||d==='south'&&faces.length<6)icon=tile
     let [tx,ty]=tiles[tile], [u,v,U,V]=f.uv||uvAuto(d,el.from,el.to)
     let uv=[[u,V],[U,V],[U,v],[u,v]]
     let turn=(f.rotation||0)/90
     if(variant.uvlock&&d==='up')turn-=(variant.y||0)/90
     const coords=corners[d].map(i=>points[i])
     const normal=vec(coords[1]).sub(vec(coords[0])).cross(vec(coords[2]).sub(vec(coords[0]))).normalize().toArray()
     let tint=0xffffff
     if(f.tintindex!=null)tint=/(cherry|azalea)_leaves/.test(id)?0xffffff:id.includes('spruce')?0x80ad79:id.includes('birch')?0x96bb63:id.includes('leaves')||id.includes('vine')?0x75aa49:id.includes('redstone')?0xb81d12:0x93c85e
     if(id==='minecraft:grass_block'&&d==='up')icon=tile
     faces.push({coords,normal,uv:uv.map((_,i)=>{
      let [x,y]=uv[(i+turn+8)%4]
      return [(tx+x)/atlas.width,1-(ty+y)/atlas.height]
     }),tint:new T.Color(tint).toArray(),cull:f.cullface?vec(dirs[f.cullface]).applyEuler(rot).round().toArray():null})
    }
   }
  }
  if(id==='minecraft:water'||id==='minecraft:lava'){
   let t=id==='minecraft:water'?'minecraft:block/water_still':'minecraft:block/lava_still'
   let [x,y]=tiles[t]
   icon=t
   for(let [d,q] of Object.entries(corners))faces.push({coords:q.map(i=>[i&1,(i&2)?.88:0,(i&4)?1:0]),normal:dirs[d],cull:dirs[d],tint:new T.Color(id.endsWith('water')?0x4488ec:0xffffff).toArray(),uv:[[0,16],[16,16],[16,0],[0,0]].map(([a,b])=>[(x+a)/atlas.width,1-(y+b)/atlas.height])})
  }
  if(!faces.length&&!/:(air|cave_air|void_air|light|barrier|structure_void)$/.test(id)){
   special=true;icon=icons[id]||icon
   const clay=(from,to,t)=>({from,to,faces:Object.fromEntries(Object.keys(dirs).map(k=>[k,{texture:t}]))})
   if(/timber_|daub|way_sign|blackboard|goblet|flower_box|jar|awning_|hanging_sign|wall_banner|cabinet|materially|shingle|fancy_/.test(id)){
    const texName=icon||Object.keys(tiles).find(k=>k.startsWith(id.split(':')[0]+':'))||'minecraft:block/oak_planks'
    const stand=[clay([2,0,2],[14,12,14],texName.replace(/^[^:]+:/,''))]
    list=[{model:'block/cube',fallback:stand}]
    const tile=tiles[texName]||tiles['minecraft:block/oak_planks']
    if(tile){
     icon=tiles[texName]?texName:'minecraft:block/oak_planks'
     const [tx,ty]=tile
     for(const [d,q] of Object.entries(corners))faces.push({coords:q.map(i=>[(i&1)?.85:.15,(i&2)?.75:0,(i&4)?.85:.15]),normal:dirs[d],cull:null,tint:[1,1,1],uv:[[0,16],[16,16],[16,0],[0,0]].map(([a,b])=>[(tx+a)/atlas.width,1-(ty+b)/atlas.height])})
    }
   }
   if(!faces.length&&icon){
    const [x,y]=tiles[icon]
    for(let sign of [-1,1])faces.push({coords:[[.1,0,.5-sign*.4],[.9,0,.5+sign*.4],[.9,1,.5+sign*.4],[.1,1,.5-sign*.4]],normal:[-.707*sign,0,.707],cull:null,tint:[1,1,1],uv:[[0,16],[16,16],[16,0],[0,0]].map(([a,b])=>[(x+a)/atlas.width,1-(y+b)/atlas.height])})
   }
  }
  const result={id,faces,icon,lit,special,full:full&&!/(glass|leaves|ice|slime|honey_block|grate|spawner)/.test(id)}
  cache.set(s,result);return result
 }
 const thumbs=new Map()
 function thumb(id){
  if(thumbs.has(id))return thumbs.get(id)
  let m=get(id),c=document.createElement('canvas');c.width=c.height=48
  let ctx=c.getContext('2d');ctx.imageSmoothingEnabled=false
  function draw(tile,matrix,shade,tint){
   let [x,y]=tiles[tile],tmp=document.createElement('canvas');tmp.width=tmp.height=16
   let b=tmp.getContext('2d');b.drawImage(atlas,x,y,16,16,0,0,16,16)
   let im=b.getImageData(0,0,16,16)
   for(let i=0;i<im.data.length;i+=4)for(let j=0;j<3;j++)im.data[i+j]*=shade*(tint?Math.sqrt(tint[j]):1)
   b.putImageData(im,0,0);ctx.setTransform(...matrix);ctx.drawImage(tmp,0,0)
  }
  if(icons[m.id]&&!m.full)draw(icons[m.id],[2.5,0,0,2.5,4,4],1)
  else if(m.icon){
   if(m.full||m.id.endsWith('leaves')){
    for(let [idx,transform,shade] of [[1,[1.32,.62,-1.32,.62,24,1],1.1],[2,[1.32,-.62,0,1.6,24,21],.76],[0,[1.32,.62,0,1.6,3,11],.96]]){
     let f=m.faces.find(f=>f.normal[idx]>.99),uv=f?.uv
     let tile=m.icon
     if(uv){
      const x=Math.round(Math.min(...uv.map(v=>v[0]))*atlas.width),y=Math.round((1-Math.max(...uv.map(v=>v[1])))*atlas.height)
      tile=Object.keys(tiles).find(k=>tiles[k][0]===x&&tiles[k][1]===y)||tile
     }
     draw(tile,transform,shade,f?.tint)
    }
   }else draw(m.icon,[2.5,0,0,2.5,4,4],1,m.faces[0]?.tint)
  }
  let url=c.toDataURL();thumbs.set(id,url);return url
 }
 return {get,rows,thumb,tiles}
}
