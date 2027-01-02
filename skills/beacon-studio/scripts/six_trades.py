"""Six freestanding building studies for the Beacon sandbox. Positive Z faces the visitor."""
from fantasy import *
from math import pi,sqrt,ceil
import json
S=(-1,1)
doors=[]
dark='stripped_dark_oak_wood'; fir='spruce_planks'; elm='stripped_oak_wood'
jade='waxed_weathered_cut_copper'; brass='waxed_exposed_cut_copper';pine='dark_prismarine'
slate='deepslate_tile';clay='brick';lime='mushroom_stem';marble='smooth_quartz';green='green_terracotta'
mortar=['stone_bricks']*7+['tuff_bricks','andesite','cracked_stone_bricks']
base={'deepslate_tile':'deepslate_tiles','deepslate_brick':'deepslate_bricks','spruce':fir,'dark_oak':'dark_oak_planks','mangrove':'mangrove_planks','brick':'bricks','tuff_brick':'tuff_bricks','stone_brick':stone,'mud_brick':'mud_bricks','oak':'oak_planks'}
def full(v):return base.get(v,v)
def woodbeam(a,y,b,X,Z,k=oak):box(a,y,b,X,y,Z,k)
def straight(x,y,z,X,Y,Z,k):line((x,y,z),(X,Y,Z),k)
def tilewall(x,y,z,X,Y,Z):
 for a in I(x,X):
  for c in I(z,Z):
   for t in I(y,Y):p(a,t,c,pick(mortar))
def lampbox(x,y,z):
 p(x,y,z,lamp);p(x,y+1,z,slab('dark_oak'));p(x,y-1,z,slab('dark_oak',True))
def leaves_at(x,y,z,flower=False):
 p(x,y,z,leaves('flowering_azalea' if flower else 'azalea'))
def planter(x,y,z,n):
 for i in R(n):
  p(x+i,y,z,slab('spruce',True));leaves_at(x+i,y+1,z,i%3==0)
def path(x,z,end,w=2):
 for a in I(z,end):
  for u in R(w):
   if (x+u,0,a) in B:p(x+u,0,a,pick(['andesite','stone','polished_andesite','andesite'] if abs(u)<w else ['stone_bricks','tuff_bricks']))
def terrace(cx,cz,w,d,y):
 for x in R(w):
  for z in R(d):
   a=cx+x;c=cz+z
   tilewall(a,0,c,a,y,c)
   if max(abs(x)-w,abs(z)-d)==0:p(a,y,c,'polished_andesite')
def steps(x,z,h,w=2,k='stone_brick',y=0):
 for t in range(h):
  for u in R(w):
   a=x+u;b=z+h-t
   if t:post(a,y+1,b,y+t,full(k))
   p(a,y+t+1,b,stair(k,2))
  for s in S:
   a=x+s*(w+1);post(a,y+1,b,y+t+1,full(k))
   p(a,y+t+2,b,'lantern' if t in (0,h-1) else slab(k))
def entry(x,y,z,style='spruce',depth=1):
 # Recessed opening with a two-block ground approach and a lit transom.
 for j in I(-2,depth):box(x,y+1,z+j,x,y+3,z+j,None)
 door(x,y+1,z,0,style);p(x,y+3,z,lamp)
 for s in S:
  post(x+s,y+1,z,y+3,dark);p(x+s,y+3,z+1,stair('spruce',2,True))
 woodbeam(x-2,y+4,z+1,x+2,z+1)
 doors.append((x,y,z))
def pier(x,y,z,H,k=dark):
 post(x,y+1,z,H,k);p(x,y+1,z,'polished_tuff');p(x,H,z,oak)
def pane(x,y,z,w,h,r=0,frame=oak):
 def at(i,t,b,k):
  dx,dz=rot(i,b,r);p(x+dx,y+t,z+dz,k)
 for i in R(w):
  for t in range(h):
   at(i,t,0,'light_gray_stained_glass' if (x+z)%3==0 else lamp if t==h-1 else 'brown_stained_glass')
   if w and not i:at(i,t,1,'spruce_fence')
  at(i,-1,1,slab('spruce',True));at(i,h,1,stair('spruce',r+2,True))
 for i in (-w-1,w+1):
  for t in range(h):at(i,t,1,frame+'_trapdoor[facing='+az[(r+2)%4]+',open=true]' if frame in ['spruce','mangrove','dark_oak'] else frame)
def timber(cx,cz,w,d,y,n,skin=cream,beam=dark):
 for lev in range(n):
  H=y+lev*6
  box(cx-w,H,cz-d,cx+w,H,cz+d,fir)
  for r in range(4):
   a,b=(w,d) if not r%2 else (d,w)
   def f(i,t,j,k):
    u,v=rot(i,b+j,r);p(cx+u,H+t,cz+v,k)
   for i in R(a):
    col=abs(i) in (a,0) or abs(i)==4 and a>=7
    f(i,0,0,beam)
    for t in I(1,5):f(i,t,0,beam if col else skin if lev or t>1 else pick(mortar))
    if col:
     f(i,5,1,stair('dark_oak',r+2,True));f(i,6,1,oak)
    elif abs(i) in (a-1,1):f(i,5,0,oak)
   for u in (-a+2,a-2):
    dx,dz=rot(u,b,r);pane(cx+dx,H+2,cz+dz,0,3,r,'spruce')
   if lev:
    for s in S:
     for m in I(1,min(3,a-3)):f(s*m,m,0,beam)
 box(cx-w,y+6*n,cz-d,cx+w,y+6*n,cz+d,beam)
def glaze(u,v,seed):
 # Broad patches separated by a few individual replacement tiles. Don't advance the garden RNG.
 return sin(.81*u+.35*v+seed)+.8*cos(.64*v-.28*u+seed)+.46*sin(4.1*u-8.7*v)
def roofmix(k,a,b,seed):
 shade=glaze(a,b,seed)
 if k=='brick':
  return 'granite' if shade>1.0 else 'polished_granite' if shade<-.92 else k
 if k==slate:return 'deepslate_brick' if shade<-.65 else 'polished_deepslate' if shade>1.3 else k
 if k=='tuff_brick':return 'polished_tuff' if shade<-.42 else 'stone_brick' if shade>1.3 else k
 if k=='mud_brick':return 'polished_granite' if shade>1.1 else k
 return k
