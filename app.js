import {readPlan,planList,resetAssets} from './local-resources.js'
import logge from './logge.js'
import redwing from './redwing.js'
import cascade from './cascade.js'
import hill from './hill.js'
import redwingRoute from './redwing-route.js'
import cascadeRoute from './cascade-route.js'
import hillRoute from './hill-route.js'
import {categories,categoryOf,landmarks,upgrades} from './catalogue.js'
import rooms from './rooms.js'
import roomSet from './chambers.js'
import cityRoutes from './ways.js'
const routes={...cityRoutes,[redwing.code]:redwingRoute,[hill.code]:hillRoute,[cascade.code]:cascadeRoute}
import marches from './marches.js'
import {letters,noticeHTML} from './bulletins.js'
import samples from './studies.js'
import vale from './vale.js'
import homes from './homes.js'
const studies=[...samples,...vale,...marches,hill,cascade,redwing,logge]
import {store,saved,unpack} from './draft.js'
import * as S from './scene.js'
import {base,props} from './blocks.js'
const $=s=>document.querySelector(s),each=(s,f)=>document.querySelectorAll(s).forEach(f)
const canvas=$('#view'),panel=$('#panel'),ico=name=>'<i data-lucide="'+name+'"></i>',icons=()=>lucide.createIcons()
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
const get=async url=>{let r=await fetch(url,{cache:'no-store'});if(!r.ok)throw Error('无法读取 '+url);return r}
let title='',source='',state='view',history=[],future=[],slot=0,pair=null,toolHint='',timer,light={dir:-32,level:38,power:1,shadow:true},y0,y1
let hot=['stone_bricks','stripped_spruce_log','spruce_planks','white_wool','deepslate_tile_stairs','cut_copper_stairs','warped_planks','oak_leaves','lantern'].map(id=>'minecraft:'+id)
const toast=(text,time=2300)=>{clearTimeout(timer);$('#notify').textContent=text;$('#notify').hidden=false;timer=setTimeout(()=>$('#notify').hidden=true,time)}
function close(){panel.hidden=true;panel.className='card';$('#lights').classList.remove('active')}
function show(type,label,body){
 if(panel.classList.contains(type)&&!panel.hidden){close();return false}
 close();panel.classList.add(type);panel.innerHTML='<h2>'+label+'<button id="close">'+ico('x')+'</button></h2>'+body
 panel.hidden=false;$('#close').onclick=close;icons();return true
}
function tool(k){
 state=k;pair=null;S.highlight(null);S.orbit(true)
 each('[data-mode]',b=>b.classList.toggle('active',b.dataset.mode===state))
 canvas.classList.toggle('edit',state!=='view')
 toolHint={view:'左键旋转　右键平移　滚轮缩放',add:'单击放置　Shift 单击替换　拖动旋转',erase:'单击移除　拖动旋转',pick:'单击吸取方块及状态',fill:'选择填充起点　Shift 选中原格'}[k]
 $('#hint').textContent=toolHint
}
function name(id){return S.blocks.rows.get(base(id))?.[1]||id}
function tray(){
 $('#tray').innerHTML=hot.map((id,i)=>'<button data-slot="'+i+'" class="slot '+(slot===i?'active':'')+'" title="'+esc(name(id))+' · '+(i+1)+'"><small>'+(i+1)+'</small><img alt="'+esc(name(id))+'" src="'+S.blocks.thumb(id)+'"></button>').join('')+'<i class="sep"></i><button id="library" title="方块库 K">'+ico('layout-grid')+'<span>方块库</span></button>'
 each('[data-slot]',b=>b.onclick=()=>{close();slot=+b.dataset.slot;tray();tool('add');toast(name(hot[slot]))})
 $('#library').onclick=library;icons()
}
function library(){
 if(!show('library','方块库 <span>'+S.blocks.rows.size+' 个注册方块</span>','<input type="search" id="q" placeholder="搜索中文名称或方块 ID"><div class="tiles"></div><div id="current"></div><div id="props"></div><button id="use" class="primary" style="width:100%;margin-top:12px">放入快捷栏 '+(slot+1)+'</button>'))return
 let chosen=hot[slot],ids=[],shown
 function inspect(id){
  chosen=id
  let row=S.blocks.rows.get(base(id)),values={...props(row[2]),...props(id)},m=S.blocks.get(id)
  $('#current').innerHTML='<img src="'+S.blocks.thumb(id)+'"><div>'+esc(row[1])+'<small>'+esc(row[0])+'</small></div>'
  $('#props').innerHTML=(m.special?'<p>特殊实体模型使用原版图标或粒子材质预览。</p>':!m.faces.length?'<p>该方块无可显示的普通模型。</p>':'')+Object.entries(row[3]).map(([k,v])=>'<label>'+esc(k)+'<select data-prop="'+esc(k)+'">'+v.map(a=>'<option '+(a===values[k]?'selected':'')+'>'+esc(a)+'</option>').join('')+'</select></label>').join('')
  each('.tile',b=>b.classList.toggle('active',b.dataset.id===row[0]))
 }
 function more(){
  const el=$('.tiles')
  for(let k=0;k<60&&shown<ids.length;k++,shown++){
   const id=ids[shown],b=document.createElement('button');b.className='tile';b.dataset.id=id;b.title=name(id)+' · '+id
   const m=S.blocks.get(id);b.innerHTML=m.icon?'<img alt="" src="'+S.blocks.thumb(id)+'">':'◇'
   b.onclick=()=>inspect(id);b.ondblclick=()=>$('#use').click()
   el.append(b)
  }
 }
 function filter(){
  let q=$('#q').value.trim().toLowerCase()
  ids=[...S.blocks.rows.keys()].filter(id=>id.includes(q)||name(id).toLowerCase().includes(q))
  $('.tiles').innerHTML='';shown=0;more()
  if(!ids.length)$('.tiles').innerHTML='<span style="grid-column:1/7">没有匹配方块</span>'
  else if(q)inspect(ids[0])
 }
 $('.tiles').onscroll=e=>{let d=e.target;if(d.scrollHeight-d.scrollTop-d.clientHeight<90)more()}
 $('#q').oninput=filter;filter();inspect(chosen);$('#q').focus()
 $('#use').onclick=()=>{
  const ps=[...document.querySelectorAll('[data-prop]')].map(b=>b.dataset.prop+'='+b.value)
  hot[slot]=base(chosen)+(ps.length?'['+ps.join(',')+']':'')
  close();tray();tool('add');toast(name(chosen))
 }
}
function update(){
 $('#count').textContent=S.world.size.toLocaleString('en-US')
 $('#undo').disabled=!history.length;$('#redo').disabled=!future.length
 let m=[Infinity,Infinity,Infinity],M=[-Infinity,-Infinity,-Infinity]
 for(let {x,y,z} of S.world.values())for(let [i,a] of [x,y,z].entries()){m[i]=Math.min(a,m[i]);M[i]=Math.max(a,M[i])}
 y0=m[1];y1=M[1]
 $('#dims').textContent=S.world.size?M.map((a,i)=>a-m[i]+1).join(' × ')+' 格':''
 $('#name').textContent=title+(history.length?' *':'')
}
const MOD_JARS=['macaws-doors.jar','macaws-windows.jar','dramatic-doors.jar','ultramarine.jar','yuushya-townscape.jar','lets-do-brewery-farmcharm-compat.jar','lets-do-vinery.jar','supplementaries.jar']
let MOD_FALLBACK=null
async function fallbackMap(){
 if(MOD_FALLBACK)return MOD_FALLBACK
 try{MOD_FALLBACK=await (await fetch('./mod_fallback.json')).json()}
 catch{MOD_FALLBACK={}}
 return MOD_FALLBACK
}
function vanillaFallback(id,map){
 const bid=base(id), hit=map[bid]
 if(!hit)return null
 const src=props(id), row=S.blocks.rows.get(hit)
 if(!row)return hit
 const keep={}
 for(const [k,v] of Object.entries(src))if(row[3][k]?.includes(v))keep[k]=v
 if(hit.endsWith('_door')&&!keep.half)keep.half='lower'
 return hit+(Object.keys(keep).length?'['+Object.entries(keep).map(([k,v])=>k+'='+v).join(',')+']':'')
}
function plan(text,label,file){
 let vox=[],n=0,bad=new Set(),ids=new Map(),replaced=0
 const map=plan.fallback||{}
 for(let line of text.trim().split(/\r?\n/)){
  n++;if(!line.trim()||line.trim().startsWith('#'))continue
  const args=line.trim().split(/\s+/),[x,y,z]=args.slice(0,3).map(Number)
  let id=args[3]
  if(args.length!==4||![x,y,z].every(Number.isInteger)||Math.abs(x)>350||Math.abs(z)>350||y< -134||y>249||n>950000)throw Error('第 '+n+' 行超出蓝图规格')
  if(ids.has(id)){vox.push([x,y,z,ids.get(id)]);continue}
  let row=S.blocks.rows.get(base(id))
  if(!row){
   const sub=vanillaFallback(id,map)
   if(sub){id=sub;row=S.blocks.rows.get(base(id));replaced++}
  }
  if(!row){bad.add(base(id));continue}
  if(!/^(?:[\w.-]+:)?[\w./-]+(?:\[[\w=,.A-Z-]+\])?$/.test(id)||Object.entries(props(id)).some(([k,v])=>!row[3][k]?.includes(v)))throw Error('无效方块状态，第 '+n+' 行')
  ids.set(args[3],id.includes(':')?id:'minecraft:'+id);vox.push([x,y,z,ids.get(args[3])])
 }
 if(bad.size)throw Error('注册表中缺少 '+[...bad].slice(0,3).join('、')+'。未加载对应模组 JAR 时，模组精装版会改用原版替代显示。')
 if(!vox.length)throw Error('蓝图为空')
 if(replaced)toast('有 '+replaced+' 个模组方块用原版替代显示。完整外观可选模组：'+MOD_JARS.join('、'),7000)
 S.world.clear();for(let v of vox)S.place(...v)
 const total=vox.length;vox.length=0
 clearTimeout(timer);$('#notify').hidden=true;source=file;title=label;history=[];future=[];tool('view');close();S.rebuild(Infinity);S.home('perspective',true,source===logge.file?'M3':source===redwing.file?'L3':source===cascade.file?'K3':source===hill.file?'J3':studies.some(st=>st.file===source)||total>65000);update()
 modelItem=null
 $('#walk').hidden=true;$('#roomBar').hidden=true
 $('#readNotice').hidden=true
 const picked=studies.find(st=>st.file===source)
 $('#walkMap').hidden=!(picked && (routes[picked.code]||picked===logge))
 $('#toneCompare').hidden=$('#walkMap').hidden
 $('#toneCompare').onclick=()=>window.open('./tones.html?city='+picked.code,'_blank','noopener')
 $('#walkMap').onclick=()=>window.open('./streets.html?city='+picked.code,'_blank','noopener')
 const jump=$('#district')
 jump.hidden=!picked?.views
 jump.innerHTML='<option value="">地标导航</option>'+(picked?.views||[]).map(([v],i)=>'<option value="'+i+'">'+v+'</option>').join('')
 if(Object.keys(rooms).some(k=>k.startsWith(picked?.code+'-')))jump.insertAdjacentHTML('afterbegin','<option value="room">室内导览</option>')
 jump.value=''
 if(routes[picked?.code])jump.insertAdjacentHTML('beforeend','<option value="walk">沿主街进城</option>')
 jump.onchange=()=>{if(jump.value==='room')visitRoom(picked.code);else if(jump.value==='walk')beginRoute(picked.code);else if(!jump.value)$('[data-view=perspective]').click();else $('[data-view=detail]').click()}
 if(picked||new URL(location).searchParams.has('study')||new URL(location).searchParams.has('model')){
  const url=new URL(location)
  forgetRoom(url);url.searchParams.delete('gate');url.searchParams.delete('step');url.searchParams.delete('view');url.searchParams.delete('spot');url.searchParams.delete('model');url.searchParams.delete('pose')
  if(picked)url.searchParams.set('study',picked.code);else url.searchParams.delete('study')
  window.history.replaceState(null,'',url)
 }
 if(picked)document.title=picked.name+' · 灯塔沙盘'
 
 each('[data-view]',b=>b.classList.toggle('active',b.dataset.view==='perspective'))
 if(S.proxies)toast(S.proxies+' 个特殊模型以图标或粒子材质预览')
}
const label=f=>f.replace(/^\d+[A-Z]?\s+/,'')
let modelItem=null
function inspectRoof(view){
 const item=modelItem
 const jump=$('#district')
 if(!['front','rear','eaves'].includes(view)&&!(item.oldtown&&view==='tiles'))view='front'
 jump.value=view
 S.portrait(item,view)
 const u=new URL(location)
 u.searchParams.set('model',item.type)
 if(view==='front')u.searchParams.delete('pose');else u.searchParams.set('pose',view)
 window.history.replaceState(null,'',u)
 each('[data-view]',a=>a.classList.toggle('active',a.dataset.view===(view==='front'?'perspective':'detail')))
}
async function showModel(item,view='front'){
 const text=item.file?await planText(item.file):await (await get('./home-'+item.type+'.txt')).text()
 plan(text,item.name,item.file||'')
 modelItem=item
 const selector=$('#district')
 selector.hidden=false
 selector.innerHTML='<option value="front">整栋外观</option><option value="eaves">檐下仰视</option><option value="rear">后坡与背檐</option>'
 if(item.oldtown)selector.add(new Option('屋顶细节','tiles'))
 selector.onchange=()=>inspectRoof(selector.value)
 inspectRoof(view)
 const u=new URL(location);u.searchParams.set('model',item.type);window.history.replaceState(null,'',u)
 document.title=item.name+' · 灯塔沙盘'
}
async function planText(f){return await readPlan(f)}
async function load(f){
 const item=landmarks.find(x=>x.file===f)
 try{if(item)await showModel(item);else{plan.fallback=await fallbackMap();plan(await planText(f),label(f),f)}}
 catch(e){toast(e.message,5000);if(!S.world.size)throw e}
}
function serialize(){return [...S.world.values()].map(b=>[b.x,b.y,b.z,b.id].join(' ')).join('\n')+'\n'}
async function checkpoint(){
 try{await store(title,serialize());toast('已保存浏览器草稿 · '+title)}
 catch{toast('浏览器存储不足，请用右上角导出蓝图')}
}
function maySwitch(){return !history.length||confirm('切换将清除本次修改。已导出需要保存的蓝图吗？')}
async function projects(){
 const list=(await planList()).filter(f=>!/^3[123] /.test(f))
 const sections=categories.map(c=>({...c,items:[]}))
 const custom=[]
 const upgradeFiles=new Set(upgrades.map(item=>item.file))
 const upgradeItems=[]
 for(const item of upgrades){
  if(list.includes(item.file))upgradeItems.push({file:item.file,name:label(item.file),sample:false})
 }
 for(const file of list){
  if(upgradeFiles.has(file))continue
  const record=studies.find(item=>item.file===file)||landmarks.find(item=>item.file===file)
  const section=sections.find(c=>c.id===categoryOf(record)?.id)
  ;(section?.items||custom).push({file,name:label(file),sample:record?.k!=null})
 }
 for(const group of sections)group.items.sort((a,b)=>Number(a.sample)-Number(b.sample))
 sections[3].items.push(...homes)
 if(upgradeItems.length)sections.push({id:'upgrade',label:'升级建筑',items:upgradeItems})
 if(custom.length)sections.push({id:'other',label:'其他',items:custom})
 const options=sections.map(c=>'<option value="'+c.id+'">'+c.label+' · '+c.items.length+'</option>').join('')
 if(!show('projects','建筑蓝图','<select id="projectGroup" aria-label="蓝图分类">'+options+'</select><div id="projectList"></div><hr><button class="wide" id="import">'+ico('folder-open')+'导入本地 .plan</button><button class="wide" id="stash">'+ico('save')+'保存当前草稿 · Ctrl S</button><button class="wide" id="recall">'+ico('history')+'恢复草稿 · '+esc(saved()?.title||'暂无')+'</button><button class="wide" id="empty">'+ico('plus')+'新建空白地台</button><button class="wide" id="refresh">'+ico('refresh-cw')+'重载当前蓝图</button>'))return
 const group=$('#projectGroup')
 const chosen=item=>modelItem?item.type===modelItem.type||item.file&&item.file===modelItem.file:item.file&&source===item.file
 group.value=sections.find(c=>c.items.some(chosen))?.id||sections[0].id
 group.onchange=()=>{
  const entries=sections.find(c=>c.id===group.value).items
  $('#projectList').innerHTML=entries.map((item,i)=>'<button class="wide '+(chosen(item)?'active':'')+'" data-file="'+i+'">'+ico(chosen(item)?'check':'box')+esc(item.name)+(item.sample?'<small>风格小样</small>':'')+'</button>').join('')
  each('[data-file]',b=>b.onclick=async()=>{
   if(!maySwitch())return
   const item=entries[b.dataset.file]
   try{if(item.file)await load(item.file);else await showModel(item)}catch(e){toast(e.message,5000)}
  })
  icons()
 }
 group.onchange()
 $('#stash').onclick=()=>{checkpoint();close()}
 $('#recall').disabled=!saved()
 $('#recall').onclick=async()=>{let d=saved();if(d&&maySwitch())try{plan(await unpack(d),d.title,'')}catch(e){toast('草稿加载失败 · '+e.message)}}
 $('#import').onclick=()=>$('#file').click()
 $('#empty').onclick=()=>{if(maySwitch())plan(Array.from({length:625},(_,n)=>(n%25-12)+' 0 '+(Math.floor(n/25)-12)+' minecraft:grass_block').join('\n'),'新建地台','')}
 $('#refresh').disabled=!source&&!modelItem
 $('#refresh').onclick=()=>{if(maySwitch())modelItem?showModel(modelItem,$('#district').value):load(source)}
}
function range(id,label,min,max,val,unit,fn){
 let box=document.createElement('div')
 box.innerHTML='<label>'+label+'<output>'+val+unit+'</output></label><input aria-label="'+label+'" class="range" id="'+id+'" type="range" min="'+min+'" max="'+max+'" value="'+val+'">'
 panel.append(box);let input=box.querySelector('input');input.oninput=()=>{box.querySelector('output').textContent=input.value+unit;fn(+input.value)}
}
function lights(){
 if(!show('lights','环境光影','<div class="times">'+[['day','晴昼','sun'],['gold','落日','sunset'],['night','月夜','moon-star']].map(([id,n,icon])=>'<button class="'+(S.mode===id?'active':'')+'" data-light="'+id+'"><i class="'+id+'">'+ico(icon)+'</i>'+n+'</button>').join('')+'</div>'))return
 $('#lights').classList.add('active')
 each('[data-light]',b=>b.onclick=()=>{S.light(b.dataset.light);each('[data-light]',t=>t.classList.toggle('active',t===b))})
 range('dir','太阳方位',-180,180,light.dir,'°',n=>S.light(S.mode,{dir:light.dir=n}))
 range('level','光源高度',8,86,light.level,'°',n=>S.light(S.mode,{level:light.level=n}))
 range('power','光照强度',20,180,Math.round(100*light.power),'%',n=>S.light(S.mode,{power:light.power=n/100}))
 let check=document.createElement('label');check.innerHTML='实时阴影<input type="checkbox" '+(light.shadow?'checked':'')+'>';panel.append(check)
 check.querySelector('input').onchange=e=>S.light(S.mode,{shadow:light.shadow=e.target.checked})
}
function floor(){
 if(!show('floor','高度剖切','<p>仅隐藏指定高度以上的方块，导出保留全部楼层。</p>'))return
 let t;range('cut','显示至 Y',y0,y1,Math.min(y1,S.layer()),'',v=>{clearTimeout(t);t=setTimeout(()=>{if(panel.classList.contains('floor'))S.rebuild(v===y1?Infinity:v)},100)})
 let b=document.createElement('button');b.textContent='显示全部';b.className='wide';panel.append(b);b.onclick=()=>{clearTimeout(t);S.rebuild(Infinity);close()}
}
function download(href,suffix){
 let a=document.createElement('a');a.href=href;a.download=title+suffix;a.click()
}
function commit(changes){
 if(!changes.length)return
 for(let [x,y,z,from,to] of changes)S.place(x,y,z,to)
 history.push(changes);if(history.length>80)history.shift();future=[];S.rebuild();update()
}
function back(redo=false){
 const a=redo?future:history,b=redo?history:future,changes=a.pop()
 if(!changes)return
 for(let [x,y,z,from,to] of changes)S.place(x,y,z,redo?to:from)
 b.push(changes);S.rebuild();update()
}
function click(e){
 if(state==='view')return
 const b=S.hit(e);if(!b)return
 if(state==='pick'){hot[slot]=b.id;tray();toast(name(b.id));tool('add');return}
 let end=[b.x,b.y,b.z].map((n,i)=>n+((state==='erase'||e.shiftKey)?0:b.d[i]))
 if(state==='fill'&&!pair){pair=end;$('#hint').textContent='起点 '+end.join(', ')+'　选择第二个角';return}
 let a=pair||end;pair=null;$('#hint').textContent=toolHint
 let lo=a.map((n,i)=>Math.min(n,end[i])),hi=a.map((n,i)=>Math.max(n,end[i]))
 if(hi.reduce((n,h,i)=>n*(h-lo[i]+1),1)>16000)return toast('一次最多填充 16,000 格')
 if(lo[1]<-134||hi[1]>249||lo[0]<-350||hi[0]>350||lo[2]<-350||hi[2]>350)return toast('超过沙盘蓝图范围')
 if(hi[1]>S.layer())return toast('请先调高剖切高度')
 let edits=[],to=state==='erase'||base(hot[slot])==='minecraft:air'?null:hot[slot],size=S.world.size
 for(let x=lo[0];x<=hi[0];x++)for(let y=lo[1];y<=hi[1];y++)for(let z=lo[2];z<=hi[2];z++){
  let from=S.world.get(S.key(x,y,z))?.id
  if(from!==to){edits.push([x,y,z,from,to]);size+=Number(!!to)-Number(!!from)}
 }
 if(size>950000||!size)return toast('沙盘需保留 1 至 950,000 格')
 commit(edits);S.highlight(null)
}
function forgetRoom(url){for(const k of ['room','level','angle'])url.searchParams.delete(k)}
function visitRoom(code,key,level=0,angle=0){
 const group=Object.entries(rooms).filter(([k])=>k.startsWith(code+'-'))
 if(!group.length)return
 const book=$('#houseNo'),storey=$('#storey')
 close();tool('view');$('#walk').hidden=true;$('#readNotice').hidden=true
 $('#roomBar').hidden=false;$('#district').value='room'
 each('[data-view]',b=>b.classList.toggle('active',b.dataset.view==='detail'))
 book.replaceChildren(...group.map(([k,h])=>new Option(h.name+' · '+k,k)))
 book.value=group.some(([k])=>k===key)?key:group[0][0]
 const look=()=>{
  const floor=storey.selectedIndex
  S.interior(rooms[book.value],floor,angle)
  const u=new URL(location)
  for(const k of ['spot','view','step','gate'])u.searchParams.delete(k)
  u.searchParams.set('room',book.value);u.searchParams.set('level',floor);u.searchParams.set('angle',angle)
  window.history.replaceState(null,'',u)
 }
 const change=floor=>{
  storey.replaceChildren(...rooms[book.value].levels.map((title,i)=>new Option((i+1)+'F · '+title,i)))
  storey.selectedIndex=Number.isInteger(floor)&&floor>=0&&floor<storey.length?floor:0
  look()
 }
 angle=[0,1,2].includes(angle)?angle:0
 change(level)
 book.onchange=()=>{angle=0;change(0)}
 storey.onchange=()=>{angle=0;look()}
 $('#turnRoom').onclick=()=>{angle=(angle+1)%3;look()}
 $('#leaveRoom').onclick=()=>$('#home').click()
}
function beginRoute(code,gate=0,step=0){
 $('#roomBar').hidden=true
 const bar=$('#walk'),selector=$('#originGate'),input=$('#pace'),data=routes[code]
 close();tool('view');$('#readNotice').hidden=true
 $('#district').value='walk';bar.hidden=false
 each('[data-view]',b=>b.classList.toggle('active',b.dataset.view==='detail'))
 selector.length=4
 const names=data.names||['南门','西门','北门','东门']
 for(let i=0;i<4;i++)selector.options[i].textContent=names[i]
 selector.add(new Option('步道 · '+data.detour.title,'4'))
 selector.selectedIndex=[0,1,2,3,4].includes(gate)?gate:0
 const branch=()=>selector.selectedIndex===4
 const track=()=>branch()?data.detour.line:data.ways[selector.selectedIndex]
 function move(save=true){
  const line=track(),i=+input.value
  S.onRoad(line,i,data.targets?.[selector.selectedIndex]||(branch()?data.detour.target:data.spring))
  $('#walk span').textContent=code===redwing.code?['王堡','教堂','水磨','烽塔','南岸'][selector.selectedIndex]:code===cascade.code?['王宫','观星台','东岸','修院','码头'][selector.selectedIndex]:branch()?'街区':code===hill.code?'山顶':'市集'
  $('#completed').textContent=Math.round(i*100/(line.length-1))+'%'
  if(save){
   const u=new URL(location)
   forgetRoom(u);u.searchParams.delete('view');u.searchParams.delete('spot')
   u.searchParams.set('gate',selector.selectedIndex);u.searchParams.set('step',i)
   window.history.replaceState(null,'',u)
  }
 }
 function enter(i){input.max=track().length-1;input.value=i||0;move()}
 selector.onchange=()=>enter(0)
 input.oninput=()=>move(false);input.onchange=()=>move()
 $('#advance').onclick=()=>{input.stepUp(5);move()}
 $('#retreat').onclick=()=>{input.stepDown(5);move()}
 $('#leaveWalk').onclick=()=>$('#home').click()
 enter(step)
}
function wire(){
 $('#readNotice').onclick=()=>{
  const id=studies.find(r=>r.file===source)?.code
  if(letters[id])show('bulletin','城中公告',noticeHTML(id))
 }
 if([...marches,logge].find(t=>t.file===source))$('#back').href='./?region='+[...marches,logge].find(t=>t.file===source).code
 $('#gallery').onclick=()=>{if(!maySwitch())return
  if(modelItem){location.href='./?category=building'+(modelItem.oldtown?'&family=oldtown':modelItem.fantasy?'&family=fantasy':'')+'&homes='+$('#district').value+'#model-'+modelItem.type;return}
 const town=studies.find(t=>t.file===source)
 const start=town?.views?.findIndex(([v])=>v==='市集喷泉')??-1
 if(!$('#roomBar').hidden){
  const key=$('#houseNo').value,floor=$('#storey').selectedIndex
  const exact=roomSet.findIndex(([k,j])=>k===key&&j===floor)
  const sameHouse=roomSet.findIndex(([k])=>k===key)
  const similar=roomSet.findIndex(([k])=>rooms[k].type===rooms[key].type)
  location.href='./?inside='+(exact>=0?exact:sameHouse>=0?sameHouse:Math.max(0,similar))+'#rooms'
  return
 }
 const pick=Number($('#district').value)
 if(start>=0 && !$('#walk').hidden){
  location.href='./?life='+town.code+'&scene=' + ($('#originGate').selectedIndex===4?10:9)+'#life';return
 }
 if(start>=0 && pick>=start && pick<start+12){
  location.href='./?region='+town.code+'&life='+town.code+'&scene='+(pick-start)+'#life'
  return
 }
 const place=[...marches,...vale,hill,cascade,redwing,logge].find(t=>t.file===source)
 const url=new URL('./',location)
 if(town)url.searchParams.set('category',categoryOf(town).id)
 if(town?.k!=null)url.hash='sketches'
 if(place){
  url.searchParams.set('region',place.code)
  const at=Number(document.querySelector('#district').value)||0
  const current=new URL(location).searchParams.get('view')
  const special=place.views.findIndex(([v])=>/引航|两岸|湖滨|星穹/.test(v))
  const angle=current!=='detail'?'main':place.keys?(place!==logge&&at===0&&S.mode==='night'?'night':place.keys[at]||'court'):place.code.startsWith('V')?(place.views[at]?.[0]?.match(/南坡麦田|西溪粮田|南门外田庄/)?'farm':'street'):place.scale===2&&at===1?'gate':place.scale===2&&at===special?'land':'court'
  url.searchParams.set('angle',angle)
 }
 location.href=url.href};$('#project').onclick=projects;$('#lights').onclick=lights;$('#floor').onclick=floor
 $('#grid').onclick=e=>S.grid(e.currentTarget.classList.toggle('active'))
 $('#undo').onclick=()=>back();$('#redo').onclick=()=>back(true)
 $('#file').onchange=async e=>{const f=e.target.files[0];if(f&&maySwitch())try{if(f.size>64000000)throw Error('文件超过 64 MB');plan(await f.text(),f.name.split('.')[0],'')}catch(err){toast(err.message,5000)}e.target.value=''}
 $('#save').onclick=()=>{
  let url=URL.createObjectURL(new Blob([serialize()],{type:'text/plain'}))
  download(url,'.plan');setTimeout(()=>URL.revokeObjectURL(url),3000);toast('已导出完整蓝图')
 }
 $('#shot').onclick=()=>download(S.snapshot(),'.png')
 $('#fullscreen').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
 $('#home').onclick=()=>$('[data-view=perspective]').click()
 $('#help').onclick=()=>{if(!show('help','操作帮助','<p>左键拖动旋转，右键拖动平移，滚轮跟随鼠标缩放。R 回到全景。</p><hr><p>B 单击放置，按住 Shift 替换。E 移除，I 吸取当前方块和朝向。F 单击两个角填充长方体。V 返回查看。</p><p>K 打开方块库，数字 1–9 切换方块。Ctrl+Z 撤销，Ctrl+Y 重做。Ctrl+S 保存一份浏览器草稿，新草稿会覆盖旧草稿。</p><p>点击顶部建筑名称切换或导入 .plan。大型聚落请在网页中查看，游戏版沙盘仍有 12 万格和坐标范围限制。网页编辑不会改写存档，离开前请导出。</p><button class="wide" id="forget">清除浏览器材质缓存并重载</button>'))return;$('#forget').onclick=()=>{if(maySwitch())resetAssets().catch(()=>location.reload())}}
 each('[data-mode]',b=>b.onclick=()=>{close();tool(b.dataset.mode)})
 each('[data-view]',b=>b.onclick=()=>{
  const id=studies.find(r=>r.file===source)?.code
  if(modelItem){
   if(['perspective','detail'].includes(b.dataset.view)){close();inspectRoof(b.dataset.view==='perspective'?'front':'eaves');return}
   const u=new URL(location);u.searchParams.delete('pose');window.history.replaceState(null,'',u)
  }
  $('#walk').hidden=true;$('#roomBar').hidden=true
  if(['walk','room'].includes($('#district').value))$('#district').value=''
  const street=id&&b.dataset.view==='detail'
  const spot=Number($('#district').value)||0
  const name=studies.find(r=>r.code===id)?.views?.[spot]?.[0]
  $('#readNotice').hidden=!(street&&letters[id]&&name==='公会公告栏')
  if(panel.classList.contains('bulletin'))close()
  if(street)S.streetView(id,spot);else {S.home(b.dataset.view);$('#district').value=''}
  if(id){
   const url=new URL(location)
   forgetRoom(url);url.searchParams.delete('gate');url.searchParams.delete('step')
   if(street&&spot)url.searchParams.set('spot',spot);else url.searchParams.delete('spot')
   if(street)url.searchParams.set('view','detail');else url.searchParams.delete('view')
   window.history.replaceState(null,'',url)
  }
  each('[data-view]',a=>a.classList.toggle('active',a===b))
 })
 let down,last=0
 canvas.onpointerdown=e=>{if(!panel.hidden){close();down=null;return}down=e.button===0?[e.clientX,e.clientY]:null}
 canvas.addEventListener('pointerup',e=>{if(down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])<4)click(e);down=null})
 canvas.addEventListener('pointermove',e=>{
  if(state==='view'||e.buttons||performance.now()-last<65)return
  last=performance.now();let b=S.hit(e);S.highlight(b)
  if(b&&!pair)$('#hint').textContent=name(b.id)+'　'+[b.x,b.y,b.z].join(' , ')
 })
 canvas.onpointerleave=()=>{S.highlight(null);if(!pair)$('#hint').textContent=toolHint}
 window.addEventListener('keydown',e=>{
  const k=e.key.toLowerCase()
  if(k==='escape'){close();tool('view');return}
  if(/INPUT|SELECT/.test(e.target.tagName))return
  if(e.ctrlKey||e.metaKey){if(k==='s'){e.preventDefault();checkpoint();return}if(['z','y'].includes(k)){e.preventDefault();back(k==='y'||e.shiftKey)}return}
  if(/^[1-9]$/.test(k))$('[data-slot="'+(+k-1)+'"]').click()
  let m={v:'view',e:'erase',i:'pick',b:'add',f:'fill'}[k]
  if(m)tool(m)
  if(k==='k')library();if(k==='g')$('#grid').click();if(k==='r')$('#home').click()
 })
}
try{
 icons();await S.init();tray();wire()
 const params=new URL(location).searchParams
 const sample=studies.find(o=>o.code===(params.get('study')||'G1').replace(/^E/,'G'))
 const model=[...landmarks,...homes].find(a=>String(a.type)===params.get('model'))
 if(model)await showModel(model,params.get('pose'));else await load(sample?.file||(await planList())[0]);
 if(!model&&sample&&params.has('room')&&rooms[params.get('room')]&&params.get('room').startsWith(sample.code+'-'))visitRoom(sample.code,params.get('room'),+params.get('level'),+params.get('angle'))
 if(sample?.views&&params.has('spot'))$('#district').value=params.get('spot')
 if(sample&&params.get('view')==='detail')$('[data-view=detail]').click()
 if(!model&&sample?.keys&&params.get('view')==='top')$('[data-view=top]').click()
 if(!model&&routes[sample?.code]&&params.has('gate'))beginRoute(sample.code,+params.get('gate'),+params.get('step'))
 if(['gold','night'].includes(params.get('time')))S.light(params.get('time'))
 $('#loader').hidden=true
}catch(e){console.error(e);$('#loadStatus').textContent='加载失败 · '+e.message}

