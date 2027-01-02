"""Manor Lords–inspired 1–5 tier taverns and inns for Beacon Studio.

South (+Z) faces the street. Door-front pavement is the plot anchor.
Python 3.10+ standard library only. Deterministic seeds. Do not run with -O.
"""
from pathlib import Path
from random import Random
import json
import os
import sys

from fantasy import B, I, R, az, box, door, hang, leaves, p, post, slab, stair
from town_joints import connect

SKILL = Path(__file__).resolve().parent.parent
REG = json.loads((SKILL / "assets/states.json").read_text("utf8"))
S = (-1, 1)
STOREY = 6
DOOR_Z = 0
STREET_Z = 1

# Shared Franconian palette, then regional overrides.
FRANK = dict(
    beam="stripped_dark_oak_wood",
    post="dark_oak_log",
    fill="mushroom_stem",
    plaster="white_terracotta",
    plinth="cobblestone",
    plinth2="tuff",
    floor="spruce_planks",
    floor2="dark_oak_planks",
    roof="brick",
    roof_stair="brick",
    ridge="polished_granite",
    trim="dark_oak",
    door="spruce",
    glass="brown_stained_glass",
    shutter="spruce_trapdoor",
    fence="spruce_fence",
    stair="spruce",
    chimney="bricks",
    path="cobblestone",
    yard="grass_block",
    dirt="coarse_dirt",
    clay="mud_bricks",
    thatch="hay_block",
    accent="orange_terracotta",
)
SILVER = dict(
    FRANK,
    beam="stripped_spruce_wood",
    post="spruce_log",
    fill="mushroom_stem",
    plaster="calcite",
    plinth="tuff_bricks",
    plinth2="tuff",
    floor="spruce_planks",
    roof="deepslate_tile",
    roof_stair="deepslate_tile",
    ridge="polished_deepslate",
    trim="spruce",
    door="spruce",
    glass="light_gray_stained_glass",
    shutter="spruce_trapdoor",
    fence="spruce_fence",
    stair="spruce",
    chimney="tuff_bricks",
    path="andesite",
    accent="cyan_terracotta",
)
JIANGNAN = dict(
    FRANK,
    beam="stripped_dark_oak_wood",
    post="dark_oak_log",
    fill="mushroom_stem",
    plaster="calcite",
    plinth="stone_bricks",
    plinth2="andesite",
    floor="spruce_planks",
    roof="deepslate_tile",
    roof_stair="deepslate_tile",
    ridge="polished_deepslate",
    trim="dark_oak",
    door="dark_oak",
    glass="brown_stained_glass",
    shutter="dark_oak_trapdoor",
    fence="dark_oak_fence",
    stair="dark_oak",
    chimney="bricks",
    path="stone_bricks",
    yard="moss_block",
    accent="cyan_terracotta",
)
PORT = dict(
    FRANK,
    beam="stripped_oak_wood",
    post="dark_oak_log",
    fill="bricks",
    plaster="smooth_sandstone",
    plinth="tuff_bricks",
    plinth2="andesite",
    floor="spruce_planks",
    roof="deepslate_tile",
    roof_stair="deepslate_tile",
    ridge="waxed_oxidized_cut_copper",
    trim="dark_oak",
    door="dark_oak",
    glass="cyan_stained_glass",
    shutter="dark_oak_trapdoor",
    fence="dark_oak_fence",
    stair="spruce",
    chimney="bricks",
    path="stone_bricks",
    accent="waxed_weathered_cut_copper",
)
AMBER = dict(
    FRANK,
    beam="stripped_dark_oak_wood",
    post="dark_oak_log",
    fill="smooth_sandstone",
    plaster="sandstone",
    plinth="cut_sandstone",
    plinth2="sandstone",
    floor="smooth_sandstone",
    floor2="sandstone",
    roof="smooth_sandstone",
    roof_stair="smooth_sandstone",
    ridge="cut_sandstone",
    trim="dark_oak",
    door="dark_oak",
    glass="yellow_stained_glass",
    shutter="dark_oak_trapdoor",
    fence="dark_oak_fence",
    stair="smooth_sandstone",
    chimney="terracotta",
    path="smooth_sandstone",
    yard="sand",
    dirt="coarse_dirt",
    clay="mud_bricks",
    accent="orange_glazed_terracotta",
)
SAKURA = dict(
    FRANK,
    beam="stripped_dark_oak_wood",
    post="dark_oak_log",
    fill="mushroom_stem",
    plaster="calcite",
    plinth="stone_bricks",
    plinth2="andesite",
    floor="spruce_planks",
    floor2="cherry_planks",
    roof="deepslate_tile",
    roof_stair="deepslate_tile",
    ridge="polished_blackstone_bricks",
    trim="dark_oak",
    door="cherry",
    glass="brown_stained_glass",
    shutter="cherry_trapdoor",
    fence="dark_oak_fence",
    stair="spruce",
    chimney="bricks",
    path="stone_bricks",
    yard="moss_block",
    accent="red_terracotta",
)

STYLES = {
    "franconian": FRANK,
    "silver": SILVER,
    "jiangnan": JIANGNAN,
    "port": PORT,
    "amber": AMBER,
    "sakura": SAKURA,
}

CATALOG = [
    dict(id=60, file="60 酒馆弗兰肯 Lv1 路边酒棚", line="tavern", level=1, style="franconian",
         name="路边酒棚", note="茅顶木棚 · 长桌酒桶与柴堆"),
    dict(id=61, file="61 酒馆弗兰肯 Lv2 村口酒馆", line="tavern", level=2, style="franconian",
         name="村口酒馆", note="石脚抹灰 · 木桶招牌与酒桶棚"),
    dict(id=62, file="62 酒馆弗兰肯 Lv3 城镇酒馆", line="tavern", level=3, style="franconian",
         name="城镇酒馆", note="出挑半木构 · 吧台客房与酿酒棚"),
    dict(id=63, file="63 酒馆弗兰肯 Lv4 行会酒馆", line="tavern", level=4, style="franconian",
         name="行会酒馆", note="石砌底层 · 门廊雅间与围合酒座"),
    dict(id=64, file="64 酒馆弗兰肯 Lv5 城中大酒馆", line="tavern", level=5, style="franconian",
         name="城中大酒馆", note="院落主楼 · 钟塔酒座与后门通巷"),
    dict(id=65, file="65 驿站弗兰肯 Lv1 路边拴马点", line="inn", level=1, style="franconian",
         name="路边拴马点", note="拴马桩 · 水槽草料与草顶小棚"),
    dict(id=66, file="66 驿站弗兰肯 Lv2 驿亭", line="inn", level=2, style="franconian",
         name="驿亭", note="石脚木构 · 驿卒小屋与两间马棚"),
    dict(id=67, file="67 驿站弗兰肯 Lv3 两层驿站", line="inn", level=3, style="franconian",
         name="两层驿站", note="下厩上客 · 柜台草料架与车棚水井"),
    dict(id=68, file="68 驿站弗兰肯 Lv4 商驿", line="inn", level=4, style="franconian",
         name="商驿", note="通车拱道 · 账房货栈与六间马厩"),
    dict(id=69, file="69 驿站弗兰肯 Lv5 驿站大院", line="inn", level=5, style="franconian",
         name="驿站大院", note="门楼望楼 · 前后两进院与临街拱廊"),
    dict(id=70, file="70 酒馆银桥 Lv3 北境石木", line="tavern", level=3, style="silver",
         name="北境石木酒馆", note="凝灰岩墙脚 · 板岩瓦与侧向货门"),
    dict(id=71, file="71 酒馆江南 Lv3 粉墙黛瓦", line="tavern", level=3, style="jiangnan",
         name="粉墙黛瓦酒馆", note="马头墙天井 · 水缸晾架与深瓦檐"),
    dict(id=72, file="72 酒馆赤帆 Lv3 汉萨砖木", line="tavern", level=3, style="port",
         name="汉萨砖木酒馆", note="阶梯山墙 · 铜饰老虎窗与窄深地块"),
    dict(id=73, file="73 酒馆琥珀 Lv3 砂岩拱券", line="tavern", level=3, style="amber",
         name="砂岩拱券酒馆", note="拱券门楣 · 平顶晒台与内院引光"),
    dict(id=74, file="74 酒馆和风 Lv3 入母屋", line="tavern", level=3, style="sakura",
         name="入母屋酒馆", note="折坡厚脊 · 缘侧格子窗与石灯笼"),
]

rng = Random()
meta = {}


def seed_for(item):
    rng.seed(item["id"] * 1009 + 17)


def pal_of(style, level):
    pal = dict(STYLES[style])
    if style == "franconian":
        if level <= 1:
            pal.update(fill="packed_mud", plaster="mud_bricks", plinth="oak_log",
                       roof="hay_block", roof_stair="oak", ridge="oak_planks",
                       floor="oak_planks", path="dirt_path", chimney="cobblestone")
        elif level == 2:
            pal.update(fill="mushroom_stem", plaster="white_terracotta",
                       plinth="cobblestone", roof="spruce", roof_stair="spruce",
                       ridge="spruce_planks", chimney="bricks")
        elif level == 3:
            pal.update(roof="brick", roof_stair="brick", ridge="polished_granite")
        elif level == 4:
            pal.update(plinth="stone_bricks", roof="deepslate_tile",
                       roof_stair="deepslate_tile", ridge="polished_deepslate")
        else:
            pal.update(plinth="stone_bricks", fill="mushroom_stem",
                       roof="deepslate_tile", roof_stair="deepslate_tile",
                       ridge="waxed_oxidized_cut_copper",
                       accent="waxed_weathered_cut_copper")
    return pal


def full(name):
    return {
        "brick": "bricks",
        "deepslate_tile": "deepslate_tiles",
        "deepslate_brick": "deepslate_bricks",
        "spruce": "spruce_planks",
        "oak": "oak_planks",
        "dark_oak": "dark_oak_planks",
        "stone_brick": "stone_bricks",
        "tuff_brick": "tuff_bricks",
        "mud_brick": "mud_bricks",
        "smooth_sandstone": "smooth_sandstone",
        "sandstone": "sandstone",
        "cut_copper": "cut_copper",
        "oxidized_cut_copper": "oxidized_cut_copper",
        "waxed_oxidized_cut_copper": "waxed_oxidized_cut_copper",
        "cherry": "cherry_planks",
        "mangrove": "mangrove_planks",
    }.get(name, name)


def stair_ok(name):
    return name + "_stairs" in REG


def slab_ok(name):
    return name + "_slab" in REG