def gable(cx,cz,w,d,e,height,material,wall=cream,trim='dark_oak',r=0,closed=True):
 def put(i,h,j,k):
  u,v=rot(i,j,r);p(cx+u,h,cz+v,k)
 def roof(u):return e+1+round(height*((w+2-abs(u))/(w+2))**1.18)
 ridge={'brick':'polished_granite','tuff_brick':'polished_deepslate','mud_brick':'mud_brick'}.get(material,'deepslate_brick')
 for i in R(w+2):
  h=roof(i);face=r+(1 if i>0 else 3)
  if closed and abs(i)<=w:
   for s in S:
    for t in I(e,h-1):
     k=dark if not i or t==e or t-e==w-abs(i)+1 else wall
     if abs(i)==1 and e+2<=t<=e+4:k=lamp if t==e+4 else 'brown_stained_glass'
     put(i,t,d*s,k)
    if abs(i)<=2:put(i,e+1,s*(d+1),oak)
  for j in R(d+2):
   edge=abs(j)==d+2
   k=trim if edge else roofmix(material,i,j,cx+cz)
   if not edge and abs(i)==w+2:k=ridge
   if not edge and abs(j)==d+1 and w>=5:k=ridge
   if edge:
    put(i,h-1,j,stair(trim,face,True) if i else full(trim))
    if abs(i) in (0,w+2,w//2+1):put(i,h-2,j,oak)
   else:put(i,h-1,j,oak if abs(i)<w+2 or j%3==0 else slab('dark_oak',True))
   if i:
    top=roof(abs(i)-1)
    for t in range(h,top):put(i,t,j,full(k))
    put(i,top,j,stair(k,face))
    if r==1 and material==slate and abs(i)>2 and abs(j)<d+1 and glaze(i*.73,j*.67,6)>.62:
     put(i,top,j,'snow[layers='+str(3+(i+j)%5)+']')
   else:
    put(0,h,j,full(trim) if edge else full(ridge))
    put(0,h+1,j,slab(ridge) if abs(j)<d+1 else full(trim))
   if abs(i)==w+2 and w>=4 and abs(j)<=d:
    side=1 if i>0 else -1
    put(i+side,e,j,slab('dark_oak',True))
    if j%3==0:
     put(i,e-1,j,stair('spruce',face,True))
     put(i-side,e-1,j,dark)
 for s in S:
  y=roof(0)+1;end=(d+2)*s
  put(0,y+1,end,slab(ridge))
  if w>=5:
   put(0,y+1,end,full(ridge))
   put(0,y+2,end,slab('stone_brick'))
   put(0,y-2,end+s,stair(trim,r+(2 if s>0 else 0),True))
   for a in S:
    put(a*(w+2),e,end+s,slab(trim,True))
    put(a*(w+1),e-1,end,stair(trim,r+(1 if a>0 else 3),True))
    if closed:
     for i in range(2,w):
      t=roof(i)-2
      if t>e:put(a*i,t,s*(d+1),oak)
     put(a,e+1,s*(d+1),slab('spruce',True))
def mill_dormer(z):
 # White gable inset between a pair of timber cheeks, with a projecting sill.
 for a in R(2):
  y=22-abs(a)
  for x in I(0,5):
   if abs(a)<2:
    post(x,17,z+a,y-1,lime if a==0 else dark)
   p(x,y,z+a,full(slate) if x!=5 else dark)
   p(x,y+1,z+a,stair('deepslate_brick' if x!=5 else 'spruce',2 if a>0 else 0) if a else slab('deepslate_brick'))
   if abs(a)==2:p(x,y-1,z+a,slab('spruce',True))
 for s in S:
  post(4,18,z+s,19,lime)
  post(5,17,z+s,19,oak)
 post(5,17,z,19,'light_gray_stained_glass')
 p(6,18,z,'spruce_trapdoor[half=top]')
 p(5,20,z,lamp)
 for i in R(1):
  p(6,16,z+i,slab('spruce',True))
  p(5,16,z+i,oak)
  if i:post(6,17,z+i,19,'dark_oak_trapdoor[facing=west,open=true]')
 p(6,21,z,stair('dark_oak',1,True))
def stack(x,y,z,h):
 for t in I(y,h):
  box(x,t,z,x+1,t,z+1,'bricks' if t not in (h,h-3) else 'polished_tuff')
 for a in (x,x+1):
  for b in (z,z+1):p(a,h+1,b,slab('brick'))
  p(a,h+1,z+(a-x),'brick_wall')
  p(a,h+2,z+(a-x),slab('polished_tuff'))
 for s in S:
  for v in (z,z+1):p(x+(2 if s>0 else -1),h-1,v,stair('brick',1 if s>0 else 3,True))
def conifer(x,z,h):
 post(x,1,z,h,'spruce_log')
 for y in range(3,h+2):
  r=round((h+1-y)*.26+.3)
  for i in R(r):
   for j in R(r):
    if i==j==0 and y<=h:continue
    if hypot(i,j)<r+(0.4 if (y%3) else -.6) or i==j==0:
     if (x+i,y,z+j) not in B:p(x+i,y,z+j,leaves('spruce'))
def channel(a,b,z0,z1,y=-1):
 for x in I(a,b):
  for z in I(z0,z1):
   if (x,0,z) not in B:continue
   p(x,0,z,None);p(x,-1,z,'water');p(x,-2,z,'tuff');p(x,-3,z,'stone')
   if x in (a,b):p(x,-1,z,'tuff_bricks');p(x,0,z,stone)
def mill():
 island(0,0,25,21,4);channel(6,16,-23,23)
 timber(-3,-2,7,7,0,2,lime);gable(-3,-2,7,7,12,13,'brick',lime)
 timber(-12,1,4,6,0,1,'white_terracotta');gable(-12,1,4,6,6,7,'mud_brick','white_terracotta')
 # Paired dormers over the waterwheel break the deep clay slope.
 for z in (-6,2):mill_dormer(z)
 stack(-8,12,-5,27);entry(-3,0,5);path(-3,6,21)
 # Grain hoist and forward loft, with a split plank hatch.
 for x in I(-5,-1):
  post(x,13,6,18,dark if x in (-5,-1) else fir)
  p(x,12,7,oak)
 for x in (-5,-1):post(x,13,7,18,dark)
 gable(-3,5,2,2,18,4,'brick',lime)
 woodbeam(-3,18,5,-3,12,dark);hang(-3,17,12,3)
 for s in S:
  planter(-3+5*s,7,6,1)
  straight(-3+2*s,9,6,-3+2*s,12,8,oak)
 # Overshot wheel. Two bands, a through-axle and timber scoops over the leat.
 box(3,5,-2,14,6,-1,dark)
 for x in (8,13):
  for j in range(8):
   a=j*pi/4;straight(x,6,-1,x,6+round(6*cos(a)),-1+round(6*sin(a)),oak)
  for u in R(7):
   for v in R(7):
    q=hypot(u,v)
    if 5.7<=q<7.15:p(x,6+v,u-1,'dark_oak_planks' if q>6 else elm)
    if q<1.6:p(x,6+v,u-1,brass)
 for j in range(20):
  a=j*pi/10
  for u in [6.4,7.3]:
   y=6+round(u*cos(a));z=-1+round(u*sin(a))
   woodbeam(8,y,z,13,z,oak if j%2 else fir)
 for j in range(8):
  a=j*pi/4;straight(14,6,-1,14,6+round(6*cos(a)),-1+round(6*sin(a)),dark)
 for z in R(7):
  for y in R(7):
   if 5.65<=hypot(y,z)<6.7:p(14,6+y,z-1,dark)
   if hypot(y,z)<1.65:p(14,6+y,z-1,brass)
 p(15,6,-1,'polished_tuff')
 for z in (-12,-6,0):
  for x in (7,14):
   if z==-12 or x==7:post(x,-1,z,14 if z<0 else 5,dark)
 box(7,14,-14,13,14,-3,oak);box(8,15,-14,12,15,-3,'water')
 for x in (7,13):woodbeam(x,15,-14,x,-3,fir)
 # Enclosed header and a spill lip, with a braced raised trough.
 woodbeam(7,15,-15,13,-15,oak)
 for x in (7,13):
  for z in (-12,-9):
   post(x,-2,z,14,dark)
   straight(x,10,z,x,14,z+4,oak)
  woodbeam(x,13,-14,x,-3,dark)
 for x in I(8,12):p(x,15,-3,slab('spruce',True))
 for z in (10,14):
  for x in (6,11,16):post(x,-1,z,2,oak);p(x,3,z,'lantern')
  box(6,1,z,16,1,z,'spruce_fence')
 box(6,0,10,16,0,14,fir)
 for x in (-12,-9,1,3):
  p(x,1,8,'hay_block');p(x,1,9,'hay_block');p(x,2,8,'hay_block')
 for x,z in [(-19,-4),(-18,9),(17,-11)]:conifer(x,z,pick([9,11,14]))
 for x in (-6,0):lampstand(x,1,10)

def hip(x,z,w,d,e,k,edge='stone_brick',rise=1):
 # Half-step terracotta courses, raised ridge caps over all four hips, and corbels under the edge.
 greenroof=k==pine
 cap='waxed_weathered_cut_copper' if greenroof else 'polished_granite'
 for a in R(w):
  for c in R(d):
   da=w-abs(a);dc=d-abs(c);q=min(da,dc);X=x+a;Z=z+c
   ridge=da==dc or q==min(w,d)
   v=e+q//rise
   face=(1 if a>0 else 3) if da<dc else (2 if c>0 else 0)
   tilek=roofmix(k,a,c,x-z)
   if k=='polished_granite' and q in (1,3):tilek='brick'
   if q==0:
    p(X,e-1,Z,stair(edge,face,True) if not ridge else full(edge))
    p(X,e,Z,slab(k))
    if (a if dc==0 else c)%3==0 or ridge:p(X,e-2,Z,stair(edge if greenroof else 'spruce',face,True))
    if da*dc==0 and da!=dc:
     ux,uz=rot(0,-1,face)
     p(X+ux,e-1,Z+uz,slab('dark_prismarine' if greenroof else 'granite',True))
   else:
    p(X,v-1,Z,full(tilek))
    if q%rise or rise==1:p(X,v,Z,full(tilek))
    else:p(X,v,Z,slab(tilek))
   if ridge:
    p(X,v,Z,full(cap))
    if q%rise or rise==1:p(X,v+1,Z,slab(cap))
    if da==dc and q==min(w,d):
     p(X,v+1,Z,full(cap));p(X,v+2,Z,slab(cap))
def chimney_pots(x,z,y):
 for i in (0,1):
  post(x+i,y-3,z,y+1,'bricks' if i else 'granite')
  p(x+i,y+1,z,'polished_granite')
  p(x+i,y+2,z,'mud_brick_wall')
  p(x+i,y+3,z,slab('brick'))
 for j in S:
  for i in (0,1):p(x+i,y,z+j,stair('brick',2 if j>0 else 0,True))
def loggia(x,z,span,num,bottom,top,material=cream,basek='polished_diorite'):
 for j in range(num*span+1):
  a=x+j;m=min(j%span,span-j%span)
  if not m:
   post(a,bottom,z,top,material)
   for t in [bottom,top-2]:
    p(a,t,z,basek);p(a,t,z+1,slab('smooth_sandstone',True))
  elif m==1:
   p(a,top-2,z,stair('smooth_sandstone',1 if j%span==1 else 3,True))
   p(a,top-1,z,material)
  p(a,top,z,material);p(a,top,z+1,slab('smooth_sandstone',True))
def dye():
 island(0,0,26,22,4)
 terrace(-1,0,16,11,0)
 for x in I(-15,14):
  for z in I(-10,11):
   p(x,0,z,('polished_granite' if x%5==0 or z%5==0 else pick(['smooth_sandstone','sandstone','smooth_sandstone','cut_sandstone'])))
 # Three storey covered street and the ochre return.
 for a,c,w,d,h,colour in [(-2,-5,12,5,16,'white_terracotta'),(-11,3,4,7,12,'terracotta')]:
  for x in I(a-w,a+w):
   for z in I(c-d,c+d):
    if abs(x-a)==w or abs(z-c)==d:
     for y in I(1,h):
      p(x,y,z,cream if y in (1,6,12,h) or abs(x-a)==w and abs(z-c)==d else colour)
    for y in (6,h):p(x,y,z,fir)
  hip(a,c,w+1,d+1,h+2,'brick','smooth_sandstone',2)
 chimney_pots(-10,-6,22)
 chimney_pots(4,-7,21)
 chimney_pots(-13,5,17)
 # Shallow louvred vents with rounded brick hoods on the street slope.
 for x in (-7,0):
  for a in R(1):
   post(x+a,18,-1,20,'smooth_sandstone' if a else dark)
   p(x+a,21,-1,stair('brick',1 if a>0 else 3) if a else 'bricks')
   p(x+a,20,0,slab('granite',True))
   if not a:p(x,22,-1,slab('polished_granite'));p(x,19,-1,'spruce_trapdoor[facing=north,open=true]')
 for x in [-12,-7,-2,3,8]:
  for y in (8,13):pane(x,y,0,1,2,0,'spruce')
  pane(x,8,-10,1,3,2,'dark_oak')
  pane(x,13,-10,0,2,2,'spruce')
  pane(x,2,-10,0,3,2,'spruce')
  planter(x,1,-11,1)
 for x in (-14,-9,-4,1,6):
  post(x,1,-11,6,'smooth_sandstone')
  p(x,5,-12,stair('smooth_sandstone',0,True))
 woodbeam(-14,6,-12,7,-12,oak)
 for x in range(-14,8):
  p(x,6,-11,slab('spruce',True))
  if x%3:leaves_at(x,7,-12,x%2==1)
 for z in (2,7):pane(-7,8,z,1,3,3,'mangrove')
 loggia(-7,4,5,3,1,6,marble)
 box(-7,6,0,8,6,4,'smooth_sandstone')
 for x in I(-7,8):
  p(x,7,4,'sandstone_wall' if (x+7)%5 else 'smooth_sandstone');p(x,8,4,slab('smooth_sandstone'))
 for x in (-5,0,5):
  hang(x,5,3);box(x-1,1,0,x+1,4,0,None)
 for x in (-6,6):
  box(x,1,-8,x+1,2,-6,'bookshelf')
 entry(0,0,0,'dark_oak')
 # Side campanile with an open double bell arch.
 tilewall(9,1,-9,15,4,-3)
 for y in I(5,24):
  for x in I(9,15):
   for z in I(-9,-3):
    if x in (9,15) or z in (-9,-3):
     if y<=17 or x in (9,15) and z in (-9,-3) or y>=23:p(x,y,z,cream if (x+z)%2 or y>=17 else 'smooth_sandstone')
 for y in (16,23):
  box(8,y,-10,16,y,-2,'smooth_sandstone')
 for x in (10,14):post(x,18,-4,22,'sandstone_wall')
 post(12,21,-6,22,chain);box(11,19,-7,13,20,-5,'yellow_terracotta');p(12,18,-6,brass)
 hip(12,-6,4,4,25,'polished_granite','smooth_sandstone')
 p(12,29,-6,'polished_granite');p(12,30,-6,brass);p(12,31,-6,'granite_wall');p(12,32,-6,'lightning_rod')
 # Bolts of cloth suspended in pairs, and open vats with dyed water below.
 for x in [-15,-7]:post(x,1,12,11,oak)
 for x in I(-15,-7):p(x,10,12,oak)
 for j,k in enumerate(['cyan_terracotta','red_terracotta','yellow_terracotta']):
  for x in [-14+3*j,-13+3*j]:
   post(x,4+j,12,9,k);p(x,5+j,12,'white_wool')
 for x in (7,12):
  for z in (7,12):
   box(x-1,1,z-1,x+1,1,z+1,fir);p(x,1,z,'water')
   for i in S:p(x+i,2,z,'spruce_trapdoor[half=bottom]')
 for x in (-5,0,5):
  for i in R(1):
   p(x+i,7,5,'green_terracotta' if abs(i) else 'white_terracotta')
   leaves_at(x+i,8,5,i==0)
 for z in (3,8):pane(-15,6,z,1,3,1,'spruce')
 pane(-11,6,10,1,3,0,'dark_oak')
 for y in (6,12):
  pane(12,y,-3,0,3,0,'spruce')
  pane(15,y,-6,0,3,3,'spruce')
 for x in (12,15):
  for z in (1,4,8):p(x,1,z,'loom')
 for x,z in [(16,-6),(-18,2),(17,5),(-14,-12)]:
  post(x,1,z,6,oak);clump(x,8,z,2,6,2,leaves('spruce'))
 path(0,5,22,1)
 for x in (-14,-8):planter(x,1,11,1)
 for x in (-3,4):lampstand(x,1,14,2)
def snow():
 island(0,0,24,21,5)
 # Stone steps and a rough boulder skirt cut into a snow-covered knoll.
 for x in R(16):
  for z in R(14):
   y=min(5,round(1+min(16-abs(x),14-abs(z))*.85+sin(x*.65+z)*.82))
   if y>0:tilewall(x,1,z,x,y,z);p(x,y,z,'snow_block')
 terrace(0,-2,12,9,5)
 box(-4,1,8,4,17,16,None);steps(0,7,5,2);path(0,13,21)
 timber(0,-2,10,7,5,1,'spruce_planks',dark)
 gable(0,-2,7,10,11,9,slate,fir,'spruce',1)
 # Separate deep entry hood with crossed ridge horns and carved uprights.
 for x in [-4,4]:pier(x,5,7,13);woodbeam(x,13,7,x,8);hang(x,12,8,2)
 gable(0,6,4,2,12,7,'spruce','stripped_spruce_wood',slate)
 for s in S:straight(0,19,10,3*s,23,10,oak)
 box(-2,6,5,2,9,8,None);entry(0,5,5,'spruce',3)
 for x in (-8,8):pane(x,7,5,1,3,0,'spruce')
 # Stave tower penetrates the longhouse roof. Open beacon chamber and two tiers.
 for y in range(13,26):
  for i in R(4):
   for j in R(4):
    if max(abs(i),abs(j))==4:p(i,y,j-3,oak if i%4==0 and j%4==0 else fir)
 for r in range(4):
  for a in (-2,2):
   x,z=rot(a,4,r);pane(x,21,z-3,0,3,r,'dark_oak')
 for x in (-6,6):pane(x,7,-9,1,3,2,'spruce')
 for s in S:
  post(s*2,6,-10,11,dark)
  straight(s*2,9,-10,s*2,11,-12,oak)
 box(-3,11,-12,3,11,-9,fir)
 for i in (-1,0,1):post(i,6,-10,8,'spruce_log')
 for x in (-10,10):
  for j in (-4,0,4):pane(x,13,j-2,0,2,1 if x<0 else 3,'spruce')
 # The lookout changes from a square gallery to a steep octagonal spire.
 for y,w in [(23,7),(31,7)]:
  high=y==31
  def roofdist(i,j):
   return max(abs(i),abs(j),(abs(i)+abs(j))*.68 if high else (abs(i)+abs(j))*.56)
  def top(i,j):
   q=max(0,w-roofdist(i,j))
   return y+round((q*.58+.157*q*q) if high else q*.93)
  for i in R(w):
   for j in R(w):
    a,b=sorted((abs(i),abs(j)))
    dist=roofdist(i,j)
    if dist>w+.12 or (not high and b<4):continue
    h=top(i,j)
    lower=min(top(i+u,j+v) for u,v in ((-1,0),(1,0),(0,1),(0,-1)))
    rib=(a==0 or (a==b and not high) or (a==round(b*.44) and high))
    edge=dist>w-.88
    side=(1 if i>0 else 3) if abs(i)>abs(j) else (2 if j>0 else 0)
    k='polished_deepslate' if rib else roofmix(slate,i,j,y)
    if edge:
     p(i,h-1,j-3,stair('dark_oak',side,True))
     if a%3==1:p(i,h-2,j-3,stair('spruce',side,True))
    else:p(i,lower-1,j-3,dark)
    post(i,lower,j-3,h,full(k))
    if edge and a==0:p(i,h,j-3,'stripped_spruce_wood')
    if rib and b:
     p(i,h+1,j-3,slab('deepslate_brick') if not edge else slab('spruce'))
    elif b>0 and (i+1.4*j+3.3*glaze(i,j,12)>5 or i<-3 and j>0 and glaze(i,j,2)>.6):
     p(i,h+1,j-3,'snow[layers='+str(2+(i+j)%4)+']')
    elif b and not edge:p(i,h+1,j-3,stair(k,side))
  for r in range(4):
   for i in (-4,4):
    u,v=rot(i,4,r);dx,dz=rot(0,2,r)
    straight(u,y-3,v-3,u+dx,y-1,v+dz-3,oak)
    p(u+dx,y,v+dz-3,dark)
   for i in (-2,2):
    u,v=rot(i,5,r)
    p(u,y-1,v-3,'spruce_planks')
    p(u,y,v-3,'spruce_planks')
    if high:hang(u,y-2,v-3,1)
 box(-4,26,-7,4,26,1,oak)
 for i in (-4,4):
  for j in (-4,4):post(i,27,j-3,31,dark)
 for i in R(4):
  for j in R(4):
   if max(abs(i),abs(j))==4 and (i,j)!=(0,4):p(i,27,j-3,'spruce_fence')
 box(-1,27,-4,1,29,-2,'shroomlight')
 for x in (-2,2):
  for z in (-5,-1):post(x,27,z,35,'dark_oak_fence')
 post(0,43,-3,47,'spruce_fence');p(0,43,-3,brass)
 for x in range(1,7):p(x,47-x//4,-3,'red_terracotta');p(x,46-x//4,-3,'red_terracotta')
 for x,z,h in [(-18,-5,18),(17,2,12),(-12,14,10),(12,14,7),(14,-12,15),(-6,-15,16)]:conifer(x,z,h)
 for (x,y,z),k in list(B.items()):
  if k.startswith('snow[') and '_stairs' in B.get((x,y-1,z),''):
   p(x,y,z,None);continue
  if (x,y+1,z) in B:continue
  if k in ('grass_block','moss_block') or 'spruce_leaves' in k or k in (tile,'dark_oak_wood') and y<22 and rng.random()<.6:p(x,y+1,z,'snow')

def pagoda(w,d,e,mat):
 # Half-block heights keep the bell cast shallow at the eave and steepen it near the ridge.
 upper=mat==slate
 def profile(a,b):
  t=min(a,b)
  return round(.42*t+(.185 if upper else .109)*t*t+.54*max(0,3-a)*max(0,3-b))
 for x in R(w):
  for z in R(d):
   a,b=w-abs(x),d-abs(z);v=min(a,b)
   step=profile(a,b)
   h=e+step//2
   face=(1 if x>0 else 3) if a<b else (2 if z>0 else 0)
   seam=a==b or v==d
   k=slate if upper else pine
   if upper and v in (1,4):k='deepslate_brick'
   if v==0:
    # Thin stone drip course with individual wooden rafter ends and lacquered return.
    p(x,h-1,z,stair('dark_oak',face,True) if (x+z)%2 else slab('spruce',True))
    p(x,h,z,slab('polished_deepslate') if not step%2 else 'polished_deepslate')
   else:
    post(x,h-2,z,h-1,dark if v==1 else full(k))
    p(x,h,z,full(k) if step%2 else slab(k))
   if seam:
    p(x,h,z,'deepslate_bricks')
    p(x,h+1,z,slab('polished_deepslate'))
    if a==b and a in (1,2):p(x,h-1,z,red)
   if v==1 and (x if b<=a else z)%3==0:
    p(x,h-2,z,stair('mangrove',face,True))
    p(x,h-1,z,oak)
   if a==b==0:
    p(x,h-1,z,dark);p(x,h,z,brass)
    p(x,h+1,z,stair(slate,(face+2)%4))
    p(x,h+2,z,slab('deepslate_brick'))
    for u in (1,2):
     dx=x-u*(1 if x>0 else -1);dz=z-u*(1 if z>0 else -1)
     p(dx,e-1,dz,red)
     p(dx,e,dz,dark)
    for dx,dz in [(x-(1 if x>0 else -1),z),(x,z-(1 if z>0 else -1))]:
     p(dx,h-1,dz,tile)
    post(x,h-3,z,h-2,dark)
    hang(x,h-4,z,1)
 top=e+profile(d,d)//2
 if upper:
  # A small plaster gable at each end of the hipped roof, capped by a saddle ridge.
  for s in S:
   for i in R(3):
    h=top+1-abs(i)
    post(s*6,h-1,i,h,white if i else dark)
    p(s*7,h,i,stair('dark_oak',2 if i>0 else 0,True))
    for x in (5,6,7):p(s*x,h+1,i,stair(slate,2 if i>0 else 0) if i else tile)
   p(s*7,top,0,brass)
  for x in R(7):
   q=top+(1 if abs(x)==7 else 0)
   post(x,top,0,q+1,tile);p(x,q+2,0,slab('deepslate_brick'))
   if abs(x)>=5:p(x,q+1,0,brass if abs(x)==6 else tile)
  for s in S:p(s*7,top+3,0,stair('deepslate_brick',3 if s>0 else 1))
  for x in R(7):woodbeam(x,18,-4,x,4,dark)
  for z in (-4,4):
   for x in (-6,-3,0,3,6):
    p(x,17,z,red);p(x,18,z,oak)
 else:
  # A projecting gabled entrance canopy nested in the main eave.
  for s in S:
   for i in R(4):
    h=e+4-abs(i)
    for q in I(5,10):
     j=q*s
     p(i,h-1,j,dark if q==10 else red)
     p(i,h,j,tile if q==10 else pine)
     p(i,h+1,j,stair('deepslate_brick' if q==10 else pine,1 if i>0 else 3) if i else slab(slate))
    if abs(i)<4:
     post(i,e,s*9,h-1,lime if i else red)
     p(i,e,s*10,red)
   woodbeam(-4,e-1,s*9,4,s*9,dark)
   p(0,e+2,s*10,brass)
   for x in (-3,3):
    post(x,5,s*9,e-1,red)
    p(x,e-2,s*10,stair('mangrove',2 if s>0 else 0,True))
    p(x,e-3,s*9,brass)
def tea():
 island(0,0,26,22,4);channel(-30,30,-10,10)
 for x in R(14):
  for z in R(8):
   if abs(x)+abs(z)>19:continue
   p(x,3,z,'spruce_planks' if abs(x)<14 and abs(z)<8 else dark)
   if z%4==0 or x%4==0:p(x,2,z,dark)
 for x in [-12,-8,-4,0,4,8,12]:
  for z in (-6,0,6):
   post(x,-2,z,3,oak)
   for i in S:straight(x,0,z,x+i*2,2,z,dark)
 for z in I(-12,12):
  if abs(z)>7:box(-3,2,z,3,3,z,fir)
  if abs(z) in (9,12):
   for s in S:post(s*3,-2,z,5,red);p(s*3,6,z,'lantern')
  elif abs(z)>7:
   for s in S:p(s*3,4,z,'mangrove_fence')
 steps(0,12,3,2,'spruce');path(0,16,21);path(0,-16,-21)
 for s in S:
  for x in R(11):
   if abs(x)>3:
    p(x,4,s*8,'mangrove_fence')
    if x%4==0:lampbox(x,6,s*8)
  for z in R(5):p(s*14,4,z,'mangrove_fence')
  for u in I(1,3):
   z=-(16-u);box(-2,1,z,2,u,z,fir)
   for x in R(2):p(x,u,z,stair('spruce',0))
  for x in (-9,-6,-3,0,3,6,9):
   post(x,4,s*5,11,red)
   if x==9:continue
   for i in (1,2):
    post(x+i,4,s*5,10,'birch_planks')
    post(x+i,5,s*5,7,'white_stained_glass' if x%2 else lamp)
    p(x+i,9,s*5,green);p(x+i,8,s*5,oak)
  for z in (-6,0,6):
   post(11*s,4,z,10,red);woodbeam(10*s,9,z,12*s,z,dark)
  for x in (-11,-6,0,6,11):
   post(x,4,s*6,10,red);woodbeam(x,9,s*7,x,s*5,dark)
  for z in (-6,6):hang(s*12,8,z,2)
  for x in (4*s,7*s):
   box(x,4,-1,x,4,1,slab('dark_oak',True));chair(x,4,-2,2);chair(x,4,2,0)
  for z in I(-4,4):
   if abs(z)>1:post(9*s,4,z,10,lime if z%3 else red)
  woodbeam(-11,9,6*s,11,6*s,dark)
  for x in (-4,4):post(x,7,7*s,9,'cyan_wool');p(x,7,7*s,brass)
 box(-9,10,-5,9,10,5,dark)
 pagoda(14,9,11,pine)
 box(-7,14,-3,7,18,3,red)
 for s in S:
  for x in R(6):
   if x%3:post(x,15,3*s,17,'white_stained_glass' if x%2 else lamp)
 pagoda(10,6,19,slate)
 entry(0,3,5,'mangrove',2)
 post(0,4,6,8,None);post(0,4,-5,8,None);post(0,4,-6,8,None)
 for x in (-10,10):
  for z in (-4,4):
   woodbeam(x,9,z,x,6 if z>0 else -6,dark)
   hang(x,8,z,2)
 for x,z,h in [(-17,11,6),(17,-12,10),(-16,-12,9),(17,12,6)]:tree(x,z,h)
 for x in (-20,-17,17,20):
  for z in (-8,-4,4,8):
   if (x,-1,z) in B:
    disc(x,-1,z,2,2,'tuff');disc(x,0,z,1,1,'moss_block')
 for i in range(45):
  x=pick([-1,1])*rng.randint(8,21);z=rng.randint(-10,10)
  if B.get((x,-1,z))=='water' and (x,0,z) not in B:p(x,0,z,'lily_pad')
def dome():
 island(0,0,27,23,4)
 terrace(0,-2,18,8,2)
 for t in range(3):disc(0,t,0,13,13,stone if t<2 else 'polished_diorite')
 steps(0,13,2,4,'smooth_sandstone');path(0,16,23,4)
 # Paired wings use a lower order and an open arcade.
 for s in S:
  x=s*14
  box(x-4,3,-9,x+4,9,1,cream);box(x-3,3,-8,x+3,8,1,None)
  loggia(x-4,5,4,2,3,9,marble)
  box(x-5,9,-10,x+5,9,6,marble)
  hip(x,-2,5,8,11,'dark_prismarine','smooth_quartz',2)
  for i in (-4,0,4):lampbox(x+i,10,5)
  for j in (-7,-3,0):pane(s*18,4,j,0,4,3 if s>0 else 1,'dark_oak')
  for z in (7,11):
   for a in [13,17]:
    post(a*s,1,z,4,dark);clump(a*s,5,z,1,4,1,leaves('spruce'))
  for i in range(4,12):leaves_at(i*s,1,13-i//3,i%3==0)
 # Faceted drum with arched lancets, dentil courses and pilasters.
 for r in range(4):
  for a in R(10):
   v=min(10,14-abs(a))
   x,z=rot(a,v,r)
   for y in I(3,17):
    t=abs(a)
    k=marble if y in (3,10,16,17) else 'smooth_sandstone'
    if t in (1,2,6,7,8) and 5<=y<=14-(t!=7) and y!=10:k=lamp if y in (12,13) else 'cyan_stained_glass'
    if t in (4,0,10):k='quartz_pillar'
    p(x,y,z,k)
   if abs(a) in (0,4):
    X,Z=rot(a,v+1,r);post(X,3,Z,15,'quartz_pillar')
    for y in (4,14,15):p(X,y,Z,brass if y==14 else marble)
   if abs(a)<=4:
    X,Z=rot(a,11,r);p(X,16,Z,marble)
 for q in (3,16,17):
  for a in R(11):
   for b in R(11):
    if 9.7<=hypot(a,b)<11.6:p(a,q,b,marble if q!=17 else 'dark_prismarine')
 # Draw the dome on half-levels. Fold the standing seams over the hip joints.
 def dh(x,z):return round(19.5*sqrt(max(0,1-(hypot(x,z)/11.25)**2)))
 for x in R(11):
  for z in R(11):
   radius=hypot(x,z)
   if radius>11.25:continue
   dy=dh(x,z)
   top=17+dy//2;low=17+min(dh(x+i,z+j)//2 for i,j in [(0,1),(1,0),(-1,0),(0,-1)])
   rib=min(abs(x),abs(z),abs(abs(x)-abs(z)))==0
   k='waxed_oxidized_cut_copper' if top<21 or (top<=24 and glaze(x,z,27)<-.87) else jade
   post(x,low,z,top,k)
   if not dy%2:p(x,top,z,slab(k))
   if rib:
    post(x,low,z,top,brass)
    p(x,top+1,z,slab(brass))
   if 7.8<radius<8.8 and not rib:p(x,top,z,k)
   if abs(x)==abs(z)+1 and radius<10 and abs(z)>2:post(x,low,z,top,brass)
 # Cornice, paired light wells and a line of scalloped copper eyebrows.
 for r in range(4):
  def at(u,t,v,k):
   x,z=rot(u,v,r);p(x,t,z,k)
  for i in R(4):
   at(i,17,11,pine)
   at(i,18,11,slab('waxed_oxidized_cut_copper'))
   at(i,16,12,slab('smooth_quartz',True))
   if i%2:at(i,15,11,stair('smooth_quartz',r+2,True))
  for j in (-4,4):
   for a in R(1):
    x,z=rot(j+a,10,r)
    y=21-abs(a)
    post(x,18,z,y,pine if a else 'cyan_stained_glass')
    if not a:p(x,20,z,lamp)
    for b in (10,11):
     at(j+a,y+1,b,stair(brass,r+(1 if a>0 else 3)) if a else slab(brass))
     at(j+a,y,b,pine if a else 'waxed_exposed_cut_copper')
    at(j+a,18,11,slab('smooth_quartz',True))
    if a:at(j+a,19,11,'polished_tuff_wall')
  for i in (-1,1):
   at(i,28,3,stair('smooth_quartz',r+2,True))
   at(i,30,2,'waxed_exposed_cut_copper')
   at(i,31,2,stair(brass,r+2,True))
 disc(0,27,0,4,4,pine);disc(0,28,0,3,3,marble)
 for s in S:
  for j in S:post(2*s,29,2*j,31,'quartz_pillar')
 box(-1,29,-1,1,31,1,lamp)
 disc(0,32,0,3,3,pine);disc(0,33,0,2,2,jade)
 for r in range(4):
  x,z=rot(0,3,r);p(x,33,z,stair('waxed_weathered_cut_copper',r+2))
  x,z=rot(0,2,r);p(x,29,z,slab('smooth_quartz'))
 post(0,34,0,40,'lightning_rod')
 for i in R(3):
  for j in R(3):
   if 2.2<hypot(i,j)<3.55:
    p(i,36+j,0,gold if min(abs(i),abs(j))<=1 and max(abs(i),abs(j))==3 else brass)
 p(0,36,0,lamp);p(0,41,0,'lightning_rod')
 for s in S:
  p(3*s,36,s,slab(brass,True))
  p(3*s,36,-s,slab(brass,True))
  p(3*s,36,0,brass)
 for s in S:
  post(4*s,3,12,10,'quartz_pillar');post(3*s,3,11,9,marble)
  for i in I(1,3):p(i*s,11-i,12,marble)
  box(5*s,7,10,6*s,13,10,'blue_terracotta')
  p(5*s,8,10,brass);p(6*s,8,10,brass)
  lampstand(6*s,1,14,3)
 woodbeam(-4,10,12,4,12,marble);signstar(0,12,12,2)
 box(-1,3,8,1,8,12,None);entry(0,2,10,'dark_oak',3)
 disc(0,2,0,5,5,pine);disc(0,2,0,4,4,marble)
 for x in (-6,6):box(x,3,-3,x,5,2,'bookshelf')
 for s in S:
  for a in (12,15):
   x=a*s
   post(x,4,-9,7,'cyan_stained_glass')
   p(x,7,-9,lamp);p(x,3,-10,slab('smooth_quartz',True))
   p(x,8,-10,stair('smooth_quartz',0,True))
  for a in (10,14,18):post(a*s,2,-10,9,'quartz_pillar')
  box(10*s,1,-10,18*s,2,-9,'smooth_sandstone')
  box(10*s,0,-10,18*s,0,-9,stone)
  for x in range(11,18):leaves_at(x*s,1,-11,x%3==0)
  post(3*s,3,-11,15,'quartz_pillar')
  box(1*s,6,-11,2*s,12,-11,'blue_terracotta')
  p(s,7,-11,brass)
 signstar(0,10,-12,2);post(0,8,-11,12,marble)

def dock():
 island(0,0,27,24,4);channel(-9,7,-12,26)
 for x in (-8,-7,5,6):
  box(x,0,-13,x,0,17,fir)
  for z in range(-11,18,4):post(x,-2,z,1,dark)
 for x in I(-19,-9):box(x,0,-14,x,0,13,fir)
 for x in I(7,17):box(x,0,-12,x,0,11,fir)
 for x in (-8,6):
  for z in (-12,-6,0,6):
   post(x,-2,z,11,dark)
   straight(x,7,z,x+(3 if x<0 else -3),10,z,oak)
   for j in S:straight(x,8,z,x,10,z+2*j,oak)
  woodbeam(x,10,-13,x,8,elm)
 for z in (-12,-6,0,6):
  woodbeam(-8,10,z,6,z,oak);post(-1,10,z,19,dark)
  for i in S:straight(-1,17,z,-1+i*5,10,z,elm)
  for x in (-6,4):hang(x,9,z,2)
 gable(-1,-3,7,9,11,9,'tuff_brick',fir,'dark_oak',closed=False)
 # Raised ridge monitor for the workshop. Copper capping and a strip of clerestory windows.
 for j in I(-10,4):
  for i in R(2):
   h=24-abs(i)
   k='waxed_weathered_cut_copper' if j not in (-10,4) else 'dark_oak'
   if abs(i)==1:
    post(i-1,20,j,22,dark if (j+10)%4==0 or j==4 else 'light_gray_stained_glass')
    p(i-1,20,j,oak)
    p(i-1,22,j,'stripped_spruce_wood')
   elif i==0 and j in (-10,4):post(-1,20,j,23,fir)
   if abs(i)==2:p(i-1,h-1,j,slab('dark_oak',True))
   p(i-1,h,j,stair(k,1 if i>0 else 3) if i else slab('waxed_exposed_cut_copper'))
   if abs(i)<=1:p(i-1,h-1,j,full(k))
  if j in (-10,4):
   p(-1,22,j,lamp);p(-1,24,j,brass)
   for s in S:p(-1+s,22,j,dark)
 for x in (-1,1):
  for z in (-8,-2,4):
   for a in I(3,7):
    X=-1+x*a;face=1 if x>0 else 3
    h=12+round(9*((10-a)/9)**1.18)
    for j in I(-2,1):
     if a in (3,7):
      p(X,h,z+j,stair('polished_deepslate',face))
     elif j in (-1,0):
      post(X,h-1,z+j,h,'cyan_stained_glass')
      if a==5:p(X,h+1,z+j,'spruce_trapdoor[half=bottom]')
      if a==6:p(X,h-1,z+j,'ochre_froglight');p(X,h,z+j,'light_gray_stained_glass')
     else:
      p(X,h+1,z+j,slab('dark_oak'))
      p(X,h,z+j,'polished_deepslate')
      p(X,h-1,z+j,dark)
 for x in (-8,6):
  for z in I(-11,5):
   if z%6 and z<0:post(x,1,z,9,'stripped_spruce_wood' if z%3 else elm)
 box(-8,1,-12,6,10,-12,fir)
 # Tall plank loading shutters, transom lights and an iron-bound rail at the back.
 for x in (-8,-5,-1,3,6):
  post(x,1,-13,10,dark)
 for x in (-6,4):
  post(x,1,-13,8,oak)
  pane(x,5,-12,0,3,2,'spruce')
 for x in (-3,1):
  box(x,1,-13,x+1,7,-13,elm)
  straight(x-1,2,-14,x+1,6,-14,oak)
  pane(x,8,-12,0,2,2,'spruce')
 for h in (1,7,10):woodbeam(-8,h,-13,6,-13,dark)
 for x in (-5,3):woodbeam(x,8,-13,x,-15,oak);hang(x,7,-15,1)
 for x in (-3,-1,1):p(x,12,-12,lamp);p(x,12,-13,'spruce_fence')
 woodbeam(-6,11,-12,4,-12,oak)
 # Keel, clinker planks and ribs of the half finished cutter.
 for z in I(-8,15):
  w=min(4,1+(z+8)//2,(16-z)//2)
  rise=max(0,(z-9)//2,(-4-z)//2)
  woodbeam(-1-w,-1,z,-1+w,z,dark)
  for i in S:
   x=-1+w*i
   post(x,0,z,2+rise,oak);p(x,2+rise,z,elm)
   p(x,1,z,'stripped_mangrove_wood')
   if not z%3 and w>1:post(x-i,0,z,3+rise,fir)
  if z in (-6,-1,4,9):woodbeam(-1-w,2,z,-1+w,z,oak)
 post(-1,0,8,17,oak);woodbeam(-5,14,8,3,8,dark)
 for s in S:
  straight(-1,15,8,-1+4*s,3,8,'dark_oak_fence')
  for i in range(1,5):
   post(-1+i*s,12+i//3,8,13,'white_wool' if i!=3 else 'cyan_terracotta')
 straight(-1,4,14,-1,7,19,elm)
 # Timber loft and storefront with a blue stripe on the canvas awning.
 timber(-14,-1,5,8,0,2,'white_terracotta')
 gable(-14,-1,5,8,12,8,'brick',lime,'spruce')
 # Covered pulley over the loft hatch.
 woodbeam(-14,17,7,-14,11,dark)
 for x in (-15,-13):post(x,13,8,16,oak)
 post(-14,13,8,16,'spruce_planks')
 for y in (13,16):woodbeam(-15,y,9,-13,9,dark)
 hang(-14,16,11,2)
 stack(-17,12,-4,22);entry(-14,0,7);path(-14,8,18)
 for x in I(-18,-10):
  for z in I(8,11):p(x,6-(z-8)//2,z,'cyan_wool' if x%3==0 else 'white_wool')
 for x in (-18,-10):post(x,1,11,5,oak);hang(x,5,9,2)
 for x in (-18,-10):
  for z in (12,13):p(x,1,z,'barrel')
 # Harbour crane on a masonry pivot with hanging sling.
 box(10,1,4,14,2,8,stone)
 for x in (11,13):
  post(x,3,6,18,dark);straight(x,6,6,x,15,14,oak)
  woodbeam(x,16,2,x,17,oak);woodbeam(x,17,2,x,17,dark)
  straight(x,3,3,x,10,6,elm)
 for z in (3,6,16):woodbeam(10,16,z,14,z,dark)
 post(12,8,16,15,chain)
 box(11,5,15,13,7,17,elm)
 for x in (11,13):box(x,5,15,x,7,17,'spruce_planks')
 for i in (11,13):
  for j in (15,17):post(i,5,j,7,dark)
 for z in I(3,16):p(12,17,z,elm)
 straight(12,17,5,12,23,6,dark)
 straight(12,23,6,12,17,16,'dark_oak_fence')
 for s in S:
  for z in I(-7,12):
   w=min(4,1+(z+8)//2,(16-z)//2)
   if w>=2:p(-1+w*s,3+max(0,(z-9)//2,(-4-z)//2),z,slab('dark_oak'))
 for x in (-2,0):post(x,3,13,5,oak)
 p(-1,8,19,'lantern')
 for z in (-9,-5,-1):
  for x in (10,12,14):box(x,1,z,x+1,2,z+1,'barrel')
 for x,z in [(18,-7),(20,2),(-21,3),(-14,-15)]:conifer(x,z,12)
 for x in (-8,6):lampstand(x,2,17)
def furnish(n):
 # Keep the central approach clear between work areas.
 if n==50:
  for x in (-7,1):
   disc(x,1,-1,2,2,'polished_andesite');disc(x,2,-1,1,1,'smooth_stone')
   post(x,3,-1,5,oak)
   for z in (-7,-6):p(x,1,z,'barrel')
  woodbeam(-8,4,-1,2,-1,dark)
  ladder(-8,-5,1,7)
  for x in (-5,-1):
   box(x,7,-5,x+1,8,-3,'hay_block')
   hang(x,11,1)
 elif n==51:
  for x in (-5,5):
   box(x-1,1,-4,x+1,1,-4,'loom')
   for a in R(1):p(x+a,1,-6,pick(['red_terracotta','green_terracotta','white_wool']))
   hang(x,5,-4,1)
  ladder(7,-5,1,7)
  for x in (-4,1,6):
   box(x,7,-4,x+2,7,-3,fir);p(x,8,-4,'loom')
 elif n==52:
  for x in (-6,6):
   box(x-1,6,-4,x+1,6,-1,fir)
   for u in (-1,1):chair(x+2*u,6,-3,1 if u<0 else 3)
   hang(x,10,-3,2)
  ladder(3,-5,6,27)
  box(3,27,-4,3,28,-4,None)
  woodbeam(2,26,-4,3,-4,oak)
  for i in (-2,2):p(i,6,-8,'barrel')
 elif n==54:
  for a in R(4):
   for b in R(4):
    if 3.55<hypot(a,b)<4.45:p(a,3,b,'waxed_exposed_cut_copper_slab')
  post(0,3,0,6,brass);disc(0,6,0,1,1,jade)
  p(0,7,0,'sea_lantern')
  for x in (-3,3):
   post(x,3,0,4,marble);p(x,5,0,pine)
 elif n==55:
  ladder(-17,-6,1,7)
  for x in (-17,-11):
   box(x,1,-1,x,1,3,oak);p(x,2,-1,'crafting_table');p(x,2,3,'lantern')
   for z in (-5,-3):p(x,7,z,'barrel')
def trim():
 # Island outline noise and scattered foliage can produce detached tufts.
 seen={(0,0,0)} if (0,0,0) in B else {(0,-2,0)}
 q=list(seen)
 for x,y,z in q:
  for a in [(x-1,y,z),(x+1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z-1),(x,y,z+1)]:
   if a in B and a not in seen:seen.add(a);q.append(a)
 for a in set(B)-seen:
  assert a[1]<=1 or '_leaves' in B[a],(a,B[a])
  del B[a]
def walk(blocks,x,y,z,start):
 # The six entrances have a direct south approach. Test both landings and the entire flight.
 t=0
 for c in range(start,z-3,-1):
  k=blocks.get((x,t+1,c),'')
  if '_stairs[facing=north,half=bottom]' in k:t+=1
  ground=blocks.get((x,t,c),'')
  assert ground and ground!='water' and 'fence' not in ground,(x,t,c,ground)
  for j in (1,2):
   val=blocks.get((x,t+j,c),'')
   assert ('_door[half='+('lower','upper')[j-1] in val) if c==z else not val,(x,t+j,c,val)
 assert t==y
plans=[('溪轮水碾坊',mill,18),('彩巷织染行',dye,18),('雪岭望火楼',snow,18),('萤渡茶亭',tea,18),('青穹星象馆',dome,19),('苇湾船坞',dock,15)]
def build(n):
 name,fn,start=plans[n-50]
 name=f'{n} {name}'
 B.clear();doors.clear();rng.seed(n+7550)
 fn();furnish(n)
 if fn!=snow:garden(['azure_bluet','cornflower','lily_of_the_valley'])
 trim()
 for (x,y,z),k in B.items():
  if k=='lantern[hanging=true]':
   end=y+1
   while B.get((x,end,z))==chain:end+=1
   assert (x,end,z) in B,('hanging lantern',x,y,z)
  if k.startswith('snow['):
   support=B.get((x,y-1,z),'')
   assert support and '_stairs' not in support and '_slab' not in support,('snow',x,y,z)
 assert len(doors)==1
 walk(B,*doors[0],start)
 finish(name)
 parsed={}
 for row in (root/'designs'/(name+'.plan')).read_text('utf8').splitlines():
  x,y,z,k=row.split();pos=int(x),int(y),int(z)
  assert pos not in parsed
  parsed[pos]=k.removeprefix('minecraft:')
 assert parsed==B
 walk(parsed,*doors[0],start)
 if n==53:
  walk({(x,y,-z):k.replace('facing=south','facing=north') for (x,y,z),k in parsed.items()},0,3,-5,18)
if __name__=='__main__':
 for n in range(50,56):
  if len(sys.argv)==1 or str(n) in sys.argv[1:]:build(n)
