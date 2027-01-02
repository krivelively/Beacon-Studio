// Client-only Java Edition resources. Only block metadata and PNGs are read.
// Classes and jar paths never become executable code or network requests.
const $=s=>document.querySelector(s)
const decoder=new TextDecoder()
const sendStatus=text=>{$('#loadStatus').textContent=text}
const dbName='beacon-studio.resources.v1'
const assetsKey='1.21.1'
const modsKey='mods'
async function database(operation,value,key=assetsKey){
 const db=await new Promise((resolve,reject)=>{
  const req=indexedDB.open(dbName,1)
  req.onupgradeneeded=()=>req.result.createObjectStore('assets')
  req.onsuccess=()=>resolve(req.result)
  req.onerror=()=>reject(req.error)
 })
 try{
  return await new Promise((resolve,reject)=>{
   const tx=db.transaction('assets',operation==='get'?'readonly':'readwrite')
   const store=tx.objectStore('assets')
   const request=operation==='put'?store.put(value,key):store[operation](key)
   tx.oncomplete=()=>resolve(request.result)
   tx.onabort=()=>reject(tx.error)
  })
 }finally{db.close()}
}
export async function resetAssets(){
 await database('delete')
 await database('delete',undefined,modsKey).catch(()=>{})
 location.reload()
}
function checkFile(file,max){
 if(!file||file.dir||file._data.uncompressedSize>max)throw Error('文件缺少所需资源，或资源过大。请选择完整的 1.21.1 客户端。')
 return file
}
async function atlasFrom(pictures,tiles){
 const atlas=document.createElement('canvas')
 atlas.width=1280;atlas.height=20*Math.ceil(Math.max(pictures.length,1)/64)
 const ctx=atlas.getContext('2d')
 ctx.imageSmoothingEnabled=false
 for(let i=0;i<pictures.length;i+=20){
  if(i%100===0)sendStatus('读取本地方块材质　'+Math.round(100*i/Math.max(pictures.length,1))+'%')
  await Promise.all(pictures.slice(i,i+20).map(async ([id,entry],n)=>{
   const data=await entry.async('uint8array'),view=new DataView(data.buffer,data.byteOffset,data.byteLength)
   if(view.getUint32(0)!==0x89504e47 || view.getUint32(16)>1024||view.getUint32(20)>8192)throw Error('无法读取客户端内的 PNG 材质。')
   const image=await createImageBitmap(new Blob([data],{type:'image/png'}))
   const x=(i+n)%64*20+2,y=Math.floor((i+n)/64)*20+2,side=Math.min(image.width,image.height)
   ctx.drawImage(image,0,0,side,side,x,y,16,16);image.close()
   ctx.drawImage(atlas,x,y,1,16,x-2,y,2,16)
   ctx.drawImage(atlas,x+15,y,1,16,x+16,y,2,16)
   ctx.drawImage(atlas,x-2,y,20,1,x-2,y-2,20,2)
   ctx.drawImage(atlas,x-2,y+15,20,1,x-2,y+16,20,2)
   tiles[id]=[x,y]
  }))
 }
 return atlas
}
function firstProps(state){
 const props={}
 const take=key=>{
  if(!key)return
  for(const part of key.split(',')){
   const [k,v]=part.split('=')
   if(k&&v&&props[k]==null)props[k]=v
  }
 }
 if(state?.variants){
  for(const key of Object.keys(state.variants)){take(key);break}
  for(const key of Object.keys(state.variants))take(key)
 }
 if(state?.multipart){
  for(const part of state.multipart){
   const when=part.when||{}
   for(const [k,v] of Object.entries(when)){
    if(k==='OR'||k==='AND')continue
    if(props[k]==null)props[k]=String(v).split('|')[0].replace(/^!/,'')
   }
  }
 }
 return props
}
function propTable(state){
 const table={}
 const add=(k,v)=>{
  if(!k||v==null||k==='OR'||k==='AND')return
  table[k]=table[k]||[]
  for(const item of String(v).split('|')){
   const val=item.replace(/^!/,'')
   if(val&&!table[k].includes(val))table[k].push(val)
  }
 }
 if(state?.variants)for(const key of Object.keys(state.variants))for(const part of key.split(',')){const [k,v]=part.split('=');add(k,v)}
 if(state?.multipart)for(const part of state.multipart){
  const walk=q=>{
   if(!q)return
   if(Array.isArray(q)){q.forEach(walk);return}
   for(const [k,v] of Object.entries(q)){
    if(k==='OR'||k==='AND')walk(v)
    else add(k,v)
   }
  }
  walk(part.when)
 }
 return table
}
async function parseVanilla(file){
 if(!file || file.size>120*1024*1024)throw Error('请选择 120 MB 以内的 Java 版 1.21.1 客户端 JAR。')
 sendStatus('正在本机检查客户端版本…')
 const zip=await JSZip.loadAsync(file)
 if(Object.keys(zip.files).length>60000)throw Error('文件内容过多，请使用原版客户端。')
 const json=async entry=>JSON.parse(await checkFile(entry,1024*1024).async('string'))
 const version=await json(zip.file('version.json'))
 if(version.id!==assetsKey)throw Error('版本不匹配。需要 Java 版 1.21.1 的客户端 JAR。')
 const registry=await (await fetch('./registry.json')).json()
 const needed=new Set(registry.map(([id])=>id.slice(10)))
 const states={},models={},tiles={},icons={},pictures=[]
 let total=0
 for(const entry of Object.values(zip.files)){
  const parts=/^assets\/minecraft\/(blockstates|models\/block|textures\/block|textures\/item)\/([a-z0-9_/-]+)\.(json|png)$/.exec(entry.name)
  if(!parts)continue
  const [,kind,name,ext]=parts
  if(kind==='textures/item'&&!needed.has(name))continue
  total+=checkFile(entry,1024*1024)._data.uncompressedSize
  if(total>48*1024*1024)throw Error('资源过大，请选用未修改的客户端。')
  if(kind==='blockstates'&&ext==='json')states['minecraft:'+name]=await json(entry)
  else if(kind==='models/block'&&ext==='json')models['minecraft:block/'+name]=await json(entry)
  else if(ext==='png'&&kind.startsWith('textures/')){
   const id='minecraft:'+kind.slice(9)+'/'+name
   if(kind==='textures/item')icons['minecraft:'+name]=id
   pictures.push([id,entry])
  }
 }
 if(registry.some(([id])=>!states[id])||pictures.length<900||pictures.length>3500||!models['minecraft:block/stone'])throw Error('此文件的方块资源不完整。请选游戏客户端，不要选择加载器或服务端。')
 const atlas=await atlasFrom(pictures,tiles)
 if(!tiles['minecraft:block/water_still']||!tiles['minecraft:block/lava_still'])throw Error('缺少水或熔岩纹理。')
 const bitmap=await new Promise(resolve=>atlas.toBlob(resolve))
 return {data:{states,models,tiles,icons,registry,pictures:pictures.map(([id])=>id)},bitmap,pictures}
}
async function parseMod(file){
 if(!file || file.size>180*1024*1024)throw Error('请选择 180 MB 以内的模组 JAR。')
 const zip=await JSZip.loadAsync(file)
 if(Object.keys(zip.files).length>120000)throw Error('模组文件内容过多。')
 const json=async entry=>JSON.parse(await checkFile(entry,2*1024*1024).async('string'))
 const states={},models={},icons={},pictures=[],names={}
 let lang={}
 let total=0
 for(const entry of Object.values(zip.files)){
  const langMatch=/^assets\/([a-z0-9_.-]+)\/lang\/zh_cn\.json$/.exec(entry.name)
  if(langMatch&&langMatch[1]!=='minecraft'){
   try{Object.assign(lang,await json(entry))}catch{}
   continue
  }
  const parts=/^assets\/([a-z0-9_.-]+)\/(blockstates|models|textures)\/([a-z0-9_\/.-]+)\.(json|png)$/.exec(entry.name)
  if(!parts)continue
  const [,ns,kind,name,ext]=parts
  if(ns==='minecraft')continue
  total+=checkFile(entry,2*1024*1024)._data.uncompressedSize
  if(total>96*1024*1024)throw Error('模组资源过大。')
  if(kind==='blockstates'&&ext==='json')states[ns+':'+name]=await json(entry)
  else if(kind==='models'&&ext==='json')models[ns+':'+name]=await json(entry)
  else if(kind==='textures'&&ext==='png'){
   const id=ns+':'+name
   pictures.push([id,entry])
   if(name.startsWith('item/'))icons[ns+':'+name.slice(5)]=id
   if(name.startsWith('block/'))icons[ns+':'+name.slice(6)]=id
  }
 }
 const registry=[]
 for(const [id,state] of Object.entries(states)){
  const props=firstProps(state)
  const table=propTable(state)
  const def=id+(Object.keys(props).length?'['+Object.entries(props).map(([k,v])=>k+'='+v).join(',')+']':'')
  const key='block.'+id.replace(':','.')
  registry.push([id,lang[key]||id,def,table])
  names[id]=lang[key]||id
 }
 return {states,models,icons,pictures,registry,names,file:file.name}
}
function mergeMods(base,mods){
 const states={...base.states},models={...base.models},icons={...base.icons}
 const registry=[...base.registry]
 const pictures=[]
 for(const mod of mods){
  Object.assign(states,mod.states)
  Object.assign(models,mod.models)
  Object.assign(icons,mod.icons)
  for(const row of mod.registry)if(!registry.some(r=>r[0]===row[0]))registry.push(row)
 }
 return {states,models,icons,registry,modPictures:mods.flatMap(m=>m.pictures),modNames:mods.map(m=>m.file)}
}
async function rebuildAtlas(vanillaPictures,modPictures,tiles){
 const pictures=[...vanillaPictures,...modPictures]
 if(pictures.length>12000)throw Error('合并后的材质过多。')
 const atlas=await atlasFrom(pictures,tiles)
 return atlas
}
async function identify(file){
 const zip=await JSZip.loadAsync(file)
 return zip.file('version.json')?'vanilla':'mod'
}
export async function loadResources(){
 const control=$('#localFile'),load=$('#loadJar'),more=$('#loadMods')
 let current=await database('get').catch(()=>null)
 let storedMods=await database('get',undefined,modsKey).catch(()=>null)
 if(!current){
  $('#chooseAssets').hidden=false
  sendStatus('文件只在这台设备上读取。')
  current=await new Promise(resolve=>{
   load.onclick=()=>control.click()
   control.onchange=async()=>{
    const files=[...control.files]
    if(!files.length)return
    control.value='';load.disabled=true
    try{
     let vanilla=null,mods=[]
     for(const file of files){
      if(await identify(file)==='vanilla')vanilla=file
      else mods.push(file)
     }
     if(!vanilla)throw Error('请先选择 Java 版 1.21.1 客户端 JAR，再追加模组 JAR。')
     const assets=await parseVanilla(vanilla)
     if(mods.length){
      sendStatus('正在本机读取模组材质…')
      const parsed=[]
      for(const file of mods)parsed.push(await parseMod(file))
      const merged=mergeMods(assets.data,parsed)
      const tiles={}
      const atlas=await rebuildAtlas(assets.pictures,merged.modPictures,tiles)
      merged.tiles=tiles
      assets.data=merged
      assets.bitmap=await new Promise(resolve=>atlas.toBlob(resolve))
      assets.modNames=parsed.map(m=>m.file)
      if($('#keepLocal').checked)await database('put',{states:merged.states,models:merged.models,icons:merged.icons,registry:merged.registry,modNames:assets.modNames,bitmap:assets.bitmap},modsKey).catch(()=>{})
     }
     if($('#keepLocal').checked)await database('put',assets).catch(()=>{})
     resolve(assets)
    }catch(e){
     sendStatus(/文件|版本|客户端|材质|资源|模组/.test(e.message)?e.message:'无法打开文件，请选择完整的 1.21.1 客户端 JAR。')
    }finally{load.disabled=false}
   }
  })
  $('#chooseAssets').hidden=true
 }
 if(storedMods&&!current.data.modNames){
  current={...current,data:{...current.data,...storedMods,registry:storedMods.registry||current.data.registry},bitmap:storedMods.bitmap||current.bitmap}
 }
 if(more){
  more.hidden=false
  more.onclick=()=>{
   control.onchange=async()=>{
    const files=[...control.files]
    control.value=''
    if(!files.length)return
    try{
     sendStatus('正在追加模组 JAR…')
     const parsed=[]
     for(const file of files){
      if(await identify(file)==='vanilla')throw Error('追加时请只选择模组 JAR。')
      parsed.push(await parseMod(file))
     }
     const vanillaPics=(current.data.pictures||[]).map(id=>[id,null])
     // Rebuild from currently decoded atlas is not possible without original entries.
     // Keep previously merged registry/states and ask the user to reselect vanilla together with mods for a full atlas.
     const merged=mergeMods(current.data,parsed)
     current.data=merged
     current.modNames=[...(current.modNames||[]),...parsed.map(m=>m.file)]
     if($('#modList')){$('#modList').hidden=false;$('#modList').textContent='已加载模组：'+current.modNames.join('、')+'。完整贴图请重新选择客户端 JAR 并同时勾选模组。'}
     sendStatus('模组方块状态已合并。若贴图未更新，请重新载入并同时选择客户端与模组 JAR。')
    }catch(e){sendStatus(e.message)}
   }
   control.click()
  }
 }
 if($('#modList')&& (current.modNames||current.data.modNames)){
  $('#modList').hidden=false
  $('#modList').textContent='已加载模组：'+(current.modNames||current.data.modNames).join('、')
 }
 sendStatus('正在构建三维沙盘…')
 const url=URL.createObjectURL(current.bitmap),atlas=new Image()
 try{atlas.src=url;await atlas.decode()}finally{URL.revokeObjectURL(url)}
 return {data:current.data,atlas}
}
let plans
export async function planList(){
 if(!plans){
  const r=await fetch('./plans.json')
  if(!r.ok)throw Error('蓝图目录加载失败')
  plans=await r.json()
 }
 return Object.keys(plans)
}
export async function readPlan(title){
 await planList()
 if(!Object.hasOwn(plans,title))throw Error('没有找到这张蓝图')
 const response=await fetch('./plans/'+plans[title])
 if(!response.ok)throw Error('蓝图下载失败，请稍后重试')
 const bytes=await response.arrayBuffer()
 const header=new Uint8Array(bytes)
 if(header[0]!==31||header[1]!==139)return decoder.decode(bytes)
 const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
 return new Response(stream).text()
}
