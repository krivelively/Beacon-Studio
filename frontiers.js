import logge from './logge.js'
import redwing from './redwing.js'
import cascade from './cascade.js'
import hill from './hill.js'
import marches from './marches.js'
import vale from './vale.js'
import samples from './studies.js'
import homes from './homes.js'
import set from './chambers.js'
import {categories,categoryOf,landmarks} from './catalogue.js'

const $=id=>document.getElementById(id)
const query=new URLSearchParams(location.search)
const all=[logge,redwing,cascade,hill,...marches,...vale]
const find=code=>all.find(p=>p.code===code)
const fromRoom=find(set[query.get('inside')]?.[0].slice(0,2))
const fromStreet=find(query.get('life'))
const selected=find(query.get('region'))
const anchor=location.hash
const byLink=anchor==='#rooms'?fromRoom:anchor==='#life'?fromStreet:null
const solo=anchor==='#housing'||anchor.startsWith('#model-')
const category=(solo?categories[3]:categoryOf(byLink))||categories.find(c=>query.get('category')===c.id)
 ||(query.has('homes')?categories[3]:categoryOf(selected||fromRoom||fromStreet))||categories[0]
const codeGroup=category.digit
const studio='./studio.html?'
document.title=category.label+' · 灯塔沙盘'
for(const [i,link] of [...$('categories').children].entries()){
 if(categories[i]===category)link.setAttribute('aria-current','page')
}
function choose(group,index,onchange){
 for(const [i,button] of [...group.children].entries()){
  button.setAttribute('aria-pressed',String(i===index))
  button.classList.toggle('on',i===index)
  button.onclick=()=>onchange(i)
 }
}
function sync(params,hash){
 const u=new URL(location)
 u.search=new URLSearchParams({category:category.id,...params})
 u.hash=hash
 history.replaceState(null,'',u)
}
function restoreAnchor(){
 let target=$(anchor.slice(1))
 if(anchor==='#agriculture')target=$('frontiers')
 if(target)requestAnimationFrame(()=>target.scrollIntoView({block:'start'}))
}
function buildings(){
 $('housing').hidden=false
 const poses=['front','eaves','rear','tiles']
 const groups=[['all','全部'],['oldtown','西幻街屋'],['fantasy','日系幻想'],['landmark','独立地标'],...categories.slice(0,3).map(c=>[c.id,c.label+'民居'])]
 const models=[...landmarks.filter(x=>x.oldtown),...landmarks.filter(x=>x.fantasy),...landmarks.filter(x=>!x.oldtown&&!x.fantasy),...homes]
 const groupOf=item=>item.oldtown?'oldtown':item.fantasy?'fantasy':item.file?'landmark':categories.find(c=>c.digit===item.code[1]).id
 const bucket=key=>models.filter(item=>key==='all'||groupOf(item)===key)
 let filter=groups.some(([key])=>key===query.get('family'))?query.get('family'):'all'
 let pose=poses.includes(query.get('homes'))?query.get('homes'):'front'
 $('family').replaceChildren(...groups.map(([key,label])=>{
  const b=document.createElement('button')
  b.innerHTML=label+' <small>'+bucket(key).length+'</small>'
  return b
 }))
 function render(update){
  if(filter!=='oldtown'&&pose==='tiles')pose='front'
  $('roofPick').lastElementChild.hidden=filter!=='oldtown'
  const items=bucket(filter)
  choose($('family'),groups.findIndex(([k])=>k===filter),i=>{filter=groups[i][0];render(true)})
  choose($('roofPick'),poses.indexOf(pose),i=>{pose=poses[i];render(true)})
  $('modelCount').textContent=items.length+' 栋'
  $('models').innerHTML=items.map(item=>{
   const district=vale.find(d=>d.code===item.code?.slice(0,2))
   const src=item.file?'./solo-'+item.type+'-'+pose+'.webp':'./'+(pose==='front'?'home':pose)+'-'+item.type+'.webp'
   const url=studio+'model='+item.type+(pose==='front'?'':'&pose='+pose)
   const extra=item.oldtown?'<div class="orbit-actions"><a href="?category=building&family=oldtown&homes='+(pose==='tiles'?'eaves':'tiles')+'#model-'+item.type+'">'+(pose==='tiles'?'看檐下':'看屋顶')+'</a><a href="'+url+'">三维蓝图 ↗</a></div>':item.fantasy?'<div class="orbit-actions"><button type="button" data-orbit="'+item.type+'" aria-label="环看'+item.name+'">环看昼夜</button><a href="'+url+'">三维蓝图 ↗</a></div>':district?'<a class="context" href="'+studio+'study='+district.code+'&spot='+item.spot+'&view=detail">在聚落中看 · '+item.use+' ↗</a>':'<a class="context" href="'+url+'">打开独立蓝图 ↗</a>'
   return '<article id="model-'+item.type+'"><a href="'+url+'"><img width="680" height="640" loading="lazy" src="'+src+'" alt="'+item.name+' · '+$('roofPick').children[poses.indexOf(pose)].textContent+'"><span class="badge">'+(item.oldtown?'西幻街屋':item.fantasy?'日系幻想':district?.name||'独立地标')+'</span><section><h2>'+item.name+'</h2><p>'+item.note+'</p></section></a>'+extra+'</article>'
  }).join('')
  $('models').classList.toggle('fantasy-only',filter==='fantasy'||filter==='oldtown')
  for(const b of $('models').querySelectorAll('[data-orbit]')){
   const item=models.find(x=>x.type===b.dataset.orbit)
   b.onclick=()=>openTurntable(item,pose)
  }
  if(update)sync({homes:pose,family:filter},'housing')
 }
 render(false)
}
const stories={
 M:['','','白石主教堂坐落在环形广场中央。沿西街经过双层拱廊、书铺和钟楼商馆，往北就能走到河岸木廊。全城有 363 栋街屋、主教堂和修道院。'],
 L:['','','沿南桥穿过城门，在集市上方分路。向东越过三孔高架桥，登上金冠王堡。向西经过教堂的玫瑰花窗，可以看见赤龙栖在峡谷尽头的烽火塔上。'],
 K:['','','从双灯塔之间的码头登上王宫，沿途升高 122 格。主桥横跨瀑布峡谷，西坡是修院和风车，东峰的金环围着一座观星台。'],
 J:['','','跨过南桥，穿过双塔城门，沿风铃集市的石阶登上钟堂。西坡有风车和气球泊台，东边的溪水从三座木桥下流过。'],
 F:['风车立在牧场边，柴棚藏在长檐下。山坡上还留着一层薄雪。','议事厅与储粮院分占两级台地，山脚的林带替长屋挡风。','城墙沿山脊转折。进南门后，沿坡往北能看见庄园的双山墙。'],
 G:['两座小木桥连起风车和东岸的院子，沿水走能看到果园。','三座木桥把河道两边的长屋、工坊和田场连在一起。','穿过四座石桥，沿水轮旁的石阶上行。越过深板岩高脊，能看见瞭望塔的红旗。'],
 H:['绕过湖湾就是红顶凉亭，屋后的浆果丛一路延伸到小花圃。','住宅和储粮棚围着湖湾展开，西北高处是首领长厅。','红顶庄园在西北坡，低处留给湖岸长亭、果园和药圃。'],
 V:['白桦庄园下是木顶农舍、砖炉面包房和低檐料棚。','交梁长屋俯瞰火塘，河边分布着木梯粮仓和晾晒作坊。','四门围合十二个街区，商会、学院和冒险者公会各占一处。']
}
function cameraOptions(p){
 if(p===logge)return p.angles
 if(p===redwing)return [['court','河湾',0],['night','月夜',0],['gate','城门',1],['land','王堡',2],['dragon','赤龙',3],['rose','教堂',4],['arch','拱廊',5],['mill','水磨',6],['south','回望',7],['west','西谷',9],['ridge','全境',8],['main','鸟瞰',-1],['top','俯视',-2]]
 if(p===cascade)return [['court','港湾',0],['night','月夜',0],['gate','下城',1],['water','长桥',4],['land','王宫',2],['sky','观星台',3],['mill','修院',5],['port','船埠',6],['south','回望',7],['west','西望',9],['ridge','三峰',8],['main','鸟瞰',-1],['top','俯视',-2]]
 if(p===hill)return [['court','远眺',0],['night','月夜',0],['gate','南门',1],['market','集市',2],['water','溪桥',4],['mill','风车',5],['sky','泊台',6],['land','钟堂',3],['south','回望',7],['main','鸟瞰',-1],['top','俯视',-2]]
 const opts=[['main','全境鸟瞰',-1]]
 if(p.code[0]==='V'){
  const farm=['南坡麦田','西溪粮田','南门外田庄'][+codeGroup-1]
  opts.unshift(['street','街景',0])
  opts.push(['farm',farm,p.views.findIndex(([v])=>v===farm)])
 }else{
  opts.unshift(['court',['乡绅庄院','首领宅院','领主庄园'][p.scale],0])
  if(p.scale===2){
   const landmark={F:'星穹魔法学院',G:'两岸石桥',H:'湖滨亭'}[p.code[0]]
   opts.push(['gate','南门双塔',1],['land',landmark,p.views.findIndex(([v])=>v===landmark)])
  }
 }
 return opts
}
function sketches(){
 const styles=['写实欧洲','日式幻想','黑暗奇幻']
 const rows=samples.filter(r=>categoryOf(r)===category)
 $('sketchCount').textContent=category.label+' · '+rows.length+' 组早期方案'
 function render(i){
  choose($('angles'),i,render)
  $('cards').innerHTML=rows.map(r=>'<article><a href="'+studio+'study='+r.code+(i?'':'&view=detail')+'"><img loading="lazy" src="./'+(i?'':'street-')+r.code+'.webp" width="1120" height="810" alt="'+r.name+'"><span class="badge">'+styles[r.s]+'</span><section><h3>'+r.name+' ↗</h3><p>'+r.note+'</p></section></a></article>').join('')
 }
 render(0)
}
async function getBlueprint(file){return (await import('./local-resources.js')).readPlan(file)}
async function settlements(){
 const group=all.filter(p=>categoryOf(p)===category)
 const town=category.id==='town'
 let place=anchor==='#agriculture'?find('V'+codeGroup):[byLink,selected,fromRoom,fromStreet].find(r=>group.includes(r))||(town&&!query.has('region')?logge:find('G'+codeGroup))
 let angle=anchor==='#agriculture'?'farm':query.get('angle')
 $('settlements').hidden=false
 $('heading').textContent=category.label
 $('total').textContent=group.length+' 座 · '+group.reduce((n,p)=>n+p.buildings,0)+' 栋建筑'
 $('life').hidden=$('lifeJump').hidden=!town
 function render(){
  const {name,code,views,count}=place
  const options=cameraOptions(place)
  $('frontiers').classList.toggle('hill',!!place.keys)
  $('frontiers').classList.toggle('logge',place===logge)
  $('regionPick').classList.toggle('many',group.length>=6)
  const [key,caption,spot]=options.find(e=>e[0]===angle)||options[0]
  angle=key
  $('shotPick').replaceChildren(...options.map(([,label])=>{
   const b=document.createElement('button');b.textContent=label;return b
  }))
  choose($('shotPick'),options.findIndex(a=>a[0]===key),i=>{
   angle=options[i][0];render();sync({region:code,angle},'');$('shotPick').children[i].focus({preventScroll:true})
  })
  $('regionPick').replaceChildren(...group.map(p=>{
   const b=document.createElement('button')
   b.className='regionRow'
   const shot=p.region?'court':'street'
   b.innerHTML='<img alt="" src="./'+p.code+'-'+shot+(p.keys?'.webp':'.webp')+'"><span><small>'+(p.region||'银杉河谷')+'</small><strong>'+p.name+'</strong><em>'+p.buildings+' 栋'+(p===logge?' · 白石赤瓦':p===redwing?' · 河湾王堡':p===cascade?' · 三片高地':p.farms?' · '+p.farms+' 片田地':' · '+p.plots.length+' 个单元')+'</em></span><span class="turn" aria-hidden="true">›</span>'
   return b
  }))
  choose($('regionPick'),group.indexOf(place),i=>{
   place=group[i];render();sync({region:place.code,angle},'')
   window.dispatchEvent(new CustomEvent('townchange',{detail:place.code}))
   $('regionPick').children[i].focus({preventScroll:true})
  })
  $('heroLabel').textContent=place===logge?'圣洛迦城 · 长廊街区':name
  $('heroText').textContent=stories[code[0]][+codeGroup-1]
  $('tonesLink').hidden=!town
  if(town)$('tonesLink').href='./tones.html?city='+code
  $('atlasLink').hidden=!town
  if(town)$('atlasLink').href='./streets.html?city='+code
  $('heroData').textContent=count.toLocaleString('zh-CN')+' 格'
  $('focusPic').src='./'+code+'-'+key+(place.keys?'.webp':'.webp')
  $('focusPic').alt=name+' · '+caption
  $('focusLink').href=$('go3d').href=studio+'study='+code+(spot===-2?'&view=top':spot<0?'':'&view=detail&spot='+spot)+(key==='night'?'&time=night':key==='dusk'?'&time=gold':'')
  $('hillLinks').hidden=!place.keys
  $('hillWalk').hidden=place===logge
  $('loggePlan').hidden=place!==logge
  if(place.keys){
   $('hillWalk').href=studio+'study='+code+'&gate=0'
   $('hillWalk').textContent=place===redwing?'从南桥登堡 ↗':place===cascade?'从港口登顶 ↗':'沿南门登顶 ↗'
   $('hillZoom').href=$('focusPic').src
  }
  $('moreViews').replaceChildren(...views.map(([label],i)=>{
   const a=document.createElement('a');a.textContent=label
   a.href=studio+'study='+code+'&view=detail&spot='+i
   return a
  }))
  for(let i=0;i<3;i++)$('categories').children[i].href='?category='+categories[i].id+(place.keys&&i!==0?'':'&region='+code[0]+categories[i].digit)
 }
 $('loggePlan').onclick=async e=>{
  const button=e.currentTarget
  button.disabled=true;button.textContent='正在准备蓝图…'
  try{
   const data=await getBlueprint(logge.file)
   const a=document.createElement('a')
   a.href=URL.createObjectURL(new Blob([data],{type:'application/octet-stream'}))
   a.download=logge.file+'.plan';a.click()
   setTimeout(()=>URL.revokeObjectURL(a.href),30000)
   button.textContent='下载蓝图 ↓'
  }catch{button.textContent='下载失败，点击重试'}
  finally{button.disabled=false}
 }
 render();sketches()
 const {initRooms}=await import('./houserooms.js')
 initRooms(codeGroup,place.code)
 if(town){
  const {initLife}=await import('./streetlife.js')
  initLife(place.code)
 }
 window.addEventListener('placepick',e=>{
  const next=group.find(r=>r.code===e.detail)
  if(!next||next===place)return
  place=next;render();window.dispatchEvent(new CustomEvent('townchange',{detail:place.code}))
 })
 $('insideJump').onclick=()=>{window.dispatchEvent(new CustomEvent('townchange',{detail:place.code}))}
}
if(codeGroup)await settlements();else buildings()
restoreAnchor()
// Each atlas contains 24 real camera views. Decode only the selected model and light.
function openTurntable(item,pose){
 const dialog=$('turntable'),canvas=$('orbit-image'),ctx=canvas.getContext('2d')
 const status=$('orbit-status'),slider=$('orbit-range')
 let index=pose==='rear'?12:0,image=null,drag=null,request=0
 $('orbit-title').textContent=item.name
 $('orbit-enter').href=studio+'model='+item.type
 function frame(n){
  index=(n%24+24)%24
  slider.value=String(index)
  slider.setAttribute('aria-valuetext',index*15+'°')
  if(image)ctx.drawImage(image,index%5*816,Math.floor(index/5)*768,816,768,0,0,816,768)
 }
 async function load(i){
  choose($('orbit-time'),i,load)
  const id=++request,time=i?'night':'day',img=new Image()
  status.hidden=false;status.textContent='正在载入视角…'
  img.src='./orbit-'+item.type+'-'+time+'.webp'
  try{
   await img.decode()
   if(request!==id||!dialog.open)return
   image=img
   frame(index)
   status.hidden=true
   $('orbit-enter').href=studio+'model='+item.type+(i?'&time=night':'')
  }catch{
   if(request===id)status.textContent='载入失败，点击光照按钮重试'
  }
 }
 $('orbit-prev').onclick=()=>frame(index-1)
 $('orbit-next').onclick=()=>frame(index+1)
 $('orbit-close').onclick=()=>dialog.close()
 slider.oninput=()=>frame(+slider.value)
 canvas.onpointerdown=e=>{
  if(!e.isPrimary||e.button!==0)return
  drag={x:e.clientX,i:index}
  canvas.setPointerCapture(e.pointerId)
 }
 canvas.onpointermove=e=>{
  if(drag&&canvas.hasPointerCapture(e.pointerId))
   frame(drag.i+Math.round((drag.x-e.clientX)*19/canvas.clientWidth))
 }
 canvas.onlostpointercapture=()=>{drag=null}
 dialog.onkeydown=e=>{
  if(e.target===slider||!['ArrowLeft','ArrowRight'].includes(e.key))return
  frame(index+(e.key==='ArrowRight'?1:-1))
  e.preventDefault()
 }
 dialog.onclick=e=>{
  if(e.target!==dialog)return
  const r=dialog.getBoundingClientRect()
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()
 }
 dialog.onclose=()=>{
  ++request;image=null;drag=null
  ctx.clearRect(0,0,816,768)
 }
 dialog.showModal()
 frame(index);load(0)
}
