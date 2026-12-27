// Client-only Java Edition resources. Only block metadata and PNGs are read.
// Classes and jar paths never become executable code or network requests.
const $=s=>document.querySelector(s)
const decoder=new TextDecoder()
const sendStatus=text=>{$('#loadStatus').textContent=text}
const dbName='beacon-studio.resources.v1'
const assetsKey='1.21.1'
async function database(operation,value){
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
   const request=operation==='put'?store.put(value,assetsKey):store[operation](assetsKey)
   tx.oncomplete=()=>resolve(request.result)
   tx.onabort=()=>reject(tx.error)
  })
 }finally{db.close()}
}
export async function resetAssets(){
 await database('delete')
 location.reload()
}
function checkFile(file,max){
 if(!file||file.dir||file._data.uncompressedSize>max)throw Error('文件缺少所需资源，或资源过大。请选择完整的 1.21.1 客户端。')
 return file
}
async function parse(file){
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
 const atlas=document.createElement('canvas')
 atlas.width=1280;atlas.height=20*Math.ceil(pictures.length/64)
 const ctx=atlas.getContext('2d')
 ctx.imageSmoothingEnabled=false
 for(let i=0;i<pictures.length;i+=20){
  if(i%100===0)sendStatus('读取本地方块材质　'+Math.round(100*i/pictures.length)+'%')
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
 if(!tiles['minecraft:block/water_still']||!tiles['minecraft:block/lava_still'])throw Error('缺少水或熔岩纹理。')
 const bitmap=await new Promise(resolve=>atlas.toBlob(resolve))
 return {data:{states,models,tiles,icons,registry},bitmap}
}
export async function loadResources(){
 const control=$('#localFile'),load=$('#loadJar')
 let current=await database('get').catch(()=>null)
 if(!current){
  $('#chooseAssets').hidden=false
  sendStatus('文件只在这台设备上读取。')
  current=await new Promise(resolve=>{
   load.onclick=()=>control.click()
   control.onchange=async()=>{
    const file=control.files[0]
    if(!file)return
    control.value='';load.disabled=true
    try{
     const assets=await parse(file)
     if($('#keepLocal').checked)await database('put',assets).catch(()=>{})
     resolve(assets)
    }catch(e){
     sendStatus(/文件|版本|客户端|材质|资源/.test(e.message)?e.message:'无法打开文件，请选择完整的 1.21.1 客户端 JAR。')
    }finally{load.disabled=false}
   }
  })
  $('#chooseAssets').hidden=true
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
