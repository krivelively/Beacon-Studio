"""Amber Springs | Granadan town on five hillside landings. South = +Z."""
from fantasy import *
from math import pi,sqrt
import json
rng.seed(58029)
S=(-1,1)
milk='smooth_quartz';rose='white_terracotta';sand='sandstone';linen='mushroom_stem'
cut='cut_sandstone'; brick='bricks'; rust='terracotta';tilegreen='dark_prismarine'
clay='polished_granite';moss='moss_block'; dirt='coarse_dirt'
wood='stripped_dark_oak_wood'; grass='grass_block'
plank='spruce_planks';peacock='cyan_terracotta';sea='waxed_weathered_cut_copper'
floor=['sandstone','smooth_sandstone','andesite','stone','polished_andesite','tuff_bricks']
roofbrick=['brick','brick','polished_granite','granite']
doors=[];hmap={};roads=set();landings=[(60,4),(33,4),(3,5),(-25,5)]
def H(z):return sum(max(0,min(a-z,n)) for a,n in landings)
def pave(x,z,y,mat):
 if (x,z) in hmap:
  p(x,y,z,mat);roads.add((x,z))
def terrain():
 for x in R(103):
  for z in R(94):
   c=atan2(z,x)
   f=hypot(x/96,z/88)+.028*cos(5*c)+.03*sin(9*c)+.014*sin(x*.55+z*.3)
   if f>1:continue
   y=H(z)
   r=max(0,min(1,(f-.78)*5))
   if x*x>125 or z<-65:
    y+=round(r*(2+3*sin(x*.15+z*.07)+1.2*sin(x*.26-z*.37)+2*cos(z*.27))*(1.8 if z<-55 else 1))
   hmap[x,z]=y
 for (x,z),y in hmap.items():
  t=min(hmap.get((x+i,z+j),y) for i,j in [(1,0),(0,1),(-1,0),(0,-1)])
  ground=pick([grass,grass,moss,grass,grass,dirt,'rooted_dirt','packed_mud'])
  if t<y-1:ground=pick([grass,'andesite','tuff','stone'])
  p(x,y,z,ground)
  for h in range(min(t-1,y-2),y):p(x,h,z,pick(['stone','tuff','andesite','stone','granite']))
 for z in I(-68,90):
  for x in R(8):
   if (x,z) not in hmap:continue
   y=H(z)
   if y>H(z+1):k=stair('smooth_sandstone' if abs(x)<7 else 'polished_granite',2)
   else:k=pick([cream,sand,cut,cream]) if abs(x) not in (2,7) else clay
   pave(x,z,y,k)
   if y==H(z+1) and abs(x) in (0,6) and not z%5:p(x,y,z,'light_blue_glazed_terracotta')
 for z,w in [(63,60),(53,64),(36,68),(26,77),(6,80),(-5,75),(-22,70),(-32,64),(-60,40)]:
  for x in I(-w,w):
   for j in R(1):
    if hmap.get((x,z+j))==H(z):pave(x,z+j,H(z),pick(floor))
 for s in S:
  for a in (26,45,63):
   x=s*a
   for z in I(-52,57):
    for i in R(1):
     if hmap.get((x+i,z))!=H(z):continue
     pave(x+i,z,H(z),stair('stone_brick',2) if H(z)>H(z+1) else pick(floor))
def plot(x,z,w,d,y):
 for i in I(x-w,x+w):
  for j in I(z-d,z+d):
   a=hmap.get((i,j),y-2)
   for t in range(y+1,a+1):p(i,t,j,None)
   for t in range(a-1,y):p(i,t,j,stone)
   hmap[i,j]=y
   p(i,y,j,pick([cream,cream,cut,sand]))
def hedge(x,y,z,shade=False):p(x,y,z,leaves('azalea' if shade else 'flowering_azalea'))
def cypress(x,z,y,h):
 post(x,y+1,z,y+h-2,'spruce_log')
 for t in range(3,h+1):
  size=1 if t<h-1 else 0
  for i in R(size):
   for j in R(size):
    if t>=h-4 and i*j:continue
    if i==j==0 or (x+i,y+t,z+j) not in B:p(x+i,y+t,z+j,leaves('spruce'))
def palm(x,z,y,h=11):
 # Lift the crown off the market, bend the trunk to catch the sun, then fan out asymmetric fronds.
 tilt=1 if x>0 else -1
 top=y+h
 stem='jungle_log'
 post(x,y+1,z,top-4,stem)
 X=x+tilt
 p(X,top-4,z,'jungle_log[axis=x]')
 post(X,top-3,z,top,stem)
 for t in range(8):
  arc=t*pi/4+.16
  length=4+(x+z+t)%3
  start=(X,top,z)
  for n in range(1,length+1):
   a=X+round(cos(arc)*n);b=z+round(sin(arc)*n)
   lift=round(1.55*sin(n*pi/length)-(n/length)**4*(1+t%2))
   end=(a,top+lift,b)
   line(start,end,leaves('jungle' if n<length else 'acacia'))
   if n==length-2 and t%2:p(a,top+lift-1,b,leaves('jungle'))
   start=end
 for t in range(4):
  a,b=rot(0,1,t)
  p(X+a,top-1,z+b,'brown_terracotta')
  line((X,top+1,z),(X+2*a,top+3+t%2,z+b*2),leaves('acacia'))
 p(X,top+1,z,leaves('jungle'));p(X,top+2,z,leaves('acacia'))
def lantern(x,y,z):
 post(x,y+1,z,y+2,sand);p(x,y+3,z,slab('smooth_sandstone',True));p(x,y+4,z,'lantern')
