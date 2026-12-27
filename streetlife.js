import marches from './marches.js'
import vale from './vale.js'
import {letters,noticeHTML} from './bulletins.js'
const $=id=>document.getElementById(id)
const cities=[...marches,...vale].filter(a=>letters[a.code])
const modes=['day','day','night','day','gold','day','day']
const captions=[
 '石阶围出一圈浅池。四面水口下方嵌着海晶灯，天黑后仍能看清池沿。',
 '',
 '入夜后，铜环围着一簇簇紫水晶。最高的晶尖正对环顶的铜针。',
 '棚车旁堆着交错捆扎的麦秆，留下的空地用来装车、过秤。',
 '趁天还亮，先把木料码进檐下。铁砧和淬火槽就放在炉边。',
 '开花的杜鹃叶覆在花架上，药师把水缸放在两排花草之间。',
 '驿站门外有一条长水槽，石柱旁备了干草，方便过路的车夫歇脚。'
]
const params=new URLSearchParams(location.search)
let city=cities.find(a=>a.code===params.get('life'))||cities.find(a=>a.code===params.get('region'))||cities.find(a=>a.code==='G3')
let n=Math.max(0,Math.min(6,parseInt(params.get('scene'),10)||0))
function paint(update){
 const {code,views,name}=city
 const start=views.findIndex(v=>v[0]==='市集喷泉')
 if(start<0){$('life').hidden=true;return}
 const labels=views.slice(start,start+7).map(v=>v[0])
 $('lifeCities').replaceChildren(...cities.map(c=>{
  const b=document.createElement('button');b.textContent=c.name;b.classList.toggle('on',city===c)
  b.setAttribute('aria-pressed',city===c);b.onclick=()=>{city=c;paint(true);$('lifeCities').children[cities.indexOf(c)].focus({preventScroll:true})}
  return b
 }))
 const photo=i=>'./life-'+code+'-'+i+'.webp'
 const url='./studio.html?study='+code+'&view=detail&spot='+(start+n)+'&time='+modes[n]
 $('lifeCover').src=photo(n);$('lifeCover').alt=name+' · '+labels[n]
 $('lifeLink').href=$('lifeEnter').href=url
 $('lifeTitle').textContent=labels[n]
 $('lifeCity').textContent=name+'　/　'+({day:'白昼',gold:'落日',night:'月夜'})[modes[n]]
 $('lifeDesc').textContent=captions[n]
 $('letter').hidden=n!==1
 $('letter').innerHTML=n===1?noticeHTML(code):''
 $('lifeStrip').replaceChildren(...labels.map((label,i)=>{
  const b=document.createElement('button');b.setAttribute('aria-pressed',n===i)
  b.innerHTML='<img alt="" loading="lazy" src="'+photo(i)+'"><span>'+label+'</span>'
  b.onclick=()=>{n=i;paint(true);$('lifeStrip').children[n].focus({preventScroll:true})}
  return b
 }))
 if(update){
  const u=new URL(location);u.searchParams.set('life',code);u.searchParams.set('scene',n);u.hash='life'
  history.replaceState(null,'',u)
 }
}
window.addEventListener('townchange',e=>{
 const next=cities.find(c=>c.code===e.detail)
 if(next){city=next;paint(false)}
})
paint(/^E[123]$/.test(params.get('life')||''))
