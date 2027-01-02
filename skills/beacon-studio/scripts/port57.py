"""赤帆港. A Hanseatic free town on six wharf islands. Front is south."""
from fantasy import *
import json
from math import sqrt,pi
from collections import deque
rng.seed(570019)
sg=(-1,1)
beam=oak;plank='spruce_planks';brick='bricks'; buff='smooth_sandstone'; bas='tuff_bricks'; fir='spruce_planks'; dark='stripped_dark_oak_wood'; blue='dark_prismarine'
sl='deepslate_tile';brass='waxed_exposed_cut_copper';verd='waxed_weathered_cut_copper'
cream='mushroom_stem';redS='red_terracotta'; lit='ochre_froglight';fence='spruce_fence'
paves=['stone','andesite','tuff','stone_bricks','stone','andesite','cobblestone','stone']
worn=[brick]*8+['granite','polished_granite']
roofs={sl:tile,'deepslate_brick':'deepslate_bricks','brick':brick,'spruce':fir,'dark_oak':'dark_oak_planks','mud_brick':'mud_bricks','tuff_brick':bas}
def stoneof(v):return roofs.get(v,v)
def hor(x,y,z,X,Z,k=oak):box(x,y,z,X,y,Z,k)
def joint(x,z,y=1):
 p(x,y,z,bas);post(x,y+1,z,y+3,'dark_oak_fence');p(x,y+4,z,'lantern')
doors=[]
class Face:
 def __init__(self,x,z,r=0):self.x=x;self.z=z;self.r=r
 def at(self,i,j):
  dx,dz=rot(i,j,self.r);return self.x+dx,self.z+dz
 def __call__(self,i,h,j,k):
  a,b=self.at(i,j);p(a,h,b,k)
 def col(self,i,h,j,H,k):
  a,b=self.at(i,j);post(a,h,b,H,k)
 def beam(self,i,h,j,I,J,k):
  x,z=self.at(i,j);X,Z=self.at(I,J);hor(x,h,z,X,Z,k)
 def stair(self,i,h,j,k,r,inv=False):self(i,h,j,stair(k,self.r+r,inv))
 def door(self,i,j,skin='spruce'):
  x,z=self.at(i,j);door(x,1,z,self.r,skin);doors.append((x,z,self.r))
 def window(self,i,h,j,length=3,litup=False,stonework=False):
  k='smooth_sandstone' if stonework else 'spruce'
  self.col(i,h,j,h+length-1,'cyan_stained_glass' if stonework else 'light_gray_stained_glass' if not litup else 'brown_stained_glass')
  if litup:self(i,h+length-1,j,lit)
  self(i,h-1,j+1,slab(k,True))
  self.stair(i,h+length,j+1,k,2,True)
 def out(self,i,j,r=0):return Face(*self.at(i,j),r+self.r)

def land(x,z):
 if abs(x)>108 or z<-91 or z>53:return False
 if 5<=z<=17 or 34<=x<=45 or (-53<=x<=-42 and z<5):return False
 if z>46 and x>45:return False
 if z>=18 and x<-55 and z>48:return False
 return abs(x)-z<196
def seabed():
 for x in R(116):
  for z in I(-97,96):
   if abs(x)+abs(z)>203:continue
   if not land(x,z):
    p(x,-3,z,'water');p(x,-4,z,'tuff' if (x+z*2)%7 else 'prismarine')
    continue
   rim=any(not land(x+i,z+j) for i,j in ((1,0),(0,1),(-1,0),(0,-1)))
   if rim:
    post(x,-4,z,-2,pick([bas,stone,'mossy_stone_bricks','cobblestone']));p(x,-1,z,stone)
    p(x,0,z,'polished_andesite')
   else:
    block=pick(paves)
    if abs(x)>73 or z<-62 or (x<-28 and z<-7) or (x<-62 and z>30):block=pick(['grass_block']*7+['moss_block'])
    if -28<=x<=28 and -16<=z<=2:
     block=pick([buff,'polished_diorite','calcite','smooth_sandstone','sandstone']) if x%8 and (z+1)%8 else 'polished_granite'
    p(x,0,z,block)
 # Frequent trampling has exposed the inner bands of light granite.
 for z in (-63,-42,-16,1,21,44):
  for x in R(106):
   for v in R(2):
    if land(x,z+v):p(x,0,z+v,'polished_andesite' if abs(v)==2 else pick(paves+[bas]))
 for x in (-75,-56,-38,0,29,49,79):
  for z in I(-90,51):
   for v in R(2):
    if land(x+v,z):p(x+v,0,z,'polished_andesite' if abs(v)==2 else pick(paves+[bas]))
 for z in (4,18):
  for x in range(-106,106,6):
   if land(x,z):post(x,-3,z+(-1 if z==18 else 1),1,oak)
def bridge(x,z,w=3,r=0):
 f=Face(x,z,r)
 for j in R(7):
  for i in R(w):
   f(i,0,j,'polished_andesite' if abs(i)==w else pick([stone,'smooth_stone',stone,'andesite']))
   if abs(j)>=4:f.col(i,-1 if abs(j)<6 else -3,j,-1,bas)
  for a in sg:
   f(a*w,1,j,'stone_brick_wall')
   if j in (-6,0,6):
    f(a*w,1,j,stone);f(a*w,2,j,'lantern')
   if abs(j)==3:f.stair(a*w,-1,j,'stone_brick',0 if j>0 else 2,True)
def flag(x,y,z,n=5,c='red_wool'):
 post(x,y,z,y+4,'dark_oak_fence')
 p(x,y+4,z,brass)
 for i in I(1,n):
  h=y+3-i//4;post(x+i,h-1,z,h,c if i!=2 else 'white_wool')
def gable(f,w,d,e,rise,m,trim='dark_oak',close=True):
 def Y(i):return e+round(rise*((w-abs(i))/w)**1.18)
 for i in R(w):
  h=Y(i);face=1 if i>0 else 3
  for j in R(d):
   tip=abs(j)==d
   a=m if not tip else trim
   t=sin(i*.84+j*.51)+cos(j*.91-i*.3)+.27*sin(i*3.8-j*7.4)
   if not tip and t>1.05:a={'brick':'polished_granite',sl:'deepslate_brick',blue:verd}.get(m,m)
   if not tip and m=='brick' and t<-.98:a='granite'
   if not tip and m==sl and t<-.98:a='polished_deepslate'
   if not tip and m=='mud_brick' and t>1.12:a='polished_granite'
   f(i,h-1,j,stair(trim,f.r+face,True) if tip else oak)
   if i:
    for y in range(h,Y(abs(i)-1)):f(i,y,j,stoneof(a))
    f.stair(i,Y(abs(i)-1),j,a,face)
   else:
    f(i,h,j,stoneof(a));f(i,h+1,j,slab(trim) if not tip else stoneof(trim))
   if abs(i)==w and (j%3==0 or tip):f.stair(i,e-2,j,trim,face,True)
  if close and abs(i)<w:
   for s in sg:
    for y in range(e,h):f(i,y,(d-1)*s,cream if i and y>e else dark)
 for s in sg:f(0,e+rise+2,d*s,slab('stone_brick'))
 if w>=7:
  # Aged drip courses, fascia and projecting rafter tails.
  for s in sg:
   for j in R(d-1):
    f(s*w,e-1,j,slab('dark_oak',True) if j%3 else oak)
    if j%3==0:
     f.stair(s*w,e-2,j,'spruce',1 if s>0 else 3,True)
     f(s*(w-1),e-2,j,dark)
    if abs(j)==d-1:
     for i in range(1,w-1):f(s*i,Y(i)-1,j,dark)
 if 4<=w<=6 and d>=5 and (f.x+f.z)%3==0:
  for side in sg:
   # Half-hip dormers break long runs of red tile.
   top=e+4
   for j in R(1):
    for u in range(w-3,w):
     if not j:
      f.col(side*u,e+1,j,top-1,dark)
      f(side*u,top,j,slab('deepslate_brick'))
     else:
      f(side*u,top-2,j,oak);f.stair(side*u,top-1,j,'deepslate_brick',2 if j>0 else 0)
   f(side*(w-1),top-2,0,'brown_stained_glass')
   f(side*(w-1),top-3,0,lit)
   f(side*w,e+1,0,slab('dark_oak',True))
def bay(f,q,y,v,stonework,style,glow,wide=True):
 # Three lights behind a real sill, with a stone relieving arch or operable timber shutters.
 width=1 if wide else 0
 k='smooth_sandstone' if stonework else 'spruce'
 b='light_gray_stained_glass' if not glow else 'brown_stained_glass'
 for u in R(width):
  h=y+2+(u==0 and stonework)
  f.col(q+u,y,v,h,b if abs(u) or not wide else 'stripped_spruce_wood')
  if glow and (abs(u) or not wide):f(q+u,h,v,lit)
  f(q+u,y-1,v+1,slab(k,True))
  f.stair(q+u,h+1,v+1,k,2 if not stonework else 3 if u<0 else 1 if u else 2,True)
 if not stonework:
  for u in sg:
   if style%2 or not wide:
    f.col(q+u*(width+1),y,v+1,y+2,'spruce_trapdoor[facing='+az[(f.r+2)%4]+',open=true]')
   elif u==1:
    for t in R(width):f(q+t,y,v+1,leaves('flowering_azalea' if t==0 else 'azalea'))
