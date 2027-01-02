"""Three freestanding fantasy buildings for Beacon, south (+Z) is the entrance."""
from pathlib import Path
from math import sin, cos, atan2, hypot
from random import Random
import sys
import json, os

root=Path(os.environ.get('BEACON_OUT','beacon-output')).resolve()
reg=json.loads((Path(__file__).resolve().parent.parent/'assets/states.json').read_text('utf8'))
B={}
rng=Random()
R=lambda n:range(-n,n+1)
I=lambda a,b:range(min(a,b),max(a,b)+1)
pick=rng.choice
az=['south','west','north','east']
wood='dark_oak_wood'
oak='stripped_spruce_wood'
red='stripped_mangrove_wood'
cream='smooth_sandstone'
white='calcite'
gold='gold_block'
bronze='cut_copper'
mint='oxidized_cut_copper'
lamp='ochre_froglight'
stone='stone_bricks'
tile='deepslate_tiles'
glass='glass'
chain='chain'
def stair(s,r=0,up=False):
    return s+'_stairs[facing='+az[r%4]+',half='+('top' if up else 'bottom')+']'
def slab(s,up=False):return s+'_slab'+('[type=top]' if up else '')
def leaves(s):return s+'_leaves[persistent=true]'
def rot(x,z,r):return ((x,z),(-z,x),(-x,-z),(z,-x))[r%4]
def p(x,y,z,k):
    if k:B[x,y,z]=k
    else:B.pop((x,y,z),None)
def box(x,y,z,X,Y,Z,k):
    for a in I(x,X):
        for c in I(z,Z):
            for b in I(y,Y):p(a,b,c,k)
def line(a,b,k):
    delta=[v-u for u,v in zip(a,b)]
    n=max(map(abs,delta)) or 1
    last=list(a)
    p(*last,k)
    for i in range(1,n+1):
        for j,v in enumerate(delta):
            q=a[j]+round(v*i/n)
            if last[j]!=q:
                last[j]=q
                p(*last,k)
def post(x,y,z,top,k=oak):box(x,y,z,x,top,z,k)
def disc(x,y,z,w,d,k):
    for u in R(w):
        for v in R(d):
            if (u/(w+.4))**2+(v/(d+.4))**2<=1:p(x+u,y,z+v,k)
def door(x,y,z,r=0,k='spruce'):
    for a,s in enumerate(['lower','upper']):p(x,y+a,z,k+'_door[half='+s+',facing='+az[r%4]+']')
def hang(x,y,z,n=1,k='lantern'):
    if n:post(x,y,z,y-n+1,chain)
    p(x,y-n,z,k+'[hanging=true]')
def chair(x,y,z,r):p(x,y,z,stair('spruce',r))
def lampstand(x,y,z,h=2):
    p(x,y,z,'stone_brick_wall')
    post(x,y+1,z,y+h,'spruce_fence')
    p(x,y+h+1,z,'lantern')
def ladder(x,z,y,Y,k=wood):
    post(x,y,z-1,Y,k)
    post(x,y,z,Y,'ladder[facing=south]')
def signstar(x,y,z,r=3):
    for i in R(r):
        for j in R(r):
            if abs(i)*abs(j)==0 or r>2 and abs(i)*abs(j)==1:
                p(x+i,y+j,z,gold if max(abs(i),abs(j))!=1 else lamp)
    if r>=2:p(x,y,z+1,'sea_lantern')
def clump(x,y,z,w,h,d,k):
    for u in R(w):
        for v in R(d):
            for t in R(h):
                if (u/(w+.25))**2+(v/(d+.25))**2+(t/(h+.3))**2<rng.uniform(.76,1.18):
                    a=x+u,y+t,z+v
                    if a not in B:p(*a,k)
