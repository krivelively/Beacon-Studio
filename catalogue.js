export const categories=[
 {id:'town',label:'城镇',digit:'3',sketch:0},
 {id:'village',label:'村落',digit:'1',sketch:2},
 {id:'tribe',label:'部落',digit:'2',sketch:1},
 {id:'building',label:'单体建筑'}
]
export const landmarks=[
 {type:'S6',file:'06 灰炉锻坊',name:'灰炉锻坊',oldtown:true,note:'烟熏砖炉 · 吊臂与敞棚铁砧',poses:{
  front:[0,13,0,33,13,66],eaves:[1,9,7,18,2,30,52],rear:[0,13,0,-38,23,-56],tiles:[-6,21,-1,32,17,28,44]}},
 {type:'S7',file:'07 苔石书院',name:'苔石书院',oldtown:true,note:'扶壁长窗 · 螺塔与铜绿檐口',poses:{
  front:[0,19,0,26,14,83],eaves:[-4,14,6,8,-3,27,54],rear:[0,19,0,-46,28,-68],tiles:[-2,28,-2,17,22,40,44]}},
 {type:'S8',file:'08 旧桶酒馆',name:'旧桶酒馆',oldtown:true,note:'红褐陶瓦 · 悬挑山墙与木廊',poses:{
  front:[0,14,0,35,15,65],eaves:[-4,9,11,14,1,30,53],rear:[0,14,0,-36,22,-61],tiles:[0,22,0,26,19,34,43]}},
 {type:'S1',file:'01 海风铜钟',name:'海风铜钟',note:'铜绿钟楼 · 檐下货摊'},
 {type:'S2',file:'02 白石瞭望庄园',name:'白石瞭望庄园',note:'白石高墙 · 侧向瞭望廊'},
 {type:'S3',file:'03 星砂调合屋',name:'星砂调合屋',fantasy:true,note:'垂星帽檐 · 铜骨温室',poses:{
  front:[-1,17,0,25,15,68],eaves:[-4,9,9,8,-4,22,55],rear:[-1,18,0,-42,22,-58]}},
 {type:'S4',file:'04 风见云驿',name:'风见云驿',fantasy:true,note:'十字布帆 · 浮岛泊台',poses:{
  front:[3,14,2,25,15,86],eaves:[0,10,9,8,-6,28,55],rear:[3,14,0,-42,27,-77]}},
 {type:'S5',file:'05 宵樱汤宿',name:'宵樱汤宿',fantasy:true,note:'重檐望楼 · 樱下汤池',poses:{
  front:[0,16,1,34,18,76],eaves:[-3,10,7,10,-6,19,58],rear:[0,16,1,-42,24,-74]}}
]
export function categoryOf(item){
 if(!item)return null
 if(item.type!=null || landmarks.some(m=>m.file===item.file))return categories[3]
 return categories.find(c=>item.k!=null?c.sketch===item.k:c.digit===item.code?.[1])
}
