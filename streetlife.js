import marches from './marches.js'
import vale from './vale.js'
import {letters,noticeHTML} from './bulletins.js'
const $=id=>document.getElementById(id)
const cities=[...marches,...vale].filter(a=>letters[a.code])
const modes=['day','day','night','day','gold','day','day','day','day','day','day','day']
const captions=[
 '石阶围出一圈浅池。四面水口下方嵌着海晶灯，天黑后仍能看清池沿。',
 '',
 '入夜后，铜环围着一簇簇紫水晶。最高的晶尖正对环顶的铜针。',
 '棚车旁堆着交错捆扎的麦秆，留下的空地用来装车、过秤。',
 '趁天还亮，先把木料码进檐下。铁砧和淬火槽就放在炉边。',
 '开花的杜鹃叶覆在花架上，药师把水缸放在两排花草之间。',
 '驿站门外有一条长水槽，石柱旁备了干草，方便过路的车夫歇脚。',
 '四条进城路在喷泉旁会合。看石环怎样绕开车道，给遮阳棚下的摊贩留出一圈空地。',
 '',
 '从南门进城。浅色路沿标出车道，灰石支路通向作坊，沿土路拐进去就是民居和田地。'
]
const districts={
 G3:['粮船停在石桥北侧，西岸的木轮带动吊臂。沿岸歇脚的石阶接回桥面，顺着石桥就能走到东岸的秤棚。','从船上看向桥口。棚下的铜秤盘对着河面，后排留给货桶与麦捆，过秤后就能沿西街送进城。'],
 H3:['三座红瓦山墙沿湖堤排开。栈桥正对中间的拱门，刚卸下的瓜果可以从这里搬到两排摊位上。','两排石拱之间留了一条穿廊。瓜果摆上木案，空桶收在柱边，沿廊走到尽头就能回到湖堤。'],
 F3:['翻过北关，山路在上层院子里展开。驮畜分栏歇脚，楼板上存放草料，院心留给车队换装。','落日照到角楼时，草棚先亮起灯。跨过一阶石坎就是成捆的干草，转身便能看见驮畜栏。'],
 V3:['从东门顺着石路往商会走。两边的布棚向外挑出，抬头能看到跨街的蓝金纹章。','入夜后沿反方向看布街。灯笼挂在挑檐下，照着布卷和柜面，正中的车道一直通到东门。']
}
export function initLife(place){
const params=new URLSearchParams(location.search)
let city=cities.find(a=>a.code===place)||cities.find(a=>a.code==='G3')
let n=Math.max(0,Math.min(11,parseInt(params.get('scene')??'10',10)||0))
function paint(update){
 const {code,views,name}=city
 const start=views.findIndex(v=>v[0]==='市集喷泉')
 if(start<0){$('life').hidden=true;return}
 const labels=views.slice(start,start+12).map(v=>v[0])
 $('lifeCities').replaceChildren(...cities.map(c=>{
  const b=document.createElement('button');b.textContent=c.name;b.classList.toggle('on',city===c)
  b.setAttribute('aria-pressed',city===c);b.onclick=()=>{city=c;paint(true);$('lifeCities').children[cities.indexOf(c)].focus({preventScroll:true})}
  return b
 }))
 const time=n===11&&code==='V3'?'night':n===11&&code==='F3'?'gold':modes[n]
 const photo=i=>'./life-'+code+'-'+i+'.webp'
 const url='./studio.html?study='+code+'&view=detail&spot='+(start+n)+'&time='+time
 const compare=before=>{
  $('lifeCover').src=photo(before?'before':n)
  $('lifeCover').alt=name+' · '+labels[n]+(before?' · 改造前':'')
  $('former').setAttribute('aria-pressed',String(before))
  $('currentStreet').setAttribute('aria-pressed',String(!before))
  $('lifeLink').title=before?'进入改造后的三维沙盘':'从这里进入三维沙盘'
 }
 $('lifeCompare').hidden=n!==10
 $('former').onclick=()=>compare(true)
 $('currentStreet').onclick=()=>compare(false)
 compare(false)
 $('lifeLink').href=$('lifeEnter').href=url
 $('lifeTitle').textContent=labels[n]
 $('lifeCity').textContent=name+'　/　'+({day:'白昼',gold:'落日',night:'月夜'})[time]
 $('lifeDesc').textContent=n>=10?districts[code][n-10]:n===8?{
  F3:'原木在山路边分垛码放，坡顶挡雪。木匠在檐下开料，车从长棚前面装货。',
  G3:'浅渠贴着东街走。两处木板把车道接到洗衣台，水缸和晾衣绳留在同一侧。',
  H3:'西道的瓜果摊沿长廊排开，棚架垂下发亮的浆果。摊前的石地留给装卸和挑拣。',
  V3:'染缸安在织机旁，长梁下晾着一排布。走回街口，沿石路可以到商会交货。'
 }[code]:captions[n]
 const gate=n>=10?{G3:1,F3:2,H3:3,V3:3}[code]:0
 $('detour').hidden=n<10
 $('detour').href='./studio.html?study='+code+'&gate=4&time='+time
 $('walkEnter').href='./studio.html?study='+code+'&gate='+gate
 $('walkEnter').textContent='从'+'南西北东'[gate]+'门进城　→'
 $('letter').hidden=n!==1
 $('letter').innerHTML=n===1?noticeHTML(code):''
 $('lifeStrip').replaceChildren(...[10,11,9,7,8,0,1,2,3,4,5,6].map(i=>{
  const label=labels[i]
  const b=document.createElement('button');b.setAttribute('aria-pressed',n===i)
  b.innerHTML='<img alt="" loading="lazy" src="'+photo(i)+'"><span>'+label+'</span>'
  b.onclick=()=>{n=i;paint(true);$('lifeStrip').querySelector('[aria-pressed=true]').focus({preventScroll:true})}
  return b
 }))
 if(update){
  window.dispatchEvent(new CustomEvent('placepick',{detail:code}))
  const u=new URL(location);u.searchParams.set('region',code);u.searchParams.set('life',code);u.searchParams.set('scene',n);u.hash='life'
  history.replaceState(null,'',u)
 }
}
window.addEventListener('townchange',e=>{
 const next=cities.find(c=>c.code===e.detail)
 if(next&&next!==city){city=next;paint(false)}
})
paint(/^E[123]$/.test(params.get('life')||''))

}
