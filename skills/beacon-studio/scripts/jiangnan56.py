"""烟汀府｜水市、七层浮图、三进府第。正南 +Z。"""
from fantasy import *
import json
from math import pi
S=(-1,1)
slate='deepslate_tile'
kat='deepslate_brick'
mast='stripped_dark_oak_wood'
pine='dark_prismarine'
jade='waxed_weathered_cut_copper'
brass='waxed_exposed_cut_copper'
wall='mushroom_stem'
pave=[stone,stone,'polished_andesite','andesite','tuff_bricks']
deco=[stone,'andesite','mossy_stone_bricks','cracked_stone_bricks',stone,'tuff_bricks']
pallet={slate:tile,kat:'deepslate_bricks',pine:pine,'spruce':'spruce_planks','dark_oak':'dark_oak_planks','stone_brick':stone,'polished_deepslate':'polished_deepslate'}
doors=[];bridges={};canals=set();lots=[]
def fill(a,y,c,b,d,k):box(a,y,c,b,y,d,k)
def gong(x,y,z):
 p(x,y+1,z,'mangrove_slab');p(x,y,z,lamp);p(x,y-1,z,slab('mangrove',True))
def rod(x,z,h=4):
 post(x,1,z,h,mast);p(x,1,z,'tuff_bricks');gong(x,h+1,z)
def vent(x,y,z):
 p(x,y,z,lamp);p(x,y+1,z,slab('spruce'))
def m(u):return round(u*1.47)
def ground():
 for x in R(m(96)):
  for z in R(m(86)):
   a,b=x/1.47,z/1.47
   if abs(a)+abs(b)>148+round(2*sin(a*.3+b*.4)):continue
   land=abs(a)<=91 and abs(b)<=81 and abs(a)+abs(b)<=141
   water=(23.6<=b<=41.4 or 32.7<=a<=45.3 or -62<=a<=-51 and -4<=b<=60 or 46<=a<=74 and -17<=b<=3 and hypot((a-58)/16,(b+6)/10)<=1)
   if water or not land:
    p(x,-2,z,'tuff');p(x,-1,z,'water');canals.add((x,z))
   else:
    p(x,-1,z,pick(deco))
    floor=pick(['grass_block']*5+['moss_block'])
    if abs(a)<=5 or abs(b-18)<=4 or 42<=b<=48 or abs(b+3)<=2 or abs(b-64)<=2 or abs(a-31)<=1 or abs(a-47)<=1 or abs(b+75)<=1:floor=pick(pave)
    p(x,0,z,floor)
 for x,z in canals:
  for i,j in [(1,0),(0,1),(-1,0),(0,-1)]:
   if (x+i,0,z+j) in B:p(x+i,0,z+j,pick(deco));p(x+i,-2,z+j,pick(deco))
def lane(x,z,X,Z,w=1):
 for i in I(min(x,X)-w,max(x,X)+w):
  for j in I(min(z,Z)-w,max(z,Z)+w):
   if B.get((i,0,j)) in ('moss_block','grass_block') and not (i,j) in bridges:p(i,0,j,pick(pave))
