import rooms from './rooms.js'
import set from './chambers.js'
import vale from './vale.js'
import marches from './marches.js'
const maps=[...vale,...marches]
const id=n=>document.getElementById(n)
export function initRooms(digit,place){
const q=new URLSearchParams(location.search)
const ids=set.map((_,i)=>i).filter(i=>set[i][0][1]===digit)
const forPlace=c=>ids.find(i=>set[i][0]===c+'-M')??ids.find(i=>set[i][0].startsWith(c))??ids[0]
const deep=q.has('inside')?Number(q.get('inside')):-1
let active=ids.includes(deep)&&set[deep][0].startsWith(place)?deep:forPlace(place)
id('roomCount').textContent=ids.length+' 组同机位对照'
const num=n=>String(n).padStart(2,'0')
const pic=(n,before=false)=>'./room-'+n+(before?'-before':'')+'.webp'
function view(n,update=true){
 active=n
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
 id('roomPage').textContent=num(ids.indexOf(active)+1)+' / '+num(ids.length)
 id('roomFloor').replaceChildren(...house.levels.map((label,i)=>{
  const link=document.createElement('a')
  link.href='./studio.html?study='+place.code+'&room='+key+'&level='+i+'&time=gold'
  link.classList.toggle('here',level===i)
  link.textContent=(i+1)+'F　'+label
  link.title='在三维沙盘中查看'
  return link
 }))
 ;[...id('roomStrip').children].forEach((b,i)=>b.setAttribute('aria-pressed',String(ids[i]===active)))
 if(update){
  window.dispatchEvent(new CustomEvent('placepick',{detail:place.code}))
  const u=new URL(location);u.searchParams.set('inside',active);u.searchParams.set('region',place.code);u.hash='rooms'
  history.replaceState(null,'',u)
 }
}
id('roomStrip').replaceChildren(...ids.map(i=>{
 const [key,,,t,n]=set[i]
 const b=document.createElement('button')
 b.dataset.index=i;b.title=maps.find(m=>m.code===key.slice(0,2)).name+' · '+t+' · '+n
 b.innerHTML='<img loading="lazy" alt="" width="144" height="90" src="'+pic(i)+'"><span>'+n+'</span>'
 b.onclick=()=>view(i)
 return b
}))
const step=delta=>view(ids[(ids.indexOf(active)+delta+ids.length)%ids.length])
id('roomPrev').onclick=()=>step(-1)
id('roomNext').onclick=()=>step(1)
const estates=ids.filter(i=>set[i][0].endsWith('-M'))
id('estateJump').href='?inside='+estates[0]+'#rooms'
id('estateJump').onclick=e=>{e.preventDefault();view(estates[(estates.indexOf(active)+1)%estates.length])}
window.addEventListener('townchange',e=>{
 if(!set[active][0].startsWith(e.detail))view(forPlace(e.detail),false)
})
view(active,false)
}