def entry(f,d,brickwork,style,x):
 # Twin leaves recessed behind 2m of carved stone or timber. The portal's lintel
 # is independent of the balcony above it, so the ground-level passage stays clear.
 k='smooth_sandstone' if brickwork else 'dark_oak'
 wall=stoneof(k)
 for q in (-1,0):
  for t,h in [(1,'lower'),(2,'upper')]:
   f(q,t,d,'dark_oak_door[facing='+az[f.r%4]+',half='+h+',hinge='+('left' if q==0 else 'right')+',open=false]')
  f(q,3,d,'brown_stained_glass');f(q,4,d,lit)
  f(q,5,d+1,wall)
  for depth in (1,2,3):f.col(q,1,d+depth,3,None)
 a,b=f.at(0,d);doors.append((a,b,f.r))
 for q in (-2,1):
  f.col(q,1,d+1,4,wall);f(q,1,d+1,bas)
  f.stair(q,4,d+2,k,2,True)
  f(q,5,d+1,wall)
 for i in I(-2,1):f(i,5,d+2,slab('stone_brick' if brickwork else 'spruce',True))
 f.beam(-3,6,d+1,2,d+1,dark)
 for q in (-2,1):
  f(q,3,d+2,'lantern[hanging=true]')
 if style in (0,1,4):
  for i in I(-3,2):
   f(i,6,d+2,'dark_oak_planks');f.stair(i,6,d+3,'deepslate_brick',2)
   f(i,7,d+2,slab('deepslate_brick'))
   if i in (-3,2):f.stair(i,5,d+2,'spruce',2,True)
 else:
  for i in I(-3,2):f(i,6,d+2,oak);f(i,7,d+2,'dark_oak_fence')
  for i in (-3,2):f(i,8,d+2,'lantern')
 # Wrought shop bracket off centre.
 f.beam(3,5,d+1,3,d+3,dark)
 f(3,4,d+3,chain);f(3,3,d+3,['red_terracotta',blue,'yellow_terracotta','brown_terracotta'][x%4])
def dorm(f,v,i,e,k):
 # Recess the leaded pane behind a timber reveal. Clay flashing under
 # each cheek, a returned verge and a bracketed sill tie into the roof.
 for m in R(2):
  y=e+7-abs(m)
  for j in I(v-4,v+1):
   if abs(m)<2 and j<=v:
    f.col(i+m,e+1,j,y-1,dark if j==v else 'spruce_planks')
   if abs(m)==2 and j in (v-2,v-1):
    f(i+m,e+3,j,'polished_tuff')
    f.stair(i+m,e+4,j,k,2)
   else:f(i+m,y-1,j,oak if j<=v else slab('dark_oak',True))
   if m:f.stair(i+m,y,j,k if j<=v else 'polished_deepslate',1 if m>0 else 3)
   else:f(i,y,j,slab(k))
  if abs(m)!=2:f(i+m,e+2,v+1,slab('polished_tuff',True))
 f(i,e+3,v,'brown_stained_glass');f(i,e+4,v,lit)
 f(i,e+5,v+1,'spruce_trapdoor[half=top,facing='+az[(f.r+2)%4]+']')
 for t in sg:
  f(i+t,e+2,v,'polished_tuff')
  f(i+t,e+1,v+1,stair('spruce',f.r+2,True))
  f.col(i+t,e+3,v+1,e+4,'dark_oak_trapdoor[facing='+az[(f.r+2)%4]+',open=true]')
  f(i+t,e+5,v,cream)
def roofwork(f,w,d,e,rise,m,style):
 # A few full-width old tile courses weather differently to the patches.
 # Keep the centre of each slope clear for the high ventilation windows.
 def y(i):return e+round(rise*((w+1-abs(i))/(w+1))**1.18)
 edge={'brick':'polished_granite',sl:'polished_deepslate','deepslate_brick':'polished_deepslate','mud_brick':'mud_brick'}.get(m,m)
 band={'brick':'granite',sl:'deepslate_brick','deepslate_brick':sl,'mud_brick':'polished_granite'}.get(m,m)
 for j in R(d):
  f(0,e+rise+1,j,slab(edge))
  if j in (-d,d):
   f(0,e+rise+1,j,stoneof(edge));f(0,e+rise+2,j,slab(edge))
  for s in sg:
   for i in (2,4+(w>8),w+1):
    a=edge if i==2 else band
    if i!=w+1 and (j+i*2+f.x)%9 in (1,2):a=m
    top=y(i-1)
    if top>y(i):f(i*s,top-1,j,stoneof(a))
    f.stair(i*s,top,j,a,1 if s>0 else 3)
   if abs(j)==d:
    for i in I(1,w):
     f.stair(i*s,y(i-1),j,edge,1 if s>0 else 3)
 # Grounded second tier, limited to the broader warehouse plots.
 if w<7 or d<8 or style==4:return
 for side in (1,3):
  if style!=2 and (f.x+f.z+side)%4<2:continue
  t=f.out(0,0,side)
  v=4 if w<=8 else 5
  q=-1 if side==3 else 1
  sill=y(v-1)
  cap=sill+4
  k='deepslate_brick' if m in ('brick','mud_brick') else 'polished_tuff'
  for u in R(2):
   for depth in (v-2,v-1,v,v+1):
    h=cap-abs(u)
    if depth<=v and abs(u)<2:
     t.col(q+u,sill-1,depth,h-1,oak if u else dark)
    t(q+u,h-1,depth,slab('dark_oak',True) if depth==v+1 else dark)
    if u:t.stair(q+u,h,depth,k,1 if u>0 else 3)
    else:t(q,h,depth,slab(k))
   if abs(u)<2:t(q+u,sill-1,v+1,slab('spruce',True))
  t(q,sill,v,'brown_stained_glass')
  t(q,sill+1,v,lit if style==2 else 'light_gray_stained_glass')
  if style==2 and side==3:
   t.beam(q,sill+2,v,q,v+3,dark)
   t(q,sill+1,v+3,chain);t(q,sill,v+3,'lantern[hanging=true]')
   for s in sg:t.stair(q+s,sill-2,v+1,'spruce',2,True)
  else:
   t(q,sill+1,v+1,'spruce_trapdoor[facing='+az[(t.r+2)%4]+',open=true]')