def put_stair(x, y, z, name, facing, up=False):
    if stair_ok(name):
        p(x, y, z, stair(name, facing, up))
    else:
        p(x, y, z, full(name))


def put_slab(x, y, z, name, up=False):
    if slab_ok(name):
        p(x, y, z, slab(name, up))
    else:
        p(x, y, z, full(name))


def pane(k="glass_pane"):
    return k


def fence_state(kind, east=False, west=False, north=False, south=False):
    bits = []
    if east:
        bits.append("east=true")
    if west:
        bits.append("west=true")
    if north:
        bits.append("north=true")
    if south:
        bits.append("south=true")
    return kind + ("[" + ",".join(bits) + "]" if bits else "")


def occupy(x, y, z):
    return (x, y, z) in B


def solid_floor(k):
    if not k:
        return False
    base = k.split("[")[0]
    if base in ("water", "lava", "air"):
        return False
    if any(base.endswith(s) for s in ("_door", "_fence", "_fence_gate", "_wall",
                                      "_pane", "_bars", "_carpet", "_sign",
                                      "_banner", "_torch", "_button", "_sapling")):
        return False
    if base in ("lantern", "soul_lantern", "torch", "chain", "ladder", "flower_pot",
                "short_grass", "fern", "dead_bush", "azure_bluet", "poppy"):
        return False
    return True


def clear_box(x0, y0, z0, x1, y1, z1):
    for x in I(x0, x1):
        for y in I(y0, y1):
            for z in I(z0, z1):
                p(x, y, z, None)


def fill_ground(x0, x1, z0, z1, pal, street=True):
    for x in I(x0, x1):
        for z in I(z0, z1):
            p(x, -1, z, pal["plinth2"] if pal["plinth2"] in REG else "dirt")
            if street and z >= STREET_Z:
                k = pal["path"] if abs(x) <= 2 or z <= STREET_Z + 2 else pal["yard"]
                if pal["path"] == "dirt_path" and abs(x) > 2:
                    k = pal["dirt"]
                p(x, 0, z, k)
            elif z <= -1:
                edge = x in (x0, x1) or z == z0
                p(x, 0, z, pal["path"] if abs(x) <= 1 else (pal["dirt"] if edge else pal["yard"]))
            else:
                p(x, 0, z, pal["floor"])


def lantern_post(x, z, pal, h=3):
    p(x, 1, z, pal["plinth"] if pal["plinth"] in REG else "cobblestone")
    post(x, 2, z, h, pal["fence"])
    p(x, h + 1, z, "lantern")


def hitch(x, z, pal):
    p(x, 1, z, pal["fence"])
    p(x, 2, z, pal["fence"])


def barrel(x, y, z, facing="up"):
    p(x, y, z, f"barrel[facing={facing}]")


def keg_rack(x, y, z, n=3, pal=None):
    pal = pal or FRANK
    for i in range(n):
        barrel(x, y, z - i, "north")
        if i % 2 == 0:
            barrel(x, y + 1, z - i, "north")
    p(x, y, z + 1, pal["fence"])


def table_set(x, y, z, pal, chairs=True):
    p(x, y, z, pal["fence"])
    p(x, y + 1, z, "spruce_pressure_plate")
    if chairs:
        p(x, y, z + 1, stair(pal["stair"] if stair_ok(pal["stair"]) else "spruce", 0))
        p(x, y, z - 1, stair(pal["stair"] if stair_ok(pal["stair"]) else "spruce", 2))


def bench(x, y, z, pal, facing=0):
    p(x, y, z, stair(pal["stair"] if stair_ok(pal["stair"]) else "spruce", facing))


def flower_box(x, y, z, pal):
    put_slab(x, y, z, pal["trim"] if slab_ok(pal["trim"]) else "spruce", True)
    p(x, y + 1, z, "potted_poppy" if (x + z) % 2 else "potted_azure_bluet")


def hanging_sign(x, y, z, pal, barrel_sign=True):
    p(x, y, z, pal["beam"])
    p(x, y, z + 1, pal["beam"])
    p(x, y - 1, z + 1, "chain")
    if barrel_sign:
        barrel(x, y - 2, z + 1, "south")
    else:
        p(x, y - 2, z + 1, "lantern[hanging=true]")


def chimney(x, z, y0, y1, pal):
    for y in I(y0, y1):
        box(x, y, z, x + 1, y, z + 1, pal["chimney"] if y < y1 - 1 else "polished_tuff")
    for a in (x, x + 1):
        for b in (z, z + 1):
            put_slab(a, y1 + 1, b, "brick" if pal["chimney"] == "bricks" else pal["roof_stair"])
    p(x, y1 + 2, z, "campfire[lit=true,signal_fire=false,facing=south]")


def well(x, z, pal):
    for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
        p(x + dx, 0, z + dz, pal["plinth"])
        p(x + dx, 1, z + dz, pal["plinth"])
    p(x, 0, z, "water")
    p(x, -1, z, "water")
    for s in S:
        post(x + s, 2, z, 3, pal["post"])
    box(x - 1, 4, z, x + 1, 4, z, pal["beam"])
    p(x, 3, z, "chain")
    p(x, 2, z, "lantern[hanging=true]")


def woodpile(x, z, pal):
    for i in range(3):
        p(x + i, 1, z, pal["post"] + "[axis=x]" if pal["post"].endswith("log") else pal["post"])
        if i != 1:
            p(x + i, 2, z, pal["post"] + "[axis=x]" if pal["post"].endswith("log") else pal["post"])


def haystack(x, z):
    p(x, 1, z, "hay_block")
    p(x + 1, 1, z, "hay_block[axis=x]")
    p(x, 1, z - 1, "hay_block[axis=z]")
    p(x, 2, z, "hay_block")


def trough(x, z, pal):
    p(x, 1, z, "water_cauldron[level=3]")
    p(x + 1, 1, z, pal["plinth"])
    p(x - 1, 1, z, "hay_block")


def bed(x, y, z, facing="north", color="red"):
    # Head toward the wall; facing is the direction from foot to head.
    dx, dz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[facing]
    p(x, y, z, f"{color}_bed[facing={facing},part=foot,occupied=false]")
    p(x + dx, y, z + dz, f"{color}_bed[facing={facing},part=head,occupied=false]")


def fireplace(x, y, z, pal, wide=1):
    for i in I(0, wide):
        p(x + i, y, z, pal["chimney"])
        p(x + i, y + 1, z, "campfire[lit=true,signal_fire=false,facing=south]")
        p(x + i, y + 2, z, pal["chimney"])
    p(x - 1, y, z, pal["plinth"])
    p(x + wide + 1, y, z, pal["plinth"])
    p(x - 1, y + 1, z, pal["beam"])
    p(x + wide + 1, y + 1, z, pal["beam"])
    box(x - 1, y + 3, z, x + wide + 1, y + 3, z, pal["beam"])