def bridge(cx,cz,l,w,r=0,wooden=False):
 # Flat treads alternate with steps at both springings. The arch stands free over the water.
 def pt(u,j):
  a,b=rot(u,j,r);return cx+a,cz+b
 def put(u,y,j,k):p(pt(u,j)[0],y,pt(u,j)[1],k)
 height=6 if l>=16 else 4
 def depth(j):return max(0,min(height,(l+1-abs(j))//2))
 k='spruce' if wooden else 'stone_brick'
 for j in R(l):
  h=depth(j);ramp= h>depth(abs(j)+1)
  for u in R(w+1):
   x,z=pt(u,j)
   rail=abs(u)==w+1
   under=max(-1,h-1 if wooden else round((height+1)*max(0,1-(j/(l*.77))**2)**.62)-3)
   for v in range(under,h):p(x,v,z,mast if wooden else pick(deco))
   p(x,h,z,pallet[k] if rail or not ramp else stair(k,r+(2 if j>0 else 0)))
   if not rail:bridges[x,z]=h
   else:
    p(x,h+1,z,'dark_oak_fence' if wooden else 'stone_brick_wall')
    if j%4==0 or abs(j)==l:
     p(x,h+1,z,oak if wooden else 'polished_andesite')
     p(x,h+2,z,'lantern' if not j or abs(j)==l else slab(k))
    if wooden and (abs(j)==l-2 or abs(j)==4):post(x,-2,z,h,oak)
def bridges_all():
 for x in (0,-76,-39,67):bridge(m(x),m(32),19,4 if not x else 3,0,x==-76)
 for z in (11,53,-29,-65):bridge(m(39),m(z),15,3,1,z in (11,-65))
 for z in (9,54):bridge(m(-56),m(z),15,3,1,True)
def highroof(x,z,w,d,e,k=slate,tower=False):
 # Curved hip rafters, sculpted corner returns and raised ridge tiles.
 for i in R(w):
  for j in R(d):
   a,b=w-abs(i),d-abs(j);v=min(a,b)
   X,Z=x+i,z+j
   step=round(.4*v+(.147 if tower else .096)*v*v+(.57 if d>=4 else .39)*max(0,3-a)*max(0,3-b))
   h=e+step//2
   edge=a==b or v==d
   face=(1 if i>0 else 3) if a<b else (2 if j>0 else 0)
   shade=k if v!=0 else kat
   if v==0:
    p(X,h-1,Z,stair('dark_oak',face,True) if (i+j)%2 else slab('mangrove',True))
   else:
    post(X,h-2,Z,h-1,mast if v==1 else pallet[shade])
   p(X,h,Z,pallet[shade] if step%2 else slab(shade))
   if v==1 and (i if a>b else j)%3==0:
    p(X,h-2,Z,stair('mangrove',face,True))
   if edge:
    p(X,h,Z,'deepslate_bricks');p(X,h+1,Z,slab('polished_deepslate'))
   if a==b==0:
    post(X,e-1,Z,h-1,mast);p(X,h,Z,brass);p(X,h+1,Z,stair(kat,face+2))
    p(X,h+2,Z,slab(kat))
    for s in (1,2):
     dx=X-(1 if i>0 else -1)*s;dz=Z-(1 if j>0 else -1)*s
     post(dx,e-1,dz,e,red)
    post(X,e-3,Z,e-2,'chain[axis=y]');p(X,e-4,Z,'lantern[hanging=true]')
 top=e+round(.4*d+(.147 if tower else .096)*d*d)//2
 if w>d:
  fill(x-w+d,top+1,z,x+w-d,z,'deepslate_bricks')
  for u in S:
   X=x+(w-d)*u;p(X,top+2,z,brass)
   p(X+u,top+2,z,stair(kat,3 if u>0 else 1));p(X+u,top+1,z,tile)
def frame(cx,cz,w,d,y,h,bays,roof=True,through=False,k=pine):
 # Modular timber bays, open corridor with patterned screens around the enclosed hall.
 for i in R(w):
  for j in R(d):
   x,z=cx+i,cz+j
   p(x,y,z,oak if abs(i)==w or abs(j)==d else 'spruce_planks')
   if y and (y<5):post(x,0,z,y-1,pick(deco))
 for s in S:
  for i in R(w):
   x,z=cx+i,cz+s*d
   for t in range(1,h):
    b=red if (i+w)%bays==0 or abs(i)==w else mast if t in (1,h-1) else 'brown_stained_glass' if t in (2,3) else lamp if i%3==1 and t==h-2 else wall
    p(x,y+t,z,b)
   if ((i+w)%bays==0 or abs(i)==w):
    post(x,y,z+s,y+h-1,red)
    p(x,y+1,z+s,stone)
    p(x,y+h-2,z+2*s,stair('mangrove',2 if s>0 else 0,True));p(x,y+h-1,z+2*s,oak)
    for j in S:
     p(x+j,y+h-1,z+2*s,stair('mangrove',1 if j>0 else 3,True))
     p(x+j,y+h,z+2*s,pine)
    p(x,y+h,z+2*s,brass);p(x,y+h,z+3*s,mast)
   p(x,y+h-1,z+s,mast)
  for j in R(d-1):
   x,z=cx+s*w,cz+j
   post(x,y+1,z,y+h-1,red if j%4==0 else wall)
   if j%4:p(x,y+2,z,'brown_stained_glass')
   if not j%4:post(x+s,y,z,y+h-1,red)
 for s in (S if through else [1]):
  for j in range(d-1,d+3):box(cx-1,y+1,cz+s*j,cx+1,y+4,cz+s*j,None)
  if not through:door(cx,y+1,cz+s*d,0,'mangrove')
  for i in S:
   post(cx+2*i,y+1,cz+s*d,y+4,red)
   gong(cx+3*i,y+3,cz+s*(d+1))
 fill(cx-w,y+h,cz-d,cx+w,cz+d,mast)
 if roof:highroof(cx,cz,w+3,d+3,y+h+1,k)
def steps(cx,z,w,h):
 for j in I(1,h):
  for i in R(w):
   post(cx+i,0,z+j,h-j,stone)
   p(cx+i,h+1-j,z+j,stair('stone_brick',2));bridges[cx+i,z+j]=h+1-j
  for s in S:
   post(cx+(w+1)*s,0,z+j,h-j+1,stone)
   p(cx+(w+1)*s,h-j+2,z+j,'lantern' if j in (1,h) else slab('stone_brick'))

def precinct():
 lane(-31,-106,31,-17,0)
 # Four-sided compound with a gate hall, reception court and rear school.
 frame(0,-18,13,5,0,9,5,True,True)
 frame(0,-73,16,9,2,10,4)
 steps(0,-64,2,2)
 frame(0,-73,11,6,16,7,5,True,False,slate)
 doors.append((0,2,-64))
 for j in S:
  x=j*23
  frame(x,-40,6,9,0,7,4,True,True,slate)
  frame(j*21,-96,7,6,0,7,5,True,False,kat)
  for z in (-57,-25):rod(j*6,z)
  for z in (-33,-53):
   box(j*12,1,z-1,j*12,1,z+1,stone)
   for dz in R(1):p(j*12,2,z+dz,leaves('flowering_azalea'))
  for z in I(-105,-15):
   X=j*32
   post(X,1,z,5,wall);p(X,5,z,slab(kat));p(X,4,z,tile)
   if z%5==0:post(X,1,z,5,mast);p(X,6,z,slab(kat))
   if z in (-83,-37):
    box(X,1,z-2,X,4,z+2,None);p(X,4,z+2,wall);p(X,4,z-2,wall)
  for i in I(14,31):
   post(i*j,1,-16,5,red if i%4==0 else wall);p(i*j,6,-16,tile)
   for z in (-15,-17):p(i*j,6,z,stair(slate,2 if z==-15 else 0))
 for i in R(32):
  post(i,1,-106,5,wall if i%5 else mast);p(i,6,-106,slab(kat))
 for z in (-52,-30):
  for s in S:
   disc(s*11,0,z,4,5,'moss_block')
   tree(s*11,z,11,'cherry' if z==-30 else 'azalea',s)
 frame(0,-97,8,5,0,7,5,True,False,slate)
 for z in (-27,-44,-58):
  for i in R(5):
   p(i,0,z,'polished_diorite' if abs(i)==5 else 'andesite')
 for x in (-11,11):
  for z in I(-50,-39):
   for i in R(3):
    p(x+i,0,z,stone if z in (-50,-39) or abs(i)==3 else 'water')
    if abs(i)==3:p(x+i,1,z,slab('stone_brick'))
  for i,j in [(-1,-42),(1,-46),(0,-47),(1,-41)]:p(x+i,1,j,'lily_pad')
 for j in S:
  x=23*j
  for z in I(-86,-54):
   for i in R(2):
    p(x+i,6-abs(i)//2,z,stair(slate,1 if i>0 else 3) if i else tile)
    p(x+i,5-abs(i)//2,z,mast)
   if z%5==0:
    for i in S:post(x+i,1,z,4,red)
def pagoda():
 x,z=-59,-46
 terrace=15
 for i in R(terrace):
  for j in R(terrace):
   if abs(i)+abs(j)>26:continue
   post(x+i,0,z+j,1,pick(deco));p(x+i,2,z+j,'polished_andesite')
   if max(abs(i),abs(j))==terrace and not (j==15 and abs(i)<=4):
    p(x+i,3,z+j,stone if (i+j)%5==0 else 'stone_brick_wall')
 steps(x,z+15,3,2)
 for n,w in enumerate((10,9,8,8,7,6,5)):
  y=2+n*9
  for i in R(w+1):
   for j in R(w+1):
    if abs(i)+abs(j)>w*2:continue
    X,Z=x+i,z+j
    p(X,y,Z,'mangrove_planks')
    a,b=abs(i),abs(j)
    if max(a,b)==w:
     if a==b or min(a,b)%3==0:post(X,y+1,Z,y+6,red)
     else:
      post(X,y+1,Z,y+5,wall)
      post(X,y+2,Z,y+3,lamp if min(a,b)%2 else 'brown_stained_glass')
      p(X,y+5,Z,mast)
    if max(a,b)==w+1:
     p(X,y+1,Z,'mangrove_fence')
     if min(a,b)%3==0:post(X,y+1,Z,y+5,red)
    p(X,y+6,Z,mast)
  for s in S:
   for j in S:
    post(x+s*w,y+1,z+j*w,y+5,red)
    p(x+s*w,y+4,z+j*w,brass)
  highroof(x,z,w+3,w+3,y+8,slate if n%2==0 else kat,n==6)
  for r in range(4):
   for i in R(w):
    a,b=rot(i,w+1,r);u,v=rot(0,1,r)
    p(x+a,y+6,z+b,pine)
    p(x+a,y+7,z+b,mast)
    if i%3==0:
     p(x+a,y+5,z+b,brass)
     p(x+a+u,y+6,z+b+v,red)
     p(x+a+u,y+7,z+b+v,oak)
     p(x+a+u*2,y+7,z+b+v*2,stair('mangrove',r+2,True))
  if n:
   for i in R(w):
    for j in R(w):
     if max(abs(i),abs(j))<w:box(x+i,y+1,z+j,x+i,y+4,z+j,None)
 for j in range(9,16):box(x-1,3,z+j,x+1,6,z+j,None)
 for i in S:post(x+2*i,3,z+10,6,red)
 door(x,3,z+10,0,'mangrove');doors.append((x,2,z+10))
 for h in I(69,80):
  p(x,h,z,brass if h%2 else 'polished_deepslate')
  if h in (69,71,73):
   for i,j in [(0,1),(1,0),(0,-1),(-1,0)]:p(x+i,h,z+j,slab(kat))
 p(x,81,z,gold);p(x,82,z,'lightning_rod')
def paifang(x,z):
 for i in (-8,-4,4,8):
  X=x+i
  post(X,1,z,9 if abs(i)==4 else 7,red)
  for j in R(1):post(X,1,z+j,2,stone)
  p(X,3,z,brass)
 for i in R(8):
  X=x+i;t=9 if abs(i)<=4 else 7
  p(X,t,z,mast);p(X,t-1,z,red)
  if abs(i)<=2:p(X,t-1,z+1,brass if not i else pine)
  if i%4==0:
   for a in S:p(X+a,t-2,z,stair('mangrove',1 if a>0 else 3,True))
 for i in (-6,6):highroof(x+i,z,3,2,8,kat)
 highroof(x,z,5,2,10,pine)
def house(cx,cz,w,d,r=0,storeys=1,style=0):
 # Three-bay and five-bay dwellings. Courtyard variants separate a narrow front shop
 # and a second hall with two covered side galleries around an open sky well.
 cx,cz=m(cx),m(cz)
 w,d=max(6,m(w)),max(7,m(d))
 if style%4==2 and w<8:w+=1
 if w==9 and d==7:d=8
 court=style%3!=1 and d>=7
 def pt(i,j):
  a,b=rot(i,j,r);return cx+a,cz+b
 def put(i,t,j,k):
  a,b=pt(i,j);p(a,t,b,k)
 def column(i,y,j,h,k):
  a,b=pt(i,j);post(a,y,b,h,k)
 beam=mast if style%3!=1 else oak
 panel=wall if style%3!=2 else 'smooth_sandstone'
 k=slate if style%3 else kat
 cols={-w,w,-2,2}
 if w>=8:cols.update([-5,5])
 if style==3:storeys=2
 h=6*storeys+1
 for i in R(w):
  for j in R(d):
   X,Z=pt(i,j)
   if (X,Z) in canals or (X,-1,Z) not in B:
    post(X,-2,Z,-1,oak if i%3==0 else pick(deco))
   well=court and abs(i)<w-3 and abs(j)<=2
   put(i,0,j,pick(pave) if well else 'spruce_planks')
   if storeys==2 and not well:put(i,6,j,beam if i in cols or j%4==0 else 'spruce_planks')
   if abs(i)!=w and abs(j)!=d:continue
   for t in range(1,h):
    b=panel
    if t==1:b=pick(deco)
    if t%6==0:b=beam
    if abs(j)==d and i in cols:b=beam
    if abs(i)==w and abs(j)==d:b=beam
    put(i,t,j,b)
 def roofband(j0,j1,level):
  mid=(j0+j1)//2;last=j1-mid+j0
  # Raised pan-and-cover tile runs terminate in paired dragon tails on the larger halls.
  for j in I(j0,j1):
   a=min(j-j0,j1-j)
   H=round(.75*a+.067*a*a)
   Y=level+H//2
   face=r+(2 if j>mid else 0)
   for i in R(w+1):
    ridge=j in (mid,last)
    reed=not i%3 and abs(i)<w
    main=k if a not in (1,4) else (kat if k==slate else slate)
    if reed:main='polished_deepslate'
    if not a:
     put(i,Y-1,j,stair('dark_oak',face,True) if i%2==0 else slab('spruce',True))
    else:put(i,Y-1,j,pallet[k])
    put(i,Y,j,pallet[main] if H%2 or ridge or reed else slab(main))
    if reed and H%2 and not ridge:put(i,Y+1,j,slab('polished_deepslate'))
    if ridge:
     put(i,Y+1,j,slab('polished_deepslate') if abs(i)<w-2 else pallet[kat])
     if abs(i)==w-2:put(i,Y+2,j,stair(kat,r+(3 if i>0 else 1)))
   for s in S:
    if j0<j<j1:
     top=Y+1
     if style%3!=1:top=max(top,level+2+(a//3)*2)
     column(s*w,level-1,j,top-1,panel)
     put(s*w,top,j,pallet[k]);put(s*w,top+1,j,slab(kat))
     put(s*(w+1),top-1,j,stair('polished_deepslate',r+(1 if s>0 else 3),True))
     put(s*(w+1),top,j,slab(kat))
     if (a+1)%3==0:
      put(s*w,top+1,j,stair(kat,face))
      put(s*(w+1),top-2,j,slab('polished_deepslate',True))
     if j==mid:
      put(s*w,top+1,j,pallet[kat])
      put(s*w,top+2,j,stair(kat,r+(3 if s>0 else 1)))
      put(s*(w+1),top+1,j,stair(kat,r+(3 if s>0 else 1),True))
      put(s*(w+1),top+2,j,slab('polished_deepslate'))
      if not court:
       # Lozenge-shaped attic vent with a dark eyebrow in the white gable.
       for v in R(2):
        for t in R(2):
         if abs(v)+abs(t)>2:continue
         put(s*w,level+2+t,j+v,'polished_deepslate' if abs(v)+abs(t)==2 else 'brown_stained_glass' if t else oak)
       put(s*w,level+2,j,lamp)
       for v in R(1):put(s*(w+1),level+4,j+v,slab(kat,True))
    if j in (j0+1,j1-1):
     put(s*w,level+2,j,pallet[k])
     put(s*w,level+3,j,slab(kat))
 if court:
  roofband(-d-1,-2,h);roofband(2,d+1,h)
  for side in S:
   for a in range(6):
    for j in R(2):
     i=(w+1-a)*side;y=h+min(a,5-a)//2
     put(i,y-1,j,mast);put(i,y,j,pallet[k] if a in (2,3) else slab(k))
     if a==3:put(i,y+1,j,slab(kat))
   for j in (-3,3):
    for i in R(w-1):
     if i in cols:column(i,1,j,h-1,beam)
     if abs(i)>2:put(i,1,j,'spruce_planks')
     put(i,5,j,mast)
     if storeys==2:put(i,7,j,'spruce_fence')
  put(3,1,0,'water_cauldron[level=3]');put(-3,1,-1,'flowering_azalea')
  put(-3,1,-1,leaves('azalea'));put(-3,2,-1,leaves('flowering_azalea'))
 else:roofband(-d-1,d+1,h)
 for s in S:
  for t in range(storeys):
   y=t*6
   for i in R(w-1):
    if i in cols or (abs(i)<=1 and not t and s>0):continue
    put(i,y+2,d*s,'brown_stained_glass' if style%2==0 else 'light_gray_stained_glass')
    put(i,y+3,d*s,lamp if (i%4==1 and (t or style%2)) else 'brown_stained_glass')
    put(i,y+4,d*s,oak if i%2 else 'spruce_trapdoor[facing='+az[(r+(2 if s>0 else 0))%4]+',open=true]')
    put(i,y+1,(d+1)*s,slab('spruce',True))
    if i%3==0:put(i,y+2,(d+1)*s,'spruce_trapdoor[facing='+az[(r+(2 if s>0 else 0))%4]+',open=true]')
   for j in (-4,0,4):
    # Side windows are set behind a projecting sill, timber lintel and slatted shutters.
    for u in R(1):
     put(w*s,y+2,j+u,'brown_stained_glass' if u else beam)
     put(w*s,y+3,j+u,lamp if not u else 'light_gray_stained_glass')
     put(w*s,y+4,j+u,mast)
     put((w+1)*s,y+1,j+u,slab('dark_oak',True))
     put((w+1)*s,y+4,j+u,stair('spruce',r+(1 if s>0 else 3),True))
     if u:
      put((w+1)*s,y+2,j+u,'spruce_trapdoor[facing='+az[(r+(1 if s>0 else 3))%4]+',open=true]')
      put((w+1)*s,y+3,j+u,'dark_oak_trapdoor[facing='+az[(r+(1 if s>0 else 3))%4]+',open=true]')
 for i in R(w):
  put(i,5,d+1,beam)
  if i in cols:
   column(i,1,d+1,h-1,beam);put(i,1,d+1,stone)
   for a in S:put(i+a,5,d+1,stair('spruce',r+(1 if a>0 else 3),True))
   put(i,5,d+2,stair('spruce',r+2,True))
  if storeys==2:
   put(i,6,d+1,mast);put(i,6,d+2,slab('spruce',True))
   put(i,7,d+2,'spruce_fence')
   if i in cols:
    put(i,6,d+2,beam);put(i,7,d+2,oak)
    put(i,11,d+2,stair('spruce',r+2,True))
    put(i,12,d+2,mast)
   else:put(i,12,d+2,slab(kat,True))
  else:
   put(i,6,d+2,stair(k,r+2))
 if storeys==2:
  x,z=pt(1,-d+1);a,b=rot(0,-1,r)
  post(x+a,1,z+b,7,beam);post(x,1,z,7,'ladder[facing='+az[r]+']')
 for side in S:
  for i in R(w):
   zf=(d+2)*side
   if i in cols:
    put(i,h-2,zf,stair('dark_oak',r+(2 if side>0 else 0),True))
    put(i,h-1,zf,oak)
    put(i,h-1,zf+side,slab('dark_oak',True))
    for a in S:
     put(i+a,h-1,zf,stair('spruce',r+(1 if a>0 else 3),True))
   elif i%2==0:put(i,h-1,zf,slab('spruce',True))
   else:put(i,h-1,zf,slab('dark_oak',True))
   put(i,h,zf,slab(kat) if i%3 else pallet['polished_deepslate'])
 for i in (-w+1,w-1):
  put(i,3,d+1,'lantern[hanging=true]');put(i,4,d+1,beam)
 for i in (-1,1):
  column(i,1,d,4,beam)
  put(i,4,d+1,stair('dark_oak',r+2,True))
  put(i,5,d+2,slab('dark_oak',True))
 for i in R(1):put(i,5,d+1,'stripped_mangrove_wood' if style%2 else pine)
 x,z=pt(0,d);door(x,1,z,r);put(0,3,d,lamp)
 doors.append((x,0,z))
 for i in (-w+1,w-1):
  put(i,1,-d+1,'loom' if style%2 else 'bookshelf');put(i,2,-d+1,'lantern')
  for j in I(4,d-1):put(i,1,j,'oak_planks')
  put(i,2,4,'flower_pot')
  put(i,2,d-1,'lantern')
 x,z=pt(0,d+1);a,b=pt(0,d+4)
 lane(x,z,a,b,1)
 lots.append((cx,cz,w,d,r,storeys))
def towns():
 # Water street. Low south quay opens a view of the towers across the river.
 for i,(x,z,w,d,n,r) in enumerate([
  (-85,5,4,5,1,0),(-73,4,5,5,2,0),(-46,1,4,4,2,2),(-35,5,5,4,1,0),(-21,6,5,6,1,0),(-9,4,4,5,2,0),
  (11,6,4,5,1,0),(22,6,5,5,2,0),(57,13,5,4,1,0),(68,10,5,4,2,0),(82,8,5,6,1,0),
  (-85,52,4,5,2,2),(-73,54,5,5,1,2),(-40,55,4,5,1,2),(-29,54,5,5,2,2),(-15,55,6,6,1,2),
  (11,53,4,4,1,2),(22,55,4,5,2,2),(56,55,4,5,1,2),(79,54,5,5,2,2),
  (-55,70,5,4,1,2),(-41,70,5,5,2,2),(-26,72,5,4,1,2),(19,72,6,5,1,2),(54,70,5,5,1,2),
  (-80,-12,6,5,1,0),(-64,-13,5,6,2,0),(-81,-30,5,6,2,3),(-61,-31,5,6,1,1),(-81,-49,5,6,1,3),(-61,-49,5,6,2,1),
  (-54,-63,5,5,1,3),(-40,-64,6,6,2,0),(-28,-63,4,5,1,0),
  (27,-43,4,4,2,0),(27,-18,4,4,1,0),(28,-56,4,4,1,0),
  (54,-41,5,5,1,0),(68,-43,6,6,2,0),(82,-40,5,6,2,0),
  (54,-56,5,5,2,2),(68,-56,5,4,1,2),(54,-74,5,4,1,0),(79,-22,5,6,1,1)
 ]):
  house(x,z,w,d,r,n,i%6)
 for z in [18,46,63,-5,-73,-31]:
  lane(m(-87),m(z),m(87),m(z),2)
 for x in [-72,-48,-24,24,49,70]:lane(m(x),-100,m(x),103,2)
 for z in (15,20,44,47):
  for x in (-85,-64,-49,-31,-17,-6,6,19,30,49,63,80):
   if (m(x),1,m(z)) not in B and (m(x),4,m(z)) not in B:rod(m(x),m(z),4)
def ferry(x,z,r=0,awning=True):
 def at(i,y,j,k):
  a,b=rot(i,j,r);p(x+a,y,z+b,k)
 for i in R(5):
  w=1 if abs(i)<=3 else 0
  for j in R(w):
   at(i,-1,j,mast)
   if abs(i)>=4:at(i,0,j,oak)
   elif j:at(i,0,j,slab('spruce'))
 if awning:
  for j in S:
   for i in (-2,1):post(x+rot(i,j,r)[0],0,z+rot(i,j,r)[1],2,'spruce_fence')
  for i in I(-2,1):
   for j in R(1):at(i,2 if j else 3,j,oak)
   at(i,2,0,slab('spruce',True))
 at(4,1,0,'lantern')
def water():
 for x,z,r in [(-23,27,0),(13,38,0),(52,30,0),(-69,37,0),(-52,31,0),(39,-7,1),(39,31,1),(39,67,1),(-56,24,1)]:ferry(m(x),m(z),r)
 for x,z,s in [(-12,23,1),(20,23,1),(-25,42,-1),(29,42,-1),(73,23,1),(-86,42,-1)]:
  x,z=m(x),m(z)
  fill(x-2,0,z,x+2,z+s*5,'spruce_planks')
  for i in S:
   for j in (2,5):
    post(x+i*2,-3,z+j*s,1,oak);p(x+i*2,2,z+j*s,'lantern')
  for i in R(1):p(x+i,1,z+s,'barrel')
 for z in (-7,-4,-1):
  for x in range(47,68,3):
   if (m(x),m(z)) in canals:p(m(x),0,m(z),'lily_pad')
def garden56():
 # A waterside pavilion on a raised post deck reached from the eastern walk.
 x,z=88,-13
 fill(82,1,-18,94,-8,oak)
 for s in S:
  for i in (-5,0,5):
   post(x+i,-3,z+4*s,7,red)
   p(x+i,2,z+4*s,stone)
   post(x+5*s,-3,z+i,7,red)
  fill(x-5,7,z+4*s,x+5,z+4*s,mast)
  fill(x+5*s,7,z-5,x+5*s,z+5,mast)
 for t in I(-13,-11):fill(68,1,t,82,t,oak);p(67,1,t,stair('spruce',3))
 for i in range(68,83,3):
  for j in (-13,-11):post(i,-3,j,2,mast)
 highroof(x,z,8,7,8,pine)
 for i,j,h in [(-84,-7,12),(-75,-19,10),(-55,-39,13),(-28,-20,10),(-32,-47,11),(-46,-49,12),(-11,-74,10),(30,-71,11),(74,-9,12),(50,-19,10),(66,-21,13),(59,2,9),(76,16,11),(86,-5,12),(-35,16,8),(-9,17,9),(28,16,8),(-50,44,10),(-7,50,8),(7,59,9),(31,67,10),(68,62,11),(86,46,9),(-21,60,8)]:
  if (m(i),0,m(j)) in B and (m(i),1,m(j)) not in B:tree(m(i),m(j),h+2,'cherry' if (i+j)%5==0 else 'azalea')
 for a,c in [(-68,-67),(-52,-18),(-86,20),(-46,13),(24,-7),(79,-8),(77,-54),(10,74),(-42,77)]:
  for i in range(8):
   x,z=m(a)+pick(list(R(3))),m(c)+pick(list(R(3)))
   if (x,0,z) not in B or (x,1,z) in B or (x,z) in bridges:continue
   h=pick([7,9,13,15]);p(x,0,z,'grass_block')
   post(x,1,z,h-3,'bamboo[age=1,leaves=none]')
   post(x,h-2,z,h,'bamboo[age=1,leaves=large]')
def willow(x,z,h):
 post(x,1,z,h-3,'oak_wood')
 for a,b,t in [(0,0,h),(3,2,h-2),(-3,1,h-3),(-1,-3,h-1)]:
  line((x,h//2,z),(x+a,t,z+b),'oak_wood')
  clump(x+a,t,z+b,3,2,3,leaves('oak'))
  for s in S:
   for dx,dz in [(s*3,0),(s*2,s*2),(0,-s*3)]:
    X=x+a+dx;Z=z+b+dz
    if (X,t,Z) in B:
     for y in I(t-pick([2,3,4,5,6]),t):
      if y>2 and (X,y,Z) not in B:p(X,y,Z,leaves('oak'))
def stall(x,z,k,q):
 for s in S:
  for t in S:post(x+s*2,1,z+t,4,oak)
 for i in R(2):
  for j in R(1):
   h=5-abs(j)
   if not j:p(x+i,h-1,z,oak)
   p(x+i,h,z+j,k if i%2==0 else 'white_terracotta')
 for i in R(1):
  p(x+i,1,z,oak);p(x+i,2,z,pick(q))
 for s in S:p(x+s*2,3,z+2,'lantern[hanging=true]');p(x+s*2,4,z+2,oak)
def waterside():
 for x,z,h in [(-87,21,11),(-46,21,11),(-28,22,10),(-17,22,8),(29,23,10),(50,22,12),(84,22,9),(15,43,9),(-68,44,11),(-31,44,11),(72,44,11),(48,4,12),(49,-40,10),(48,-58,9),(30,-53,11),(-46,58,10),(-65,61,12),(-20,75,11),(29,75,10)]:
  if (m(x),0,m(z)) in B and (m(x),1,m(z)) not in B:willow(m(x),m(z),h+2)
 for j,(x,z) in enumerate([(-81,15),(-68,15),(-25,16),(-14,15),(11,15),(20,15),(60,21),(77,17),(-47,46),(-17,47),(23,46),(59,45),(-12,66),(13,63)]):
  x,z=m(x),m(z)
  if all((x+i,1,z+h) not in B for i in R(2) for h in R(1)):
   stall(x,z,['red_terracotta','cyan_terracotta','yellow_terracotta','green_terracotta'][j%4],(['pumpkin','melon','hay_block'],['flower_pot','lantern'],['bookshelf','loom'])[j%3])
 # Small waterside stage at the crossing of the two canals.
 cx,cz=22,38
 fill(16,0,34,28,42,'spruce_planks')
 for i in (-5,5):
  for j in (-3,3):
   x,z=cx+i,cz+j
   post(x,-3,z,6,red);p(x,1,z,stone);p(x,5,z,brass)
 for j in (-3,3):
  fill(16,6,cz+j,28,cz+j,mast)
  for i in (-4,4):gong(cx+i,4,cz+j)
 for i in (-5,5):
  fill(cx+i,6,34,cx+i,42,mast)
  fill(cx+i,1,36,cx+i,40,'mangrove_fence')
 for i in R(3):
  post(cx+i,1,35,5,red if i%3==0 else 'blue_terracotta')
  p(cx+i,4,35,brass if i%3 else red)
 for u in (-3,3):p(cx+u,1,40,'note_block')
 highroof(cx,cz,8,5,7,pine)
 # Chinese covered walks at the rear gates.
 for s in S:
  X=s*31
  for z in I(-101,-22):
   for i in R(1):
    p(X+i,5,z,stair(kat,1 if i>0 else 3) if i else slab(slate))
    p(X+i,4,z,mast)
   if z%5==0:post(X-s,1,z,4,red)
  for z in (-31,-19,-43,-58):p(X,3,z,'lantern[hanging=true]')
 # Timber piers and canal loading bays.
 for x,z,h in [(-35,23,6),(-71,23,8),(54,23,7),(-42,42,7),(72,42,8)]:
  s=1 if z==23 else -1
  x,z=m(x),m(z)
  for i in R(2):
   for j in range(1,h+1):
    if (x+i,0,z+s*j) not in B:p(x+i,0,z+s*j,'spruce_planks')
  for u in S:
   post(x+u*2,-3,z+s*h,2,mast);p(x+u*2,3,z+s*h,'lantern')
  for i in (-1,1):p(x+i,1,z+s*2,'barrel')
 for x,z in [(-15,73),(25,69),(74,57),(-86,34),(71,-65),(-66,-67),(44,-4),(-58,19),(30,40)]:
  for i in range(22):
   a,b=m(x)+pick(list(R(4))),m(z)+pick(list(R(4)))
   if B.get((a,-1,b))=='water' and (a,0,b) not in B:p(a,0,b,'lily_pad')
 for x,z,t in [(-82,-64,12),(-72,-63,14),(-54,-26,12),(-33,-72,13),(78,-51,10),(75,-59,11),(84,-31,12),(84,-20,12),(63,65,13),(-32,73,10),(-2,-78,10),(-84,40,11)]:
  if B.get((m(x),0,m(z))) and not (m(x),1,m(z)) in B:tree(m(x),m(z),t,'oak')
def newdistrict():
 # Southern city gate and its covered arcades frame the route from the pier.
 frame(0,105,12,5,0,9,4,True,True,slate)
 frame(0,105,7,3,12,6,4,True,True,pine)
 for i in R(9):
  for z in (101,109):p(i,13,z,'mangrove_fence')
 for j in (-1,1):
  for x in I(11,41):
   X=j*x
   for z in I(115,119):
    if (X,-1,z) not in B:post(X,-2,z,-1,stone)
    p(X,0,z,stone if z in (115,119) else 'polished_andesite')
    p(X,6,z,stair(kat,2 if z>117 else 0) if z!=117 else tile)
    p(X,5,z,mast)
    if z==117:p(X,7,z,slab(slate))
   if x%4==1:
    for z in (115,119):post(X,1,z,5,red);p(X,1,z,stone)
    p(X,4,118,stair('spruce',0,True));p(X,4,116,stair('spruce',2,True))
   else:p(X,1,119,'mangrove_fence')
  for x in (13,21,29,37):p(x*j,4,117,'lantern[hanging=true]')
  lane(7*j,112,13*j,115,1)
 for i in R(4):
  for j in I(118,126):p(i,0,j,'spruce_planks')
 for i in (-4,4):
  for j in (119,122,126):
   post(i,-2,j,2,mast);p(i,3,j,'lantern')
 # Representative tributary warehouses on the east bank, around a private courtyard.
 for a in (96,114):
  for x in I(a-7,a+7):
   for j in I(-104,-91):
    if (x,0,j) not in B:post(x,-2,j,0,pick(deco))
  frame(a,-98,6,5,0,7,4,True,False,kat)
 for z in (-96,-90):
  fill(102,5,z,108,z,mast)
  fill(102,6,z,108,z,'deepslate_tiles')
 for s in S:
  for x in I(100,116):p(x,0,-88+s,pick(pave))
 # Gourd-shaped coffer and raised verge at the water market.
 for s in S:
  for i in R(12):
   z=-18+s*5
   if i%4 in (1,2):
    post(i,2,z,4,'brown_stained_glass')
    p(i,5,z,oak)
   if abs(i)<=1:post(i,1,z,5,None)
  for j in (-1,1):
   x=s*9;z=-73+j*6
   for t in (17,20):fill(x-1,t,z+j,x+1,z+j,red)
 # Quay guards at intervals along the long towpaths.
 for x in I(-128,126):
  for z in (34,61):
   if any(abs(x-m(a))<=6 for a in (0,-39,-76,67)) or (10<=x<=33):continue
   if (x,1,z) in B or (x,0,z) not in B or (x,z) in bridges:continue
   if (x%13)<8:
    p(x,1,z,slab('stone_brick') if x%4 else 'polished_andesite')
    if x%13==0 and x%4==0:p(x,2,z,'lantern')
 # Breathing room along the river, with alternating open courts, seats and loose stone.
 for x,z in [(-16,29),(-37,28),(38,26),(-92,29),(116,30),(-88,65),(-42,64),(37,63)]:
  for i in R(3):
   if (x+i,1,z) not in B and (x+i,0,z) in B:p(x+i,1,z,stair('spruce',2) if abs(i)<3 else 'tuff_bricks')
 for x in (-12,12):
  for z in (96,111):rod(x,z)
 # Pagoda enclosure with open gates facing the courtyard and the main street.
 for i in R(19):
  for s in S:
   for x,z in [(-59+i,-46+19*s),(-59+19*s,-46+i)]:
    if abs(i)<4:continue
    post(x,1,z,3,wall);p(x,4,z,slab(kat))
    if i%5==0:post(x,1,z,4,mast)
 lane(-59,-28,-59,-8,2);lane(-40,-46,-34,-46,1)
 for x,z in [(-70,-24),(-44,-20),(-35,-67),(-41,-71),(69,96),(88,98),(60,-75),(120,92)]:
  if (x,0,z) in B and (x,1,z) not in B:tree(x,z,12,'azalea')
def teahouse_and_looms():
 # X lanes are left clear to the jetty. Cut back the branches and relocate one produce stall.
 for x in I(-19,-7):
  for z in I(18,25):
   for y in I(1,8):
    if '_leaves' in B.get((x,y,z),''):p(x,y,z,None)
 box(14,1,21,18,5,24,None)
 # Deep timber screens and customs-house signboards. The central passage retains its original width.
 def shutter(face,tall=False):
  return ('dark_oak' if tall else 'spruce')+'_trapdoor[facing='+az[face]+',open=true,half=bottom]'
 def shade(x,y,z):
  # Small pendant lamps free the sightline from the street into the counter.
  p(x,y+2,z,'chain[axis=y]');p(x,y+1,z,'lantern[hanging=true]')
 def tea_table(x,y,z,r=0):
  p(x,y,z,slab('dark_oak',True))
  p(x,y+1,z,'flower_pot')
  for s in S:
   a,b=rot(s,0,r);p(x+a,y,z+b,stair('spruce',r+(3 if s>0 else 1)))
 def paintstripe(x,z,y,color):
  p(x,y,z,color)
  p(x,y,z+1,shutter(2,True))
 def front(X,Z,w,silk,up):
  # Two service windows, closed timber leaves folded against each outer jamb.
  for side in S:
   x=X+side*2
   post(x,1,Z+1,5,mast);p(x,1,Z+1,'polished_tuff')
   for i in range(3,w):
    a=X+i*side
    post(a,1,Z,4,None);post(a,1,Z+1,4,None)
    p(a,1,Z,'stripped_oak_wood');p(a,1,Z+1,slab('spruce',True))
    p(a,4,Z,'dark_oak_fence')
    p(a,4,Z+1,stair('dark_oak',2,True) if i==3 else slab('spruce',True))
    p(a,5,Z+1,oak)
    if i==w-1:
     post(a,2,Z,3,beam_black)
     post(a,2,Z+1,3,shutter(2,True))
    if silk:
     if i<w-1:p(a,2,Z,('cyan_terracotta' if i%2 else 'yellow_terracotta') if side==1 else ('red_terracotta' if i%2 else 'white_wool'))
     p(a,3,Z-1,slab('spruce',True))
    elif i==3:p(a,2,Z,'potted_azalea_bush' if side==1 else 'flower_pot')
    elif i==4:p(a,2,Z,'lantern' if side==1 else 'cake[bites=0]')
   for i in (2,w):
    a=X+i*side
    post(a,2,Z+1,5,mast)
    for t in S:p(a+t,5,Z+2,stair('dark_oak',3 if t<0 else 1,True))
    p(a,5,Z+2,oak);p(a,5,Z+3,slab('spruce',True))
   # Central doorway recessed behind a carved lintel with a transom and lacquered cheeks.
   x=X+side
   p(x,1,Z+1,'polished_tuff');post(x,2,Z+1,3,red)
   post(x,2,Z+2,3,shutter(2,True))
   p(x,4,Z+1,stair('spruce',1 if side<0 else 3,True))
   p(x,4,Z+2,stair('dark_oak',1 if side<0 else 3,True))
   p(x,5,Z+2,mast)
   p(x,6,Z+2,slab(kat))
  for i in R(w):
   x=X+i
   p(x,6,Z+2,pallet[kat] if abs(i) in (w,2) else slab(kat,True))
   p(x,6,Z+3,stair(slate,2) if i%3 else stair(kat,2))
   if abs(i) in (w,2):
    p(x,5,Z+3,stair('spruce',2,True))
    p(x,6,Z+4,slab(kat))
  for i in R(2):
   p(X+i,6,Z+3,pine if not silk else 'stripped_mangrove_wood')
   p(X+i,7,Z+3,slab('polished_deepslate'))
   if abs(i)<2:
    p(X+i,5,Z+3,'stripped_dark_oak_log[axis=x]')
    p(X+i,5,Z+4,'dark_oak_trapdoor[facing=north,open=true]' if i else ('chiseled_tuff_bricks' if not silk else 'chiseled_bookshelf[facing=south,slot_1_occupied=true,slot_4_occupied=true]'))
   if abs(i)==2:p(X+i,6,Z+5,slab('dark_oak',True))
  p(X,4,Z+1,slab('dark_oak',True));p(X,5,Z+2,mast)
  for i in (-2,2):
   a=X+i
   p(a,6,Z+4,mast);p(a,6,Z+5,slab('dark_oak',True))
   shade(a,3,Z+4)
  for j in I(Z,Z+5):
   for i in R(w):
    if (X+i,0,j) in B:p(X+i,0,j,'stone_bricks' if abs(i) in (2,w) else 'smooth_stone' if not i else 'polished_andesite' if j%3 else 'andesite')
  if up:
   # Upper dining gallery with alternating wooden mullions, shutters, projecting rails.
   for i in R(w):
    x=X+i
    if abs(i) in (w,2,0):
     post(x,7,Z+1,11,mast)
     p(x,7,Z+2,oak)
     p(x,11,Z+2,stair('spruce',2,True))
     p(x,12,Z+2,'stripped_oak_wood')
    else:
     post(x,8,Z,10,'brown_stained_glass')
     if i%3==0:p(x,9,Z,lamp)
     p(x,10,Z+1,'dark_oak_fence')
     p(x,8,Z+1,slab('spruce'))
     p(x,7,Z+2,'spruce_fence')
     if abs(i)==w-1:post(x,8,Z+1,10,shutter(2,True))
   for i in (-3,3):
    p(X+i,11,Z+2,'lantern[hanging=true]')
    p(X+i,12,Z+2,mast)
  if not silk:
   # Front tea counter, two tables in the inner court, stairs to a private dining room.
   for s in S:
    fill(X+3*s,1,Z-2,X+5*s,Z-2,slab('dark_oak',True))
    p(X+s*4,2,Z-2,'flower_pot' if s==1 else 'lantern')
    for j in range(2):
     tea_table(X+3*s,7,Z-2-j*3)
    tea_table(X+s*3,1,Z-11)
   fill(X-2,6,Z-9,X+2,Z-5,'spruce_planks')
   p(X,7,Z-3,'red_carpet');p(X,7,Z-4,'red_carpet')
   for i in R(2):
    p(X+i,1,Z-13,'bookshelf')
    p(X+i,2,Z-13,'bookshelf' if abs(i)==2 else 'flower_pot')
  else:
   # Textile bolts in three dyes, an open cutting bench and the treadle looms in the deep hall.
   for i,color in enumerate(['cyan_terracotta','white_wool','red_terracotta','yellow_terracotta']):
    x=X-5+i
    p(x,1,Z-13,oak);post(x,2,Z-13,4,color);p(x,3,Z-13,'white_terracotta')
    p(x,5,Z-13,mast)
    p(X+2+i,1,Z-12,'loom[facing=south]')
   for x in (X-4,X+4):
    for j in (1,2):
     p(x,1,Z-j,'loom[facing=south]')
    p(x,4,Z-1,'lantern[hanging=true]');p(x,5,Z-1,oak)
   fill(X+2,1,Z-10,X+5,Z-10,oak)
   for i in range(3):p(X+3+i,2,Z-10,'white_carpet')
  # Open service gardens stay on either side of the threshold.
  for s in S:
   x=X+4*s
   if not silk:
    tea_table(x,1,Z+4)
    p(x,1,Z+4,'spruce_planks')
    p(x,2,Z+4,'potted_bamboo' if s<0 else 'flower_pot')
    p(x+s*2,1,Z+3,'decorated_pot')
    p(x+s*2,2,Z+3,'potted_azalea_bush')
   else:
    # Dye-house trestles: thin end uprights and folded cloth edges in front.
    for n in (-1,1):
     post(x+n,1,Z+3,3,'dark_oak_fence')
     p(x+n,4,Z+3,slab('spruce'))
    p(x,4,Z+3,slab('spruce'))
    p(x,3,Z+3,'red_terracotta' if s<0 else 'cyan_terracotta')
    p(x,2,Z+3,'white_terracotta');p(x,1,Z+3,'loom[facing=south]')
    for n in R(1):
     p(x+n,1,Z+4,slab('spruce',True) if n==0 else stair('spruce',1 if n<0 else 3,True))
     p(x+n,2,Z+4,('red_carpet','yellow_carpet','white_carpet')[n] if s<0 else ('cyan_carpet','white_carpet','light_blue_carpet')[n])
 beam_black=mast
 front(-13,13,6,False,True);front(16,16,6,True,False)
 # Splayed bases, narrow shafts and a hooded lantern at the street corners.
 for x,z in ((-9,22),(10,22)):
  if B.get((x,5,z))==lamp:
   post(x,2,z,6,None)
   post(x,2,z,4,'dark_oak_fence')
   p(x,5,z,'lantern')
 # Side walls fronting the main route. Bracketed eaves run to the corner.
 for X,Z,s,h in [(-7,6,1,13),(10,9,-1,7)]:
  face=1 if s>0 else 3
  for j in I(-5,7):
   x=X+s;z=Z+j
   p(x,5,z,mast);p(x+s,5,z,stair('dark_oak',face,True))
   p(x+s,6,z,stair(kat,face))
   if j in (-5,-2,2,6):
    post(x,1,z,5,oak);p(x,1,z,'polished_tuff')
    p(x+s,4,z,stair('spruce',face,True))
   if j in (-4,3,7):
    p(x+s,5,z,oak)
    p(x+s,4,z,'lantern[hanging=true]')
  # The shop's fabric hanging from an extended cantilever is visible from the bridge.
  x=X+2*s
  fill(x,6,Z+6,x+s,Z+6,mast)
  p(x+s,5,Z+6,'chain[axis=y]')
  p(x+s,4,Z+6,'red_terracotta' if s<0 else 'green_terracotta')
  p(x+s,3,Z+6,'smooth_sandstone')
  p(x+s,2,Z+6,'mangrove_slab[type=top]')
def waterside_street():
 # A field of alternating long and square stones is bordered with narrow green-grey drains.
 def surface(x,z):
  u=abs(x)
  if u==7:return 'tuff_bricks'
  if u==6:return 'polished_tuff' if z%4 else 'chiseled_tuff_bricks'
  if u in (5,3):return 'polished_andesite'
  if u==4:return 'smooth_stone' if z%3 else 'andesite'
  if u==0:return 'smooth_stone' if z%8 else 'chiseled_stone_bricks'
  k=(z+(1 if x<0 else 0))%4
  return 'stone_bricks' if k in (0,1) else 'andesite' if k==2 else 'polished_andesite'
 for z in I(-11,100):
  for i in R(7):
   if (i,z) in bridges or B.get((i,0,z)) not in pave+deco+['moss_block','grass_block']:continue
   p(i,0,z,surface(i,z))
 for cz in (21,72,-3):
  for i in R(4):
   for j in R(4):
    x,z=i,cz+j
    t=abs(i)+abs(j)
    if t>4 or (x,z) in bridges:continue
    p(x,0,z,['chiseled_stone_bricks','polished_tuff','polished_andesite','smooth_stone','tuff_bricks'][t])
 for z in I(28,66):
  for x in R(4):
   if (x,z) not in bridges:continue
   y=bridges[x,z]
   if '_stairs' in B[x,y,z]:
    if abs(x) in (3,4):
     p(x,y,z,stair('polished_andesite' if abs(x)==3 else 'tuff_brick',2 if z<47 else 0))
   else:p(x,y,z,'polished_tuff' if abs(x)==4 else 'polished_andesite' if abs(x)==3 else 'smooth_stone' if not x else stone)
  for s in S:
   x=s*5;y=bridges[s*4,z]
   p(x,y,z,'polished_andesite')
   if z%4==0 or z in (47,66):
    p(x,y+1,z,'chiseled_stone_bricks')
    p(x,y+2,z,'polished_andesite')
    p(x,y+3,z,'lantern' if z%8==0 or z in (28,47,66) else slab('polished_tuff'))
   else:
    p(x,y+1,z,'stone_brick_wall')
    p(x,y+2,z,slab('polished_andesite'))
   if y>=1:
    p(x+s,y-1,z,slab('polished_tuff',True))
    if z%3==0:p(x+s,y-2,z,stair('polished_andesite',1 if s>0 else 3,True))
 # Quayside tea terraces with open sight lines to the river.
 for s in S:
  x=s*12
  for i in R(4):
   for j in I(24,33):
    if (x+i,0,j) in B:p(x+i,0,j,'polished_andesite' if abs(i)==4 else 'stone_bricks' if j%4==0 else 'andesite')
  for i in (-3,3):
   for j in (26,32):
    X=x+i
    if (X,1,j) in B:continue
    post(X,1,j,4,oak);p(X,1,j,'polished_tuff')
    p(X,5,j,slab('dark_oak'))
  for i in (-2,2):
   X=x+i
   if s<0:
    p(X,1,29,slab('spruce',True));p(X,2,29,'flower_pot')
    for u in S:p(X,1,29+u,stair('dark_oak',0 if u>0 else 2))
   else:
    p(X,1,29,'loom[facing=south]');p(X,2,29,'red_carpet' if i<0 else 'cyan_carpet')
    p(X,1,30,slab('dark_oak'))
  for j in (26,32):
   fill(x-3,4,j,x+3,j,mast)
   for i in S:p(x+i*2,3,j,'lantern[hanging=true]')
  for i in (-3,3):fill(x+i,4,26,x+i,32,mast)
  for i in R(3):
   if abs(i)!=2:
    for j in I(26,32):
     p(x+i,5,j,slab('spruce') if j%2 else slab('dark_oak'))
  for j in I(26,32):
   p(x+3*s,1,j,'spruce_fence' if j not in (26,32) else 'polished_tuff')
  for q in range(4):
   X=s*(8+q)
   for j in I(34,38):p(X,0,j,'spruce_planks')
   if q in (0,3):
    post(X,-2,38,1,oak);p(X,2,38,'lantern')
 ferry(-15,40,0,True);ferry(13,42,0,False)
 # Frame the craftsman's stalls with a folded blind and coloured lintel in the higher streets.
 for n,(cx,cz,w,d,r,storeys) in enumerate(lots):
  if r not in (0,2) or n in (5,6):continue
  s=1 if not r else -1
  for side in S:
   X=cx+side*2
   for i in R(1):
    p(X+i,5,cz+s*(d+2),stair('dark_oak',r+(3 if i>0 else 1),True) if i else oak)
   if n%3==1:
    p(X,5,cz+s*(d+3),oak)
    p(X,4,cz+s*(d+3),'lantern[hanging=true]')
   else:
    p(X,5,cz+s*(d+3),slab('spruce',True))
   for j in I(3,w-1):
    a=cx+j*side
    p(a,4,cz+s*(d+1),'dark_oak_fence')
    if not j%2:p(a,3,cz+s*(d+1),'spruce_trapdoor[half=top,facing='+az[(r+2)%4]+',open=true]')
    if j==4:
     p(a,2,cz+s*(d+1),'flower_pot' if n%2 else 'potted_azalea_bush')
  for i in R(1):
   p(cx+i,5,cz+s*(d+2),['green_terracotta',pine,red,'cyan_terracotta'][n%4])
def clean():
 q=[(0,0,0)];s=set(q)
 for x,y,z in q:
  for u in ((x-1,y,z),(x+1,y,z),(x,y-1,z),(x,y+1,z),(x,y,z-1),(x,y,z+1)):
   if u not in s and u in B:q.append(u);s.add(u)
 tail=set(B)-s
 if tail:print('loose',len(tail),[(a,B[a]) for a in sorted(tail)[:12]])
 for u in tail:
  assert 'leaves' in B[u] or u[1]<1,(u,B[u])
  del B[u]
def walkcheck():
 # Approaches, common passages and the ten bridge decks are evaluated against the final field.
 for (x,z),y in bridges.items():
  assert all((x,y+i,z) not in B for i in (1,2)),(x,y,z)
 heights=bridges.copy()
 for i in R(14):
  for j in R(14):heights[-59+i,-46+j]=2
 heights[-59,-31]=2
 for i in R(3):
  for z in range(-68,-63):heights[i,z]=2
 def valid(x,z):
  y=heights.get((x,z),0)
  return (x,y,z) in B and all((x,y+h,z) not in B or '_door[' in B[x,y+h,z] for h in (1,2))
 q=[(0,123)];seen=set(q)
 for x,z in q:
  for a,c in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
   if (a,c) in seen or not valid(a,c):continue
   y=heights.get((x,z),0);t=heights.get((a,c),0)
   if abs(y-t)>1:continue
   if t!=y:
    xh,zh=(x,z) if y>t else (a,c)
    stairdir=(xh*2-a-x,zh*2-c-z)
    if 'stairs[facing='+az[[rot(0,1,i) for i in range(4)].index(stairdir)] not in B[xh,max(y,t),zh]:continue
   seen.add((a,c));q.append((a,c))
 print('paths',len(doors),len(seen),'cells')
 for x,y,z in doors:
  v=B[x,y+1,z];assert '_door[' in v,(x,y,z)
  i=az.index(v.partition('facing=')[2].split(']')[0])
  dx,dz=rot(0,1,i)
  assert all((x+dx*s,z+dz*s) in seen for s in (-1,0,1)),(x,y,z)
 return seen
def verify():
 start=(0,123)
 def clear(x,z):
  y=bridges.get((x,z),0)
  if (x,y,z) not in B:return False
  return all(not B.get((x,h,z)) or '_door[' in B[x,h,z] for h in (y+1,y+2))
 q=[start];seen=set(q)
 for x,z in q:
  for u in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
   if u not in seen and clear(*u):seen.add(u);q.append(u)
 missing=[(x,y,z) for x,y,z in doors if y==0 and (x,z) not in seen]
 print('walkable',len(seen),'missing',missing)
 for x,y,z in doors:
  if not '_door[' in B.get((x,y+1,z),''):print('invalid',x,y,z)
 points=[(0,bridges.get((0,z),0),z) for z in [123,112,105,95,90,68,66,64,62,60,58,56,54,47,40,38,36,34,32,30,28,10,-1,-18,-34,-57,-61,-62,-63]]
 for z in I(-64,123):
  y=bridges.get((0,z),2 if z<=-64 else 0)
  if any(B.get((0,h,z)) and '_door[' not in B[0,h,z] for h in (y+1,y+2)):print('blocked',z,y,B.get((0,y+1,z)),B.get((0,y+2,z)))
 points.append((0,2,-64));return points
def build():
 B.clear();bridges.clear();doors.clear();lots.clear();canals.clear();rng.seed(5612)
 ground();bridges_all();precinct();pagoda();paifang(0,85);paifang(0,10);towns();water();garden56();waterside();newdistrict()
 teahouse_and_looms();waterside_street()
 for (x,z),y in bridges.items():
  for t in (y+1,y+2,y+3):
   if '_leaves' in B.get((x,t,z),''):p(x,t,z,None)
 clean();points=verify();walkcheck()
 from town_joints import connect;connect(B)
 finish('56 烟汀府')
 settings={'name':'烟汀府','file':'56 烟汀府','poses':{'front':[2,9,4,91,146,269,42],'detail':[-31,24,-33,74,49,129,45],'street':[0,8,14,1,3,27,65],'rear':[23,11,4,30,28,37,48],'night':[-4,18,15,92,73,166,47]},'light':{'dir':-34,'level':38,'power':1.03},'points':points,'note':'穿过南门双檐和跨河石桥，经过临水戏台，沿中轴走入府第。街屋以天井串联前后厅，西岸七层浮图可从水市望见。'}
 if not (root/'survey/realm56.json').exists():
  (root/'survey/realm56.json').write_text(json.dumps(settings,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':build()
