import settlements from './marches.js'
const $=selector=>document.querySelector(selector)
const terrain=[
 ['潮水退到航标塔下，渔舍的木棚里堆着装货用的桶。','首领宅院背靠林坡，向南顺着长屋之间的土道下到码头。','南门外有四条栈桥。顺着灯塔向内看，远处的铜顶高楼就是领主庄园。'],
 ['柴棚收在长檐下，风车立在牧场旁，山坡上留下了一层薄雪。','议事厅与储粮院分占两级台地，山脚靠林带避风。','城墙沿山脊转折。进南门后，沿坡往北能看见庄园的双山墙。'],
 ['两座小木桥连起风车和东岸的院子，沿水走能看到果园。','三座木桥把河道两边的长屋、工坊和田场连在一起。','四座桥通向两岸街区。河道从水门穿过，两侧山坡收窄了城墙的轮廓。'],
 ['绕过湖湾就是红顶凉亭。农家在屋后种了浆果，庄院旁留有小花圃。','住宅和储粮棚围着湖湾展开，西北高处是首领长厅。','红顶庄园在西北坡，低处留给湖岸长亭、果园和药圃。']
]
const labels=['乡绅庄院','首领宅院','领主庄园']
const query=new URLSearchParams(location.search)
const given=settlements.find(x=>x.code===query.get('region'))
let scale=given?.scale??2,region='EFGH'.indexOf(given?.code[0]||'E')
let focus=['main','gate','court','land'].includes(query.get('angle'))?query.get('angle'):'court'
const selector=(el,labels,active,change)=>{
 el.replaceChildren(...labels.map((label,i)=>{
  const b=document.createElement('button')
  b.type='button';b.textContent=label;b.classList.toggle('on',active===i);b.setAttribute('aria-pressed',active===i)
  b.onclick=()=>{change(i);render();el.children[i].focus({preventScroll:true})}
  return b
 }))
}
const setUrl=(code,angle)=>{
 const url=new URL(location)
 url.searchParams.set('region',code);url.searchParams.set('angle',angle);history.replaceState(null,'',url)
}
function render(){
 const group=settlements.filter(e=>e.scale===scale),place=group[region]
 if(!place)return
 const angles=['court','main',...scale===2?['gate','land']:[]]
 if(!angles.includes(focus))focus='court'
 selector($('#scalePick'),['城镇 90 栋','部落 40 栋','村庄 10 栋'],2-scale,i=>scale=2-i)
 const landscape=['灯塔码头','魔法学院','河上石桥','湖滨亭'][region]
 selector($('#shotPick'),[labels[scale],'全境鸟瞰',...scale===2?['南门双塔',landscape]:[]],angles.indexOf(focus),i=>focus=angles[i])
 $('#regionPick').replaceChildren(...group.map(({code,name,region:land,buildings,farms},i)=>{
  const b=document.createElement('button')
  b.className='regionRow';b.setAttribute('aria-pressed',i===region)
  b.innerHTML='<img alt="" src="./'+code+'-main.webp"><span><small>'+land+'</small><strong>'+name+'</strong><em>'+buildings+' 栋 · '+farms+' 片田地</em></span><span class="turn">›</span>'
  b.onclick=()=>{region=i;render();window.dispatchEvent(new CustomEvent("townchange",{detail:group[i].code[0]+"3"}));$('#regionPick').children[i].focus({preventScroll:true})}
  return b
 }))
 const {name,views,code,count}=place
 const spot=focus==='main'?-1:focus==='court'?0:focus==='gate'?1:views.findIndex(([label])=>/引航|两岸|湖滨|星穹/.test(label))
 const url='./studio.html?study='+code+(spot<0?'':'&view=detail&spot='+spot)
 $('#heroLabel').textContent=name
 $('#heroText').textContent=terrain[region][scale]
 $('#heroData').textContent=count.toLocaleString('zh-CN')+' 格'
 $('#focusPic').src='./'+code+'-'+focus+'.webp'
 $('#focusPic').alt=name+' · '+(views[spot]?.[0]||'全境鸟瞰')
 $('#focusLink').href=$('#go3d').href=url
 $('#moreViews').replaceChildren(...views.map(([label],i)=>{
  const a=document.createElement('a')
  a.textContent=label;a.href='./studio.html?study='+code+'&view=detail&spot='+i
  return a
 }))
 setUrl(code,focus)
}
render()