def bar_counter(x0, x1, y, z, pal):
    for x in I(x0, x1):
        p(x, y, z, pal["floor2"] if pal.get("floor2") else pal["floor"])
        put_slab(x, y + 1, z, pal["trim"] if slab_ok(pal["trim"]) else "spruce")
    barrel(x0, y, z - 1, "south")
    barrel(x1, y, z - 1, "south")
    p((x0 + x1) // 2, y + 1, z - 1, "brewing_stand")


def guest_room(x0, x1, z0, z1, y, pal, color="red"):
    # Leave a 1-block aisle; bed against the outer wall.
    hx = x0 + 1
    hz = z0 + 1
    if hz - 1 >= z0:
        bed(hx, y, hz, "north", color)
    p(x1 - 1, y, z1 - 1, "chest[facing=south]")
    p(x1 - 1, y + 1, z1 - 1, "lantern")
    p(x0 + 1, y, z1 - 1, pal["fence"])
    p(x0 + 1, y + 1, z1 - 1, "spruce_pressure_plate")


def stairs_run(x, y, z, pal, facing="north", steps=6):
    # Walk toward `facing` while climbing. Keep 2-high headroom.
    dx, dz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[facing]
    face = {"south": 0, "west": 1, "north": 2, "east": 3}[facing]
    name = pal["stair"] if stair_ok(pal["stair"]) else "spruce"
    for i in range(steps):
        sx, sz = x + dx * i, z + dz * i
        sy = y + i
        p(sx, sy, sz, stair(name, face))
        clear_box(sx, sy + 1, sz, sx, sy + 2, sz)
        # Support under the first steps if floating.
        if not occupy(sx, sy - 1, sz):
            p(sx, sy - 1, sz, pal["floor"])
    # Landing
    lx, lz = x + dx * steps, z + dz * steps
    p(lx, y + steps - 1, lz, pal["floor"])
    return (x, y, z, lx, y + steps, lz)


def window(x, y, z, pal, facing="south", h=2):
    p(x, y, z, pal["glass"])
    if h > 1:
        p(x, y + 1, z, pal["glass"])
    # Shutters sit outside the wall.
    dx, dz = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[facing]
    trap = pal["shutter"]
    p(x + dx, y, z + dz, f"{trap}[facing={facing},open=true,half=bottom]")
    if h > 1:
        p(x + dx, y + 1, z + dz, f"{trap}[facing={facing},open=true,half=top]")
    put_slab(x + dx, y - 1, z + dz, pal["trim"] if slab_ok(pal["trim"]) else "spruce", True)


def timber_wall_x(x0, x1, y0, y1, z, pal, posts=None, windows=(), door_x=None, jetty=False):
    posts = set(posts or [])
    posts.update({x0, x1})
    for x in I(x0, x1):
        for y in I(y0, y1):
            if door_x is not None and x == door_x and y in (y0, y0 + 1):
                continue
            if (x, y) in windows or (x, y - 1) in windows:
                continue
            k = pal["fill"]
            if y == y0 and pal.get("plinth") and y0 <= 1:
                k = pal["plinth"]
            if x in posts or y in (y0, y1) or (y - y0) in (0, STOREY):
                k = pal["beam"] if x in posts or y == y1 else pal["beam"]
            if x in posts:
                k = pal["post"] if y < y1 else pal["beam"]
            if y == y1:
                k = pal["beam"]
            p(x, y, z, k)
    if jetty:
        for x in I(x0, x1):
            if x in posts or (x - x0) % 2 == 0:
                put_stair(x, y0 - 1, z + 1, pal["trim"], 0, True)
                p(x, y0 - 1, z, pal["beam"])


def brace_bay(x, y, z, pal, width=3, height=4):
    for i in range(min(width, height)):
        p(x + i, y + i, z, pal["beam"])
        p(x + width - 1 - i, y + i, z, pal["beam"])


def framed_box(x0, x1, z0, z1, y0, storeys, pal, jetty=0, door=True, style="franconian"):
    y_top = y0 + storeys * STOREY
    # Floors
    for s in range(storeys + 1):
        y = y0 - 1 + s * STOREY if s else 0
        if s == 0:
            y = 0
        else:
            y = s * STOREY
        j = jetty if s >= 1 else 0
        box(x0 - (1 if s >= 1 and jetty else 0), y, z0, x1 + (1 if s >= 1 and jetty else 0),
            y, z1 + j, pal["floor"] if s == 0 else pal["floor"])
    # Walls
    for s in range(storeys):
        yb = 1 + s * STOREY
        yt = yb + STOREY - 1
        j = jetty if s >= 1 else 0
        xa, xb = x0 - (1 if s >= 1 and jetty else 0), x1 + (1 if s >= 1 and jetty else 0)
        za, zb = z0, z1 + j
        posts_x = [xa, xb] + [x for x in I(xa, xb) if (x - xa) % 3 == 0]
        # South facade
        for x in I(xa, xb):
            for y in I(yb, yt):
                k = pal["fill"]
                if s == 0 and y <= 2:
                    k = pal["plinth"] if style != "franconian" or pal["plinth"] != "oak_log" else pal["post"]
                if x in posts_x or y == yt:
                    k = pal["beam"] if y == yt else pal["post"]
                p(x, y, zb, k)
        # North, west, east
        for z in I(za, zb):
            for y in I(yb, yt):
                for x in (xa, xb):
                    k = pal["fill"]
                    if s == 0 and y <= 2:
                        k = pal["plinth"] if pal["plinth"] != "oak_log" else pal["post"]
                    if z in (za, zb) or y == yt or (z - za) % 3 == 0:
                        k = pal["beam"] if y == yt or z in (za, zb) else pal["post"]
                    p(x, y, z, k)
        for x in I(xa, xb):
            for y in I(yb, yt):
                k = pal["fill"]
                if s == 0 and y <= 2:
                    k = pal["plinth"] if pal["plinth"] != "oak_log" else pal["post"]
                if x in posts_x or y == yt:
                    k = pal["beam"] if y == yt else pal["post"]
                p(x, y, za, k)
        if s >= 1 and pal["beam"]:
            brace_bay(xa + 1, yb + 1, zb, pal, 3, 4)
            if xb - xa >= 8:
                brace_bay(xb - 4, yb + 1, zb, pal, 3, 4)
        if s >= 1 and jetty:
            for x in I(xa, xb):
                put_stair(x, yb - 1, zb + 1, pal["trim"], 0, True)
                p(x, yb - 1, zb, pal["beam"])
    return y_top


def cut_opening(x, y, z, w=1, h=3):
    for i in I(0, w - 1):
        for t in I(0, h - 1):
            p(x + i, y + t, z, None)


def place_door(x, z, pal, facing=0, recessed=False):
    door(x, 1, z, facing, pal["door"])
    p(x, 3, z, pal["glass"])
    p(x, 4, z, pal["beam"])
    for s in S:
        if facing in (0, 2):
            p(x + s, 3, z, pal["beam"])
        else:
            p(x, 3, z + s, pal["beam"])
    # Keep approach and interior clear.
    dz = 1 if facing == 0 else -1 if facing == 2 else 0
    dx = 1 if facing == 3 else -1 if facing == 1 else 0
    clear_box(x + dx, 1, z + dz, x + dx, 2, z + dz)
    clear_box(x - dx, 1, z - dz, x - dx, 2, z - dz)


def gable_roof(x0, x1, z0, z1, eave, pal, overhang=1, closed=True):
    """Ridge along Z, gables facing north/south. Steep Franconian pitch."""
    xa, xb = x0 - overhang, x1 + overhang
    za, zb = z0 - overhang, z1 + overhang
    cx = (x0 + x1) // 2
    half = max(cx - xa, xb - cx)
    rise = half + (1 if half >= 4 else 0)
    tile = pal["roof"]
    st = pal["roof_stair"]
    ridge = pal["ridge"]
    trim = pal["trim"]
    for z in I(za, zb):
        for i in I(0, half):
            y = eave + rise - i
            for s in ((0,) if i == 0 else S):
                x = cx + s * i
                if not (xa <= x <= xb):
                    continue
                # Underside
                if eave - 1 >= 1:
                    p(x, eave - 1, z, pal["beam"] if i in (0, half) or z in (za, zb) else pal["floor"])
                if i == 0:
                    p(x, y, z, full(ridge) if ridge in REG or full(ridge) in REG else pal["beam"])
                    put_slab(x, y + 1, z, ridge if slab_ok(ridge) else pal["roof_stair"])
                else:
                    face = 1 if s > 0 else 3  # east slope faces west? stairs face outward
                    # East side (s>0): stairs facing east (3); west side facing west (1)
                    face = 3 if s > 0 else 1
                    if tile == "hay_block":
                        p(x, y, z, "hay_block[axis=z]" if i < half else "hay_block[axis=x]")
                    else:
                        put_stair(x, y, z, st, face)
                        if y - 1 > eave - 1:
                            p(x, y - 1, z, full(tile) if full(tile) in REG else pal["beam"])
                if i == half:
                    # Barge / eave
                    put_stair(x + s, eave - 1, z, trim, 3 if s > 0 else 1, True)
                    if z in (za, zb):
                        p(x, y, z, pal["beam"])
        if closed and z in (z0, z1):
            for i in I(1, half - overhang):
                y = eave + rise - i
                for s in S:
                    x = cx + s * i
                    if x0 <= x <= x1:
                        for t in I(eave, y - 1):
                            k = pal["fill"]
                            if abs(x - cx) == (x1 - x0) // 2 or t == eave:
                                k = pal["beam"]
                            if occupy(x, t, z) and B[(x, t, z)] == pal["glass"]:
                                continue
                            if t >= eave:
                                p(x, t, z, k)
            # Gable window
            if x1 - x0 >= 6:
                p(cx, eave + 1, z, pal["glass"])
                p(cx, eave + 2, z, pal["glass"])
    # Ridge caps at gable ends
    p(cx, eave + rise + 1, za, pal["beam"])
    p(cx, eave + rise + 1, zb, pal["beam"])
    return eave + rise


def eaves_roof(x0, x1, z0, z1, eave, pal, overhang=1):
    """Ridge along X, eaves facing the street. Used by inns and some styles."""
    za, zb = z0 - overhang, z1 + overhang
    xa, xb = x0 - overhang, x1 + overhang
    cz = (z0 + z1) // 2
    half = max(cz - za, zb - cz)
    rise = half + (1 if half >= 4 else 0)
    tile, st, ridge, trim = pal["roof"], pal["roof_stair"], pal["ridge"], pal["trim"]
    for x in I(xa, xb):
        for i in I(0, half):
            y = eave + rise - i
            for s in ((0,) if i == 0 else S):
                z = cz + s * i
                if not (za <= z <= zb):
                    continue
                if eave - 1 >= 1:
                    p(x, eave - 1, z, pal["beam"] if i in (0, half) else pal["floor"])
                if i == 0:
                    p(x, y, z, full(ridge) if full(ridge) in REG else pal["beam"])
                    put_slab(x, y + 1, z, ridge if slab_ok(ridge) else st)
                elif tile == "hay_block":
                    p(x, y, z, "hay_block[axis=x]")
                else:
                    face = 0 if s > 0 else 2
                    put_stair(x, y, z, st, face)
                    if y - 1 > eave - 1:
                        p(x, y - 1, z, full(tile) if full(tile) in REG else pal["beam"])
        if x in (x0, x1):
            for i in I(1, max(1, half - overhang)):
                y = eave + rise - i
                for s in S:
                    z = cz + s * i
                    if z0 <= z <= z1:
                        for t in I(eave, y - 1):
                            p(x, t, z, pal["beam"] if t == eave or abs(z - cz) == (z1 - z0) // 2 else pal["fill"])
    return eave + rise


def dormer(x, z, eave, pal, facing="south"):
    dz = 1 if facing == "south" else -1
    for i in S:
        post(x + i, eave, z, eave + 2, pal["beam"])
        p(x + i, eave + 3, z, pal["beam"])
    p(x, eave + 1, z, pal["glass"])
    p(x, eave + 2, z, pal["glass"])
    put_stair(x, eave + 3, z + dz, pal["roof_stair"], 0 if facing == "south" else 2)
    p(x, eave + 3, z, pal["beam"])
    put_slab(x, eave, z + dz, pal["trim"] if slab_ok(pal["trim"]) else "spruce", True)


def porch(x, z, pal, w=2, depth=2):
    for s in S:
        post(x + s * w, 1, z + depth, 4, pal["post"])
        p(x + s * w, 1, z + depth, pal["plinth"] if pal["plinth"] in REG else pal["post"])
    box(x - w, 4, z, x + w, 4, z + depth, pal["beam"])
    for i in I(x - w, x + w):
        put_stair(i, 5, z + depth, pal["roof_stair"] if pal["roof"] != "hay_block" else "oak", 0)
    # Hang the lamp off the aisle so the street-to-door path stays clear.
    hang(x + w, 3, z + depth, 1)
    bench(x - w + 1, 1, z + 1, pal, 1)
    bench(x + w - 1, 1, z + 1, pal, 3)


def fence_yard(x0, x1, z0, z1, pal, gate_x=0, gate_z=None):
    gate_z = z0 if gate_z is None else gate_z
    kind = pal["fence"]
    for x in I(x0, x1):
        if not (x == gate_x and gate_z == z0):
            p(x, 1, z0, kind)
        p(x, 1, z1, kind)
    for z in I(z0, z1):
        p(x0, 1, z, kind)
        p(x1, 1, z, kind)
    if gate_z == z0:
        p(gate_x, 1, z0, f"{pal['door'].replace('spruce','spruce').replace('dark_oak','dark_oak')}_fence_gate[facing=south]"
          if pal["door"] + "_fence_gate" in REG else kind)
        # Use matching fence gate when available.
        gate = pal["trim"] + "_fence_gate"
        if gate not in REG:
            gate = "spruce_fence_gate"
        p(gate_x, 1, z0, f"{gate}[facing=south,open=false]")


def path_to_back(z_from, z_to, pal):
    for z in I(z_from, z_to):
        for x in (-1, 0, 1):
            if occupy(x, 0, z):
                p(x, 0, z, pal["path"])
            clear_box(x, 1, z, x, 2, z)


def interior_clear_aisle(z0, z1):
    # Keep the street door plane intact: recessed leaves sit at z=-1.
    for z in I(min(z0, z1), min(-2, max(z0, z1))):
        clear_box(-1, 1, z, 1, 2, z)


# --- Taverns -----------------------------------------------------------------

def tavern_lv1(pal):
    x0, x1, z0, z1 = -3, 3, -6, 0
    fill_ground(-6, 6, -12, 5, pal)
    # Open timber shed, south face open to the street.
    for x in (x0, x1):
        for z in (z0, z1, -3):
            post(x, 1, z, 4, pal["post"])
            p(x, 1, z, pal["post"])
    for z in I(z0, z1):
        p(x0, 4, z, pal["beam"])
        p(x1, 4, z, pal["beam"])
    for x in I(x0, x1):
        p(x, 4, z0, pal["beam"])
        p(x, 4, z1, pal["beam"])
    # Low side walls, south stays open except corner posts.
    for z in I(z0 + 1, z1 - 1):
        p(x0, 1, z, pal["clay"])
        p(x0, 2, z, pal["fill"])
        p(x1, 1, z, pal["clay"])
        p(x1, 2, z, pal["fill"])
    for x in I(x0 + 1, x1 - 1):
        p(x, 1, z0, pal["clay"])
        p(x, 2, z0, pal["fill"])
        p(x, 3, z0, pal["fill"])
    box(x0, 0, z0, x1, 0, z1, pal["floor"])
    eaves_roof(x0, x1, z0, z1, 5, pal, 1)
    # Counter facing the street, long table, kegs, simple hearth.
    for x in I(-2, 2):
        p(x, 1, -1, pal["floor"])
        put_slab(x, 2, -1, "oak", True)
    barrel(-2, 1, -2)
    barrel(2, 1, -2)
    table_set(-2, 1, -4, pal)
    table_set(2, 1, -4, pal)
    clear_box(0, 1, -1, 0, 3, -5)
    p(0, 1, z0 + 1, "cobblestone")
    p(0, 2, z0 + 1, "campfire[lit=true,signal_fire=false,facing=south]")
    p(-1, 1, z0 + 1, "cobblestone")
    p(1, 1, z0 + 1, "cobblestone")
    hanging_sign(2, 4, 0, pal)
    woodpile(-5, -9, pal)
    barrel(4, 1, -8)
    barrel(5, 1, -8)
    hitch(-4, 2, pal)
    bench(-2, 1, 2, pal, 0)
    lantern_post(4, 3, pal, 3)
    # Open entrance aisle
    clear_box(-1, 1, 0, 1, 3, 1)
    meta.update(door=(0, 1, 0), stairs=None, back=(0, 1, -8),
                size=(x0, x1, z0, -12), ridge=7, open_entry=True)


def tavern_lv2(pal):
    x0, x1, z0, z1 = -4, 4, -9, 0
    fill_ground(-7, 7, -16, 5, pal)
    framed_box(x0, x1, z0, z1, 1, 1, pal, jetty=0)
    # Attic loft under a steeper roof.
    gable_roof(x0, x1, z0, z1, 6, pal, 1)
    cut_opening(0, 1, 0, 1, 3)
    place_door(0, 0, pal)
    window(-3, 2, 0, pal, "south")
    window(3, 2, 0, pal, "south")
    window(-4, 2, -4, pal, "west")
    window(4, 2, -4, pal, "east")
    window(-2, 2, z0, pal, "north")
    window(2, 2, z0, pal, "north")
    porch(0, 0, pal, 2, 2)
    hanging_sign(3, 5, 1, pal)
    chimney(x1 - 1, z0 + 1, 1, 12, pal)
    # Interior
    bar_counter(-2, 2, 1, -3, pal)
    fireplace(-3, 1, z0 + 1, pal, 1)
    table_set(-2, 1, -6, pal)
    table_set(2, 1, -6, pal)
    keg_rack(3, 1, -7, 2, pal)
    p(-3, 1, -6, "spruce_stairs[facing=east]")
    interior_clear_aisle(-1, -8)
    # Back door and keg shed
    cut_opening(0, 1, z0, 1, 3)
    place_door(0, z0, pal, 2)
    path_to_back(z0 - 1, -14, pal)
    # Keg shed
    for x in I(3, 6):
        for z in I(-14, -11):
            p(x, 0, z, pal["floor"])
    for x, z in ((3, -14), (6, -14), (3, -11), (6, -11)):
        post(x, 1, z, 3, pal["post"])
    eaves_roof(3, 6, -14, -11, 4, pal, 0)
    barrel(4, 1, -13)
    barrel(5, 1, -13)
    barrel(4, 1, -12)
    barrel(5, 2, -13)
    bench(-5, 1, 2, pal, 0)
    hitch(5, 2, pal)
    lantern_post(-5, 3, pal)
    lantern_post(5, 3, pal)
    flower_box(-3, 2, 1, pal)
    flower_box(3, 2, 1, pal)
    meta.update(door=(0, 1, 0), stairs=None, back=(0, 1, -12),
                size=(x0, x1, z0, -16), ridge=12)


def tavern_common_interior(pal, x0, x1, z0, z1, level):
    bar_counter(-2, 2, 1, -3, pal)
    fireplace(x0 + 1, 1, z0 + 1, pal, 1 if level < 4 else 2)
    table_set(-3, 1, -6, pal)
    table_set(3, 1, -6, pal)
    if level >= 3:
        table_set(0, 1, -7, pal)
        keg_rack(x1 - 1, 1, z0 + 2, 3, pal)
    if level >= 4:
        # Private booth
        for z in I(z0 + 1, z0 + 4):
            p(x0 + 3, 1, z, pal["beam"])
            p(x0 + 3, 2, z, pal["fill"])
        table_set(x0 + 1, 1, z0 + 3, pal)
        p(x1 - 2, 1, -5, "lectern[facing=south,has_book=true]")
    interior_clear_aisle(-1, z0 + 1)
    # Back door
    cut_opening(0, 1, z0, 1, 3)
    place_door(0, z0, pal, 2)


def tavern_upstairs(pal, x0, x1, z0, z1, rooms=3):
    y = 7
    # Corridor along the south jetty / street side, rooms to the north.
    for x in I(x0 + 1, x1 - 1):
        p(x, 6, z1 - 1, pal["floor"])
    # Partition walls
    span = max(2, (x1 - x0 - 2) // rooms)
    for i in range(1, rooms):
        x = x0 + 1 + i * span
        if x >= x1 - 1:
            break
        for z in I(z0 + 1, z1 - 2):
            p(x, 7, z, pal["fill"])
            p(x, 8, z, pal["fill"])
            p(x, 9, z, pal["beam"])
        # Room door gap
        p(x, 7, z1 - 2, None)
        p(x, 8, z1 - 2, None)
    colors = ("red", "brown", "white", "orange")
    for i in range(rooms):
        xa = x0 + 1 + i * span
        xb = min(x1 - 1, xa + span - 1)
        if xa >= x1 - 1:
            break
        guest_room(xa, xb, z0 + 1, z1 - 2, y, pal, colors[i % 4])
        window((xa + xb) // 2, 8, z0, pal, "north")
    # Upper windows on street
    window(-3, 8, z1, pal, "south")
    window(3, 8, z1, pal, "south")
    hang(0, 11, -4, 1)


def tavern_lv3(pal, style="franconian"):
    if style == "jiangnan":
        return tavern_lv3_jiangnan(pal)
    if style == "port":
        return tavern_lv3_port(pal)
    if style == "amber":
        return tavern_lv3_amber(pal)
    if style == "sakura":
        return tavern_lv3_sakura(pal)
    if style == "silver":
        return tavern_lv3_silver(pal)
    x0, x1, z0, z1 = -5, 5, -11, 0
    fill_ground(-8, 8, -20, 6, pal)
    framed_box(x0, x1, z0, z1, 1, 2, pal, jetty=1)
    gable_roof(x0 - 1, x1 + 1, z0, z1 + 1, 12, pal, 1)
    # Recessed entry
    cut_opening(-1, 1, 0, 3, 3)
    place_door(0, -1, pal)
    clear_box(0, 1, 0, 0, 2, 0)
    for s in S:
        post(s * 2, 1, 1, 4, pal["post"])
        p(s * 2, 1, 1, pal["plinth"])
    box(-2, 4, 0, 2, 4, 1, pal["beam"])
    hanging_sign(3, 6, 1, pal)
    # Awning
    for x in I(-2, 2):
        p(x, 4, 2, "orange_wool" if x % 2 == 0 else "white_wool")
        put_slab(x, 3, 2, "spruce", True)
    window(-4, 2, 0, pal, "south")
    window(4, 2, 0, pal, "south")
    window(-5, 2, -5, pal, "west")
    window(5, 2, -5, pal, "east")
    chimney(x1 - 1, z0 + 1, 1, 18, pal)
    tavern_common_interior(pal, x0, x1, z0, z1, 3)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    # Stair hole in upper floor
    clear_box(x1 - 1, 6, -2, x1 - 1, 6, -7)
    p(x1 - 1, 6, -8, pal["floor"])
    tavern_upstairs(pal, x0, x1, z0, z1 + 1, 3)
    path_to_back(z0 - 1, -18, pal)
    brewery_shed(4, -16, pal)
    well(-5, -15, pal)
    table_set(-3, 1, -14, pal)
    lantern_post(-6, 3, pal)
    lantern_post(6, 3, pal)
    hitch(6, 2, pal)
    flower_box(-4, 2, 1, pal)
    flower_box(4, 2, 1, pal)
    meta.update(door=(0, 1, -1), stairs=(x1 - 1, 1, -2), back=(0, 1, -14),
                size=(x0 - 1, x1 + 1, z0, -20), ridge=19)


def brewery_shed(x, z, pal):
    x0, x1, z0, z1 = x, x + 3, z - 3, z
    for a in I(x0, x1):
        for b in I(z0, z1):
            p(a, 0, b, pal["floor"])
    for a, b in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        post(a, 1, b, 3, pal["post"])
    eaves_roof(x0, x1, z0, z1, 4, pal, 0)
    p(x0 + 1, 1, z0 + 1, "brewing_stand")
    barrel(x0 + 2, 1, z0 + 1)
    barrel(x0 + 1, 1, z0 + 2)
    p(x0 + 2, 1, z0 + 2, "cauldron")
    p(x0 + 1, 1, z1, None)  # open south


def tavern_lv4(pal):
    x0, x1, z0, z1 = -6, 6, -13, 0
    fill_ground(-10, 10, -24, 6, pal)
    framed_box(x0, x1, z0, z1, 1, 3, pal, jetty=1)
    # Stone ground floor overlay
    for x in I(x0, x1):
        for y in (1, 2, 3):
            if B.get((x, y, z1)) not in (pal["glass"],) and not str(B.get((x, y, z1), "")).endswith("door"):
                if x not in (x0, x1) and abs(x) not in (0,):
                    p(x, y, z1, pal["plinth"] if y == 1 else "stone_bricks")
    gable_roof(x0 - 1, x1 + 1, z0, z1 + 1, 18, pal, 1)
    dormer(-3, z1 + 1, 18, pal)
    dormer(3, z1 + 1, 18, pal)
    cut_opening(-1, 1, 0, 3, 3)
    place_door(0, -1, pal)
    clear_box(0, 1, 0, 0, 2, 0)
    porch(0, 0, pal, 3, 2)
    hanging_sign(4, 6, 1, pal)
    window(-5, 2, 0, pal, "south")
    window(5, 2, 0, pal, "south")
    window(-6, 8, -6, pal, "west")
    window(6, 8, -6, pal, "east")
    chimney(x1 - 1, z0 + 1, 1, 24, pal)
    tavern_common_interior(pal, x0, x1, z0, z1, 4)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    clear_box(x1 - 1, 6, -2, x1 - 1, 6, -7)
    stairs_run(x1 - 1, 7, -8, pal, "south", 6)
    clear_box(x1 - 1, 12, -8, x1 - 1, 12, -3)
    tavern_upstairs(pal, x0, x1, z0, z1 + 1, 3)
    # Attic storage
    barrel(x0 + 2, 13, z0 + 2)
    barrel(x0 + 3, 13, z0 + 2)
    p(0, 13, -6, "chest[facing=south]")
    path_to_back(z0 - 1, -22, pal)
    fence_yard(-9, 9, -23, z0 - 1, pal, 0, z0 - 1)
    # Keep backyard path open through the fence
    p(0, 1, z0 - 1, f"spruce_fence_gate[facing=south,open=true]")
    clear_box(-1, 1, z0 - 1, 1, 2, z0 - 1)
    brewery_shed(5, -18, pal)
    well(-6, -18, pal)
    for x, z in ((-3, -16), (3, -16), (-3, -20), (3, -20)):
        table_set(x, 1, z, pal)
    lantern_post(-8, 3, pal)
    lantern_post(8, 3, pal)
    p(-4, 8, 2, "red_banner[rotation=8]")
    p(4, 8, 2, "brown_banner[rotation=8]")
    flower_box(-5, 2, 1, pal)
    flower_box(5, 2, 1, pal)
    meta.update(door=(0, 1, -1), stairs=(x1 - 1, 1, -2), back=(0, 1, -18),
                size=(x0 - 1, x1 + 1, z0, -24), ridge=25)


def tavern_lv5(pal):
    x0, x1, z0, z1 = -7, 7, -14, 0
    fill_ground(-13, 13, -28, 7, pal)
    framed_box(x0, x1, z0, z1, 1, 3, pal, jetty=1)
    gable_roof(x0 - 1, x1 + 1, z0, z1 + 1, 18, pal, 1)
    dormer(-4, z1 + 1, 18, pal)
    dormer(4, z1 + 1, 18, pal)
    # Side wing
    framed_box(8, 12, -12, -4, 1, 2, pal, jetty=0)
    gable_roof(8, 12, -12, -4, 12, pal, 1)
    # Connect wing to hall
    box(7, 0, -8, 8, 0, -6, pal["floor"])
    cut_opening(7, 1, -7, 1, 3)
    cut_opening(8, 1, -7, 1, 3)
    # Bell tower on the west
    for y in I(1, 22):
        for x, z in ((-11, -2), (-9, -2), (-11, 0), (-9, 0)):
            p(x, y, z, pal["plinth"] if y < 8 else pal["beam"] if y % 6 == 0 else pal["fill"])
    box(-11, 0, -2, -9, 0, 0, pal["plinth"])
    gable_roof(-11, -9, -2, 0, 23, pal, 1)
    p(-10, 20, -1, "gold_block")
    p(-10, 19, -1, "lantern[hanging=true]")
    p(-10, 24, -1, pal["beam"])
    p(-10, 25, -1, "red_banner[rotation=0]")
    # Street arcade
    for x in I(-6, 6):
        if abs(x) > 1:
            post(x, 1, 3, 4, pal["plinth"])
            p(x, 4, 3, pal["beam"])
    box(-6, 4, 2, 6, 4, 3, pal["beam"])
    cut_opening(-1, 1, 0, 3, 3)
    place_door(0, -1, pal)
    clear_box(0, 1, 0, 0, 3, 3)
    hanging_sign(4, 6, 1, pal)
    chimney(x1 - 1, z0 + 1, 1, 26, pal)
    tavern_common_interior(pal, x0, x1, z0, z1, 5)
    # Stage / music corner
    box(-5, 1, -8, -3, 1, -8, pal["floor2"] if pal.get("floor2") else pal["floor"])
    p(-4, 2, -8, "note_block")
    p(-5, 2, -8, "jukebox")
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    clear_box(x1 - 1, 6, -2, x1 - 1, 6, -7)
    stairs_run(x1 - 1, 7, -8, pal, "south", 6)
    clear_box(x1 - 1, 12, -8, x1 - 1, 12, -3)
    tavern_upstairs(pal, x0, x1, z0, z1 + 1, 3)
    # Extra guest rooms in the wing
    bed(10, 7, -10, "north", "white")
    p(11, 7, -6, "chest[facing=south]")
    hang(10, 11, -8, 1)
    # Kitchen in wing ground floor
    p(9, 1, -10, "smoker[facing=south,lit=true]")
    p(10, 1, -10, "furnace[facing=south,lit=true]")
    p(11, 1, -10, "crafting_table")
    barrel(9, 1, -6)
    path_to_back(z0 - 1, -26, pal)
    fence_yard(-12, 12, -27, z0 - 1, pal, 0, -27)
    p(0, 1, -27, "spruce_fence_gate[facing=north,open=true]")
    clear_box(-1, 1, -27, 1, 2, -27)
    well(-4, -20, pal)
    for x, z in ((-2, -18), (3, -18), (-2, -23), (3, -23)):
        table_set(x, 1, z, pal)
    # Small stable
    for x in I(7, 11):
        p(x, 0, -22, pal["floor"])
        p(x, 0, -25, pal["floor"])
    for x in (7, 11):
        post(x, 1, -25, 3, pal["post"])
        post(x, 1, -22, 3, pal["post"])
    eaves_roof(7, 11, -25, -22, 4, pal, 0)
    hitch(8, -23, pal)
    hitch(10, -23, pal)
    haystack(8, -24)
    brewery_shed(-11, -20, pal)
    lantern_post(-8, 4, pal)
    lantern_post(8, 4, pal)
    p(-3, 10, 2, "orange_banner[rotation=8]")
    p(3, 10, 2, "red_banner[rotation=8]")
    meta.update(door=(0, 1, -1), stairs=(x1 - 1, 1, -2), back=(0, 1, -20),
                size=(-12, 13, -2, -28), ridge=27)


# --- Regional Lv3 taverns ----------------------------------------------------

def tavern_lv3_silver(pal):
    x0, x1, z0, z1 = -6, 5, -12, 0
    fill_ground(-9, 9, -20, 6, pal)
    framed_box(x0, x1, z0, z1, 1, 2, pal, jetty=0, style="silver")
    # Heavier stone plinth and lower slate roof, eaves to street.
    for x in I(x0, x1):
        p(x, 1, z1, pal["plinth"])
        p(x, 2, z1, pal["plinth"])
    eaves_roof(x0, x1, z0, z1, 12, pal, 1)
    cut_opening(0, 1, 0, 1, 3)
    place_door(0, 0, pal)
    # Separate service door on the east
    cut_opening(x1, 1, -4, 1, 3)
    door(x1, 1, -4, 3, pal["door"])
    window(-4, 2, 0, pal, "south")
    window(3, 2, 0, pal, "south")
    window(-3, 8, 0, pal, "south")
    window(3, 8, 0, pal, "south")
    chimney(x0 + 1, z0 + 1, 1, 16, pal)
    porch(0, 0, pal, 2, 2)
    hanging_sign(3, 5, 1, pal)
    tavern_common_interior(pal, x0, x1, z0, z1, 3)
    stairs_run(x0 + 1, 1, -2, pal, "north", 6)
    clear_box(x0 + 1, 6, -2, x0 + 1, 6, -7)
    tavern_upstairs(pal, x0, x1, z0, z1, 3)
    path_to_back(z0 - 1, -18, pal)
    brewery_shed(4, -16, pal)
    well(-6, -15, pal)
    # Loading stoop
    box(x1 + 1, 0, -5, x1 + 2, 0, -3, pal["path"])
    barrel(x1 + 2, 1, -4)
    lantern_post(-7, 3, pal)
    lantern_post(7, 3, pal)
    meta.update(door=(0, 1, 0), stairs=(x0 + 1, 1, -2), back=(0, 1, -14),
                size=(x0, x1 + 2, z0, -20), ridge=18)


def tavern_lv3_jiangnan(pal):
    x0, x1, z0, z1 = -5, 5, -12, 0
    fill_ground(-8, 8, -20, 6, pal)
    framed_box(x0, x1, z0, z1, 1, 2, pal, jetty=0, style="jiangnan")
    # White walls already; raise horse-head gables.
    eaves_roof(x0, x1, z0, z1, 12, pal, 1)
    for s, x in ((-1, x0), (1, x1)):
        for z in I(z0 - 1, z1 + 1):
            # Horse-head walls step up toward the street and rear gables.
            step = 3 if z in (z0, z1, z0 - 1, z1 + 1) else 2 if abs(z - (z0 + z1) // 2) > 3 else 1
            h = 13 + step
            for y in I(12, h):
                p(x, y, z, pal["fill"] if y < h else pal["beam"])
            put_slab(x, h + 1, z, pal["roof_stair"])
            put_stair(x + s, h, z, pal["roof_stair"], 1 if s < 0 else 3)
            p(x, h, z, pal["ridge"] if pal["ridge"] in REG else "polished_deepslate")
    # Courtyard skywell behind the front hall
    for x in I(-2, 2):
        for z in I(-9, -7):
            p(x, 0, z, pal["path"])
            clear_box(x, 1, z, x, 11, z)
            p(x, 6, z, None)
    cut_opening(0, 1, 0, 1, 3)
    place_door(0, 0, pal)
    window(-3, 2, 0, pal, "south")
    window(3, 2, 0, pal, "south")
    window(-3, 8, 0, pal, "south")
    window(3, 8, 0, pal, "south")
    hanging_sign(3, 5, 1, pal)
    tavern_common_interior(pal, x0, x1, z0, z1, 3)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    clear_box(x1 - 1, 6, -2, x1 - 1, 6, -7)
    tavern_upstairs(pal, x0, x1, z0, z1, 2)
    path_to_back(z0 - 1, -18, pal)
    # Water jars and drying rack
    p(-4, 1, -15, "water_cauldron[level=3]")
    p(-3, 1, -15, "decorated_pot")
    p(4, 1, -15, "decorated_pot")
    for x in I(2, 5):
        p(x, 1, -17, pal["fence"])
        p(x, 2, -17, pal["fence"])
        p(x, 3, -17, "white_wool" if x % 2 else "cyan_wool")
    well(-5, -17, pal)
    lantern_post(-6, 3, pal)
    lantern_post(6, 3, pal)
    meta.update(door=(0, 1, 0), stairs=(x1 - 1, 1, -2), back=(0, 1, -14),
                size=(x0, x1, z0, -20), ridge=16)


def tavern_lv3_port(pal):
    # Narrow, deep Hanseatic plot with stepped gable.
    x0, x1, z0, z1 = -4, 4, -14, 0
    fill_ground(-7, 7, -22, 6, pal)
    framed_box(x0, x1, z0, z1, 1, 2, pal, jetty=0, style="port")
    # Brick walls
    for x in I(x0, x1):
        for y in I(1, 11):
            if abs(x) not in (0,) or y > 3:
                if B.get((x, y, z1)) != pal["glass"]:
                    p(x, y, z1, "smooth_sandstone" if y in (3, 9) else "bricks")
            p(x, y, z0, "bricks" if y not in (6,) else pal["beam"])
    # Stepped gable on the street
    for i, h in enumerate((16, 15, 14, 13, 12)):
        for s in S:
            x = s * i
            if abs(x) > x1:
                continue
            for y in I(12, h):
                p(x, y, z1, "bricks" if i % 2 else "smooth_sandstone")
            put_slab(x, h + 1, z1, "smooth_sandstone")
    gable_roof(x0, x1, z0, z1, 12, pal, 1)
    dormer(-2, z1, 12, pal)
    dormer(2, z1, 12, pal)
    cut_opening(0, 1, 0, 1, 3)
    place_door(0, -1, pal)
    clear_box(0, 1, 0, 0, 2, 0)
    window(-3, 2, 0, pal, "south")
    window(3, 2, 0, pal, "south")
    window(-2, 8, 0, pal, "south")
    window(2, 8, 0, pal, "south")
    chimney(x1 - 1, z0 + 1, 1, 18, pal)
    hanging_sign(2, 6, 1, pal)
    p(0, 14, 1, "waxed_oxidized_cut_copper")
    tavern_common_interior(pal, x0, x1, z0, z1, 3)
    stairs_run(x1 - 1, 1, -3, pal, "north", 6)
    clear_box(x1 - 1, 6, -3, x1 - 1, 6, -8)
    tavern_upstairs(pal, x0, x1, z0, z1, 2)
    path_to_back(z0 - 1, -20, pal)
    brewery_shed(3, -18, pal)
    well(-4, -17, pal)
    lantern_post(-5, 3, pal)
    lantern_post(5, 3, pal)
    meta.update(door=(0, 1, -1), stairs=(x1 - 1, 1, -3), back=(0, 1, -16),
                size=(x0, x1, z0, -22), ridge=18)


def arch(x, y, z, pal, facing="south", w=1):
    # Simple 3-high opening with a sandstone lintel and glazed accent.
    cut_opening(x, y, z, w, 3)
    for i in I(0, w - 1):
        p(x + i, y + 3, z, pal["plinth"])
        p(x + i, y + 4, z, pal["accent"] if i == w // 2 else pal["fill"])
    dz = 1 if facing == "south" else -1
    p(x, y + 3, z + dz, pal["accent"])


def tavern_lv3_amber(pal):
    x0, x1, z0, z1 = -6, 6, -12, 0
    fill_ground(-9, 9, -20, 6, pal)
    # Thick sandstone walls, inner court, flat terrace roof.
    box(x0, 0, z0, x1, 0, z1, pal["floor"])
    for y in I(1, 11):
        for x in I(x0, x1):
            p(x, y, z0, pal["fill"] if y not in (6,) else pal["plinth"])
            p(x, y, z1, pal["fill"] if y not in (6,) else pal["plinth"])
        for z in I(z0, z1):
            p(x0, y, z, pal["fill"] if y not in (6,) else pal["plinth"])
            p(x1, y, z, pal["fill"] if y not in (6,) else pal["plinth"])
    box(x0, 6, z0, x1, 6, z1, pal["floor"])
    box(x0, 12, z0, x1, 12, z1, pal["fill"])
    # Crenellated parapet and a low clay eave course.
    for x in I(x0, x1):
        p(x, 13, z0, pal["plinth"] if x % 2 == 0 else pal["accent"])
        p(x, 13, z1, pal["plinth"] if x % 2 == 0 else pal["accent"])
        put_stair(x, 12, z1 + 1, "smooth_sandstone", 0, True)
        p(x, 11, z1 + 1, pal["beam"])
    for z in I(z0, z1):
        p(x0, 13, z, pal["plinth"] if z % 2 == 0 else pal["accent"])
        p(x1, 13, z, pal["plinth"] if z % 2 == 0 else pal["accent"])
    # Street arcade: three arches, centre bay recessed.
    for x in (-4, 0, 4):
        arch(x, 1, 0, pal, "south", 1)
        p(x, 2, 0, pal["glass"] if x else None)
        p(x, 3, 0, pal["glass"] if x else None)
    for x in I(-5, 5):
        p(x, 5, 1, pal["beam"])
        put_stair(x, 5, 2, "smooth_sandstone", 0, True)
    for x in (-5, 5):
        post(x, 1, 2, 4, pal["plinth"])
    # Inner light well
    for x in I(-1, 1):
        for z in I(-8, -6):
            p(x, 0, z, pal["path"])
            clear_box(x, 1, z, x, 12, z)
            p(x, 13, z, None)
    place_door(0, -1, pal)
    clear_box(0, 1, 0, 0, 3, 2)
    for x in (-4, 4):
        p(x, 8, 0, pal["glass"])
        p(x, 9, 0, pal["glass"])
        p(x, 10, 0, pal["accent"])
    tavern_common_interior(pal, x0, x1, z0, z1, 3)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    clear_box(x1 - 1, 6, -2, x1 - 1, 6, -7)
    tavern_upstairs(pal, x0, x1, z0, z1, 2)
    path_to_back(z0 - 1, -18, pal)
    # Rear courtyard with well, pots and a shaded bench.
    for x in I(-6, 6):
        p(x, 1, -19, pal["plinth"])
    well(0, -16, pal)
    p(-5, 1, -15, "cactus")
    p(5, 1, -15, "dead_bush")
    p(-4, 1, -17, "decorated_pot")
    p(4, 1, -17, "flowering_azalea")
    bench(-3, 1, -15, pal, 0)
    lantern_post(-7, 3, pal)
    lantern_post(7, 3, pal)
    hanging_sign(3, 5, 1, pal)
    meta.update(door=(0, 1, -1), stairs=(x1 - 1, 1, -2), back=(0, 1, -14),
                size=(x0, x1, z0, -20), ridge=13)


def irimoya_roof(x0, x1, z0, z1, eave, pal, overhang=1):
    """Hip-and-gable: connected lower hip, open upper gable, thick ridge."""
    xa, xb = x0 - overhang, x1 + overhang
    za, zb = z0 - overhang, z1 + overhang
    cx = (x0 + x1) // 2
    tile, st, ridge = pal["roof"], pal["roof_stair"], pal["ridge"]
    deck = full(tile) if full(tile) in REG else pal["beam"]
    # Lower hip skirt around the whole mass, rising two courses to a deck.
    for x in I(xa, xb):
        for z in I(za, zb):
            edge = min(x - xa, xb - x, z - za, zb - z)
            p(x, eave - 1, z, pal["beam"])
            if edge == 0:
                face = 0 if z == zb else 2 if z == za else (3 if x == xb else 1)
                put_stair(x, eave, z, st, face)
            elif edge == 1:
                p(x, eave + 1, z, deck)
            else:
                p(x, eave + 2, z, deck)
    # Upper gable sits on the hip deck. Ridge along Z, shortened at both ends.
    half = max(2, (x1 - x0) // 2 - 1)
    z_lo, z_hi = z0 + 1, z1
    for z in I(z_lo, z_hi):
        for i in I(0, half):
            y = eave + 3 + (half - i)
            for s in ((0,) if i == 0 else S):
                x = cx + s * i
                if not (x0 <= x <= x1):
                    continue
                if i == 0:
                    p(x, y, z, full(ridge) if full(ridge) in REG else pal["beam"])
                    put_slab(x, y + 1, z, "deepslate_tile")
                else:
                    put_stair(x, y, z, st, 3 if s > 0 else 1)
                    if y - 1 > eave + 2:
                        p(x, y - 1, z, deck)
        # Close only the street and rear gable triangles, never the whole loft.
        if z in (z_lo, z_hi):
            for i in I(0, half):
                y = eave + 3 + (half - i)
                for s in ((0,) if i == 0 else S):
                    x = cx + s * i
                    for t in I(eave + 3, y - 1):
                        p(x, t, z, pal["beam"] if i in (0, half) or t == eave + 3 else pal["fill"])
            p(cx, eave + 4, z, pal["glass"])
            p(cx, eave + 5, z, pal["glass"])
    # Thick ridge caps
    p(cx, eave + 3 + half + 1, z_lo, pal["beam"])
    p(cx, eave + 3 + half + 1, z_hi, pal["beam"])
    return eave + 3 + half + 1


def tavern_lv3_sakura(pal):
    x0, x1, z0, z1 = -6, 6, -11, 0
    fill_ground(-9, 9, -20, 6, pal)
    framed_box(x0, x1, z0, z1, 1, 2, pal, jetty=0, style="sakura")
    irimoya_roof(x0, x1, z0, z1, 12, pal, 1)
    # Engawa veranda
    for x in I(x0, x1):
        p(x, 0, 1, pal["floor"])
        p(x, 0, 2, pal["floor2"] if pal.get("floor2") else pal["floor"])
        if abs(x) > 1:
            p(x, 1, 2, pal["fence"])
    cut_opening(0, 1, 0, 1, 3)
    place_door(0, 0, pal)
    # Lattice windows
    for x in (-4, -3, 3, 4):
        p(x, 2, 0, pal["glass"])
        p(x, 3, 0, pal["glass"])
        p(x, 8, 0, pal["glass"])
        p(x, 9, 0, pal["glass"])
        p(x, 2, 1, "dark_oak_fence")
    tavern_common_interior(pal, x0, x1, z0, z1, 3)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    clear_box(x1 - 1, 6, -2, x1 - 1, 6, -7)
    tavern_upstairs(pal, x0, x1, z0, z1, 2)
    path_to_back(z0 - 1, -18, pal)
    # Stone lanterns and dry garden
    for x, z in ((-5, 3), (5, 3), (-6, -15), (6, -15)):
        p(x, 1, z, "andesite_wall")
        p(x, 2, z, "ochre_froglight")
        put_slab(x, 3, z, "deepslate_tile")
    p(-3, 1, -16, "moss_carpet")
    p(3, 1, -16, "pink_petals")
    well(0, -16, pal)
    hanging_sign(3, 5, 2, pal)
    meta.update(door=(0, 1, 0), stairs=(x1 - 1, 1, -2), back=(0, 1, -14),
                size=(x0, x1, z0, -20), ridge=19)


# --- Inns --------------------------------------------------------------------

def stall_row(x0, x1, z0, z1, pal, count):
    box(x0, 0, z0, x1, 0, z1, pal["floor"])
    step = max(2, (x1 - x0) // count)
    for i in range(count + 1):
        x = min(x1, x0 + i * step)
        for z in I(z0, z1):
            p(x, 1, z, pal["fence"] if z != z1 else pal["post"])
            p(x, 2, z, pal["fence"] if z not in (z0, z1) else pal["beam"])
        p(x, 3, z0, pal["beam"])
    for i in range(count):
        x = x0 + i * step + 1
        if x >= x1:
            break
        haystack(x, z0 + 1)
        p(x, 1, z1 - 1, "hay_block")
        clear_box(x, 1, z1, x, 2, z1)


def inn_lv1(pal):
    fill_ground(-6, 6, -10, 5, pal)
    # Thatch shelter
    for x, z in ((-3, -4), (3, -4), (-3, -1), (3, -1)):
        post(x, 1, z, 3, pal["post"])
    eaves_roof(-3, 3, -4, -1, 4, pal, 1)
    box(-3, 0, -4, 3, 0, -1, pal["floor"])
    for x in (-4, -2, 2, 4):
        hitch(x, 1, pal)
    trough(0, -2, pal)
    haystack(-5, -6)
    haystack(4, -6)
    barrel(2, 1, -3)
    lantern_post(5, 3, pal, 3)
    woodpile(-5, -8, pal)
    clear_box(-1, 1, 0, 1, 3, 2)
    meta.update(door=(0, 1, 0), stairs=None, back=(0, 1, -6),
                size=(-6, 6, -4, -10), ridge=6, open_entry=True)


def inn_lv2(pal):
    x0, x1, z0, z1 = -5, 5, -8, 0
    fill_ground(-8, 8, -16, 5, pal)
    framed_box(x0, x1, z0, z1, 1, 1, pal)
    gable_roof(x0, x1, z0, z1, 6, pal, 1)
    cut_opening(0, 1, 0, 1, 3)
    place_door(0, 0, pal)
    porch(0, 0, pal, 2, 2)
    window(-3, 2, 0, pal, "south")
    window(3, 2, 0, pal, "south")
    chimney(x1 - 1, z0 + 1, 1, 11, pal)
    # Clerk room
    p(-3, 1, -3, "lectern[facing=south,has_book=true]")
    p(-2, 1, -3, pal["fence"])
    put_slab(-2, 2, -3, "spruce", True)
    barrel(-4, 1, -6)
    table_set(2, 1, -5, pal)
    interior_clear_aisle(-1, -7)
    cut_opening(0, 1, z0, 1, 3)
    place_door(0, z0, pal, 2)
    path_to_back(z0 - 1, -14, pal)
    stall_row(-7, -2, -14, -10, pal, 2)
    eaves_roof(-7, -2, -14, -10, 4, pal, 0)
    haystack(3, -12)
    trough(4, -10, pal)
    hitch(6, 1, pal)
    hitch(-6, 1, pal)
    # Weather vane
    p(0, 12, z0, pal["beam"])
    p(0, 13, z0, "lightning_rod")
    lantern_post(-6, 3, pal)
    lantern_post(6, 3, pal)
    meta.update(door=(0, 1, 0), stairs=None, back=(0, 1, -12),
                size=(x0, x1, z0, -16), ridge=12)


def inn_lv3(pal):
    x0, x1, z0, z1 = -6, 6, -12, 0
    fill_ground(-10, 10, -22, 6, pal)
    framed_box(x0, x1, z0, z1, 1, 2, pal, jetty=1)
    gable_roof(x0 - 1, x1 + 1, z0, z1 + 1, 12, pal, 1)
    cut_opening(-1, 1, 0, 3, 3)
    place_door(0, -1, pal)
    clear_box(0, 1, 0, 0, 2, 0)
    porch(0, 0, pal, 3, 2)
    hanging_sign(4, 6, 1, pal, barrel_sign=False)
    window(-4, 2, 0, pal, "south")
    window(4, 2, 0, pal, "south")
    window(-3, 8, 1, pal, "south")
    window(3, 8, 1, pal, "south")
    chimney(x1 - 1, z0 + 1, 1, 18, pal)
    # Ground: reception + stalls
    p(-4, 1, -3, "lectern[facing=south,has_book=true]")
    bar_counter(-2, 1, 1, -3, pal)
    stall_row(2, 5, -10, -5, pal, 3)
    haystack(-5, -9)
    barrel(-5, 1, -6)
    interior_clear_aisle(-1, -4)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    clear_box(x1 - 1, 6, -2, x1 - 1, 6, -7)
    tavern_upstairs(pal, x0, x1, z0, z1 + 1, 3)
    cut_opening(0, 1, z0, 1, 3)
    place_door(0, z0, pal, 2)
    path_to_back(z0 - 1, -20, pal)
    well(-6, -16, pal)
    # Cart shed
    for x in I(4, 8):
        p(x, 0, -18, pal["floor"])
        p(x, 0, -15, pal["floor"])
    for x in (4, 8):
        post(x, 1, -18, 3, pal["post"])
        post(x, 1, -15, 3, pal["post"])
    eaves_roof(4, 8, -18, -15, 4, pal, 0)
    p(6, 1, -17, "hay_block")
    barrel(5, 1, -16)
    lantern_post(-8, 3, pal)
    lantern_post(8, 3, pal)
    p(0, 14, z0, "lightning_rod")
    meta.update(door=(0, 1, -1), stairs=(x1 - 1, 1, -2), back=(0, 1, -16),
                size=(x0 - 1, x1 + 1, z0, -22), ridge=19)


def wagon_arch(x, z, pal, w=3, h=4):
    for i in I(-(w // 2), w // 2):
        clear_box(x + i, 1, z, x + i, h, z)
        p(x + i, h + 1, z, pal["beam"])
    for s in (-(w // 2) - 1, w // 2 + 1):
        post(x + s, 1, z, h + 1, pal["plinth"] if pal["plinth"] in REG else pal["post"])
    p(x, h + 2, z, pal["accent"] if pal["accent"] in REG else pal["beam"])


def inn_lv4(pal):
    x0, x1, z0, z1 = -7, 7, -13, 0
    fill_ground(-12, 12, -26, 6, pal)
    framed_box(x0, x1, z0, z1, 1, 2, pal, jetty=1)
    gable_roof(x0 - 1, x1 + 1, z0, z1 + 1, 12, pal, 1)
    # Stone ground
    for x in I(x0, x1):
        p(x, 1, z1, "stone_bricks")
        p(x, 2, z1, "stone_bricks")
    wagon_arch(4, 0, pal, 3, 4)
    cut_opening(-1, 1, 0, 3, 3)
    place_door(-3, 0, pal)
    # Keep guest door walkable; wagon arch is a second street opening.
    porch(-3, 0, pal, 2, 2)
    hanging_sign(-5, 6, 1, pal, False)
    chimney(x0 + 1, z0 + 1, 1, 18, pal)
    p(-5, 1, -3, "lectern[facing=south,has_book=true]")
    p(-4, 1, -3, "cartography_table")
    bar_counter(-2, 0, 1, -4, pal)
    stall_row(-6, 2, -11, -6, pal, 6)
    barrel(5, 1, -8)
    barrel(6, 1, -8)
    p(6, 1, -10, "chest[facing=west]")
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    clear_box(x1 - 1, 6, -2, x1 - 1, 6, -7)
    tavern_upstairs(pal, x0, x1, z0, z1 + 1, 3)
    # Wagon path through the arch into the yard
    for z in I(-12, 1):
        for x in (3, 4, 5):
            p(x, 0, z, pal["path"])
            if z != 0:
                clear_box(x, 1, z, x, 3, z)
    path_to_back(z0 - 1, -24, pal)
    fence_yard(-11, 11, -25, z0 - 1, pal, 0, z0 - 1)
    p(0, 1, z0 - 1, "spruce_fence_gate[facing=south,open=true]")
    well(-7, -18, pal)
    # Smith / wheelwright corner
    p(8, 1, -18, "anvil[facing=east]")
    p(9, 1, -18, "stonecutter[facing=south]")
    p(8, 1, -19, "smithing_table")
    p(9, 1, -20, "furnace[facing=west,lit=true]")
    haystack(-9, -20)
    lantern_post(-9, 3, pal)
    lantern_post(9, 3, pal)
    meta.update(door=(-3, 1, 0), stairs=(x1 - 1, 1, -2), back=(0, 1, -18),
                size=(x0 - 1, x1 + 1, z0, -26), ridge=19, wagon=(4, 1, 1))


def inn_lv5(pal):
    fill_ground(-14, 14, -30, 7, pal)
    # Gatehouse
    framed_box(-4, 4, -3, 0, 1, 2, pal, jetty=0)
    gable_roof(-4, 4, -3, 0, 12, pal, 1)
    wagon_arch(0, 0, pal, 3, 4)
    wagon_arch(0, -3, pal, 3, 4)
    # Front court arcade
    for x in I(-10, 10):
        if abs(x) > 2:
            post(x, 1, 3, 4, "stone_bricks")
            p(x, 4, 3, pal["beam"])
    # West guest wing
    framed_box(-13, -6, -16, -6, 1, 2, pal, jetty=1)
    gable_roof(-13, -6, -16, -6, 12, pal, 1)
    cut_opening(-9, 1, -6, 1, 3)
    door(-9, 1, -6, 0, pal["door"])
    # East warehouse / stables
    framed_box(6, 13, -16, -6, 1, 2, pal, jetty=0)
    eaves_roof(6, 13, -16, -6, 12, pal, 1)
    stall_row(7, 12, -14, -8, pal, 4)
    # Rear hall
    framed_box(-6, 6, -26, -18, 1, 2, pal, jetty=0)
    gable_roof(-6, 6, -26, -18, 12, pal, 1)
    cut_opening(0, 1, -18, 1, 3)
    door(0, 1, -18, 0, pal["door"])
    # Watch tower
    for y in I(1, 20):
        for x, z in ((11, -2), (13, -2), (11, 0), (13, 0)):
            p(x, y, z, "stone_bricks" if y < 10 else pal["beam"] if y % 5 == 0 else pal["fill"])
    box(11, 0, -2, 13, 0, 0, "stone_bricks")
    gable_roof(11, 13, -2, 0, 21, pal, 1)
    p(12, 18, -1, "gold_block")
    p(12, 17, -1, "lantern[hanging=true]")
    p(12, 23, -1, pal["beam"])
    p(12, 24, -1, "red_banner[rotation=0]")
    # Interiors
    p(-11, 1, -10, "lectern[facing=south,has_book=true]")
    bar_counter(-11, -8, 1, -8, pal)
    bed(-11, 7, -14, "north", "brown")
    bed(-8, 7, -14, "north", "white")
    stairs_run(-7, 1, -8, pal, "north", 6)
    clear_box(-7, 6, -8, -7, 6, -13)
    p(8, 1, -10, "chest[facing=south]")
    barrel(9, 1, -10)
    p(-4, 1, -22, "anvil[facing=south]")
    p(-3, 1, -22, "stonecutter[facing=east]")
    table_set(3, 1, -22, pal)
    # Courts
    well(-2, -10, pal)
    well(3, -20, pal)
    path_to_back(-4, -28, pal)
    for z in I(-28, 1):
        for x in (-1, 0, 1):
            p(x, 0, z, pal["path"])
            if z not in (0, -3, -18):
                clear_box(x, 1, z, x, 3, z)
    fence_yard(-13, 13, -29, -4, pal, 0, -29)
    p(0, 1, -29, "spruce_fence_gate[facing=north,open=true]")
    lantern_post(-11, 4, pal)
    lantern_post(11, 4, pal)
    p(-3, 8, 1, "orange_banner[rotation=8]")
    p(3, 8, 1, "brown_banner[rotation=8]")
    haystack(8, -20)
    # Guest door for walk check: the gatehouse arch is the street entrance.
    meta.update(door=(0, 1, 0), stairs=(-7, 1, -8), back=(0, 1, -20),
                size=(-14, 14, 0, -30), ridge=24, wagon=(0, 1, 1), open_entry=True)


def build_item(item):
    B.clear()
    meta.clear()
    seed_for(item)
    pal = pal_of(item["style"], item["level"])
    if item["line"] == "tavern":
        if item["level"] == 1:
            tavern_lv1(pal)
        elif item["level"] == 2:
            tavern_lv2(pal)
        elif item["level"] == 3:
            tavern_lv3(pal, item["style"])
        elif item["level"] == 4:
            tavern_lv4(pal)
        else:
            tavern_lv5(pal)
    else:
        {1: inn_lv1, 2: inn_lv2, 3: inn_lv3, 4: inn_lv4, 5: inn_lv5}[item["level"]](pal)
    # Repair connectivity of fences/stairs and drop illegal leftovers.
    stitch(pal)
    connect(B, verbose=False)
    clear_walk()
    restore_door(pal)
    sanitize()
    return pal


def restore_door(pal):
    door_pos = meta.get("door")
    if not door_pos or meta.get("open_entry"):
        return
    x, _, z = door_pos
    facing = 0
    door(x, 1, z, facing, pal["door"])
    p(x, 3, z, pal["glass"])
    p(x, 4, z, pal["beam"])


def components():
    todo = set(B)
    groups = []
    while todo:
        start = todo.pop()
        q = [start]
        for x, y, z in q:
            for n in ((x - 1, y, z), (x + 1, y, z), (x, y - 1, z),
                      (x, y + 1, z), (x, y, z - 1), (x, y, z + 1)):
                if n in todo:
                    todo.remove(n)
                    q.append(n)
        groups.append(q)
    groups.sort(key=len, reverse=True)
    return groups


def stitch(pal):
    """Drop a support under any floating roof, lamp or sign so the plan stays one piece."""
    support = pal["beam"] if pal["beam"] in REG else "spruce_planks"
    for _ in range(8):
        groups = components()
        if len(groups) == 1:
            return
        main = set(groups[0])
        changed = False
        for group in groups[1:]:
            for x, y, z in group:
                # Prefer hanging from a beam above, then drop a post to the mass below.
                yy = y + 1
                hung = False
                while yy <= y + 4 and (x, yy, z) not in B:
                    yy += 1
                if (x, yy, z) in main:
                    for t in I(y + 1, yy - 1):
                        p(x, t, z, "chain")
                        changed = True
                    hung = True
                if hung:
                    continue
                yy = y - 1
                while yy >= -1 and (x, yy, z) not in B:
                    p(x, yy, z, support if yy > 0 else pal["plinth"])
                    changed = True
                    yy -= 1
                if (x, yy, z) in main or yy < 0:
                    break
            if not changed:
                # Last resort: bridge sideways to the main mass.
                x, y, z = group[0]
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + dx, y, z + dz) in main:
                        p(x, y, z, B[(x, y, z)])
                        break
        if not changed:
            break


def clear_walk():
    door = meta.get("door", (0, 1, 0))
    dx, _, dz = door
    for z in I(1, 4):
        clear_box(dx, 1, z, dx, 2, z)
    if dz <= 0:
        clear_box(dx, 1, dz - 1, dx, 2, dz - 1)
    if meta.get("back"):
        bx, _, bz = meta["back"]
        clear_box(bx, 1, bz, bx, 2, bz)
    if meta.get("wagon"):
        wx, _, wz = meta["wagon"]
        clear_box(wx, 1, wz, wx, 3, wz)
        clear_box(wx, 1, 0, wx, 3, 0)


def sanitize():
    bad = []
    for pos, k in list(B.items()):
        base, _, args = k.partition("[")
        if base not in REG:
            bad.append((pos, k, "unknown"))
            continue
        seen = set()
        ok = True
        for prop in args.rstrip("]").split(",") if args else []:
            if not prop:
                continue
            a, _, b = prop.partition("=")
            if a in seen or b not in REG[base].get(a, []):
                ok = False
                break
            seen.add(a)
        if not ok:
            bad.append((pos, k, "state"))
    if bad:
        raise ValueError("非法方块状态: " + "; ".join(f"{p} {k} {why}" for p, k, why in bad[:12]))


def export_plan(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    txt = "".join(f"{x} {y} {z} minecraft:{B[x, y, z]}\n"
                  for x, y, z in sorted(B, key=lambda a: (a[1], a[2], a[0])))
    path.write_text(txt, "utf8")
    xs = [p[0] for p in B]
    ys = [p[1] for p in B]
    zs = [p[2] for p in B]
    return dict(blocks=len(B),
                dims=(max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, max(zs) - min(zs) + 1),
                bounds=((min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))))


def walkable_at(x, y, z):
    floor = B.get((x, y - 1, z), "")
    if not solid_floor(floor) and "_stairs" not in floor and "_slab" not in floor:
        # Allow standing on ground y=0 with feet at y=1
        if not (y == 1 and solid_floor(B.get((x, 0, z), ""))):
            return False
    for dy in (0, 1):
        k = B.get((x, y + dy, z), "")
        if not k:
            continue
        base = k.split("[")[0]
        if base.endswith("_door") or base.endswith("_fence_gate") or "carpet" in base:
            continue
        if base.endswith("_stairs") or base.endswith("_slab"):
            continue
        return False
    return True


def walk_check(start, goal):
    from collections import deque
    q = deque([start])
    seen = {start}
    while q:
        x, y, z = q.popleft()
        if (x, y, z) == goal or (abs(x - goal[0]) + abs(z - goal[2]) <= 1 and abs(y - goal[1]) <= 1):
            return True
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1):
                n = (x + dx, y + dy, z + dz)
                if n in seen:
                    continue
                if abs(n[0]) > 40 or abs(n[2]) > 40 or not (-2 <= n[1] <= 20):
                    continue
                if walkable_at(*n):
                    seen.add(n)
                    q.append(n)
    return False


def clearance_boxes(item):
    door = meta.get("door", (0, 1, 0))
    dx, dy, dz = door
    boxes = []
    # Street approach
    boxes.append((dx, 1, 1, dx, 2, 4))
    # Inside the door
    boxes.append((dx, 1, dz - 1, dx, 2, dz - 1))
    if meta.get("stairs"):
        sx, sy, sz = meta["stairs"]
        boxes.append((sx, sy + 1, sz, sx, sy + 2, sz))
    if meta.get("back"):
        bx, by, bz = meta["back"]
        boxes.append((bx, 1, bz, bx, 2, bz))
    if meta.get("wagon"):
        wx, wy, wz = meta["wagon"]
        boxes.append((wx, 1, wz, wx, 3, wz))
    return boxes


def generate_all(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    reports = []
    for item in CATALOG:
        build_item(item)
        plan = out_dir / (item["file"] + ".plan")
        if plan.exists():
            plan.unlink()
        info = export_plan(plan)
        start = (0, 1, 4)
        goal = meta.get("door", (0, 1, 0))
        # For recessed doors, walk to the street opening then inside.
        reached = walk_check(start, (goal[0], 1, 1)) or walk_check(start, goal)
        if meta.get("open_entry"):
            reached = walk_check((0, 1, 4), (0, 1, -1))
        reports.append({**item, **info, "door": meta.get("door"),
                        "walk": reached, "clear": clearance_boxes(item),
                        "meta": dict(meta)})
        print(f"{item['file']}: {info['blocks']} blocks, dims {info['dims']}, "
              f"door {meta.get('door')}, walk {reached}")
        if not reached:
            print("  WARNING: street-to-door walk failed", start, goal)
    (out_dir / "upgrade_report.json").write_text(
        json.dumps(reports, ensure_ascii=False, indent=2), "utf8")
    return reports


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("work/upgrades")
    generate_all(out)


if __name__ == "__main__":
    main()