def tree(x,z,h,k='cherry',s=1):
    log=k+'_wood' if k!='azalea' else 'oak_wood'
    post(x,1,z,h-3,log)
    for side,f,shift in [(-1,0,0),(1,-1,1),(0,1,-2),(0,-1,-1),(1,1,-1),(-1,1,2),(0,0,4)]:
        X=x+side*(h//4+1)+s;Z=z+f*(h//4)
        Y=h-2+shift
        line((x,h//2,z),(X,Y-1,Z),log)
        clump(X,Y,Z,max(2,h//3),max(1,h//5),max(2,h//3-1),leaves(k if k!='azalea' or shift<0 else 'flowering_azalea'))
def island(cx,cz,w,d,depth=3):
    for u in R(w+1):
        for v in R(d+1):
            x,z=cx+u,cz+v
            a=atan2(v,u)
            f=hypot(u/w,v/d)-.038*cos(5*a)-.021*cos(9*a)+rng.uniform(-.031,.031)
            if f>1:continue
            m=round(max(1,(1-max(f,0)**1.75)*depth+rng.uniform(-.8,.8)))
            for y in range(-m,1):
                k=pick(['andesite','stone','stone','tuff','cobblestone','stone','stone'])
                if y==0 and f<.945:k=pick(['grass_block']*9+['moss_block'])
                if y==-1 and f<.9:k='dirt'
                p(x,y,z,k)
def road(x,z,end,w=2):
    for v in I(z,end):
        for u in R(w):
            if (x+u,0,v) in B:
                p(x+u,0,v,pick(['andesite','cobblestone','stone','stone_bricks','tuff_bricks'] if abs(u)==w else ['packed_mud','rooted_dirt','coarse_dirt','packed_mud','granite']))
def garden(flowers=['azure_bluet','cornflower','allium','lily_of_the_valley','pink_tulip']):
    for (x,y,z),k in list(B.items()):
        if y!=0 or k not in ('grass_block','moss_block') or (x,1,z) in B:continue
        f=rng.random()
        if f<.11:p(x,1,z,pick(flowers))
        elif f<.22:p(x,1,z,'short_grass')
        elif f<.26:p(x,1,z,pick(['azalea','flowering_azalea',leaves('flowering_azalea')]))
def finish(name):
    ids=set(B.values())
    for k in ids:
        base,_,args=k.partition('[')
        assert base in reg,base
        for prop in args.strip(']').split(',') if args else []:
            a,b=prop.split('=')
            assert b in reg[base][a],(k,reg[base])
    todo=set(B)
    groups=[]
    while todo:
        start=todo.pop()
        q=[start]
        for x,y,z in q:
            for b in ((x-1,y,z),(x+1,y,z),(x,y-1,z),(x,y+1,z),(x,y,z-1),(x,y,z+1)):
                if b in todo:todo.remove(b);q.append(b)
        groups.append(q)
    print(name,len(B),len(ids),'states',[(min(t),max(t)) for t in zip(*B)],'components',len(groups))
    assert len(groups)==1,[(len(a),a[0],B[a[0]]) for a in sorted(groups,key=len,reverse=True)[1:15]]
    txt=''.join(f'{x} {y} {z} minecraft:{B[x,y,z]}\n' for x,y,z in sorted(B,key=lambda a:(a[1],a[2],a[0])))
    (root/'designs').mkdir(parents=True, exist_ok=True)
    (root/'survey').mkdir(exist_ok=True)
    with (root/'designs'/(name+'.plan')).open('xb') as handle:
        handle.write(txt.encode('utf8'))
def atelier():
    island(0,0,24,18)
    a,b=-4,-2
    # The main hall has eight equal bays, an open loft and a ladder behind the counter.
    for y in (0,6,12):
        for u in R(9):
            for v in R(9):
                if abs(u)+abs(v)<=13:p(a+u,y,b+v,'spruce_planks')
    for r in range(4):
        def f(u,y,v,k):
            x,z=rot(u,v,r)
            p(a+x,y,b+z,k)
        for u in R(4):
            for y in range(1,13):
                k=white if y>6 else cream
                if abs(u) in (4,2) or y in (5,6,11,12):k=wood if abs(u)==4 or y in (6,12) else oak
                elif abs(u)<=1 and (y in [3,4,9,10]):k=lamp if u!=0 else 'spruce_fence[east=true,west=true]'
                elif y in (1,7):k=stone if y==1 else oak
                f(u,y,9,k)
            for y in (5,11):
                f(u,y,10,stair('dark_oak',r+2,True) if abs(u)>=2 else slab('spruce',True))
                if abs(u)<2:f(u,y-3,10,'spruce_trapdoor[facing='+az[r]+',open=true]')
                if abs(u)==4:
                    f(u,y-1,10,'dark_oak_fence')
                    f(u,y,11,oak)
                f(u,y+1,10,slab('dark_oak'))
        for i in range(1,5):
            for y in range(1,13):
                k=wood if y in (6,12) else oak if y in (1,5,7,11) else cream
                if i in [2,3] and y in (3,4,9,10):k=lamp
                f(4+i,y,9-i,k)
                f(4+i,y,10-i,wood if i in [1,4] or y in (6,12) else 'brown_stained_glass' if k==lamp else oak)
    # Floppy brim. A raised lip, a timber soffit and copper piping follow its ripples.
    for u in R(16):
        for v in R(15):
            d=hypot(u,v*1.08)
            if d>15.55:continue
            angle=atan2(v,u)
            t=max(0,(d-10)/5.5)
            y=round(17.6-.39*d+(1.3*sin(3*angle+.55)+.9*cos(2*angle)+1)*t**2)
            x,z=a+u,b+v
            if d<=8:continue
            if not (v>9 and abs(u)<6):
                p(x,y-2,z,slab('spruce',True) if d<14 else slab('dark_oak',True))
                p(x,y-1,z,wood if d>14 or abs(sin(8*angle))<.23 else 'spruce_planks')
            k='blue_terracotta' if d<12 else 'blue_concrete'
            p(x,y,z,bronze if d>14.6 else 'dark_prismarine' if d>13.9 else k)
            if d>14.8:p(x,y+1,z,slab('cut_copper'))
    hat=[(0,11),(0,10),(0,10),(0,9),(0,9),(0,9),(0,8),(0,8),(0,8),
         (0,7),(0,7),(0,7),(0,6),(0,6),(0,5),(0,5),(-1,5),(-1,4),(-1,4),
         (-2,4),(-2,3),(-3,3),(-4,3),(-5,2),(-6,2),(-8,2),(-10,1),(-11,1)]
    for i,(off,rad) in enumerate(hat):
        y=14+i
        for u in R(rad+1):
            for v in R(rad+1):
                d=hypot(u,v)
                if d>rad+.4 or d<rad-1.2:continue
                k=pick(['blue_concrete']*12+['blue_terracotta']*2+['lapis_block'])
                if i in [2,6]:k=bronze
                if 3<=i<=5:k='warped_planks'
                if i in [20,25]:k=gold
                p(a+u+off,y,b+v,k)
    for x,y in [(-16,41),(-17,41),(-18,40),(-19,40),(-20,39)]:
        disc(x,y,b,1,1,'blue_concrete')
        disc(x,y-1,b,1,1,'blue_terracotta')
    p(-20,37,b,gold)
    post(-20,33,b,36,chain)
    signstar(-20,30,b,2)
    # Seven-point-height gilt brooch with a central crystal.
    box(a-1,18,6,a+1,20,7,'dark_prismarine')
    signstar(a,19,8)
    p(a,19,9,'diamond_block')
    for x,y,z in [(1,25,2),(-8,29,2),(-2,33,1),(-10,22,3),(-1,24,-8),(-9,30,-5)]:
        line((a-1,y,b),(x,y,z),gold)
        signstar(x,y,z,1)
    # Tall crooked chimney with paired flues behind the left cheek of the roof.
    for x in [-15,-14,-13]:
        for z in [-10,-9,-8]:
            for y in range(0,25):
                p(x,y,z,stone if y<8 else pick(['bricks']*7+['granite']))
            for y in [9,20,24]:p(x,y,z,'polished_blackstone_bricks')
    box(-16,25,-11,-12,25,-7,slab('polished_blackstone_brick'))
    for x in [-15,-13]:
        post(x,25,-9,27,'brick_wall')
        p(x,28,-9,'flower_pot')
    # Curved gable over the shopfront.
    for u,h in enumerate([16,15,13,11,10,9,9]):
        for s in (-1,1):
            x=a+s*u
            if u<=4:
                post(x,1,10,h-1,cream)
                for y in [1,6,7]:
                    p(x,y,10,oak)
                if u in (2,4):post(x,1,11,h-1,wood)
                if u==3:post(x,3,10,5,lamp)
            for z in I(5,12):
                for y in (6,):p(x,y,z,'spruce_planks')
                p(x,h,z,'dark_prismarine')
                if u:
                    for j in I(h+1,[16,15,13,11,10,9][u-1]):
                        p(x,j,z,stair('dark_prismarine',1 if s>0 else 3) if j==[16,15,13,11,10,9][u-1] else mint)
                p(x,h-1,z,wood)
            post(x,h-1,13,h,oak)
            if u<=4:
                p(x,h-2,13,stair('spruce',1 if s>0 else 3,True))
            p(x,h+1,13,bronze)
            if u in (3,5):hang(x,h-2,13,1)
    box(a-4,1,7,a+4,5,9,None)
    for u in [-4,4]:box(a+u,1,7,a+u,6,10,wood)
    box(a-4,0,7,a+4,0,12,'spruce_planks')
    box(a-4,8,7,a+4,10,10,cream)
    box(a-2,8,11,a+2,12,13,None)
    box(a-2,7,12,a+2,7,12,oak)
    for u in R(2):
        for t in R(2):
            if hypot(u,t)<=2.5:p(a+u,10+t,12,oak if hypot(u,t)>1.8 else 'shroomlight' if u*t else lamp)
    post(a,13,12,15,oak)
    p(a,10,13,'dark_oak_trapdoor[open=true,facing=south]')
    for u in R(2):p(a+u,7,13,slab('spruce',True))
    for x in [a-3,a+3]:
        post(x,2,11,4,lamp)
        p(x,2,11,leaves('flowering_azalea'))
    p(a,16,13,gold)
    for u in R(4):
        for z in I(11,14):
            y=6-(z-11)//2
            p(a+u,y,z,'white_wool' if u%2 else 'purple_wool')
            if z==14:p(a+u,y-1,z,slab('dark_oak',True))
        if abs(u)==4:post(a+u,1,14,5,oak)
    road(a,13,18)
    door(a,1,10);p(a,3,10,lamp)
    for x in (a+1,a-1):
        post(x,1,11,3,oak)
    for x in (a+3,a-3):
        p(x,1,12,'barrel');p(x,2,12,'potted_allium')
    # Greenhouse extension with glass vault and copper ribs.
    box(6,0,-7,17,0,7,'birch_planks')
    for u,h in enumerate([11,11,11,10,9,8,6]):
        for s in [-1,1]:
            x=11+s*u
            for z in I(-8,8):
                frame=z%4==0
                if u==6 or abs(z)==8:
                    post(x,1,z,h-1,glass if u!=6 or not frame else mint)
                    p(x,1,z,stone)
                    if u%3==0 and abs(z)==8:post(x,2,z,h-1,mint)
                p(x,h,z,mint if frame or u==0 else glass)
                if u and [11,11,11,10,9,8][u-1]>h:
                    post(x,h+1,z,[11,11,11,10,9,8][u-1],mint if frame else glass)
            p(x,h,9,bronze)
    box(4,1,-3,6,4,-1,None)
    box(4,0,-3,7,0,-1,'birch_planks')
    for x in (8,14):
        for z in I(-6,6):
            p(x,1,z,'moss_block')
            p(x,2,z,pick(['allium','pink_tulip','lily_of_the_valley','flowering_azalea','poppy']))
    for z in (-4,0,4):hang(11,10,z,4)
    for z in [-8,8]:
        for u in R(6):
            x=11+u
            p(x,2,z,oak)
            p(x,6,z,bronze)
            if u==0:post(x,7,z,10,glass)
        signstar(11,9,z+(1 if z>0 else -1),2)
    for x in (9,13,15,7):
        p(x,1,9,'spruce_planks')
        p(x,2,9,leaves('flowering_azalea'))
    for z in I(-8,8):
        p(17,2,z,oak)
        if z%4==0:hang(17,5,z,1)
    box(10,4,9,12,4,10,slab('cut_copper'))
    for x in (10,12):post(x,1,9,3,oak)
    door(11,1,8);road(11,9,15,1)
    for x in [8,14]:lampstand(x,1,9,2)
    # Deep windows facing the garden.
    for x in [-5,-4,-3]:
        for y in [3,4,8,9]:
            p(x,y,-11,lamp)
            p(x,y,-12,'spruce_trapdoor[open=true,facing=north]' if x==-4 else None)
        p(x,2,-12,leaves('flowering_azalea'))
    for x in [-7,-1]:
        post(x,1,-12,10,oak)
        p(x,1,-12,stone)
        hang(x,4,-13,1)
        p(x,5,-13,wood)
    for x in [1,2,3,4,5,6]:
        p(x,1,12,'spruce_planks')
        p(x,2,12,leaves('flowering_azalea'))
    # Open shelves, a work island, and loft reading room.
    for y in (1,7):
        box(-7,y,-10,-1,y+3,-10,'bookshelf')
        for z in I(-5,1):
            p(-12,y,z,'barrel')
            p(-12,y+1,z,pick(['potted_fern','potted_red_mushroom','brewing_stand','lantern']))
        hang(-4,y+4,-2,1)
    ladder(2,-5,1,7)
    box(-8,1,-2,-2,1,-2,'dark_oak_planks')
    for i,k in enumerate(['lantern','brewing_stand','potted_fern','amethyst_cluster','brewing_stand','potted_crimson_fungus','lantern']):p(-8+i,2,-2,k)
    p(-9,1,-2,'water_cauldron[level=3]')
    p(-8,7,-2,'lectern');chair(-8,7,0,2)
    for x,z in [(-18,2),(18,-6),(-15,-10),(0,-14),(19,1),(-14,7),(-10,12),(5,10)]:
        clump(x,2,z,2,1,2,leaves('flowering_azalea'))
    tree(14,-10,11,'azalea')
    tree(-18,1,9,'azalea',-1)
    for x in (a-3,a+3):lampstand(x,1,15)
    garden()
    finish('03 星砂调合屋')
def flag(x,y,z,n=7):
    post(x,y,z,y+6,'dark_oak_fence')
    p(x,y+7,z,gold)
    for i in range(n):
        h=y+6-i//4
        for j in range(3 if i!=n-2 else 2):
            p(x-i-1,h-j,z,'yellow_wool' if (j==1 and i<4) else 'red_wool')
def port():
    island(-2,0,23,16,10)
    # Rock keels break up the island's underside. Roots run down its rim.
    for x,z,h,w in [(-9,0,16,6),(4,-2,13,4),(-15,4,10,3),(-4,10,12,3),(13,4,8,2),(10,-8,10,3)]:
        for t in range(1,h+1):
            r=round(w*(h-t)/h)
            disc(x,-t,z,r,r,pick(['andesite','stone','tuff','cobblestone','stone','stone']))
    for (x,y,z),k in list(B.items()):
        if y==-1 and rng.random()<.15 and (x,-3,z) not in B:
            for i in range(1,rng.randrange(3,9)):
                p(x,-i,z,leaves('oak' if i%2 else 'azalea'))
    # Lighthouse white mill drum with projecting galleries.
    a,b=-10,-2
    for y in range(0,25):
        rad=7 if y<6 else 6 if y<13 else 5
        if y in (0,6,12,18,24):disc(a,y,b,rad,rad,'spruce_planks')
        for u in R(rad):
            for v in R(rad):
                d=hypot(u,v)
                if not rad-.81<d<rad+.45:continue
                k=white if y>4 else pick([stone,'andesite','cobblestone',stone])
                if y in (5,6,12,18,23,24):k=wood if y%6==0 else oak
                if y%6 in (2,3,4) and min(abs(u),abs(v))==0:k=lamp
                if y>=6 and abs(abs(u)-abs(v))<=1:k=oak
                p(a+u,y,b+v,k)
    for y,r in [(6,8),(12,8),(24,7)]:
        for u in R(r):
            for v in R(r):
                d=hypot(u,v)
                if not (6.5 if y==6 else 5.4)<d<=r+.42:continue
                p(a+u,y,b+v,'spruce_planks' if d<r-.65 else wood)
                if d>r-.78 and y==12:
                    p(a+u,y+1,b+v,'spruce_fence')
                    if min(abs(u),abs(v))==0:p(a+u,y+2,b+v,'lantern')
                if d<r-.66 and (min(abs(u),abs(v))==1 or abs(u)==abs(v)):
                    p(a+u,y-1,b+v,wood)
                    p(a+u,y-2,b+v,'spruce_fence')
    for i,w in enumerate([8,7,6,6,5,5,4,4,3,3,2,1]):
        y=25+i
        for u in R(w):
            for v in R(w):
                d=hypot(u,v)
                if w-1.6<=d<w+.4:
                    k=pick(['red_terracotta','bricks','terracotta','red_terracotta','red_terracotta'])
                    if i in (0,1,10):k=bronze if i!=1 else 'orange_terracotta'
                    p(a+u,y,b+v,k)
                    if d>w-.37 and i not in (0,10):p(a+u,y+1,b+v,slab('brick'))
    p(a,36,b,wood);flag(a,37,b,9)
    for y,r in ((1,6),(7,5),(13,4),(19,4)):
        for u in R(2):
            p(a+u,y,b-r+1,'barrel')
            p(a+u,y+1,b-r+1,'bookshelf' if u else 'lantern')
    ladder(a-2,b-1,1,19)
    box(a-1,1,b+6,a+1,4,b+7,None)
    for x in (a-2,a+2):post(x,1,6,5,oak)
    box(a-2,5,5,a+2,5,6,'dark_oak_planks')
    for x in (a-2,a+2):hang(x,4,7,1)
    box(a-2,5,7,a+2,5,7,slab('spruce',True))
    road(a,4,14,1)
    # Long timber parcel hall, exposed gable and deep upper gallery.
    c=5
    for y in (0,6,12):box(-3,y,-8,13,y,7,'spruce_planks')
    for r in [0,2]:
        z=7 if r==0 else -8
        s=1 if r==0 else -1
        for u in R(8):
            x=c+u
            post(x,1,z,11,cream)
            for y in [1,6,7,12]:
                p(x,y,z,oak)
                p(x,y,z+s,stair('dark_oak',r+2,True) if y in (6,12) else slab('spruce',True))
            if u%4==0:
                post(x,1,z+s,11,wood)
                for y in [5,11]:p(x,y,z+2*s,stair('spruce',r+2,True))
            if abs(u)%4==2:
                for y in (3,4,9,10):
                    p(x,y,z,lamp)
                    for m in [-1,1]:p(x+m,y,z+s,'spruce_trapdoor[open=true,facing='+az[r]+']')
                for y in (2,8):
                    p(x,y,z+s,leaves('flowering_azalea'))
    for u in [-8,8]:
        for z in I(-8,7):
            x=c+u
            post(x,1,z,11,cream)
            if z%4==0:post(x,1,z,11,wood)
            if z%4==2:
                for y in (3,4,9,10):p(x,y,z,lamp)
            for y in (1,6,11,12):p(x,y,z,oak)
    box(-5,1,-3,-2,4,-1,None)
    box(-4,0,-3,-2,0,-1,'spruce_planks')
    # The roof steps down steeply from its spine and flattens over the eaves.
    for u,h in enumerate([24,23,21,19,17,15,14,13,12,11,11]):
        for s in [-1,1]:
            x=c+s*u
            if u<8:
                for z in (-8,7):
                    post(x,13,z,h-1,cream if u%3 else oak)
            for z in I(-11,10):
                p(x,h-1,z,wood)
                k=pick(['red_terracotta']*6+['bricks','orange_terracotta'])
                p(x,h,z,bronze if z in (-11,10) else k)
                if u>0:
                    p(x,h+1,z,stair('cut_copper' if z in (-11,10) else 'brick',1 if s>0 else 3))
                    if 2<=u<=5:p(x,h+2,z,slab('brick'))
                else:p(x,h+1,z,'cut_copper')
                if z in (-11,10):p(x,h-2,z,stair('spruce',1 if s>0 else 3,True))
    for z in (-9,8):
        for s in [-1,1]:
            line((c,13,z),(c+5*s,16,z),oak)
        for u in R(3):
            for t in R(3):
                if hypot(u,t)<3.5:p(c+u,17+t,z,wood if hypot(u,t)>2.45 else lamp if u*t else 'stripped_mangrove_wood')
        post(c,21,z,23,oak)
        for x in [c-4,c+4]:post(x,12,z,16,wood)
    box(c-1,1,7,c+1,4,8,None)
    for x in (c-1,c+1):post(x,1,7,4,oak)
    door(c,1,7)
    p(c,3,7,lamp)
    box(-1,6,8,12,6,11,'spruce_planks')
    for x in I(-1,12):
        p(x,7,11,'spruce_fence[east=true,west=true]')
        if x in (-1,2,8,12):
            post(x,1,11,6,oak)
            p(x,1,11,stone)
            p(x,8,11,'lantern')
        for z in I(10,12):p(x,6-(z==12),z,'red_wool' if x%4<2 else 'white_wool')
    box(c,7,7,c,9,8,None);door(c,7,7)
    road(c,8,17)
    for z in I(-5,3):
        p(11,1,z,'barrel');p(11,2,z,'barrel' if z%2 else 'lantern')
    box(2,1,1,7,1,1,'spruce_planks')
    p(5,2,1,'lantern');p(3,2,1,'cartography_table')
    ladder(1,-4,1,7)
    for x in I(3,8):p(x,7,-6,'bookshelf' if x%3 else 'barrel')
    for x in (1,8):hang(x,11,-1,2)
    # Mooring jetty reaches the basket at floor 2.
    box(13,6,-5,24,6,2,'spruce_planks')
    for z in [-5,2]:
        for x in I(14,24):
            p(x,7,z,'dark_oak_fence[east=true,west=true]')
            p(x,6,z,wood)
            if x in (15,19,24):
                post(x,-2,z,7,oak)
                p(x,8,z,'lantern')
        line((18,0,z),(23,5,z),wood)
    box(13,7,-2,14,9,-1,None)
    door(13,7,-2,3)
    for x,z in [(16,0),(17,0),(18,-4),(17,-4),(18,-3),(16,-1)]:
        p(x,7,z,'barrel')
    box(20,7,-4,24,7,0,'spruce_planks')
    for z in (-5,2):
        line((16,-1,z),(24,5,z),oak)
        box(23,-2,z,24,2,z,None)
        p(24,2,z,'dark_oak_fence')
        hang(24,1,z,2)
        for x in I(15,24):
            p(x,5,z,stair('dark_oak',1,True))
    for z in [-5,2]:p(24,8,z,'lantern')
    box(21,7,-3,23,7,-1,None)
    p(20,7,-2,None)
    # Cream and turquoise air envelope, gold equator and four rigging lines.
    X,Z=22,-2
    for dx in [-2,2]:
        for dz in [-2,2]:
            post(X+dx,8,Z+dz,15,'dark_oak_fence')
            line((X+dx,15,Z+dz),(X+dx*3,23,Z+dz*3),oak)
            p(X+dx,8,Z+dz,'dark_oak_wood')
    disc(X,15,Z,3,3,wood);p(X,14,Z,'shroomlight')
    for j,r in enumerate([3,3,4,4,5,6,7,8,8,9,9,9,9,9,9,8,8,7,6,5,3]):
        for u in R(r):
            for v in R(r):
                d=hypot(u,v)
                if d>=r+.45 or (d<r-(2.3 if j>=17 else 1.34) and j<20):continue
                k='white_wool' if cos(6*atan2(v,u))>0 else 'cyan_wool'
                if j in [0,5,15,19]:k='yellow_wool'
                if j in [1,20]:k=bronze
                if j in [4,6,14,16] and k=='cyan_wool':k='light_blue_wool'
                p(X+u,j+16,Z+v,k)
    post(X,37,Z,38,'dark_oak_fence')
    p(X,39,Z,gold)
    # A gilt compass marks the arrival side of the balloon.
    signstar(X,28,Z+10,3)
    signstar(X,28,Z-10,3)
    p(X,28,Z+11,'diamond_block')
    # Four arms at a 31-degree cant. Each sail has two spars and a red tip.
    for r in range(4):
        for x in R(16):
            for y in R(16):
                i=.857*x+.515*y;t=-.515*x+.857*y
                if 3.6<i<15.7 and -.5<t<3.9:
                    u,v=rot(x,y,r)
                    k='red_wool' if i>13.9 or 6.5<i<7.6 else 'white_wool'
                    p(a+u,21+v,13,k)
                    if any(abs(i-tie)<.55 for tie in [5,10,15]) and t>1:p(a+u,21+v,14,'spruce_trapdoor[open=true,facing=south]')
        u,v=rot(14,8,r)
        line((a,21,14),(a+u,21+v,14),wood)
    box(a-1,20,2,a+1,22,15,oak)
    for j in R(2):
        for i in R(2):
            if hypot(i,j)<2.4:p(a+i,21+j,16,bronze if hypot(i,j)>1.45 else gold)
    p(a,21,17,lamp)
    tree(-18,-5,9,'azalea')
    for x,z in [(-14,6),(-18,0),(-3,12),(11,12),(15,6),(0,-11)]:
        clump(x,2,z,2,1,2,leaves('azalea'))
    for x,z in [(-13,9),(-7,9),(2,13),(8,13)]:lampstand(x,1,z)
    garden(['poppy','oxeye_daisy','dandelion','azure_bluet'])
    finish('04 风见云驿')
def chochin(x,y,z):
    p(x,y,z,chain)
    p(x,y-1,z,'red_stained_glass')
    p(x,y-2,z,'shroomlight')
    p(x,y-3,z,'red_wool')
    p(x,y-4,z,slab('dark_oak',True))

def irimoya(cx,cz,e,w,d,cap=False,blue=False):
    # Lower hip turns up in two half-block steps. Upper gable stops at the short ridge.
    def height(i,j):
        u=w-abs(i);v=d-abs(j)
        corner=max(0,4-u-v)
        depth=min(u,v) if u<4 else v
        return 2*e+max(0,corner-1)+depth+max(0,depth-3) if cap else 2*e+corner+min(u,v)
    for x in R(w):
        for z in R(d):
            u=w-abs(x);v=d-abs(z)
            if (not cap and min(u,v)>3) or (cap and u<4 and min(u,v)>3):continue
            X=cx+x;Z=cz+z
            h=height(x,z)
            if cap and u==4 and v>=4:
                post(X,e,Z,h//2,white if z%3 else red)
                if v>=5:p(X,e+2,Z,red)
            # Hip flashing, tile courses and a line of gilded rafter tips.
            ridge=u==v and u<4
            y=h//2
            k='dark_prismarine' if blue else tile
            sl='dark_prismarine' if blue else 'deepslate_tile'
            if min(u,v)<=1:
                p(X,y-2,Z,slab('dark_oak',True) if (x+z)%2 else slab('mangrove',True))
                p(X,y-1,Z,wood if min(u,v)==0 else red)
            else:
                p(X,y-1,Z,red if u==4 or v==2 or x%4==0 or z%4==0 else oak)
            if cap and min(u,v)>3:
                p(X,y-1,Z,k)
                p(X,y,Z,k if h%2==0 else stair(sl,2 if z>0 else 0))
            else:p(X,y,Z,k if h%2==0 else slab(sl))
            if ridge:
                p(X,y,Z,'polished_blackstone_bricks')
                p(X,y+1,Z,slab('polished_blackstone_brick') if u else gold)
            elif min(u,v)==0 and (x+z)%3==0:
                p(X,y-1,Z,oak)
    if cap:
        h=height(0,0)//2
        for z in R(d-4):
            for s in (-1,1):
                for dx in [3,4]:
                    x=cx+s*(w-dx)
                    y=height(0,z)//2
                    p(x,y-1,cz+z,red)
                    p(x,y,cz+z,wood)
                    p(x,y+1,cz+z,slab('deepslate_tile'))
        box(cx-w+3,h,cz,cx+w-3,h,cz,'polished_blackstone_bricks')
        box(cx-w+3,h+1,cz,cx+w-3,h+1,cz,'polished_blackstone_bricks')
        box(cx-w+3,h+2,cz,cx+w-3,h+2,cz,slab('deepslate_tile'))
        for s in (-1,1):
            X=cx+s*(w-3)
            p(X,h+2,cz,gold)
            p(X+s,h+2,cz,stair('cut_copper',1 if s<0 else 3))
            p(X+s,h+3,cz,'lightning_rod')
def ryokan_floor(cx,cz,y,w,d,h,rail=False):
    box(cx-w-1,y,cz-d-1,cx+w+1,y,cz+d+1,'spruce_planks')
    box(cx-w+1,y,cz-d+1,cx+w-1,y,cz+d-1,'stripped_birch_wood')
    for r in range(4):
        span,off=(w,d) if r%2==0 else (d,w)
        for u in R(span):
            def pos(v):
                a,b=rot(u,off+v,r)
                return cx+a,cz+b
            x,z=pos(0)
            X,Z=pos(1)
            xx,zz=pos(2)
            beam=(span-u)%4==0 or abs(u)==span
            post(x,y+1,z,y+h-1,cream)
            if beam:
                post(x,y+1,z,y+h-1,wood)
                post(X,y+1,Z,y+h-1,red)
                p(X,y+1,Z,stone if y==0 else oak)
                for dx in [-1,0,1]:
                    a,b=rot(u+dx,off+2,r)
                    p(cx+a,y+h-2,cz+b,stair('mangrove',r+2,True))
                p(xx,y+h-3,zz,wood)
            else:
                for t in range(2,h-2):
                    p(x,y+t,z,lamp if (u-span)%4!=2 else 'shroomlight')
                    if t==3 or (u-span)%4==2:
                        p(X,y+t,Z,'birch_trapdoor[open=true,facing='+az[r]+']')
                p(x,y+1,z,red)
            p(x,y+h-1,z,wood)
            p(X,y+h-1,Z,red)
            if rail:
                p(xx,y,zz,wood)
                p(xx,y+1,zz,'mangrove_fence['+('east=true,west=true' if r%2==0 else 'south=true,north=true')+']')
                if beam:
                    p(xx,y+1,zz,red)
                    p(xx,y+2,zz,slab('polished_blackstone'))
            if u%8==2 and y>0:
                p(xx,y+h-2,zz,oak)
                hang(xx,y+h-3,zz,1)
    for dx in [-1,1]:
        for dz in [-1,1]:
            x,z=cx+dx*w,cz+dz*d
            if rail:
                box(x,y,z,x+2*dx,y,z+2*dz,wood)
                p(x+2*dx,y+1,z+2*dz,red)
                p(x+2*dx,y+2,z+2*dz,'lantern')
    for z in [cz-2,cz+2]:
        box(cx-w,y+h-1,z,cx+w,y+h-1,z,wood)
        for x in range(cx-w+2,cx+w,4):
            p(x,y+h-1,z,'dark_oak_planks')
            hang(x,y+h-2,z,1)
def inn():
    island(0,0,30,24,4)
    # Round off isolated stones on the irregular shoreline.
    for x,y,z in list(B):
        if y==0 and not any((x+i,0,z+j) in B for i,j in ((0,1),(1,0),(-1,0),(0,-1))):
            for h in I(-5,0):p(x,h,z,None)
    # Sunken stream and stone-lined outdoor baths.
    for x in I(-24,24):
        for z in I(7,21):
            q=hypot(x/23,(z-15+1.4*sin(x*.28))/5)
            if q<1.03 and (x,0,z) in B:
                p(x,-1,z,pick(['prismarine','clay','gravel','sand']))
                p(x,0,z,'water' if q<.9 and z>10 else pick(['andesite','stone','mossy_cobblestone']))
    # Contain every source at the cut edge and cover exposed bed stones with a bank.
    for (x,y,z),k in list(B.items()):
        if k=='water':
            for dx,dz in [(0,1),(1,0),(-1,0),(0,-1)]:
                X,Z=x+dx,z+dz
                if (X,0,Z) not in B:
                    post(X,-2,Z,0,'andesite')
                    if (X+Z)%2:p(X,1,Z,leaves('azalea'))
    for x in I(-25,-15):
        for z in I(-10,6):
            q=hypot((x+20)/5.5,(z+2)/8)
            if q<1.05:
                p(x,-1,z,'prismarine_bricks')
                p(x,0,z,'water' if q<.78 else 'smooth_stone')
                if q>.8 and x<-17:p(x,1,z,pick(['andesite','stone','mossy_cobblestone','stone_slab']))
    for x in [-23,-21,-19]:
        post(x,1,-9,2,'andesite')
        p(x,3,-9,'bamboo_planks')
        p(x,3,-8,stair('bamboo',2,True))
    # Long two-story wing beside a four-level lookout.
    for y in [0,8]:
        ryokan_floor(-4,-3,y,12,8,8,y!=0)
        irimoya(-4,-3,y+8,16,12,y==8)
    for i in range(4):
        y=8*i
        w=6 if i<=1 else 5 if i==2 else 4
        if i<3:
            box(11-w,y+1,-6-w,11+w,y+7,-6+w,None)
        ryokan_floor(11,-6,y,w,w,8,i>0)
        irimoya(11,-6,y+8,w+4,w+4,i==3,i==3)
    # Passage through the overlapping wings. Guest floors have their own ladders.
    for y in [0,8]:
        box(3,y+1,-7,11,y+5,-5,None)
        box(3,y,-7,11,y,-5,'stripped_birch_wood')
        for x in [-14,0]:
            box(x,y+1,-9,x+1,y+1,-7,'white_wool')
            box(x,y+1,-9,x+1,y+1,-9,'red_wool')
        for x in (-11,1):
            box(x,y+1,0,x+1,y+1,1,slab('dark_oak'))
            for j in [x,x+1]:
                for z in [-1,2]:p(j,y+1,z,'red_carpet')
        p(-11,y+2,0,'potted_azalea_bush')
        p(1,y+2,0,'lantern')
    ladder(-13,-5,1,9)
    ladder(12,-7,1,25)
    for y in [1,9,17,25]:
        box(9,y,-5,10,y,-5,'barrel')
        p(10,y+1,-5,'lantern')
    box(-17,1,-2,-15,4,0,None)
    box(-17,0,-2,-15,0,0,'spruce_planks')
    # Upper street gable, framed in dark tile with a fan of lit lattice panels.
    for i,h in enumerate([25,24,23,22,21,20,19,19]):
        for s in [-1,1]:
            x=-5+i*s
            for z in I(-1,6):
                if z<0 or B.get((x,h,z))=='polished_blackstone_bricks':continue
                if i<7 and h>=19:
                    post(x,18,z,h-1,white if i%3 else red)
                p(x,h,z,tile)
                p(x,h+1,z,stair('deepslate_tile',1 if s>0 else 3))
            if i<5:
                for y in range(19,h-1):
                    p(x,y,6,red if i%2==0 else lamp)
                p(x,18,6,wood)
            p(x,h-1,7,oak)
            p(x,h,7,'polished_blackstone_bricks')
            p(x,h+1,7,slab('deepslate_tile'))
            if i==7:p(x,h+1,7,gold)
    post(-5,24,7,26,'polished_blackstone_bricks')
    p(-5,26,7,gold)
    # A small crest under the roof and a curved bargeboard above the entrance.
    for s in [-1,1]:
        for i,up in enumerate([5,5,4,3,2,1,1,2]):
            x=-4+s*i
            h=7+up
            for z in I(4,10):
                p(x,h,z,'dark_prismarine')
                p(x,h-1,z,red)
                if i<6:p(x,h-2,z,wood)
                if z==10:
                    p(x,h,z,'polished_blackstone_bricks')
                    p(x,h-1,z,'stripped_birch_wood')
                    p(x,h+1,z,slab('deepslate_tile'))
            if i<5:
                post(x,7,9,h-2,white if i%3 else red)
            if i==7:p(x,h+1,10,gold)
    signstar(-4,10,10,1)
    box(-10,0,5,2,0,10,'spruce_planks')
    box(-6,1,5,-2,6,9,None)
    for s in [-1,1]:
        x=-4+s*4
        for z in [7,10]:
            post(x,1,z,7,red);p(x,1,z,stone)
            p(x,7,z,wood)
            p(x,6,z,oak)
        p(x+s,7,10,red)
        chochin(x+s,6,10)
    box(-8,7,10,0,7,10,red)
    for u in R(3):
        p(-4+u,6,9,wood)
        p(-4+u,5,9,'blue_wool')
        p(-4+u,4,9,'blue_wool' if u%2 else 'light_blue_wool')
    box(-7,1,0,-2,1,0,'spruce_planks')
    p(-7,2,0,'lantern');p(-3,2,0,'potted_cherry_sapling')
    for x in [-14,5]:
        p(x,6,7,wood)
        chochin(x,5,7)
    # Arched bridge deck rises in half-block increments. Red railings face the stream.
    for z in I(10,22):
        h=min(z-10,22-z,4)
        y=h//2
        for u in R(3):
            x=-4+u
            p(x,y,z,slab('mangrove') if h%2 else 'mangrove_planks')
            p(x,y-1,z,wood)
            if abs(u)==3:
                if z%3==1:
                    post(x,-1,z,y+1,red)
                    p(x,y+2,z,'lantern' if z!=16 else slab('polished_blackstone'))
                else:
                    p(x,y+1,z,'mangrove_fence[north=true,south=true]')
                    p(x,y,z,red)
    for z in (22,23,24,25):
        box(-8,-2,z,0,-1,z,'stone')
        for x in I(-8,0):
            if z>22:p(x,0,z,'andesite' if abs(x+4)>2 else 'stone_bricks')
        if z==24:
            for x in (-7,-1):lampstand(x,1,z,1)
    for x,z,h,s in [(-22,7,14,-1),(21,3,12,1),(13,15,9,1),(-15,-15,12,1),(0,-17,10,-1)]:
        tree(x,z,h,'cherry',s)
    for x,z in [(-23,3),(-20,11),(18,8),(13,13),(7,17),(-15,11),(21,-9),(-17,-13),(9,-17)]:
        clump(x,2,z,2,1,2,leaves('azalea'))
    for x,z in [(-11,9), (3,9),(-11,20),(3,20),(-23,-4),(-23,1),(16,6)]:
        if (x,0,z) not in B:continue
        p(x,1,z,'andesite_wall')
        p(x,2,z,lamp)
        p(x,3,z,slab('deepslate_tile'))
    garden(['pink_tulip','azure_bluet','pink_petals','lily_of_the_valley'])
    finish('05 宵樱汤宿')

if __name__=='__main__':
    for n,generate in enumerate([atelier,port,inn],3):
        if len(sys.argv)>1 and str(n) not in sys.argv[1:]:continue
        B.clear();rng.seed(n);generate()
