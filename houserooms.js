import rooms from './rooms.js'
import set from './chambers.js'
import vale from './vale.js'
import marches from './marches.js'
const maps=[...vale,...marches]
const id=n=>document.getElementById(n)
const q=new URLSearchParams(location.search)
const step=(n)=>Math.max(0,Math.min(set.length-1,Number.parseInt(n,10)||0))
let active=step(q.get('inside'))
const num=n=>String(n).padStart(2,'0')
const pic=(n,before=false)=>'./room-'+n+(before?'-before':'')+'.webp'
function view(n,update=true){
 active=(n+set.length)%set.length
 const [key,level,angle,title,name,caption]=set[active],house=rooms[key]
 const place=maps.find(x=>x.code===key.slice(0,2))
 const url='./studio.html?study='+place.code+'&room='+key+'&level='+level+'&angle='+angle+'&time=gold'
 const compare=before=>{
  id('roomPic').src=pic(active,before)
  id('roomPic').alt=place.name+' · '+title+' · '+name+(before?' · 改造前':'')
  for(const b of id('thenNow').children)b.setAttribute('aria-pressed',String((b.id==='roomOld')===before))
 }
 id('thenNow').hidden=false
 id('roomOld').onclick=()=>compare(true)
 id('roomNow').onclick=()=>compare(false)
 compare(false)
 id('roomView').href=id('roomOpen').href=url
 id('roomID').textContent=place.name+'　/　'+title+'　·　'+(level+1)+' 层'
 id('roomName').textContent=name
 id('roomStory').textContent=caption
 id('roomPage').textContent=num(active+1)+' / '+num(set.length)
 id('roomFloor').replaceChildren(...house.levels.map((label,i)=>{
  const link=document.createElement('a')
  link.href='./studio.html?study='+place.code+'&room='+key+'&level='+i+'&time=gold'
  link.classList.toggle('here',level===i)
  link.textContent=(i+1)+'F　'+label
  link.title='在三维沙盘中查看'
  return link
 }))
 ;[...id('roomStrip').children].forEach((b,i)=>b.setAttribute('aria-pressed',String(i===active)))
 if(update){
  const u=new URL(location);u.searchParams.set('inside',active);u.hash='rooms'
  history.replaceState(null,'',u)
 }
}
id('roomStrip').replaceChildren(...set.map(([,l,a,t,n],i)=>{
 const b=document.createElement('button')
 b.title=t+' · '+n
 b.innerHTML='<img loading="lazy" alt="" width="144" height="90" src="'+pic(i)+'"><span>'+n+'</span>'
 b.onclick=()=>view(i)
 return b
}))
id('roomPrev').onclick=()=>view(active-1)
id('roomNext').onclick=()=>view(active+1)
view(active,false)
