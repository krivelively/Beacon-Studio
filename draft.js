// Single local checkpoint. Retain compatibility with existing uncompressed records.
const slot='beacon-studio-pages-v1'
export async function store(title,data){
 const at=Date.now()
 if(data.length<1500000||typeof CompressionStream==='undefined'){
  localStorage.setItem(slot,JSON.stringify({title,data,at}));return
 }
 const stream=new Blob([data]).stream().pipeThrough(new CompressionStream('gzip'))
 const bytes=new Uint8Array(await new Response(stream).arrayBuffer())
 let packed=''
 for(let i=0;i<bytes.length;i+=16384)packed+=String.fromCharCode(...bytes.subarray(i,i+16384))
 localStorage.setItem(slot,JSON.stringify({title,gzip:btoa(packed),at}))
}
export function saved(){
 try{return JSON.parse(localStorage.getItem(slot))}catch{return null}
}
export async function unpack(d){
 if(!d.gzip)return d.data
 const bytes=Uint8Array.from(atob(d.gzip),c=>c.charCodeAt(0))
 return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text()
}
