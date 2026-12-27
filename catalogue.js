export const categories=[
 {id:'town',label:'城镇',digit:'3',sketch:0},
 {id:'village',label:'村落',digit:'1',sketch:2},
 {id:'tribe',label:'部落',digit:'2',sketch:1},
 {id:'building',label:'单体建筑'}
]
export const landmarks=[
 {type:'S1',file:'01 海风铜钟',name:'海风铜钟',note:'铜绿钟楼 · 檐下货摊'},
 {type:'S2',file:'02 白石瞭望庄园',name:'白石瞭望庄园',note:'白石高墙 · 侧向瞭望廊'}
]
export function categoryOf(item){
 if(!item)return null
 if(item.type!=null || landmarks.some(m=>m.file===item.file))return categories[3]
 return categories.find(c=>item.k!=null?c.sketch===item.k:c.digit===item.code?.[1])
}