def roof(x,z,w,d,e,k='brick',steep=False):
 # Raised hip ridges, rafter tails and bronze flashing accompany each course.
 for i in R(w):
  for j in R(d):
   u=x+i;v=z+j
   a=w-abs(i);b=d-abs(j);q=min(a,b)
   h=e+(q if steep else q//2)
   r=(1 if i>0 else 3) if a<b else (2 if j>0 else 0)
   stem=k
   if k=='brick':
    vj=sin(i*.8+j*.17+x)+cos(j*.72-i*.45+z)
    stem='polished_granite' if vj>1 else 'granite' if vj<-.85 else k
   block={'brick':brick}.get(stem,stem)
   cap='polished_granite' if k=='brick' else sea
   p(u,h-1,v,block if q else slab('spruce',True))
   if a==b or q==min(w,d):
    p(u,h,v,cap)
    if q%2 or steep:p(u,h+1,v,slab(cap))
   elif steep:p(u,h,v,stair(stem,r))
   elif q%2:p(u,h,v,block)
   else:p(u,h,v,slab(stem))
   if not q and (j if not a else i)%3==0:
    p(u,h-1,v,oak);p(u,h-2,v,stair('spruce',r,True))
def entry(x,y,z,r=0):
 dx,dz=rot(0,1,r)
 for q in I(-1,2):
  a=x+q*dx;b=z+q*dz
  post(a,y+1,b,y+3,None)
  if q>0:
   for h in range(y+1,hmap.get((a,b),y)+1):p(a,h,b,None)
   p(a,y,b,cream);p(a,y-1,b,cut)
   hmap[a,b]=y;roads.add((a,b))
 door(x,y+1,z,r,'dark_oak');p(x,y+3,z,lamp)
 for i in S:
  a,b=rot(i,0,r)
  post(x+a,y+1,z+b,y+3,cut)
  p(x+a+dx,y+3,z+b+dz,stair('smooth_sandstone',r+2,True))
 p(x+dx,y+4,z+dz,slab('polished_granite'))
 doors.append((x,y,z,dx,dz))
def win(x,y,z,r=0,w=0,bloom=False,shutter=False):
 dx,dz=rot(0,1,r)
 for i in R(w):
  a,b=rot(i,0,r);u=x+a;v=z+b
  post(u,y,v,y+1,'light_gray_stained_glass' if (x+z)%2 else 'brown_stained_glass')
  p(u,y+2,v,lamp if not i and (x-z+y)%3 else 'brown_stained_glass')
  p(u+dx,y+3,v+dz,stair('spruce',r+2,True))
  p(u+dx,y-1,v+dz,slab('smooth_sandstone',True))
  if bloom:hedge(u+dx,y,v+dz,i!=0)
  elif w and not i:post(u+dx,y,v+dz,y+1,'dark_oak_fence')
 if shutter:
  for s in S:
   a,b=rot((w+1)*s,1,r)
   post(x+a,y,z+b,y+2,'spruce_trapdoor[open=true,facing='+az[(r+2)%4]+']')
def gallery(x,y,z,num,r=0,style=0):
 # Five-block bays with projecting red and pale voussoirs.
 for i in range(num*6+1):
  u,v=rot(i,0,r);a=x+u;b=z+v;dx,dz=rot(0,1,r)
  t=i%6;w=min(t,6-t)
  if w==0:
   post(a,y+1,b,y+7,'smooth_quartz' if style==0 else cut)
   p(a,y+1,b,clay);p(a,y+5,b,peacock if not style else 'bricks')
  if w==1:p(a,y+5,b,stair('smooth_sandstone',r+(1 if t==1 else 3),True))
  for h in range(6+w//2+(w==3),9):
   p(a,y+h,b,cream)
  k=y+min(7,5+w)
  p(a+dx,k,b+dz,clay if t%2 else milk)
  p(a+dx,y+8,b+dz,slab('smooth_sandstone',True))
  if t==3:
   p(a,y+8,b,cream);hang(a,y+7,b,2)
def mosaic(x,y,z,w,d):
 for i in R(w):
  for j in R(d):
   k=cream
   if i%6==0 or j%6==0:k='polished_diorite'
   if not (i+j)%8 or not (i-j)%8:k='polished_granite' if (i+j)%4 else 'light_blue_glazed_terracotta'
   p(x+i,y,z+j,k)
def pool(x,y,z,w,d):
 for i in R(w):
  for j in R(d):
   if abs(i)==w or abs(j)==d:p(x+i,y,z+j,sea if (i+j)%2 else 'prismarine_bricks')
   else:
    p(x+i,y-1,z+j,'prismarine');p(x+i,y,z+j,'water')

def bentroof(x,z,w,d,e,steep=False):
 # Each court is roofed as separate wings. Along the rakes, folded rows close over the angled hips.
 def course(u):return round(u*(1.38 if steep else 1.13)+.038*u*u)
 for a in R(w):
  for b in R(d):
   i=x+a;j=z+b
   qx=w-abs(a);qz=d-abs(b);q=min(qx,qz)
   r=(1 if a>0 else 3) if qx<qz else (2 if b>0 else 0)
   H=course(q);h=e+H//2
   hue=sin(.66*i+.28*j)+.68*cos(.29*i-.75*j)+.42*sin(i*4.2-j*2.82)
   k='polished_granite' if hue<-.28 else 'brick' if hue>.35 else 'granite'
   fill='bricks' if k=='brick' else k
   ridge=qx==qz or q==min(w,d)
   if q==0:
    p(i,h-1,j,slab('dark_oak',True))
    if (a if qz==0 else b)%3==0 or not qx+qz:
     p(i,h-1,j,oak);p(i,h-2,j,stair('spruce',r,True))
    p(i,h,j,slab('brick' if (a+b)%4 else k))
   else:
    post(i,e-1 if q<2 else h-2,j,h-1,fill)
    if course(min(q+1,w,d))-H>=2:p(i,h,j,stair(k,r))
    else:p(i,h,j,fill if H%2 else slab(k))
   if q==0 and (a if qz==0 else b)%4==0:
    dx,dz=rot(0,-1,r)
    # A half-round clay drip edge, small enough to leave the arris visible.
    p(i,h-1,j,brick)
    p(i,h-2,j,stair('dark_oak',r,True))
   if ridge:
    p(i,h,j,clay)
    if H%2:p(i,h+1,j,slab('brick'))
    if qx==qz==min(w,d):
     p(i,h+1,j,brick);p(i,h+2,j,slab('granite'))
def stack(x,y,z):
 for i in (x,x+1):
  post(i,y,z,y+4,clay if x==i else brick)
  p(i,y+4,z,'mud_brick_wall');p(i,y+5,z,slab('brick'))
  for s in S:p(i,y+2,z+s,stair('brick',2 if s==1 else 0,True))
def portico(x,y,z):
 # Double door in a recessed brick horseshoe surround with a pierced transom and side lamps.
 entry(x,y,z)
 for i in (0,1):
  for t,part in enumerate(('lower','upper'),1):
   p(x+i,y+t,z,'dark_oak_door[half='+part+',hinge='+('left' if i==0 else 'right')+',facing=south]')
  p(x+i,y+3,z,'spruce_trapdoor[facing=north,half=bottom,open=true]')
  p(x+i,y+4,z,lamp)
  post(x+i,y+1,z+1,y+4,None)
 for i in I(-3,4):
  u=x+i;m=abs(i-.5)
  if m>=1.5:
   post(u,y+1,z,y+5,wood if m<2 else cut)
   if m>2:
    post(u,y+1,z+1,y+5,'smooth_sandstone' if m==2.5 else clay)
    p(u,y+1,z+1,stone)
   else:p(u,y+4,z+1,stair('smooth_sandstone',1 if i<0 else 3,True))
  h=6-int(m*.76)
  p(u,y+h,z+1,cream if i%2 else clay)
  p(u,y+6,z+1,oak)
  if m<=2.5:p(u,y+6,z+2,slab('granite',True))
  if m==2.5:
   p(u,y+5,z+2,oak);hang(u,y+4,z+2)
def riad(x,z,w,d,st,n=2,y=None):
 # Two masonry storeys span the plot. A shaded walk rings the open lightwell and a higher north range.
 if y==None:y=H(z)
 plot(x,z,w,d,y)
 wall=[linen,rose,sand,cream,'white_terracotta',cream,'smooth_quartz'][st%7]
 openings=max(2,w-6)
 for a in R(w):
  for b in R(d):
   u=x+a;v=z+b
   edge=abs(a)==w or abs(b)==d
   inner=abs(a)<=openings and abs(b)<=d-5 and d>=7
   if inner:
    p(u,y,v,'polished_diorite' if a%2 else 'polished_granite')
    continue
   for t in range(1,n+1):
    p(u,y+6*t,v,'spruce_planks')
   if edge:
    for t in I(1,6*n):
     mat=wall
     if t==1:mat=pick([stone,stone,'andesite',clay])
     if abs(a)==w and abs(b)==d:mat=cut if t%2 else cream
     if t%6==0:mat=clay if st%2 else 'stripped_spruce_wood'
     if t==6*n:mat=cream
     p(u,y+t,v,mat)
 if d>=7:
  if d>7:pool(x,y,z,1,1)
  for s in S:
   for t in S:
    post(x+s*(openings+1),y+1,z+t*(d-4),y+6*n,'quartz_pillar')
   for a in I(-openings,openings):
    for h in range(1,n+1):p(x+a,y+h*6,z+s*(d-5),slab('spruce',True))
 for r in range(4):
  a,b=(w,d) if not r%2 else (d,w)
  if a<4:continue
  for j in range(n):
   panes=(-a+2,a-2) if a<9 else (-a+2,-a+5,a-5,a-2)
   for i in panes:
    if r==0 and j==0 and -4<=i<=4:continue
    dx,dz=rot(i,b,r);win(x+dx,y+2+j*6,z+dz,r,int(a<9),j and (i+st+r)%3==1,(st+r+j)%2==1)
   if (r or j) and a>=5:
    dx,dz=rot(0,b,r)
    win(x+dx,y+2+j*6,z+dz,r,1,j==1,False)
   for i in (-a,a):
    dx,dz=rot(i,b+1,r)
    post(x+dx,y+1+j*6,z+dz,y+5+j*6,'cut_sandstone' if j else 'polished_granite')
    p(x+dx,y+6+j*6,z+dz,slab('smooth_sandstone',True))
 # Horizontal upper galleries and deep tile canopies.
 for r in (0,1 if st%2 else 3):
  a,b=(w,d) if not r%2 else (d,w)
  if n<2:continue
  span=min(a-1,4+st%3)
  for t in R(span):
   for c in (1,2):
    dx,dz=rot(t,b+c,r)
    p(x+dx,y+6,z+dz,'spruce_planks' if c==1 else slab('spruce',True))
    if c==2:p(x+dx,y+7,z+dz,'dark_oak_fence')
    if abs(t)==span or t==0:
     p(x+dx,y+5,z+dz,stair('spruce',r+2,True))
     if c==2 and abs(t)==span:post(x+dx,y+7,z+dz,y+10,oak)
    p(x+dx,y+12-c,z+dz,stair('brick' if st%2 else 'polished_granite',r+2))
    if c==2 and t%4==2:hedge(x+dx,y+7,z+dz,t<0)
 portico(x,y,z+d)
 # Cross-wings flank a central patio. On some houses one turns into a rooftop loggia.
 h=y+6*n+2
 if d<7:
  bentroof(x,z,w+1,d+1,h)
 elif st in (1,11,12,19):
  # Deep ceramics workshop. A single broad ridge over drying lofts and projecting kilns.
  bentroof(x,z,w+1,d+1,h,st==1)
  for s in S:
   u=x+s*(w-3);v=z-2
   stack(u,h+3,v)
   if st%2==1:
    box(x+s*3-1,h+1,z+d-4,x+s*3+1,h+4,z+d-1,cream)
    win(x+s*3,h+1,z+d-1,0,0,False,True)
    bentroof(x+s*3,z+d-2,2,2,h+6)
 elif st in (4,8,9,17):
  # The L wing keeps one half of the roof available as a covered terrace.
  side=1 if st%2 else -1
  box(x-w,h-2,z-d,x+w,h-2,z+d,cream)
  for i in R(w):
   p(x+i,h-1,z+d,cut if i%3 else rose)
   if not i%3:p(x+i,h,z+d,slab('smooth_sandstone'))
   if i*side<0:hedge(x+i,h-1,z+d-1,i%3)
  for j in R(d):
   p(x-w*side,h-1,z+j,cream)
  for t in S:post(x-w*side,h-1,z+d*t,h+1,oak)
  bentroof(x,z-d+3,w+1,4,h+1)
  xx=x+(w-3)*side;zz=z+2
  box(xx-3,h-1,zz-5,xx+3,h+4,zz+5,wall)
  for s in S:
   for t in S:
    post(xx+3*s,h-1,zz+5*t,h+4,oak)
   win(xx+3*s,h,zz+2,1 if s<0 else 3,1,True)
   win(xx+3*s,h,zz-2,1 if s<0 else 3,1)
  win(xx,h,zz+5,0,1,True,True)
  if st==9:roof(xx,zz,4,6,h+6,tilegreen)
  else:bentroof(xx,zz,4,6,h+6,True)
  for i in I(1,w):
   for a in (2,5):
    if i in (1,w):post(x-i*side,h-1,z+a,h+2,oak)
    p(x-i*side,h+3,z+a,wood)
   for j in I(2,5):
    p(x-i*side,h+3,z+j,slab('spruce') if i%2 else 'spruce_fence')
    if i%3==0:hedge(x-i*side,h+4,z+j,j!=4)
  # Screened family terrace. Keep one free access lane between the wall and the table.
  def at(i,t,j,k):p(x-i*side,h-2+t,z+j,k)
  c=(w+1)//2
  for i in I(1,w-1):
   for j in I(1,d-1):
    if abs(i-c)==2 or j in (2,6):at(i,0,j,'polished_granite' if (i+j)%2 else 'light_blue_glazed_terracotta')
    elif abs(i-c)<2 and 2<j<6:at(i,0,j,'polished_diorite')
  for j in (3,4,5):
   at(c,1,j,slab('dark_oak',True) if j!=4 else 'spruce_planks')
   for s in S:
    if j!=4:at(c+s,1,j,stair('spruce',1 if -s*side<0 else 3))
  at(c,2,3,'cake[bites=1]')
  at(c,2,4,'potted_red_tulip')
  at(c,2,5,'flower_pot')
  # Copper-lit corbels and the herb trays facing the street.
  for i in (1,w):
   for j in (2,5):
    at(i,1,j,clay)
    at(i,4,j,stair('spruce',2 if j==5 else 0,True))
    at(i,5,j,oak)
   at(i,4,6,oak)
   at(i,3,6,'lantern[hanging=true]')
  for i in (2,w-2):
   at(i,5,2,wood)
   at(i,4,2,'chain[axis=y]');at(i,3,2,'lantern[hanging=true]')
  for j in (2,3,4,5):
   at(w,1,j,'stripped_spruce_wood' if j in (2,5) else 'polished_granite')
   if j in (3,4):at(w,2,j,'potted_azalea_bush' if j==3 else 'potted_white_tulip')
  for i in (1,w-1):
   at(i,1,d-1,'terracotta');at(i,2,d-1,'potted_flowering_azalea_bush')
  for i in range(1,w+1):
   if i%3==0:at(i,2,d,slab('polished_granite'))
  # Access from the stair landing in the cross wing.
  xx=x+(w-6)*side
  for t in (h-1,h,h+1):
   p(xx,t,z+2,None);p(xx+side,t,z+2,None);p(xx-side,t,z+2,None)
  door(xx,h-1,z+2,3 if side<0 else 1,'spruce')
  p(xx,h+1,z+2,lamp)
  if st in (8,17):
   bentroof(x-side*c,z+3,c,3,h+5)
  stack(x-(w-3)*side,h+3,z-d+3)
 else:
  for s in S:
   j=z+s*(d-2)
   if s==1 and st%4==2:
    box(x-w,h-2,j-2,x+w,h-2,j+2,cream)
    for i in R(w):
     p(x+i,h-1,j+2,cut if i%3==0 else 'sandstone_wall')
     if i%3==0:post(x+i,h,j+2,h+3,oak)
    bentroof(x,j,w+1,3,h+5)
   else:
    rise=2 if s<0 and st%3==2 else 0
    if rise:box(x-w,h-1,j-2,x+w,h,j+2,wall)
    bentroof(x,j,w+1,3,h+rise,st%2)
   bentroof(x+s*(w-2),z,3,d-2,h+(st%2))
  k=1 if st%2 else -1
  if st%3!=1:
   # Cross-gabled loft with shutters and an iron weather vane.
   xx=x+k*(w-3);zz=z+(-d+3 if st%2 else d-3)
   box(xx-2,h-1,zz-2,xx+2,h+3,zz+2,cream if st%2 else wall)
   win(xx,h,zz+2,0,0,False,True)
   win(xx+k*2,h,zz,3 if k>0 else 1)
   bentroof(xx,zz,3,3,h+5,True)
  if st%4!=2:stack(x-k*(w-3),h+1,z-d+2)
 for i in S:
  p(x+i*3,y+1,z-d+1,'bookshelf');p(x+i*3,y+2,z-d+1,'lantern')
  hang(x+i*(w-2),y+5,z+d-2)
def tower(x,y,z,w,h,mode=0):
 # The patterned plaster of the campanile is distinct from the fortress towers.
 wall=cream if mode==1 else rust
 for r in range(4):
  for i in R(w):
   u,v=rot(i,w,r);a=x+u;b=z+v
   dx,dz=rot(0,1,r)
   for t in I(1,h):
    k=wall
    if t<=3:k=clay if mode!=1 else cut
    if mode!=1 and sin(i*.85+t*.13+x)+.45*sin(t*.57+i*.42)>.8:k='granite' if t%2 else 'polished_granite'
    if abs(i)==w:k=cut if mode==1 else 'bricks'
    if t%8==0:k='bricks' if mode else 'granite'
    if 5<=t<=h-5 and t%8 in (5,6) and i in (-2,2):k='brown_stained_glass'
    p(a,y+t,b,k)
   if mode==1:
    for t in I(5,h-3):
     if abs(i)<=w-1 and ((i+t)%6==0 or (i-t)%6==0):
      p(a,y+t,b,'polished_granite')
     if abs(i)<=w-1 and not i%2 and t%6==0:
      p(a+dx,y+t,b+dz,'waxed_weathered_cut_copper' if i else 'light_blue_glazed_terracotta')
    for t in (7,15,23):
     if t<h-6 and i in (-2,2):
      post(a,y+t,b,y+t+3,'brown_stained_glass')
      p(a+dx,y+t-1,b+dz,slab('smooth_sandstone',True))
      p(a,y+t+3,b,lamp)
   if abs(i)%2==0:
    p(a+dx,y+h-2,b+dz,stair('brick',r+2,True))
    p(a+dx,y+h-1,b+dz,brick)
   p(a+dx,y+h,b+dz,cut if mode else clay)
   if not mode:
    p(a+dx,y+h+1,b+dz,rust)
    if (i+w)%2==0:post(a+dx,y+h+2,b+dz,y+h+3,brick)
  for v in (w+1,):
   u,b=rot(v,v,r);p(x+u,y+h,z+b,brick)
 box(x-w,y+h,z-w,x+w,y+h,z+w,cream)
 if mode:
  for s in S:
   for t in S:
    post(x+s*(w-1),y+h+1,z+t*(w-1),y+h+7,cream)
  for r in range(4):
   for i in R(w-1):
    u,v=rot(i,w-1,r)
    p(x+u,y+h+1,z+v,'sandstone_wall')
    if abs(i)>=w-2 or i==0:post(x+u,y+h+2,z+v,y+h+6,cut)
    p(x+u,y+h+6,z+v,cream)
    if abs(i)==2:p(x+u,y+h+5,z+v,slab('smooth_sandstone',True))
  box(x-w+1,y+h+7,z-w+1,x+w-1,y+h+7,z+w-1,cream)
  box(x-1,y+h+3,z-1,x+1,y+h+4,z+1,'yellow_terracotta')
  post(x,y+h+5,z,y+h+6,chain)
  box(x-w,y+h+8,z-w,x+w,y+h+9,z+w,cream)
  roof(x,z,w+1,w+1,y+h+9,tilegreen,True)
  post(x,y+h+10+w,z,y+h+14+w,'waxed_exposed_cut_copper')
  p(x,y+h+15+w,z,'lightning_rod')
 if not mode and h>17:
  post(x,y+h+1,z,y+h+10,'spruce_fence')
  for i in I(1,6):
   t=h+10-i//4;post(x+i,y+t-2,z,y+t,'red_terracotta')
   if i==2:p(x+i,y+t-1,z,'yellow_terracotta')
def archgate(z,y,width,edge=rust):
 # Recessed horseshoe arch, polychrome stone ring and lit jambs.
 for i in R(width):
  t=abs(i);cutline=[10,10,9,9,8,6,0][min(6,t)]
  for j in I(-1,1):
   for v in range(cutline+1,14):
    k=edge
    if v<=cutline+2:k=cream if t%2 else brick
    if t==6 and v>=5:k=cream
    if v in (12,13):k=clay if v==12 else cream
    p(i,y+v,z+j,k)
  if t<=5:p(i,y+cutline+1,z+2,cut if t%2 else 'bricks')
  if t==5:
   for j in (-1,1):p(i,y+6,z+j,stair('smooth_sandstone',1 if i<0 else 3,True))
  if t==6:
   post(i,y+1,z+2,y+10,cream);p(i,y+7,z+3,oak);hang(i,y+6,z+3,2)
  p(i,y+13,z+2,slab('polished_granite'))
  if not i%2:post(i,y+14,z,y+15,brick)

def hall(x,z,w,d,y,h,mat,rooft='brick'):
 for s in S:
  box(x-w,y+1,z+d*s,x+w,y+h,z+d*s,mat)
  box(x+s*w,y+1,z-d,x+s*w,y+h,z+d,mat)
 box(x-w,y+h,z-d,x+w,y+h,z+d,cream)
 for r in range(4):
  a,b=(w,d) if not r%2 else (d,w)
  for u in R(a):
   i,j=rot(u,b,r)
   if abs(u)==a or u%6==3:post(x+i,y+1,z+j,y+h,cut)
   for t in (1,h-1):p(x+i,y+t,z+j,clay)
   if u%6==0 and abs(u)<=a-2:
    win(x+i,y+3,z+j,r,1,False,False)
    if h>=12:win(x+i,y+8,z+j,r,1,False,False)
 roof(x,z,w+1,d+1,y+h+2,rooft)
 entry(x,y,z+d)
def palace():
 y=18
 plot(0,-49,35,18,y)
 mosaic(0,y,-46,19,14)
 pool(0,y,-44,3,8)
 for s in S:
  x=27*s
  hall(x,-47,6,12,y,13,rust)
  gallery(18*s,y,-56 if s>0 else -38,3,1 if s>0 else 3)
  roof(20*s,-47,2,10,y+10)
  for z in (-54,-45,-38):
   cypress(14*s,z,y,13)
   lantern(s*5,y,z)
  for z in (-48,-40):
   for a in I(8,12):
    for c in R(2):
     p(a*s,y,z+c,moss)
     if a in (8,12) or abs(c)==2:hedge(a*s,y+1,z+c,a%2)
   palm(s*10,z,y,10)
  for z in (-60,-34):tower(31*s,y,z,5,22 if z==-60 else 16)
  for x in I(7,26):
   a=x*s
   post(a,y+1,-33,y+8,rust)
   p(a,y+8,-32,slab('polished_granite',True))
   if not x%2:post(a,y+9,-33,y+10,brick)
   if x%5==0:win(a,y+3,-33,0,0,False,False)
 archgate(-33,y,8)
 hall(0,-62,19,6,y,14,cream,tilegreen)
 gallery(-18,y,-54,6)
 roof(0,-55,19,2,y+10)
 tower(-12,y+14,-63,6,16,1)
 tower(8,y+14,-62,6,23)
 for s in S:
  for j in range(5):
   u=9+j*4
   if not j%2:cypress(s*u,-29,17,11)
 # Rill feeding the lower market.
 for z in I(-30,-4):
  t=H(z)
  for i in R(1):
   p(i,t-1,z,'prismarine');p(i,t,z,'water')
  for s in S:
   p(s*2,t,z,'prismarine_bricks');p(s*2,t+1,z,slab('smooth_quartz'))
   if z in (-24,-18,-11,-5):
    lantern(6*s,t,z)
    cypress(9*s,z,t,10)
 for j in (-22,-6):
  for x in R(2):
   for k in R(1):
    p(x,y-4,j+k,None);p(x,y-5,j+k,cream)
def market():
 y=8
 plot(0,16,20,11,y);mosaic(0,y,16,19,10)
 pool(0,y,16,3,3)
 for i in R(2):
  for j in R(2):
   if abs(i)==2 or abs(j)==2:p(i,y+1,16+j,slab('smooth_quartz'))
 post(0,y,16,y+3,milk);disc(0,y+3,16,1,1,'prismarine_bricks');p(0,y+4,16,'sea_lantern')
 for s in S:
  for z in (8,24):
   palm(s*10,z,y,12);lantern(s*6,y,z)
  for z in (11,16,21):
   x=15*s
   for i in R(2):
    for j in R(1):
     p(x+i,y+4,z+j,'white_wool' if not i%2 else {11:'red_terracotta',16:'cyan_terracotta',21:'yellow_terracotta'}[z])
     if abs(i)==2 and j:post(x+i,y+1,z+j,y+3,'spruce_fence')
    p(x+i,y+1,z,oak)
    if abs(i)<2:p(x+i,y+2,z,pick(['melon','pumpkin','flower_pot','cake','barrel']))
 # Cloistered western prayer hall with a blue tiled lantern.
 plot(-40,16,15,11,y)
 hall(-40,16,12,8,y,14,cream)
 gallery(-52,y,26,4);roof(-40,25,13,2,y+10)
 for a in R(8):
  for b in R(8):
   rr=hypot(a,b)
   if rr>8.2:continue
   h=round(7*sqrt(1-rr**2/8.21**2))
   post(-40+a,y+16,16+b,y+20+h,sea if a and b and abs(a)!=abs(b) else tilegreen)
 disc(-40,y+19,16,9,9,cream)
 post(-40,y+28,16,y+32,'waxed_exposed_cut_copper');p(-40,y+33,16,gold)
 tower(-26,y,11,5,31,1)
 for x in (-33,-47):cypress(x,27,y,12)
 # Market's eastern arcades lead to a caravan court.
 plot(34,16,12,11,y)
 hall(36,16,8,8,y,12,rose)
 gallery(25,y,7,3,1);roof(26,16,2,10,y+10)
 for z in (6,26):tower(43,y,z,3,12)
 for z in (9,23):palm(21,z,y,10)
def gate():
 archgate(67,0,8)
 for s in S:
  for i in range(10,47):
   x=i*s
   if hmap.get((x,67))!=0:continue
   post(x,1,67,7,rust)
   if not i%2:post(x,8,67,9,brick)
   if i%7==4:post(x,1,68,6,clay)
   p(x,7,68,slab('polished_granite',True))
  for i in (12,32):tower(s*i,0,67,4,15 if i==12 else 10)
  for z in (73,79):palm(s*8,z,0,11)
  for z in (34,49,60):cypress(8*s,z,H(z),10)
def blocks():
 for s in S:
  for x,w,d,st in ((19,7,8,1),(40,9,8,4),(62,8,7,8)):
   riad(x*s,44,w,d,st if s==1 else st+3,2 if x<50 else 1)
  for x,w,d,st in ((19,7,8,12),(41,9,8,14),(65,10,8,7)):
   riad(x*s,-13,w,d,st if s==1 else st+5,2 if x!=41 else 3)
  riad(49*s,-45,9,9,5 if s>0 else 2,2)
  for z in (42,47):lantern(s*6,H(z),z)
  for x,z in ((28,30),(58,5),(43,-27),(39,-40),(21,58),(31,-5),(15,31)):
   if (s*x,z) in hmap and (s*x,H(z)+1,z) not in B:palm(s*x,z,H(z),rng.randint(8,13))
 riad(64,16,12,8,9,2)
def groves():
 for (x,z),y in list(hmap.items()):
  if (x,z) in roads or (x,y+1,z) in B or B.get((x,y,z)) not in (grass,moss):continue
  val=rng.random()
  if val<.012 and (abs(x)>55 or z<-68 or abs(x)>16 and z>67):cypress(x,z,y,rng.randint(8,16))
  elif val<.028 and abs(x)>47:
   h=rng.randint(4,8);post(x,y+1,z,y+h,oak)
   clump(x,y+h,z,3,2,3,leaves('oak'))
  elif val<.09:p(x,y+1,z,pick(['short_grass','short_grass','oxeye_daisy','poppy','azure_bluet']))
  elif val<.12:hedge(x,y+1,z,rng.random()<.8)
def district():
 # Stone terraces step down to the southern dyers' row. Recessed ground floors meet the street.
 for s in S:
  for col,x in enumerate((23,42)):
   X=x*s
   riad(X,59,6,3,7 if s==1 else 4,1,0)
 # A former bath house converted into the potters' hall.
 plot(-69,15,10,9,8)
 hall(-69,15,8,6,8,9,'white_terracotta')
 for s in S:
  x=-69+s*4
  for i in R(4):
   for j in R(4):
    r=hypot(i,j)
    if r<4.1:
     h=round(3.8*sqrt(1-(r/4.12)**2))
     post(x+i,19,15+j,21+h,tilegreen if i*j else sea)
  p(x,26,15,'waxed_exposed_cut_copper')
 gallery(-75,8,23,2);roof(-69,22,7,2,18)
 for x in (-76,-62):cypress(x,24,8,11)
 # Town wall gardens and several projecting street shops.
 for x in (-40,43):
  for z in (-28,30):
   if x>0 and z>0:continue
   for i in I(-4,4):
    for j in I(-1,1):
     y=H(z+j)
     p(x+i,y,z+j,moss)
     if i%3==0:hedge(x+i,y+1,z+j,j%2==0)
   cypress(x,z,H(z),11)
 for s in S:
  for x in (14,19,33,46):
   X=s*x
   if (X,9,27) not in B:lantern(X,8,27)
  for j in (35,):
   for a in (15,21,31,36):
    x=a*s;y=H(j)
    if not any((x+i,y+1,j) in B for i in R(2)):
     for i in R(2):
      p(x+i,y+3,j,'white_wool' if not i%2 else 'red_terracotta' if s==-1 else 'cyan_terracotta')
      if abs(i)==2:post(x+i,y+1,j,y+2,oak)
      else:p(x+i,y+1,j,plank)
      if abs(i)==1:p(x+i,y+2,j,'melon' if j==35 else 'pumpkin')
 for s in S:
  for x in (23,43,64):
   for z in (-30,-2,34):
    if not (x==23 and z==-30) and (s*x,H(z)+1,z) not in B:cypress(s*x,z,H(z),11)
def details():
 # Glazed battlement caps and a tiled oriel facing the palace pool.
 for cx,cz,w,baseY in ((8,-62,6,32),(-31,-60,5,18),(31,-60,5,18),(-31,-34,5,18),(31,-34,5,18),(-12,67,4,0),(12,67,4,0)):
  for s in S:
   for t in S:
    x=cx+s*w;z=cz+t*w
    for a in range(5,13,4):
     post(x,baseY+a,z,baseY+a+1,clay)
   x=cx+s*2;z=cz+w
   win(x,baseY+6,z,0,0,True)
  if baseY==32:
   for r in (0,1,3):
    for i in R(4):
     x,z=rot(i,w+1,r);x+=cx;z+=cz
     p(x,45,z,clay);p(x,46,z,cut)
     if i%2==0:
      post(x,47,z,49,cream)
     else:
      post(x,47,z,49,'brown_stained_glass')
      p(x,49,z,lamp)
     p(x,50,z,peacock)
     x,z=rot(i,w+2,r);x+=cx;z+=cz
     p(x,50,z,stair(tilegreen,r+2))
     p(x,46,z,slab('smooth_sandstone',True))
   for i in R(4):
    p(cx+i,44,cz+w+1,stair('brick',2,True))
 # Carpentered pergolas over the vacant gate tower roofs.
 for s in S:
  for x,z,h in [(31*s,-34,34),(32*s,67,10)]:
   for i in S:
    for j in S:post(x+2*i,h+1,z+2*j,h+4,oak)
   roof(x,z,3,3,h+6,'brick' if s<0 else tilegreen)
   box(x-2,h+4,z-2,x+2,h+4,z+2,plank)
 # Masonry under the exposed margins, tapered to keep the profile irregular.
 for (x,z),y in hmap.items():
  if max(abs(x),abs(z))>18:
   lo=min(y,hmap.get((x-1,z),y),hmap.get((x+1,z),y),hmap.get((x,z-1),y),hmap.get((x,z+1),y))
   for dy in range(3,6+round(1.4*sin(.21*x+.15*z)+1.2*cos(.17*z))):
    p(x,lo-dy,z,pick(['stone','tuff','andesite','stone']))
def fix_routes():
 # Open double bays opposite the doors so no central column closes the threshold.
 for x,y,z in [(0,18,-54),(-40,8,26),(-69,8,23)]:
  post(x,y+1,z,y+5,None);p(x,y+5,z+1,None)
  for i in S:
   post(x+i*2,y+1,z,y+5,cut)
   p(x+i,y+5,z,stair('smooth_sandstone',1 if i==-1 else 3,True))
 for s in S:
  # The palace wings open onto the inner arcades, clear of the corner towers.
  doors.remove((s*27,18,-35,0,1))
  post(s*27,19,-35,22,rust)
  entry(21*s,18,-43,1 if s>0 else 3)
  for x in I(15,42):
   i=s*x;z=64
   if x==15:
    for j in I(62,64):
     p(i,0,j,cream);post(i,1,j,3,None)
   else:
    p(i,0,z,cream);post(i,1,z,3,None)
 # Doorways open onto continuous stone lanes. Remove any encroaching greenery.
 for zz,xx in ((54,64),(-3,68),(-34,54),(26,69)):
  y=H(zz)
  for i in I(-xx,xx):
   if abs(i)<=8:continue
   if zz==-34 and abs(i)<39 or zz==26 and -55<i<51:continue
   if abs(i)==xx:continue
   for j in (zz,):
    if hmap.get((i,j))!=y and abs(i)>48:
     prev=hmap.get((i,j),y-3)
     for a in range(prev-1,y):p(i,a,j,stone)
     for a in range(y+1,prev+1):p(i,a,j,None)
    p(i,y,j,cream if i%3 else 'polished_andesite')
    for h in I(1,3):
     k=B.get((i,y+h,j),'')
     if k and ('leaves' in k or 'log' in k or k in ('oxeye_daisy','poppy','short_grass','azure_bluet')):p(i,y+h,j,None)
def azulejo(i,j,pale=False):
 # Rotate each group of four tiles around the heart of the rosette.
 ang=(0 if i%2 else 3) if j%2 else (1 if i%2 else 2)
 return ('light_blue' if pale else 'cyan')+'_glazed_terracotta[facing='+az[ang]+']'
def arcade_pier(x,y,z,h,accent=clay):
 post(x,y+1,z,y+h,'quartz_pillar')
 p(x,y+1,z,accent);p(x,y+2,z,'chiseled_sandstone')
 p(x,y+h-1,z,'chiseled_sandstone');p(x,y+h,z,accent)
def jug(x,y,z,n=0):
 p(x,y,z,('decorated_pot','potted_azure_bluet','potted_flowering_azalea_bush','potted_red_tulip','flower_pot','potted_cactus','potted_fern')[n%7])
def portal(z,y):
 # A stepped inner moulding traces the outer voussoirs. The leaves are parked behind the jambs.
 for s in S:
  for x in I(5,8):
   u=x*s
   for j in (0,-1,1):
    if x==5:
     post(u,y+1,z+j,y+5,wood)
     for h in (1,4):p(u,y+h,z+j,'dark_oak_planks')
    if x==6:
     post(u,y+1,z+j,y+6,cut)
     for h in (1,5):p(u,y+h,z+j,clay)
  arcade_pier(s*6,y,z+2,7)
  arcade_pier(s*7,y,z+2,7)
  for i in (6,7,8):
   p(s*i,y+7,z+3,slab('polished_granite',True))
   p(s*i,y+1,z+3,slab('smooth_sandstone'))
  for i in (6,7):
   p(s*i,y+8,z+2,stair('smooth_sandstone',1 if s>0 else 3,True))
  for h in I(2,6):
   p(8*s,y+h,z+2,peacock if h in (2,6) else azulejo(h,s,h==4))
  p(7*s,y+7,z+3,wood);hang(7*s,y+6,z+3,2)
  p(6*s,y+7,z+3,slab('polished_granite',True))
  post(6*s,y+4,z+3,y+6,None)
  for i in (5,6):
   p(s*i,y+1,z+4,'polished_granite')
   jug(s*i,y+2,z+4,2 if i==5 else 0)
  for j in (-1,0,1):
   for h in (1,4):p(s*5,y+h,z+j,'dark_oak_trapdoor[open=true,facing='+('west' if s<0 else 'east')+']')
 for i in R(8):
  t=abs(i);H=[11,11,11,10,9,7,0,0,0][t]
  if t<=5:
   for j in (-1,0,1,2):
    if H>=8:post(i,y+7,z+j,y+H-1,None)
    p(i,y+H,z+j,'smooth_sandstone' if j<2 else brick if t%2 else cream)
    p(i,y+H+1,z+j,cream if j!=2 or t%2 else clay)
    if i and t>1:p(i,y+H-1,z+j,stair('smooth_sandstone',3 if i<0 else 1,True))
   if t>=3:
    p(i,y+H+2,z+2,brick if t%2 else cream)
    if t==5:p(i,y+H+3,z+2,cream)
   p(i,y+H,z+3,stair('polished_granite' if t%2 else 'smooth_sandstone',2,True))
   if t in (3,4):p(i,y+H+1,z+3,slab('polished_granite'))
  if t>=6:
   post(i,y+8,z+1,y+12,rust)
   for h in I(9,11):p(i,y+h,z+2,azulejo(i,h,t==6) if t!=7 else cut)
  p(i,y+12,z+2,tilegreen if t in (0,3,6,8) else sea)
  p(i,y+13,z+2,slab('smooth_sandstone',True))
  if t%2==0:
   p(i,y+13,z+3,stair('dark_oak',2,True))
 p(0,y+11,z+3,'chiseled_sandstone')
 for x in R(8):
  p(x,y+14,z+2,brick)
  p(x,y+14,z+3,stair('brick',2))
  p(x,y+15,z+1,slab('granite'))
def waterworks():
 # Stepped circular fountain. The light sits below the water, with stone spouts on the cardinal axes.
 for a in R(3):
  for b in R(3):
   u=abs(a);v=abs(b)
   post(a,9,16+b,13,None)
   if u+v>=6:p(a,8,16+b,cream);continue
   p(a,7,16+b,'sea_lantern' if u*v==2 else 'prismarine')
   p(a,8,16+b,'water')
   if max(u,v)==3 or u+v>=5:
    p(a,8,16+b,azulejo(a,b));p(a,9,16+b,slab('smooth_quartz'))
 post(0,8,16,12,'quartz_pillar')
 p(0,9,16,'chiseled_sandstone');p(0,11,16,'prismarine_bricks')
 for r in range(4):
  u,v=rot(0,1,r)
  p(u,10,16+v,stair('prismarine_brick',r+2,True))
  p(u,11,16+v,slab('smooth_quartz'))
  p(u*3,9,16+v*3,'prismarine_bricks')
  p(u*3,10,16+v*3,slab('smooth_sandstone'))
 p(0,12,16,'waxed_exposed_cut_copper')
 p(0,13,16,'lightning_rod[facing=up]')
 # Glazed stars laid into the court and entry thresholds.
 for x,z,y in [(0,9,8),(0,23,8),(-8,16,8),(8,16,8),(0,74,0),(0,40,4),(0,50,4)]:
  for i in R(3):
   for j in R(3):
    t=max(abs(i),abs(j));m=abs(i)+abs(j)
    k=cream
    if m==3 or t==2 and m==4:k=tilegreen
    if t==1:k=azulejo(i,j,True)
    if t==0:k=clay
    if t==3 and m>3:k='polished_diorite'
    p(x+i,y,z+j,k)
 # A narrow blue cascade continues from the upper canal to the lower pool.
 for z in I(-4,5):
  h=H(z)
  for i in (-1,0,1):
   p(i,h-1,z,sea if z%2 else 'prismarine_bricks')
   p(i,h,z,'water' if i==0 else azulejo(i,z))
   if i:p(i,h+1,z,slab('smooth_quartz'))
  for s in S:
   if h>H(z+1):
    for a in (2,6,7):
     p(s*a,h,z,stair('polished_granite' if a==2 else 'quartz' if a==6 else 'brick',2))
   elif z!=5:
    p(2*s,h,z,tilegreen)
   if z in (-3,3):p(2*s,h+1,z,'chiseled_sandstone');p(2*s,h+2,z,slab('polished_granite'))
   if z==5:p(s,h,z,sea)
 p(0,8,6,sea)
 for s in S:
  for z in I(-24,-8):
   i=2*s
   if z not in (-23,-22,-21):
    p(i,13,z,azulejo(i,z,z%4==0))
    p(i,14,z,slab('polished_granite' if z%4==0 else 'smooth_quartz'))
  for z in (-25,-19,-13,-9,-4,3,28,34,57):
   x=s*(6 if z<-3 else 7)
   h=H(z)
   post(x,h+1,z,h+2,cut)
   p(x,h+1,z,clay);p(x,h+2,z,'chiseled_sandstone')
   p(x,h+3,z,'lantern');p(x,h+4,z,None)
  for x in I(9,22):
   z=1
   for j in range(-1,5):
    h=H(j)
    if j%2==1:
     p(x*s,h,j,cut if x%4 else 'polished_granite')
    else:
     p(x*s,h,j,grass)
     if x%4 in (0,1):hedge(x*s,h+1,j,x%4==1)
  # Lidded bench with a pot on either arm.
  for i in (13,20):
   for a in R(2):
    u=(i+a)*s
    p(u,9,5,stair('spruce',2) if abs(a)<2 else clay)
    if abs(a)==2:jug(u,10,5,3 if i==20 else 1)
def tradefront(x,y,z,w,trade):
 # Shopfront is recessed one bay; outer paired piers support a private balcony.
 box(x-w+1,y+1,z-3,x+w-1,y+5,z+1,None)
 for i in I(1-w,w-1):
  u=x+i
  for j in I(-3,1):
   p(u,y,z+j,azulejo(i,j) if j in (0,-3) and i%3 else 'polished_diorite' if abs(i)<2 else 'smooth_sandstone')
   p(u,y+6,z+j,plank if j%2 else wood)
  if i< -1 or i>2:
   p(u,y+1,z,oak if i%2 else 'stripped_dark_oak_wood')
   p(u,y+3,z-3,slab('spruce',True))
   p(u,y+1,z-3,plank)
   for t in (2,4):
    if trade==0:jug(u,y+t,z-3,0 if i%3 else (i+t)%7)
    elif trade==1:p(u,y+t,z-3,'cake' if i%2 else 'honeycomb_block')
    elif trade==2:p(u,y+t,z-3,['cyan_wool','orange_terracotta','white_wool','yellow_terracotta'][i%4])
    else:p(u,y+t,z-3,'bookshelf')
   if abs(i)<w-1:
    if trade==0:jug(u,y+2,z,0 if i%2 else 4)
    elif trade==1:p(u,y+2,z,'cake' if i%2 else 'flower_pot')
    elif trade==2:p(u,y+2,z,'loom' if i%2 else 'red_terracotta')
    else:p(u,y+2,z,'lantern' if abs(i)==4 else 'bookshelf')
 # Heavy central double door. Stone surrounds sweep up over the fanlight.
 for i in (0,1):
  for t,half in enumerate(('lower','upper'),1):
   p(x+i,y+t,z,'dark_oak_door[facing=south,half='+half+',hinge='+('right' if i else 'left')+']')
  p(x+i,y+3,z,'spruce_trapdoor[facing=north,open=true,half=top]')
  p(x+i,y+4,z,'brown_stained_glass')
  p(x+i,y+5,z,oak)
  p(x+i,y+3,z-1,lamp)
 for i in (-1,2):
  post(x+i,y+1,z,y+4,wood)
  p(x+i,y+1,z,stone);p(x+i,y+4,z,clay)
  p(x+i,y+5,z,stair('spruce',1 if i<0 else 3,True))
 # Limestone columns, glazed frieze, thin red brick and marble voussoirs.
 for i in (-w,-2,3,w):
  u=x+i
  arcade_pier(u,y,z+1,5,clay)
  p(u,y+3,z+1,'quartz_pillar')
  p(u,y+6,z+1,wood)
  p(u,y+5,z+2,stair('spruce',2,True))
  p(u,y+6,z+2,oak)
  p(u,y+7,z+2,clay)
  if abs(i)==w:
   post(u,y+1,z,y+6,cream);p(u,y+5,z-1,wood)
  else:
   p(u,y+4,z+2,'chain[axis=y]')
   p(u,y+3,z+2,'lantern[hanging=true]')
 for a,b in ((-w,-2),(-2,3),(3,w)):
  for t in range(a+1,b):
   u=x+t;q=min(t-a,b-t)
   high=4+min(q-1,2)
   k=cream if q%2 else brick
   p(u,y+high,z+1,stair('smooth_sandstone' if q%2 else 'brick',1 if t-a<b-t else 3,True))
   for j in range(high+1,7):p(u,y+j,z+1,clay if j==high+1 and q%2 else cream)
   p(u,y+6,z+2,azulejo(t,0,t%4<2))
   if high<6:p(u,y+high+1,z+2,slab('polished_granite',True))
   if b-a>=5 and q==2 and t-a<b-t and trade!=2:hang(u,y+5,z-2,1)
   # Balustrades punctuated by pots and roll-up screens.
   p(u,y+7,z+2,'dark_oak_fence')
   if t%4==0:
    p(u,y+7,z+2,clay);jug(u,y+8,z+2,(trade+t)%3+1)
   if (t+trade)%6 in (1,2,3):
    p(u,y+11,z+2,'red_terracotta' if trade%2==0 else 'cyan_terracotta')
    if (t+trade)%6==2:p(u,y+10,z+2,'white_wool')
 for i in I(-w,w):
  u=x+i
  if i%4==0:
   p(u,y+11,z+1,oak);p(u,y+10,z+1,stair('dark_oak',2,True))
  p(u,y+12,z+1,brick);p(u,y+12,z+2,stair('polished_granite',2))
  if abs(i)>2 and abs(i)<w-1:
   p(u,y+8,z,glass if i%3 else 'brown_stained_glass')
   p(u,y+9,z,lamp if i%4==0 else 'brown_stained_glass')
   if i%3==0:post(u,y+8,z+1,y+9,'spruce_trapdoor[open=true,facing=north]')
 # An open plate shop, kneading table or loom inside each trading hall.
 for s in S:
  u=x+(w-2)*s
  post(u,y+1,z-4,y+4,wood)
  p(u,y+1,z-1,clay);p(u,y+2,z-1,'lantern')
  p(x+s*3,y+1,z-5,'crafting_table' if trade==0 else 'smoker[facing=south]' if trade==1 else 'loom' if trade==2 else 'bookshelf')
  p(x+s*3,y+2,z-5,'flower_pot')
  for j in (-8,-7,-6):
   p(u,y+1,z+j,slab('spruce',True))
   jug(u,y+2,z+j,(j+trade)%3)
   if j!=-7:p(u-s,y+1,z+j,stair('oak',1 if s==1 else 3))
 # Return elevation carries a shallow stall and a hinged screen.
 s=-1 if x>0 else 1
 for i in range(4,10):
  u=x+w*s;v=z-i
  p(u,y+1,v,plank)
  post(u,y+2,v,y+4,None)
  p(u+s,y+1,v,slab('dark_oak',True))
  if i in (4,9):
   post(u+s,y+1,v,y+5,wood)
   p(u+2*s,y+5,v,stair('spruce',1 if x>0 else 3,True))
  else:
   jug(u+s,y+2,v,i%4)
   p(u,y+5,v,'spruce_trapdoor[open=true,facing='+('east' if x>0 else 'west')+']')
   p(u+2*s,y+5,v,slab('spruce',True))
  p(u+s,y+6,v,stair('brick',1 if x>0 else 3))
def streetlife():
 for x,y,z,w,trade in ((19,13,-5,7,0),(-19,13,-5,7,2),(41,13,-5,9,3),(-41,13,-5,9,1),(19,4,52,7,2),(-19,4,52,7,1),(64,8,24,12,0),(-40,4,52,9,3)):
  tradefront(x,y,z,w,trade)
 for z,y in ((67,0),(-33,18)):portal(z,y)
 waterworks()
 stepped_arcade()
def stepped_arcade():
 # Carry the two arcades down the five-metre bank. Landings stay level in front of the shop doors.
 for s in (-1,1):
  for i in range(10,28):
   x=i*s
   for z in range(-2,4):
    h=H(z)
    if i in range(18,22):
     p(x,h,z,stair('smooth_sandstone' if i in (19,20) else 'polished_granite',2) if z<3 else cream)
     post(x,h+1,z,h+3,None)
     continue
    if B.get((x,h,z),'') not in (grass,dirt,'rooted_dirt','packed_mud',moss,cut,'stone','sandstone','smooth_sandstone','granite','tuff','polished_granite','andesite'):continue
    if B.get((x,h+1,z),'') in ('short_grass','oxeye_daisy','poppy','azure_bluet','fern'):p(x,h+1,z,None)
    if z in (-2,3):
     p(x,h,z,cut if i%4 else azulejo(x,z))
    elif i in (17,22):
     p(x,h,z,clay);p(x,h+1,z,slab('smooth_sandstone'))
    elif i in (12,16,23,26):
     p(x,h,z,clay if z%2 else 'chiseled_sandstone')
    elif z in (0,2):
     p(x,h,z,moss)
     if (x,h+1,z) not in B:p(x,h+1,z,leaves('flowering_azalea' if (i+z)%4==1 else 'azalea'))
    else:p(x,h,z,cream)
  for x in (17*s,22*s):
   p(x,13,-2,clay);p(x,14,-2,'chiseled_sandstone');p(x,15,-2,'lantern')
   p(x,8,3,cut);p(x,9,3,clay);p(x,10,3,'potted_azalea_bush')
  for i in range(18,22):
   x=i*s
   for z in (4,5):
    p(x,8,z,'polished_diorite' if z==4 else cut)
    post(x,9,z,11,None)
   for z in range(-2,6):assert all((x,H(z)+t,z) not in B for t in (1,2))
def check():
 for z in I(-53,79):
  y=H(z)
  assert (4,y,z) in B and all((4,y+t,z) not in B for t in (1,2)),z
  if y>H(z+1):assert '_stairs[facing=north' in B[4,y,z],(z,B[4,y,z])
 def clear(x,y,z):
  return (x,y,z) in B and (x,y+1,z) not in B and (x,y+2,z) not in B and B[x,y,z] not in ('water','short_grass','poppy','oxeye_daisy','azure_bluet') and 'leaves' not in B[x,y,z] and not 'fence' in B[x,y,z]
 q=[(4,0,75)];seen=set(q)
 for x,y,z in q:
  for i,j in ((1,0),(0,1),(-1,0),(0,-1)):
   for h in (y-1,y,y+1):
    a,b=x+i,z+j;pt=a,h,b
    if pt in seen or not clear(*pt):continue
    if h!=y:
     if i:continue
     if '_stairs[facing=north' not in B.get((x,max(y,h),min(z,b)),''):continue
     if (h>y)!=(b<z):continue
    seen.add(pt);q.append(pt)
 globals()['seen']=seen
 print('roads',len(seen),'thresholds',len(doors))
 for x,y,z,i,j in doors:
  assert clear(x-i,y,z-j) and (x+i,y,z+j) in seen and '_door' in B.get((x,y+1,z),''),(x,y,z,i,j)
def clean():
 # Island edge specks and disconnected leaves from the generated orchards.
 q=[(0,0,70)];seen=set(q)
 for x,y,z in q:
  for pt in [(x,y+1,z),(x,y-1,z),(x+1,y,z),(x-1,y,z),(x,y,z+1),(x,y,z-1)]:
   if pt in B and pt not in seen:q.append(pt);seen.add(pt)
 others=set(B)-seen
 print('removed',len(others),[(u,B[u]) for u in sorted(others)[:10]])
 assert len(others)<200
 for u in others:del B[u]
def export():
 from town_joints import connect;connect(B)
 finish('58 琥珀泉城')
 poses={'front':[0,9,-2,77,92,166,48],'detail':[0,38,-44,23,48,68,49],'street':[0,19,-18,4,-6,42,57],'rear':[-25,28,16,44,29,52,54]}
 points=[[4,H(z),z] for z in (79,70,62,55,39,34,28,16,5,-3,-15,-23,-31,-37,-51)]
 info={'name':'琥珀泉城','file':'58 琥珀泉城','poses':poses,'points':points,'note':'南关双扇木门后藏着陶作坊和天井，越过连院晒台便是花砖钟楼。沿十八级石阶上行，水渠尽头是宫城镜池。'}
 if not (root/'survey'/'realm58.json').exists(): (root/'survey'/'realm58.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
 terrain();blocks();palace();market();gate();district();groves();fix_routes();details();streetlife();clean();check()
 export()