def crow(f,w,d,e,rise,colour,sty):
 # Two-block setbacks with stone coping, blind lancets and the cargo hatch.
 edge='smooth_sandstone' if sty==1 else 'polished_tuff'
 trim=buff if sty==1 else 'polished_granite'
 for i in R(w):
  h=e+round(rise*(1-(abs(i)//2*2)/(w+1)))
  for y in I(e-1,h):
   k=colour if (abs(i)+1)%4 else trim
   if y in (e,e+6):k=trim
   f(i,y,d+1,k)
  f(i,h+1,d+1,slab(edge))
  if abs(i)%2 and sty==1:
   f.col(i,e,d+2,h-1,buff)
   f(i,h,d+2,slab(edge))
 for u in (-4,-2,2,4):
  if abs(u)>w-2:continue
  f.window(u,e+2,d+1,3,False,True)
 for u in sg:
  f.window(u,e+7,d+1,2,True,True)
  f.col(u,e+1,d+2,e+4,dark)
 f.col(0,e+1,d+1,e+4,fir)
 f.beam(-1,e+1,d+3,1,d+3,slab('dark_oak',True))
 f.beam(0,e+5,d,0,d+4,dark)
 hang(*at(f,0,e+4,d+4),2)
 f.col(0,e+rise+1,d+1,e+rise+2,'brick_wall')
def house(x,z,w,d,n,r,style,colour,m):
 f=Face(x,z,r);e=n*6+2;rise=round(w*1.45+2)
 masonry=colour in (brick,'granite','mud_bricks')
 frame=dark if not masonry else buff if style==1 else 'polished_granite'
 cross=style in (3,5)
 # Jettied second floor sits on projecting brackets above an arcaded shop front.
 front=d-1 if style in (2,4,5) else d
 for j in R(d):f.beam(-w,0,j,w,j,fir)
 for k in range(4):
  span,dep=(w,d) if k%2==0 else (d,w)
  wall=f.out(0,0,k)
  for i in R(span):
   for y in I(1,e-1):
    b=pick(worn) if colour==brick else colour
    if abs(i)==span or (not masonry and i in (-span+4,0,span-4)):b=frame
    if y==1:b=pick([bas,stone,stone])
    if y%6==0:b=frame
    wall(i,y,front if not k and y<6 else dep,b)
   if (i+span)%4==0 or abs(i)==span:
    wall.stair(i,e-2,dep+1,'dark_oak',2,True)
   if not k and i in (-w,-w+2,-2,1,w-2,w):
    wall.stair(i,5,front+1,'spruce',2,True)
   if k==0 and i in (-span,span):wall.col(i,1,dep,e-1,frame)
  for l in range(n):
   if not k and l==0:positions=(-span+2,span-2)
   elif span<9:positions=(-span+2,0,span-2)
   else:positions=(-span+2,-3,3,span-2)
   for i in positions:
    v=front if not k and not l else dep
    if l==0 and k==0 and i<0 and abs(i)<5:continue
    bay(wall,i,2+l*6,v,masonry,style,(i+l+x+z)%5==0,abs(i)>0 or not masonry)
   if l and not masonry:
    for u in sg:
     for t in I(1,3):wall(u*(span-4-t//2),6*l+t,dep,frame)
  if masonry and k%2:
   for i in R(span):
    wall(i,e-1,dep+1,slab('brick',True))
    if i%3==0:wall.stair(i,e-2,dep+1,'brick',2,True)
 for y in range(6,e,6):f.beam(-w,y,-d,w,d,fir)
 if cross:
  # A long roof parallel to the canal. Cross-gable covers the projecting oriel.
  zrise=min(14,d+5)
  gable(f.out(0,0,1),d+1,w+1,e,zrise,m,'dark_oak')
  roofwork(f.out(0,0,1),d,w,e,zrise,m,style)
  for side in sg:dorm(f,d,side*(w-2),e,'deepslate_brick' if m=='brick' else 'brick')
  gable(f.out(0,d-1),4,3,e+1,7,'deepslate_brick' if m=='brick' else 'brick','spruce')
  f.beam(-3,6,d+1,3,d+1,dark)
  for i in R(3):f.col(i,7,d+1,e,frame if abs(i) in (0,3) else cream)
  for l in range(1,n):
   for side in sg:f.window(side,2+6*l,d+1,3,True,False)
   f.beam(-3,6*l+6,d+2,3,d+2,slab('spruce',True))
  for i in sg:f.window(i,e+2,d+1,2,False,False)
 else:
  gable(f,w+1,d+1,e,rise,m,'dark_oak')
  roofwork(f,w,d,e,rise,m,style)
  if style in (0,1,2):crow(f,w,d,e,rise,colour,style)
  else:
   for u in sg:
    f.window(u,e+1,d,3,True,False)
    f.window(u*3,e+1,d,3,False,False)
    for j in I(1,w-1):f(u*j,e+rise-round(1.4*j)-2,d,oak)
   f.beam(0,e+rise-4,d,0,d+3,dark);hang(*at(f,0,e+rise-5,d+3),2)
  for k in (1,3):
   for i in ((-d+4,d-4) if d>=8 else (0,)):dorm(f.out(0,0,k),w,i,e,'deepslate_brick' if m=='brick' else 'brick' if style==3 else 'tuff_brick')
 # Stepped chimney pots, a rear kitchen chimney for the wider houses.
 for offset in ([-3,4] if n>2 else [-3]):
  pod=f.out(offset,-2,0);H=e+(zrise if cross else rise)-1
  for j in (0,1):
   pod.col(j,e+1,0,H,brick)
   pod(j,H,0,bas);pod(j,H+1,0,'brick_wall')
   pod(j,H+2,0,slab('polished_tuff'))
   if offset==-3:pod(j,H-2,0,bas)
 entry(f,front,masonry,style,x)
 tradehouse(f,w,front,n,style)
 if n>1:ladder(*f.at(w-1,-d+2),1,6*(n-1)+1,dark)
 f.beam(-w+1,1,-d+1,-1,-d+1,oak);f(-2,2,-d+1,'lantern')
 for i in (-w+1,w-1):
  for j in (0,3):f(i,1,j,'barrel')
 f.beam(-w+2,1,0,-w+4,1,fir)
def at(f,i,h,j):
 a,b=f.at(i,j);return a,h,b

def spire(x,z,w,e,h,mat=blue):
 # An octagonal broach spire over the clock and the bell chamber.
 def width(i,j):return max(abs(i),abs(j),.72*(abs(i)+abs(j)))
 def height(i,j):return e+round(h*max(0.,1-width(i,j)/(w+.3))**1.35)
 for i in R(w):
  for j in R(w):
   if width(i,j)>w+.2:continue
   y=height(i,j);lo=min(height(i+u,j+v) for u,v in ((-1,0),(1,0),(0,-1),(0,1)))
   rib=abs(i)==abs(j) or i*j==0
   k=verd if mat==blue and rib else 'deepslate_bricks' if rib else stoneof(mat)
   post(x+i,lo-1,z+j,y,k)
   p(x+i,y+1,z+j,slab('waxed_weathered_cut_copper' if mat==blue and rib else mat))
 post(x,e+h,z,e+h+2,brass)
 flag(x,e+h+3,z)
def tower(x,z,w,h,rise,clock=True):
 for r in range(4):
  f=Face(x,z,r)
  for i in R(w):
   for y in I(1,h):
    k=pick(worn) if abs(i)<w else 'polished_granite'
    if y in (1,2,10,h-13,h-8,h-1):k=buff if y>2 else stone
    if y>h-8 and y<h-1 and (abs(i)==2 or (w>4 and abs(i) in (1,3))):k='brown_stained_glass' if y<h-3 else lit
    f(i,y,w,k)
   if abs(i)==w:
    f.col(i,1,w+1,h-1,brick)
    for y in range(5,h-3,8):f(i,y,w+1,buff)
   for y in (10,h-8,h):
    f(i,y,w+1,slab('smooth_sandstone',True))
    if i%2==0:f.stair(i,y-1,w+1,'brick',2,True)
   f(i,h,w+1,buff)
  for y in range(5,h-17,8):
   for i in (-w+2,w-2):f.window(i,y,w,4,True,True)
  for i in sg:
   f.col(i*4,1,w+2,h-8,brick)
   f.col(i*4,1,w+3,11,pick([stone,bas]))
   for y in (5,10,17,25,h-9):
    f(i*4,y,w+2,buff)
    f.stair(i*4,y+1,w+3,'brick',2)
    f(i*4,y,w+3,slab('smooth_sandstone',True))
   f.col(i*4,h-7,w+2,h-4,'brick_wall')
   for t in (14,21):
    f.window(i,t,w,4,False,True)
  for i in R(w-1):
   f(i,h-8,w+2,slab('smooth_sandstone',True))
   if i%2==0:f.stair(i,h-9,w+2,'polished_tuff',2,True)
   if i%2==0:f(i,h-7,w+2,'sandstone_wall')
  if clock:
   for i in R(4):
    for j in R(4):
     if hypot(i,j)<4.4:f(i,h-14+j,w+1,'smooth_sandstone' if hypot(i,j)<3.4 else tile)
   for j in (-3,3):f(j,h-14,w+2,brass);f(0,h-14+j,w+2,brass)
   f.col(0,h-14,w+2,h-12,tile);f.beam(-2,h-14,w+2,0,w+2,tile)
   f(0,h-14,w+2,gold)
  for i in (-w,w):
   f.col(i,h,w,h+4,brick)
   f.col(i,h+5,w,h+7,blue);f(i,h+8,w,brass)
  for a in sg:f.col(a*(w-1),h-7,w+1,h-2,brick)
 hor(x-w,h,z-w,x+w,z+w,brick);spire(x,z,w+1,h+2,rise)
def cathedral():
 x=-19;z=-40;w=10;d=15
 hor(x-w,0,z-d,x+w,z+d,'polished_diorite')
 for r in range(4):
  f=Face(x,z,r);u,v=(w,d) if r%2==0 else (d,w)
  for i in R(u):
   col=(i+u)%5==0
   for y in I(1,26):
    k=pick(worn) if y>2 else stone
    if y in (4,17,24):k=buff
    f(i,y,v,k)
   if col:
    f.col(i,1,v+1,26,brick);f.col(i,1,v+2,16,brick)
    f.col(i,1,v+3,5,bas)
    for a,h in [(3,6),(2,17),(1,26)]:
     f.stair(i,h,v+a,'smooth_sandstone',2)
     f(i,h-1,v+a,buff)
    f.col(i,27,v+1,29,'brick_wall');f(i,30,v+1,brass)
   else:
    for h in (5,18):
     span=10 if h==5 else 5
     if (i+u)%5 in (1,4):span-=2
     f.col(i,h,v,h+span,'cyan_stained_glass' if i%2 else 'light_gray_stained_glass')
     f(i,h+span,v,lit);f(i,h-1,v+1,slab('smooth_sandstone',True))
     f.stair(i,h+span+1,v+1,'smooth_sandstone',3 if (i+u)%5<3 else 1,True)
  f.beam(-u,25,v+1,u,v+1,buff)
 gable(Face(x,z),11,16,27,14,sl,'deepslate_brick')
 # Cross-aisle with its own lantern turret.
 gable(Face(x,z-3,1),6,15,21,10,sl,'brick')
 for s in sg:
  f=Face(x+s*13,z-3,3 if s>0 else 1)
  for i in R(5):
   f.col(i,1,1,21,brick)
   if i%2==0:f.window(i,6,1,10,i==0,True)
  for i in (-5,5):f.col(i,1,0,21,brick);f.col(i,1,-1,21,brick)
 # Choir loft and nave benches.
 for j in range(-9,10,3):
  for s in sg:
   hor(x+2*s,1,z+j,x+7*s,z+j,stair('dark_oak',0))
   post(x+6*s,2,z+j,26,brick)
 for j in (-10,-4,2,8):
  hor(x-10,26,z+j,x+10,z+j,dark)
  hang(x,25,z+j,8)
 tower(x,-23,5,49,23)
 box(x-2,1,-31,x+2,7,-18,None)
 box(x-2,1,-18,x+2,6,-18,brick)
 for i in [-2,2]:
  post(x+i,1,-17,5,buff);p(x+i,6,-17,stair('smooth_sandstone',1 if i>0 else 3))
  p(x+i//2,6,-17,'smooth_sandstone');p(x+i//2,7,-17,'smooth_sandstone');p(x,7,-17,buff)
 p(x,8,-17,buff)
 for i in sg:
  post(x+3*i,1,-16,7,brick)
  post(x+3*i,1,-15,4,stone)
  p(x+3*i,5,-15,stair('stone_brick',2))
  post(x+2*i,7,-16,8,brick)
  p(x+i,8,-16,brick);p(x+i,9,-16,stair('brick',1 if i>0 else 3))
  p(x+3*i,7,-15,dark);hang(x+3*i,6,-15,1)
  p(x+2*i,6,-16,buff)
  p(x+i,5,-18,'brown_stained_glass')
 p(x,9,-16,brick);p(x,10,-16,slab('smooth_sandstone'))
 p(x,5,-18,lit)
 for i in R(1):
  door(x+i,1,-18,0,'dark_oak');p(x+i,3,-18,lit)
 doors.append((x,-18,0))
 spire(x,-44,3,41,10,blue)
def rathaus():
 x=12;z=-31
 hor(-1,0,-38,25,-24,'polished_andesite')
 for r in range(4):
  f=Face(x,z,r)
  a,b=(13,7) if r%2==0 else (7,13)
  for i in R(a):
   f.col(i,1,b,20,brick)
   for h in (1,7,13,19):
    f(i,h,b,buff);f(i,h,b+1,slab('smooth_sandstone',True))
   if (i+a)%3==1:
    f.window(i,9,b,3,i%2==0,True);f.window(i,15,b,3,True,True)
   if not r and i%4==0:
    f.col(i,1,b+4,6,buff)
    for s in (-1,1):f.stair(i+s,5,b+4,'smooth_sandstone',1 if s<0 else 3,True)
    f.col(i,7,b+4,8,brick)
   if not r and i%4==2:f.col(i,2,b,3,'brown_stained_glass')
 for y in (7,13,19):hor(-1,y,-38,25,-24,fir)
 hor(-1,7,-24,25,-20,buff);hor(-1,6,-20,25,-20,brick)
 for i in I(-12,12):p(x+i,8,-20,'sandstone_wall')
 for i in range(-10,11,4):hang(x+i,5,-20,1)
 gable(Face(x,z,1),8,14,21,10,'brick')
 # Three richly stepped civic gables with lancets and copper finials.
 for i in I(-1,25):
  post(i,8,-22,18,brick)
  for y in (8,13,17):p(i,y,-22,buff);p(i,y,-23,brick)
 for cx,h in [(3,26),(12,31),(21,26)]:
  for i in R(4):
   y=h-2*abs(i)
   post(cx+i,18,-22,y,brick)
   box(cx+i,20,-25,cx+i,max(20,y-1),-23,brick)
   if i%2==0:
    post(cx+i,14,-21,y,buff);p(cx+i,y+1,-21,brass);p(cx+i,y+2,-21,'lightning_rod')
   else:
    post(cx+i,19,-22,y-1,'brown_stained_glass');p(cx+i,19,-22,lit)
   p(cx+i,y+1,-22,slab('smooth_sandstone'))
  if cx==12:
   for i in R(3):
    for j in R(3):
     if hypot(i,j)<=3.4:p(cx+i,24+j,-20,brass if hypot(i,j)>2.45 else 'cyan_stained_glass' if i*j!=0 else blue)
   for s in sg:p(cx+s,24,-19,buff);p(cx,24+s,-19,buff)
   p(cx,24,-19,lit)
  for s in sg:
   for j in (1,3):
    a=cx+j*s
    p(a,18,-21,slab('smooth_sandstone',True))
    p(a,16,-22,'brown_stained_glass');p(a,15,-22,'light_gray_stained_glass')
    p(a,14,-22,'cyan_stained_glass')
    p(a,13,-21,slab('brick',True))
    p(a,12,-22,lit if (cx+s+j)%3 else 'light_gray_stained_glass');p(a,11,-22,'brown_stained_glass')
    p(a,10,-22,'light_gray_stained_glass')
    p(a,9,-21,slab('smooth_sandstone',True))
    hor(a,16,-24,a,-23,plank)
 for i in (-6,6):
  post(x+i,9,-22,16,'red_terracotta');p(x+i,10,-22,'yellow_terracotta')
  hor(x+i,17,-24,x+i,-22,dark)
 for x in (6,18):
  door(x,1,-24,0,'dark_oak');doors.append((x,-24,0))
  p(x,3,-24,lit)
 spire(12,-31,4,31,14,blue)

def quays():
 for a,z in [(-58,76),(-20,84),(0,82),(29,89),(48,69),(79,78)]:
  for j in I(45,z):
   if land(a,j):continue
   hor(a-2,0,j,a+2,j,fir)
   for s in sg:
    if (j-z)%5==0:
     post(a+2*s,-4,j,1,dark)
     if j==z:p(a+2*s,2,j,'lantern')
   if j%11 in (1,2):p(a+1,1,j,'barrel')
 for a,z in [(-38,52),(24,52),(92,46)]:
  box(a-2,1,z-2,a+2,2,z+2,stone)
  for s in sg:
   post(a+s,3,z,17,dark)
   hor(a+s,14,z-5,a+s,z+9,oak)
   line((a+s,4,z),(a+s,14,z+7),beam)
   line((a+s,16,z),(a+s,14,z+9),'dark_oak_fence')
  hor(a-1,13,z+9,a+1,z+9,oak);post(a,8,z+9,12,chain)
  box(a-1,5,z+8,a+1,7,z+10,oak)
  for s in sg:hor(a-1,6,z+9+s,a+1,z+9+s,dark)
  for x in (a-6,a+6):
   box(x-1,1,z-2,x+1,2,z-1,'barrel');p(x,3,z-1,'lantern')
def cog(x,z,F,size=1,c='red_wool'):
 # Planked topsides with raised fore- and aftercastles. Yards lie athwartships.
 f=Face(x,z,F);W=4+size;D=12+size*3
 for a in R(D):
  w=min(W,1+(D-abs(a))//2)
  floor=max(1,abs(a)-D+5)
  for j in R(w):
   f(a,0,j,fir)
   if abs(j)==w:
    f.col(a,-3,j,floor,dark);f(a,-1,j,'stripped_mangrove_wood')
    f(a,floor,j,oak);f(a,floor+1,j,fence if a%3 else dark)
   elif floor>1:f.col(a,0,j,floor,plank)
  if abs(a)==D-5:
   for s in sg:f(a,1,s*(w-1),oak);f(a,2,s*(w-1),'lantern')
 if D>13:
  for s in sg:
   f.col(-D+2,3,s*2,8,dark);f(-D+2,9,s*2,'lantern')
 f.beam(-D,4,-1,-D+3,1,fir)
 line(at(f,D-2,3,0),at(f,D+5,9,0),oak)
 for u,h,w in [(0,24+size*6,6+size),(-D+5,16+size*3,4)]:
  f.col(u,1,0,h,dark)
  # Curved canvas drapes to leeward. Alternate cream bolt-ropes and madder cloth.
  f.beam(u-w,h-3,1,u+w,1,oak)
  for i in R(w-1):
   low=h-3-round((h-6)*.58)+(w-abs(i))//3
   top=h-4;last=1
   for y in range(top,low-1,-1):
    dz=1+round(sin(pi*(top-y)/(top-low))*2)
    k='white_wool' if abs(i)==w-1 or y in (low,top) else c
    if c=='red_wool' and u==0 and ((abs(i)==0 and top-2>=y>low+1) or (top-y==4 and abs(i)<=2)):k='yellow_terracotta'
    f.beam(u+i,y,last,u+i,dz,k)
    last=dz
  for s in sg:
   line(at(f,u,h-2,0),at(f,u,2,s*(W-1)),'dark_oak_fence')
  flag(*at(f,u,h,0),4,'red_wool')
 # Stays and shrouds lead to the stem and the rails. Deck gear, mooring lights.
 line(at(f,0,22+size*6,0),at(f,D+4,8,0),'dark_oak_fence')
 line(at(f,0,22+size*6,0),at(f,-D+5,15+size*3,0),'dark_oak_fence')
 # The stern gallery overhangs the rail; split spars and a furled sail at the bow.
 for i in I(-D+2,-D+5):
  for j in R(2):
   f(i,2,j,oak)
   if i in (-D+2,-D+5) or abs(j)==2:
    f.col(i,3,j,5,dark if j%2==0 else 'stripped_oak_wood')
    if i in (-D+3,-D+4):f(i,4,j,'brown_stained_glass')
   f(i,6,j,slab('dark_oak' if abs(j)==2 else 'spruce'))
  for j in (-3,3):f(i,5,j,slab('dark_oak',True))
 for i in I(2,D-4):
  f(i,1,-2,'dark_oak_planks')
  if i in (3,4,7,8):
   for j in (-1,-2):f(i,2,j,'barrel')
 for s in sg:
  line(at(f,D+5,9,0),at(f,D-2,3,s*2),'spruce_fence')
  line(at(f,0,17+size*4,0),at(f,4,3,s*W),'dark_oak_fence')
  for a in R(D-5):
   if a%3==0:f(a,0,s*W,brass)
 for i in sg:
  f(i*6,1,1,'barrel');f(i*6,1,2,'barrel');f(i*6,2,1,'lantern')
  for j in I(-3,3):f(j,2,i*W,slab('spruce',True))
  f.col(D-3,3,i*2,5,dark);f(D-3,6,i*2,'lantern')
def shutter(r,wood='spruce'):
 return wood+'_trapdoor[facing='+az[r%4]+',half=bottom,open=true]'
barrelx='barrel[facing=east]';barrelz='barrel[facing=south]'
binfull='composter[level=7]';jar='decorated_pot[facing=south]'
def drawbench(f,a,b,j,h=1):
 for i in I(a,b):
  f(i,h,j,'stripped_oak_wood' if i in (a,b) else slab('spruce',True))
  if i in (a,b):f(i,h,j+1,shutter(f.r+2,'dark_oak'))
def cloth(f,w,d,kind):
 # Three different market licences, with high timber ridge tents, a
 # lean-to, and a shorter through-frame. The fronts face the street.
 h=5 if kind=='spice' else 4
 for u in (-w,w):
  for j in (-d,d):
   f.col(u,1,j,h-1,'dark_oak_fence')
   f(u,1,j,oak)
   f.stair(u-(1 if u>0 else -1),h-1,j,'spruce',3 if u>0 else 1,True)
  f.beam(u,h,-d,u,d,oak)
 for i in R(w):
  for j in R(d+1):
   if kind=='spice':
    y=h+1-(abs(j)>=d)
    cloth='red_terracotta' if abs(i)<w and i!=0 else 'white_wool'
   elif kind=='wool':
    y=h+(j<1)+(j<-1)
    cloth='cyan_terracotta' if i in (-3,-2,0,2,3) else 'light_gray_wool'
   else:
    y=h+(abs(i)<w)
    cloth='yellow_terracotta' if j in (-2,2,3) else 'white_terracotta'
   f(i,y,j,cloth)
   if abs(j)==d+1:
    f(i,y-1,j,slab('dark_oak',True) if abs(i)%2==0 else stair('spruce',2 if j>0 else 0,True))
    if abs(i)<w and i%2==0:
     f(i,y,j+(1 if j>0 else -1),shutter(0 if j>0 else 2,'mangrove' if kind=='spice' else 'spruce'))
   if abs(j)==d:f(i,y-1,j,oak)
  if kind=='spice':f(i,h,0,'stripped_spruce_log[axis=x]')
 for s in sg:
  f(s*w,h-1,d+1,'stripped_spruce_log[axis=z]')
  f(s*w,h-2,d+1,'lantern[hanging=true]')
  f(s*w,h,d+1,'stripped_dark_oak_log[axis=z]')
  f(s*w,h+1,d+1,slab('spruce'))
def market(x,z,k):
 # Keep the same two sundry samples at each parcel for reproducible landscaping.
 samples=[pick(['flower_pot','cake','pumpkin']) for _ in sg]
 f=Face(x,z)
 if x==-6 and z==48:return
 if x==-16:
  # Merchant of spices. Separate sale ledge, herb rack, jars and a chain balance.
  cloth(f,3,2,'spice')
  drawbench(f,-2,2,2)
  for i,b in enumerate(['potted_dead_bush',jar,'flower_pot','potted_red_tulip','brewing_stand[has_bottle_1=true]']):f(i-2,2,2,b)
  for i in (-2,0,2):
   f(i,1,3,binfull if i else 'brown_mushroom_block')
   f(i,1,4,shutter(2))
  for i,b in [(-1,'red_sandstone'),(0,'packed_mud'),(1,'yellow_terracotta')]:
   f(i,1,3,b);f(i,1,4,shutter(2))
   f(i,2,3,['red_carpet','brown_carpet','yellow_carpet'][i+1])
  for j in (-1,1):
   f(3,1,j,'barrel');f(3,2,j,jar if j<0 else 'potted_brown_mushroom')
  for i in R(2):
   f(i,1,-2,'barrel' if i%2==0 else 'bookshelf')
   f(i,2,-2,['potted_fern','brown_candle[candles=4]',jar,'potted_cornflower','potted_red_tulip'][i+2])
   f(i,3,-2,slab('spruce',True))
   f(i,4,-2,'flower_pot' if i else 'lantern')
  # Balanced scale, two shallow copper pans.
  f(0,4,0,chain)
  f.beam(-1,3,0,1,0,'chain[axis=x]')
  for i in sg:f(i,2,0,slab('waxed_exposed_cut_copper',True))
  f(-3,1,0,'crafting_table');f(-3,2,0,'lantern')
 elif x==-24:
  cloth(f,3,2,'wool')
  drawbench(f,-2,2,2)
  for i,t in enumerate(('cyan','green','light_gray','brown','red')):
   q=i-2
   f(q,2,2,t+'_carpet')
   if q%2==0:f(q,1,3,t+'_wool');f(q,2,3,t+'_carpet')
   f(q,1,-2,'loom[facing=south]')
   f(q,2,-2,t+'_wool')
   f(q,3,-2,'white_carpet')
  for s in sg:
   f.col(s*3,2,-1,4,'white_wool')
   f(s*3,3,-1,'cyan_wool')
   f(s*3,1,0,'loom[facing=south]')
  f(2,1,0,'stripped_oak_log[axis=x]');f(2,2,0,'lantern')
  f(-2,1,0,'bookshelf')
 elif x==-9:
  # Side stall trades in flour, sourdough, beeswax and honey.
  cloth(f,3,2,'baker')
  drawbench(f,-2,2,2)
  for q,b in enumerate(['cake','yellow_candle[candles=3]','cake[bites=2]','brown_candle[candles=4]','cake[bites=1]']):f(q-2,2,2,b)
  f.beam(-2,1,-2,2,-2,bas)
  for s in sg:
   f(s,2,-2,'smoker[facing=south]')
   f(s,3,-2,slab('brick'))
   f(s*2,2,-2,'hay_block')
   f(s*3,1,0,barrelz);f(s*3,2,0,'lantern')
  f(0,2,-2,'crafting_table')
  f(-3,1,1,'hay_block')
  f(2,1,3,'barrel');f(2,2,3,'cake')
 else:
  # Light wharf stalls use a narrower trestle and a rear shelf.
  for a in sg:
   for b in sg:f.col(2*a,1,b,4,'spruce_fence')
  for i in R(2):
   for j in R(2):
    f(i,5-(abs(j)==2),j,k if i%2 else 'light_gray_wool')
    if abs(j)==1:f(i,4,j,beam)
   f(i,1,1,slab('spruce',True))
   f(i,1,-1,barrelz if i%2 else oak)
  for s in sg:
   f(s,2,1,samples[(s+1)//2]);f(2*s,3,1,'lantern[hanging=true]')
  f(0,2,1,'cake' if x%2 else 'potted_fern')
  f(0,2,-1,'crafting_table' if x%2 else 'loom[facing=south]')
  f(1,2,-1,jar)
def pushcart(x,z,r=0):
 # Box bed on two iron-rimmed wooden wheels. Handles point away from the stock.
 f=Face(x,z,r)
 f.beam(-1,1,-1,1,1,'stripped_oak_wood')
 for a in sg:
  f(a*2,1,0,'stripped_dark_oak_log[axis='+('z' if r%2 else 'x')+']')
  f(a*2,2,0,slab('dark_oak'))
  f.beam(a,2,-1,a,1,slab('spruce'))
  f.beam(a,1,2,a,3,slab('dark_oak',True))
 f(0,2,-1,barrelz);f(0,2,0,'hay_block');f(0,2,1,'pumpkin')
def canalboat(x,z):
 for i in R(4):
  hor(x+i,-2,z-1,x+i,z+1,fir)
  for j in sg:p(x+i,-1,z+j,oak)
 for i in sg:hor(x+i*4,-1,z-1,x+i*4,z+1,dark)
 p(x,-1,z,'barrel');p(x+1,-1,z,'barrel')
 p(x-3,0,z,'lantern');p(x-3,-1,z,oak)
 for j in sg:p(x+2*j,-1,z,slab('spruce',True))
def quaywork():
 # A loading apron for the weighing-house, a timber skid and tethered cargo.
 for x in (-38,24,92):
  z=52 if x!=92 else 46
  for i in sg:
   p(x+i,3,z+1,'iron_block')
   p(x+i*2,3,z,'lantern')
   for j in R(1):
    post(x+2*i,1,z+j,2,oak)
   for j in I(1,5):
    if (x+i,2,z-3-j) not in B:p(x+i,1,z-3-j,slab('spruce'))
  for a in (x-6,x+6):
   for b in (-1,1):p(a+b,2,z-2,barrelz)
   hor(a-1,3,z-2,a+1,z-2,slab('spruce'))
  hor(x-1,7,z+9,x+1,z+9,'stripped_spruce_log[axis=x]')
  for u in sg:
   post(x+u,5,z+9,7,'dark_oak_wood')
   p(x+u,5,z+10,shutter(2))
   p(x+u,7,z+10,shutter(2))
  # Pivot axle and braced winding drum below the jib.
  hor(x-2,6,z+1,x+2,z+1,'stripped_oak_log[axis=x]')
  for i in sg:
   p(x+i*2,6,z+1,'stripped_dark_oak_log[axis=x]')
   p(x+i*2,6,z+2,shutter(2))
 for x,z in [(-69,45),(-50,50),(34-5,50),(50,44),(85,42)]:
  hor(x-2,1,z-1,x+2,z-1,slab('spruce',True))
  for u in R(2):
   p(x+u,2,z-1,barrelz if u%2 else 'stripped_oak_log[axis=z]')
   if abs(u)<2:p(x+u,3,z-1,barrelz)
  for u in (-2,2):p(x+u,2,z,shutter(2))
 for x,z in [(-58,56),(-20,58),(29,57),(48,58),(79,55)]:
  for i in (0,2):
   post(x-1,-2,z+i,1,oak)
   p(x-1,2,z+i,slab('dark_oak'))
  for i in (-1,0,1):p(x+1,1,z+i,barrelx)
  p(x+1,2,z,'lantern')
 pushcart(-7,48,3)
 # Open-sided winding wheels, hoisting yokes and loads bundled by trade.
 for x,z in [(-38,52),(24,52),(92,46)]:
  for s in sg:
   u=x+s*3
   for a in R(3):
    for b in R(3):
     d=a*a+b*b
     if 5<=d<=11:
      p(u,6+a,z+1+b,'stripped_spruce_log[axis='+('y' if abs(a)<abs(b) else 'z')+']')
     elif d<6 and not a*b:
      p(u,6+a,z+1+b,'spruce_fence' if not b else 'stripped_oak_log[axis=z]')
   p(u,6,z+1,'stripped_dark_oak_log[axis=x]')
   p(u+s,6,z+1,shutter(1 if s>0 else 3))
   p(x+s,14,z+10,slab('dark_oak'))
   p(x+s,13,z+10,stair('spruce',2,True))
   p(x+s,15,z-4,slab('dark_oak'))
   p(x+s,15,z-5,slab('dark_oak'))
  for u in R(1):
   for v in R(1):
    Z=z+9+v
    p(x+u,5,Z,'spruce_planks')
    p(x+u,6,Z,barrelz if x<0 else 'stripped_oak_wood' if x==24 else 'hay_block')
    p(x+u,7,Z,slab('dark_oak') if abs(u)+abs(v)==2 else 'stripped_spruce_log[axis=x]')
    if u and v:p(x+u,8,Z,chain)
   for v in (-1,1):p(x+u,9,z+9+v,'stripped_dark_oak_log[axis=x]')
  for u in (-1,1):
   p(x,9,z+9,wood)
   p(x+u,7,z+11,shutter(2))
   p(x+u,5,z+11,shutter(2))
  p(x,10,z+9,'polished_blackstone_wall')
def square():
 # Brick gutters bound two parallel lanes. Brass grates collect rainwater at each kerb.
 for x in I(-29,26):
  for z in I(-17,3):
   if not land(x,z):continue
   block=None
   if x in (-28,-27,-3,-2,2,3,24,25) or z in (-13,-12,1,2):
    block='polished_andesite'
    if x in (-27,-3,3,24) or z in (-12,1):
     block='polished_tuff' if (x+2*z)%7 else 'waxed_exposed_copper_grate'
   elif x%6==0 or (z+2)%6==0:block='polished_granite'
   elif z<0 and x<0:
    block=['stone','stone_bricks','andesite','polished_diorite','stone_bricks','smooth_stone','andesite'][(x*17+z*19)%7]
   if block:p(x,0,z,block)
 # Worn strip for the carts and two recessed iron drains by the quay.
 for x in I(-76,30):
  for z in (45,46,47,48,49,50):
   if land(x,z):
    block='polished_andesite' if z in (45,49) else bas if z==50 else ('andesite' if x%3 else 'stone_bricks')
    if z in (45,49) and x%6==0:block='waxed_weathered_copper_grate'
    p(x,0,z,block)
 # Paired weighbridge tables and spice chests, lower than the cloth booths.
 for x in (-6,-4):
  p(x,1,-1,'barrel');p(x,2,-1,'red_candle[candles=4]' if x==-6 else 'lantern')
 p(-5,1,-1,'crafting_table');p(-5,2,-1,'light_weighted_pressure_plate')
 for x in (-10,-9,-8):
  p(x,1,-2,'composter[level=5]')
  p(x,1,-1,shutter(2));p(x,2,-2,{'-10':'yellow_carpet','-9':'red_carpet','-8':'brown_carpet'}[str(x)])
 pushcart(-25,-10,3)
 for i in (-24,-23,-22):p(i,1,-7,barrelz)
 for i in (-25,-23):p(i,2,-7,'lantern' if i==-23 else jar)
 p(-25,1,-7,'barrel')
 # Corners of the fountain have stepped drinking ledges with spouts.
 for j in sg:
  for i in sg:
   p(4+i*2,1,-7+2*j,'polished_andesite')
   p(4+i*2,2,-7+2*j,slab('polished_tuff'))
  p(4+j,4,-7,stair('polished_tuff',1 if j>0 else 3,True))
  p(4,4,-7+j,stair('polished_tuff',2 if j>0 else 0,True))
  p(4+3*j,1,-7,stair('stone_brick',1 if j>0 else 3))
  p(4,1,-7+3*j,stair('stone_brick',2 if j>0 else 0))
 post(4,6,-7,7,'polished_tuff_wall');p(4,8,-7,'lantern')
 for x,z in ((-28,-1),(-4,-12),(23,-14)):
  if (x,1,z) not in B:joint(x,z)
def streets():
 # Parcel plan. Street breadth and number of storeys vary across the islands.
 # Deep warehouse plots retain a clear towpath at either end.
 homes=[
  (-95,-74,8,11,3,0,1),(-75,-76,8,10,2,0,5),(-59,-74,5,10,3,0,2),
  (-92,-44,10,10,2,0,3),(-68,-45,10,10,3,0,1),
  (-95,-14,8,12,3,0,2),(-75,-15,8,10,2,0,0),(-59,-13,5,10,2,0,4),
  (-30,-74,8,11,2,0,2),(-10,-73,8,11,3,0,3),(11,-75,8,11,3,0,1),(27,-74,5,10,2,0,4),
  (4,-50,7,8,2,0,4),(22,-51,8,8,2,0,0),
  (58,-74,8,11,3,0,3),(79,-73,8,12,2,0,0),(98,-75,7,11,3,0,2),
  (59,-44,8,10,2,0,2),(82,-45,10,10,2,1,5),(100,-43,6,10,3,0,1),
  (58,-13,8,11,3,0,0),(79,-11,8,10,2,0,4),(99,-13,8,10,3,0,1),
  (-94,33,9,10,3,0,5),(-72,31,8,9,2,0,1),(-51,33,8,11,3,0,2),
  (-31,34,8,10,2,0,4),(-12,32,7,10,2,0,0),(13,33,8,10,2,0,3),(28,34,5,11,2,0,2),
  (57,32,7,9,3,0,1),(76,32,8,9,2,0,4),(96,31,8,9,3,0,5)]
 for n,(x,z,w,d,h,r,style) in enumerate(homes):
  skin=[brick,brick,'mud_bricks',cream,'white_terracotta','smooth_sandstone'][style]
  m=[sl,'brick','brick',sl,'mud_brick','deepslate_brick','brick','brick','mud_brick'][n%9]
  house(x,z,w,d,h,r,style,skin,m)
 for x,z in [(-9,-8),(13,-7),(22,-9),(-16,-4),(-24,-4),(-29,49),(-6,48),(20,49),(60,44),(-63,45),(-11,20)]:
  market(x,z,pick(['red_terracotta','cyan_terracotta','yellow_terracotta','green_terracotta']))
 for x,z in [(-84,44),(-60,40),(29,48),(31,21),(-34,-16),(-39,-11),(-38,-43),(-5,-51),(48,-38),(88,-5),(-83,-29),(-83,-65),(67,0),(57,-2),(48,-45),(-51,20),(-59,37),(-41,43),(-19,46),(-4,40),(5,39),(43+4,35)]:
  if land(x,z) and (x,1,z) not in B:tree(x,z,pick([8,9,10,12]),pick(['oak','azalea']),1)
 for x,z in [(-33,46),(-15,46),(-30,46),(5,45),(23,43),(67,43),(-47,45),(-63,39),(69,21),(-16,-7)]:
  if land(x,z) and (x,1,z) not in B:
   p(x,1,z,'barrel');p(x+1,1,z,'barrel');p(x,2,z,'barrel')
 for z in (-64,-42,-16,1,21,41,51):
  for x in (-75,-56,-38,0,29,49,79):
   if land(x+3,z) and (x+3,1,z) not in B:joint(x+3,z)
 disc(4,1,-7,3,3,stone);disc(4,1,-7,2,2,'water');post(4,1,-7,5,buff)
 disc(4,5,-7,1,1,bas);p(4,6,-7,slab('smooth_sandstone'))
def needle(x,z,w,h,rise):
 # A shore beacon. White seamarks point to the outer channel.
 for a in R(w):
  for b in R(w):
   dist=max(abs(a),abs(b),round((abs(a)+abs(b))*.7))
   if dist<=w:
    post(x+a,-4,z+b,1,pick(rockmix))
    p(x+a,2,z+b,bas)
   if dist in (w,w-1):
    post(x+a,3,z+b,6,bas)
   if dist==w-1:
    for y in I(6,h):
     k=buff if y in (8,9,16,17,h-1) else brick
     p(x+a,y,z+b,k)
 for r in range(4):
  f=Face(x,z,r);f.window(0,11,w-1,3,True,True)
  for s in sg:f.col(s*2,h+1,w-2,h+5,dark)
  for u in R(w-2):
   f(u,h+1,w,'spruce_fence')
 for a in R(w):
  for b in R(w):
   if abs(a)+abs(b)<=w+2:
    p(x+a,h,z+b,stone);p(x+a,h+6,z+b,beam)
 box(x-1,h+1,z-1,x+1,h+4,z+1,'shroomlight')
 spire(x,z,w,h+6,rise,blue)
 for y in I(1,h+5):p(x,y,z-1,oak)
rockmix=['andesite','tuff',stone,'stone','mossy_cobblestone']
def coast():
 needle(-87,61,6,23,11)
 needle(98,49,5,19,9)
 for z in I(46,58):
  hor(-88,0,z,-86,z,fir)
  if z%4==0:
   for x in (-88,-86):post(x,-4,z,1,dark)
 for a,b in [(-84,59),(-88,72),(-79,63),(-94,53),(103,53),(96,58),(105,33),(104,-89),(-106,-88)]:
  for i in R(6):
   for j in R(6):
    if (a+i,-4,b+j) not in B:continue
    if (a+i,0,b+j) in B:continue
    h=round(1.6-.67*hypot(i,j)+rng.uniform(-1.1,.75))
    if h<-2:continue
    post(a+i,-3,b+j,h,pick(rockmix))
    if h>=0:p(a+i,h,b+j,pick(['moss_block','grass_block','stone']))
 # Two granary dormer rows under the cathedral spire.
 for r in (1,3):
  f=Face(-19,-40,r)
  for i in (-10,-4,3,10):
   z=9
   for u in R(2):
    for j in I(5,10):
     h=34-abs(u)
     if abs(u)<2:f.col(i+u,29,j,h-1,brick if j<10 else oak)
     f(i+u,h-1,j,dark)
     if u:f.stair(i+u,h,j,'deepslate_brick',1 if u>0 else 3)
     else:f(i,h,j,slab(blue))
   f(i,31,10,lit);f(i,30,10,'brown_stained_glass')
   f(i,29,11,slab('spruce',True))
 # Timber galleries, flowers and street trees.
 for x,z in [(-34,-54),(-9,-60),(-37,-32),(4,-54),(23,-44),(-36,-10),(29,-18),(30,35),(34-3,-64),(-57,-47),(-57,-9),(79,22),(66,23),(-84,27),(44+4,-67)]:
  if not land(x,z) or (x,1,z) in B:continue
  tree(x,z,pick([8,9,11]),pick(['oak','azalea']),1)
 for x,z in [(-19,50),(30,-2),(-40,29),(-62,2),(78,34),(62,43),(-11,-15),(-5,-11)]:
  if not land(x,z) or (x,1,z) in B:continue
  for u in R(1):
   if (x+u,1,z) not in B:
    p(x+u,1,z,slab('spruce',True));p(x+u,2,z,leaves('flowering_azalea' if not u else 'azalea'))
def masonry_detail():
 # Tiered reveals on the market church. The brick hoods run in front
 # of the glass while the stone keystones sit one block further forward.
 for r in range(4):
  f=Face(-19,-23,r)
  for s in sg:
   for y in (5,13,21):
    if not r and y==5:continue
    for i in (1,3):
     h=y+4
     if y==5 and i==1:continue
     f(i*s,y-1,6,'polished_granite');f(i*s,y-1,7,slab('smooth_sandstone',True))
     f(i*s,h,6,stair('brick',(r+2)%4,True))
     f(i*s,h+1,6,'polished_granite')
     f(i*s,h+2,6,slab('brick'))
    f.col(2*s,y-1,6,y+3,'brick_wall')
    for i in (1,3):f.stair(i*s,y+3,6,'brick',2,True)
    if y>5:
     for u in (1,3):
      f(u*s,y+2,5,'light_gray_stained_glass')
      f(u*s,y,5,'brown_stained_glass')
   # Lapped angle buttress with a recessed panel.
   for y in (13,21,29):
    f(4*s,y,8,stair('polished_granite',(r+2)%4,True))
    f(4*s,y+1,8,stair('brick',(r+2)%4))
    f(4*s,y+2,7,'chiseled_stone_bricks')
    f.col(4*s,y+3,7,y+4,'granite')
  for i in R(3):
   f(i,11,6,slab('brick'))
   f(i,27,6,slab('polished_granite'))
 # Paired nested doorway, weathered oak imposts and masonry archivolt.
 f=Face(-19,-18)
 for s in sg:
  f.col(s*2,1,2,5,'polished_granite')
  f(s*2,1,2,bas);f(s*2,4,2,buff)
  f.stair(s,5,2,'brick',1 if s>0 else 3,True)
  f(s,6,2,'polished_granite')
  f(s,7,2,slab('brick'))
  f(3*s,8,2,'brick_wall');f(3*s,9,2,slab('polished_tuff'))
  f.col(3*s,2,3,3,'polished_tuff')
  f(s*2,3,3,shutter(2))
 f(0,7,2,'chiseled_stone_bricks');f(0,6,2,buff)
 # Tall windows in the east aisle have narrow tracery and a stone sill.
 for s in sg:
  f=Face(-19,-25)
  for i in (6,7,8,9):
   a=i*s
   f(a,12,1,slab('polished_andesite',True))
   f(a,16,1,slab('brick',True))
   f(a,5,1,slab('smooth_sandstone',True))
   f.stair(a,14+(i in (7,8)),1,'brick',3 if i<8 else 1,True)
   f.stair(a,21+(i in (7,8)),1,'brick',3 if i<8 else 1,True)
   if i in (6,9):f.col(a,6,1,11,'sandstone_wall')
   if i==8:f.col(a,6,1,12,'brick_wall')
 # Court arcades, sill blocks and two long civic ribbons. Glass remains inset.
 for x in I(0,24):
  for y in (8,13,18):
   p(x,y,-21,slab('polished_granite',True) if y==13 else slab('smooth_sandstone',True))
  if x%4==0:
   post(x,1,-19,2,'polished_andesite')
   p(x,3,-19,slab('smooth_sandstone'));p(x,5,-19,stair('smooth_sandstone',2,True))
   p(x,6,-19,slab('brick',True))
   p(x,7,-19,slab('smooth_sandstone'))
   if x not in (0,24):p(x,9,-20,slab('smooth_sandstone'))
  elif x%4==2:
   p(x,6,-19,slab('polished_granite',True))
  else:p(x,5,-19,stair('brick',1 if x%4==1 else 3,True))
 for x in (3,12,21):
  for u in (-3,-1,1,3):
   for y in (12,17):
    p(x+u,y,-21,stair('brick',2,True))
    p(x+u,y+1,-21,'polished_granite')
    p(x+u,y-2,-21,slab('polished_tuff'))
    p(x+u,y-1,-22,'brown_stained_glass' if y==12 else Wpane)
   if abs(u)==1:p(x+u,11,-22,'light_gray_stained_glass')
 for x in (6,18):
  hor(x,17,-24,x,-19,dark)
  post(x,10,-19,16,'red_terracotta')
  p(x,11,-19,'yellow_terracotta');p(x,9,-19,slab('mangrove',True))
  p(x,14,-19,'chiseled_sandstone')
  for dx in sg:
   post(x+dx,1,-23,4,'polished_granite')
   p(x+dx,1,-23,bas)
   p(x+dx,4,-23,buff)
  p(x,5,-23,'chiseled_stone_bricks')
 for x in (2,10,14,22):
  p(x,1,-22,oak);p(x,2,-22,'lectern[facing=south]' if x in (10,14) else 'lantern')
Wpane='light_gray_stained_glass'
def tradehouse(f,w,d,n,style):
 # An exterior brick reveal, inward threshold, projecting iron hinges
 # and age-specific shop stock. In lift houses the side bay takes cargo.
 stonework=style<3
 cladding='polished_granite' if stonework else oak
 k='brick' if stonework else 'spruce'
 for s in (-3,2):
  f.col(s,1,d+1,4,cladding)
  f(s,1,d+1,bas);f(s,4,d+1,buff if stonework else dark)
  f.stair(s,5,d+1,k,2,True)
  f(s,3,d+2,shutter(f.r+2))
  f(s,2,d+2,shutter(f.r+2))
 for i in (-2,1):
  f.stair(i,4,d+1,k,3 if i<0 else 1,True)
  f(i,5,d+1,cladding)
  f(i,1,d+2,slab('stone_brick'))
 for i in (-1,0):
  f(i,4,d+1,'dark_oak_trapdoor[half=top,facing='+az[(f.r+2)%4]+']')
  for j in (-1,0,1,2):f(i,0,d+j,'polished_andesite')
 if w>=7:
  for s in sg:
   q=s*(w-2)
   if stonework:
    for a in (-2,2):
     f.col(q+a,1,d+1,5,'brick_wall')
     f(q+a,1,d+1,bas);f(q+a,5,d+1,buff)
    for u in (-1,1):
     f.stair(q+u,5,d+1,'brick',3 if u<0 else 1,True)
     f(q+u,6,d+1,'polished_granite')
    f(q,6,d+1,'chiseled_sandstone')
   for j in (-1,0,1):
    f(q+j,1,d+2,slab('spruce',True))
   if style in (1,3,5):
    for j,b in enumerate(['flower_pot','potted_fern','potted_red_tulip'] if s<0 else ['lantern','potted_brown_mushroom','flower_pot']):f(q+j-1,2,d+2,b)
   elif style==2:
    for a in (-1,1):
     f(q+a,2,d+2,barrelz);f(q+a,3,d+2,slab('spruce'))
   elif style==4:
    for a in R(1):f(q+a,2,d+2,['cake','lantern','cake[bites=2]'][a+1])
   else:
    for j,b in enumerate([jar,'flower_pot','potted_fern'] if s<0 else ['composter[level=5]',jar,'lantern']):f(q+j-1,2,d+2,b)
 # Floor ledger counter faces the street and leaves a broad centre aisle.
 goods=[(jar,'potted_fern','brewing_stand[has_bottle_0=true]'),('bookshelf','lectern[facing=south]','lantern'),(barrelz,jar,'composter[level=5]'),('loom[facing=south]','cyan_wool','white_carpet'),('cake','cake[bites=2]','lantern'),('crafting_table','flower_pot','lantern')][style]
 for q in range(2,w-1):
  f(q,1,d-4,oak);f(q,2,d-4,goods[(q-2)%3])
 f.beam(-w+1,5,d-5,w-1,d-5,dark)
 for s in sg:
  f(s*3,4,d-5,chain);f(s*3,3,d-5,'lantern[hanging=true]')
  for j in range(-d+3,-1,3):
   q=s*(w-2)
   f(q,1,j,'bookshelf' if style in (1,3) else barrelz)
   f(q,2,j,goods[(j+10)%3])
 # Custom merchants' hall at the foot of the west loading quay.
 if f.x==-12 and f.z==32:
  for s in sg:
   for y in (2,4):
    f.beam(4*s,y,d-1,6*s,d-1,slab('spruce',True))
    for a in (4,5,6):
     f(a*s,y+1,d-1,['potted_red_tulip',jar,'potted_fern'][a-4] if y==2 else 'brown_candle[candles=3]')
   for u in R(1):
    q=5*s+u
    f(q,5,d+2,'stripped_dark_oak_wood')
    f(q,5,d+3,'red_terracotta' if not u else 'white_terracotta')
    f(q,4,d+3,slab('dark_oak',True))
   f(5*s,4,d+3,dark)
   f(5*s,3,d+3,'lantern[hanging=true]')
  f.beam(-4,1,2,-3,4,oak);f(-3,2,3,'lectern[facing=south]')
  f(-4,2,2,'lantern');f(-4,2,4,jar)
  for q in (-5,-4,-3):
   for j in (-7,-6,-5):f(q,1,j,barrelz)
   f(q,2,-6,barrelz)
  hor(-10,10,43,-10,47,dark)
  post(-10,7,47,9,chain);p(-10,6,47,barrelz)
  for i in (-11,-9):p(i,6,47,shutter(1 if i==-9 else 3))
  for i in (-17,-16,-15):p(i,0,45,oak)
def audit():
 def free(x,z):return (x,0,z) in B and (x,1,z) not in B and (x,2,z) not in B
 q=[(0,80)];seen=set(q)
 for x,z in q:
  for a in [(x-1,z),(x+1,z),(x,z-1),(x,z+1)]:
   if a not in seen and free(*a):seen.add(a);q.append(a)
 for x,z,r in doors:
  assert Face(x,z,r).at(0,1) in seen and 'door[' in B.get((x,1,z),''),(x,z,r)
 for (x,y,z),(u,v,w) in zip(data['points'],data['points'][1:]):
  for a in I(x,u):
   for b in I(z,w):assert (a,b) in seen,(a,b)
 print('Reached',len(doors),'doors from the landing,',len(seen),'ground cells')
def prepare():
 seabed()
 for x in (-57,-31,0,26,66):bridge(x,11)
 for z in (-41,-16,21,43):bridge(40,z,3,1)
 for z in (-41,-16):bridge(-47,z,3,1)
 cathedral();rathaus();streets();quays()
 cog(-39,72,0,1)
 cog(13,71,2,0,'white_wool')
 cog(56,73,0,0,'red_terracotta')
 coast()
 square();masonry_detail();quaywork()
 for v in [(-70,10),(-44,11),(-15,9),(13,13),(54,8),(78,14)]:canalboat(*v)
 for x,z,r in doors:
  f=Face(x,z,r)
  for i in (-1,1):
   a,b=f.at(0,i);post(a,1,b,2,None)
 audit()
 from town_joints import connect;connect(B)
 finish('57 赤帆港')
data=dict(name='赤帆港',file='57 赤帆港',poses=dict(front=[0,7,4,55,90,183,52],detail=[-8,32,-24,53,35,89,55],street=[-13,16,-22,16,-9,36,66],rear=[-35,13,53,35,16,50,56],night=[-10,30,-12,53,24,89,56]),points=[[0,0,80],[0,0,53],[0,0,44],[0,0,22],[0,0,11],[0,0,0],[0,0,-14],[-19,0,-14],[-19,0,-17]],note='赤帆停泊在桁架吊机旁。沿码头经山墙商街、石拱桥和香料市场，抵达铜绿尖顶的钟楼。')
if __name__=='__main__':
 prepare()
 if not (root/'survey'/'realm57.json').exists(): (root/'survey'/'realm57.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
