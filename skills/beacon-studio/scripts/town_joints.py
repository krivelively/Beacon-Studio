"""Resolve missing 1.21.1 connections in the three town plans before export.

The preview has no neighbour tick. Explicit state choices win over inferred ones.
"""
from functools import lru_cache
from collections import Counter

DIR=('north','east','south','west')
STEP=((0,-1),(1,0),(0,1),(-1,0))

@lru_cache(None)
def parse(state):
    name,_,args=state.partition('[')
    return name,dict(v.split('=') for v in args.rstrip(']').split(',') if v)

def cell(p,d):
    x,y,z=p
    a,b=STEP[d%4]
    return x+a,y,z+b

def pane(k):
    return k.endswith('glass_pane') or k=='iron_bars'

def face(k,s,d):
    # Only solid faces on the materials in these plans can accept a rail.
    if k.endswith('_stairs'):return s.get('facing','north')==DIR[(d+2)%4]
    if k.endswith('_slab'):return s.get('type')=='double'
    if k.endswith(('_fence','_wall','_fence_gate','_trapdoor','_door','_leaves','_carpet','_pane','_button','_pressure_plate','_candle','_sapling','_sign','_tulip','_rail')):return False
    if k.startswith('potted_') or k in ('','iron_bars','candle','torch','soul_torch','chain','ladder','water','flower_pot','decorated_pot','campfire','lantern','soul_lantern','fern','poppy','short_grass','tall_grass','bamboo','rail','end_rod','lightning_rod','vine','sugar_cane','cake','bell','cobweb','grindstone','brewing_stand','scaffolding','lectern','lily_pad','lever','sea_pickle','composter','cauldron','water_cauldron','snow'):return False
    return True

def stair(B,p,s):
    f=DIR.index(s.get('facing','north'));h=s.get('half','bottom')
    def direction(at):
        k,a=parse(B.get(at,''))
        return DIR.index(a.get('facing','north')) if k.endswith('_stairs') and a.get('half','bottom')==h else None
    for step,kind in ((0,'outer_'),(2,'inner_')):
        other=direction(cell(p,f+step))
        if other is None or (f-other)%2==0:continue
        if direction(cell(p,other+2-step))==f:continue
        return kind+('left' if (other-f)%4==3 else 'right')
    return 'straight'

def connect(B,verbose=True):
    changes=Counter()
    # In the open model, facing=north puts the leaf at the SOUTH edge of its voxel.
    # With a solid backing and air on the other side, keep the shutter flush.
    for p,v in B.items():
        k,s=parse(v)
        if not k.endswith('_trapdoor') or s.get('open')!='true':continue
        d=DIR.index(s.get('facing','north'))
        if cell(p,d+2) in B:continue
        backing,backstate=parse(B.get(cell(p,d),''))
        if face(backing,backstate,d) or backing in ('composter','barrel'):
            B[p]=k+'['+','.join(a+'='+b for a,b in {**s,'facing':DIR[(d+2)%4]}.items())+']'
            changes['shutters']+=1
    parts=[p for p,v in B.items() if parse(v)[0].endswith(('_stairs','_wall','_fence','glass_pane','iron_bars'))]
    for p in sorted(parts,key=lambda pos:-pos[1]):
        v=B[p];k,s=parse(v)
        if k.endswith('_stairs'):
            if 'shape' in s:continue
            shape=stair(B,p,s)
            if shape=='straight':continue
            extra={'shape':shape};kind='stairs'
        else:
            x,y,z=p
            top,t=parse(B.get((x,y+1,z),''))
            lid=(top.endswith('_slab') and t.get('type','bottom')!='top' or
                 top.endswith('_stairs') and t.get('half','bottom')=='bottom' or
                 not top.endswith(('_slab','_stairs')) and face(top,t,0))
            wall=k.endswith('_wall')
            kind='wall' if wall else 'pane' if pane(k) else 'fence'
            extra={};links=[]
            for d,name in enumerate(DIR):
                adj,a=parse(B.get(cell(p,d),''))
                joins=face(adj,a,d)
                if adj.endswith('_fence_gate'):
                    joins=not pane(k) and (DIR.index(a.get('facing','north'))-d)%2==1
                if wall:joins|=adj.endswith('_wall') or pane(adj)
                if pane(k):joins|=pane(adj) or adj.endswith('_wall')
                if k.endswith('_fence') and adj.endswith('_fence'):joins=(k=='nether_brick_fence')==(adj=='nether_brick_fence')
                if name in s:joins=s[name] not in ('false','none')
                if joins:
                    links.append(d)
                    if name not in s:extra[name]=('tall' if lid else 'low') if wall else 'true'
            if wall and len(links)==2 and links[1]-links[0]==2 and 'up' not in s:
                if not lid and not (top.endswith('_wall') and t.get('up','true')=='true') and top not in ('lantern','soul_lantern','torch','chain','bell','flower_pot','lightning_rod','end_rod') and not top.endswith(('_fence','_carpet')):
                    extra['up']='false'
            if not extra:continue
        B[p]=k+'['+','.join(a+'='+b for a,b in {**s,**extra}.items())+']'
        changes[kind]+=1
    if verbose:print('connections',dict(changes))
    return changes
