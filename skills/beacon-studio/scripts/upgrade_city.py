"""Architectural overhaul of Beacon Studio upgrade taverns and inns.

South (+Z) faces the street. Door-front pavement is the plot anchor.
Python 3.10+ standard library only. Deterministic seeds. Do not run with -O.
"""
from pathlib import Path
from random import Random
from collections import deque
import gzip
import hashlib
import json
import sys

from fantasy import B, I, az, box, door, hang, leaves, p, post, slab, stair
from town_joints import connect

SKILL = Path(__file__).resolve().parent.parent
REG = json.loads((SKILL / "assets/states.json").read_text("utf8"))
MODS = json.loads((SKILL / "assets/mod_blocks_1211.json").read_text("utf8"))
MOD_PROPS = {b["id"]: b.get("properties") or {} for b in MODS["blocks"]}
S = (-1, 1)
STOREY = 6

FRANK = dict(
    beam="stripped_dark_oak_wood", post="dark_oak_log", fill="mushroom_stem",
    plaster="white_terracotta", plinth="cobblestone", plinth2="tuff",
    floor="spruce_planks", floor2="dark_oak_planks", roof="brick",
    roof_stair="brick", ridge="polished_granite", trim="dark_oak",
    door="spruce", glass="brown_stained_glass", shutter="spruce_trapdoor",
    fence="spruce_fence", stair="spruce", chimney="bricks", path="cobblestone",
    yard="grass_block", dirt="coarse_dirt", clay="mud_bricks", thatch="hay_block",
    accent="orange_terracotta", weather="mud_bricks",
)
SILVER = dict(FRANK, beam="stripped_spruce_wood", post="spruce_log", fill="calcite",
              plaster="calcite", plinth="tuff_bricks", roof="deepslate_tile",
              roof_stair="deepslate_tile", ridge="polished_deepslate", trim="spruce",
              glass="light_gray_stained_glass", chimney="tuff_bricks", path="andesite",
              accent="cyan_terracotta", weather="cobbled_deepslate")
JIANGNAN = dict(FRANK, fill="white_terracotta", plaster="calcite", plinth="stone_bricks",
                plinth2="andesite", roof="deepslate_tile", roof_stair="deepslate_tile",
                ridge="polished_deepslate", door="dark_oak", shutter="dark_oak_trapdoor",
                fence="dark_oak_fence", stair="dark_oak", path="stone_bricks", yard="moss_block",
                accent="cyan_terracotta", weather="cobbled_deepslate")
PORT = dict(FRANK, beam="stripped_oak_wood", fill="bricks", plaster="smooth_sandstone",
            plinth="tuff_bricks", plinth2="andesite", roof="deepslate_tile",
            roof_stair="deepslate_tile", ridge="waxed_oxidized_cut_copper",
            door="dark_oak", glass="cyan_stained_glass", shutter="dark_oak_trapdoor",
            path="stone_bricks", accent="waxed_weathered_cut_copper", weather="cobbled_deepslate")
AMBER = dict(FRANK, fill="smooth_sandstone", plaster="sandstone", plinth="cut_sandstone",
             plinth2="sandstone", floor="smooth_sandstone", floor2="sandstone",
             roof="smooth_sandstone", roof_stair="smooth_sandstone", ridge="cut_sandstone",
             door="dark_oak", glass="yellow_stained_glass", shutter="dark_oak_trapdoor",
             stair="smooth_sandstone", chimney="terracotta", path="smooth_sandstone",
             yard="sand", weather="sandstone", accent="orange_glazed_terracotta")
SAKURA = dict(FRANK, fill="white_terracotta", plaster="calcite", plinth="stone_bricks",
              plinth2="andesite", floor2="cherry_planks", roof="deepslate_tile",
              roof_stair="deepslate_tile", ridge="polished_blackstone_bricks", door="cherry",
              shutter="cherry_trapdoor", path="stone_bricks", yard="moss_block",
              accent="red_terracotta", weather="cobbled_deepslate")
STYLES = {"franconian": FRANK, "silver": SILVER, "jiangnan": JIANGNAN,
          "port": PORT, "amber": AMBER, "sakura": SAKURA}

CATALOG = [
    dict(id=60, file="60 酒馆弗兰肯 Lv1 路边酒棚", line="tavern", level=1, style="franconian",
         name="路边酒棚", note="茅顶折坡 · 长桌酒桶与柴堆"),
    dict(id=61, file="61 酒馆弗兰肯 Lv2 村口酒馆", line="tavern", level=2, style="franconian",
         name="村口酒馆", note="石脚抹灰 · 陡坡木瓦与酒桶棚"),
    dict(id=62, file="62 酒馆弗兰肯 Lv3 城镇酒馆", line="tavern", level=3, style="franconian",
         name="城镇酒馆", note="出挑半木构 · 折坡老虎窗与客房"),
    dict(id=63, file="63 酒馆弗兰肯 Lv4 行会酒馆", line="tavern", level=4, style="franconian",
         name="行会酒馆", note="十字屋面 · 门廊雅间与围合酒座"),
    dict(id=64, file="64 酒馆弗兰肯 Lv5 城中大酒馆", line="tavern", level=5, style="franconian",
         name="城中大酒馆", note="院落主楼 · 钟塔酒座与后门通巷"),
    dict(id=65, file="65 驿站弗兰肯 Lv1 路边拴马点", line="inn", level=1, style="franconian",
         name="路边拴马点", note="拴马桩 · 水槽草料与草顶小棚"),
    dict(id=66, file="66 驿站弗兰肯 Lv2 驿亭", line="inn", level=2, style="franconian",
         name="驿亭", note="石脚木构 · 驿卒小屋与两间马棚"),
    dict(id=67, file="67 驿站弗兰肯 Lv3 两层驿站", line="inn", level=3, style="franconian",
         name="两层驿站", note="下厩上客 · 出挑柜台与车棚水井"),
    dict(id=68, file="68 驿站弗兰肯 Lv4 商驿", line="inn", level=4, style="franconian",
         name="商驿", note="通车拱道 · 账房货栈与六间马厩"),
    dict(id=69, file="69 驿站弗兰肯 Lv5 驿站大院", line="inn", level=5, style="franconian",
         name="驿站大院", note="门楼望楼 · 前后两进院与临街拱廊"),
    dict(id=70, file="70 酒馆银桥 Lv3 北境石木", line="tavern", level=3, style="silver",
         name="北境石木酒馆", note="凝灰岩墙脚 · 板岩折坡与侧向货门"),
    dict(id=71, file="71 酒馆江南 Lv3 粉墙黛瓦", line="tavern", level=3, style="jiangnan",
         name="粉墙黛瓦酒馆", note="举折翼角 · 马头墙檐廊与天井"),
    dict(id=72, file="72 酒馆赤帆 Lv3 汉萨砖木", line="tavern", level=3, style="port",
         name="汉萨砖木酒馆", note="阶梯山墙 · 折坡老虎窗与窄深地块"),
    dict(id=73, file="73 酒馆琥珀 Lv3 砂岩拱券", line="tavern", level=3, style="amber",
         name="砂岩拱券酒馆", note="拱券门楣 · 折坡晒台与内院引光"),
    dict(id=74, file="74 酒馆和风 Lv3 入母屋", line="tavern", level=3, style="sakura",
         name="入母屋酒馆", note="入母屋山花 · 宽出檐缘侧与石灯笼"),
]
SANDBOX = dict(id=75, file="75 升级建筑总沙盘", name="升级建筑总沙盘",
               note="三排朝南 · 十五栋返工稿与分区街景")
SANDBOX_MOD = dict(id=76, file="76 升级建筑总沙盘（1.21.1 模组精装版）",
                   name="升级建筑总沙盘（模组精装）",
                   note="同一总沙盘 · 已核验 1.21.1 NeoForge 装饰替换")

rng = Random()
meta = {}
GEOM = {}


def seed_for(item):
    rng.seed(item["id"] * 1009 + 17)


def pal_of(style, level):
    pal = dict(STYLES[style])
    if style == "franconian":
        if level <= 1:
            pal.update(fill="packed_mud", plaster="mud_bricks", plinth="oak_log",
                       roof="hay_block", roof_stair="oak", ridge="oak_planks",
                       floor="oak_planks", path="dirt_path", chimney="cobblestone",
                       weather="packed_mud")
        elif level == 2:
            pal.update(roof="spruce", roof_stair="spruce", ridge="spruce_planks")
        elif level == 3:
            pal.update(roof="brick", roof_stair="brick", ridge="polished_granite")
        elif level == 4:
            pal.update(plinth="stone_bricks", roof="deepslate_tile",
                       roof_stair="deepslate_tile", ridge="polished_deepslate",
                       weather="cobbled_deepslate")
        else:
            pal.update(plinth="stone_bricks", roof="deepslate_tile",
                       roof_stair="deepslate_tile", ridge="waxed_oxidized_cut_copper",
                       accent="waxed_weathered_cut_copper", weather="cobbled_deepslate")
    return pal


def full(name):
    return {
        "brick": "bricks", "deepslate_tile": "deepslate_tiles", "spruce": "spruce_planks",
        "oak": "oak_planks", "dark_oak": "dark_oak_planks", "stone_brick": "stone_bricks",
        "tuff_brick": "tuff_bricks", "mud_brick": "mud_bricks",
        "smooth_sandstone": "smooth_sandstone", "sandstone": "sandstone",
        "waxed_oxidized_cut_copper": "waxed_oxidized_cut_copper", "cherry": "cherry_planks",
        "cobbled_deepslate": "cobbled_deepslate", "polished_granite": "polished_granite",
        "polished_deepslate": "polished_deepslate", "cut_sandstone": "cut_sandstone",
        "polished_blackstone_bricks": "polished_blackstone_bricks",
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


def occupy(x, y, z):
    return (x, y, z) in B


def clear_box(x0, y0, z0, x1, y1, z1):
    for x in I(x0, x1):
        for y in I(y0, y1):
            for z in I(z0, z1):
                p(x, y, z, None)


def weather_pick(pal, near_eave):
    if not near_eave:
        return pal["roof"]
    return pal["weather"] if rng.random() < 0.35 else pal["roof"]


def fill_ground(x0, x1, z0, z1, pal):
    pave = [pal["path"], "cobblestone", "stone_bricks", "andesite", pal["plinth"]]
    pave = [k for k in pave if k in REG]
    for x in I(x0, x1):
        for z in I(z0, z1):
            p(x, -1, z, pal["plinth2"] if pal["plinth2"] in REG else "dirt")
            if z >= 1:
                k = pave[(x * 3 + z * 5) % len(pave)]
                if abs(x) <= 1:
                    k = pal["path"]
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


def barrel(x, y, z, facing="up"):
    p(x, y, z, f"barrel[facing={facing}]")


def table_set(x, y, z, pal):
    p(x, y, z, pal["fence"])
    p(x, y + 1, z, "spruce_pressure_plate")
    name = pal["stair"] if stair_ok(pal["stair"]) else "spruce"
    p(x, y, z + 1, stair(name, 0))
    p(x, y, z - 1, stair(name, 2))
    p(x, y + 1, z, "candle[candles=1,lit=true]" if "candle" in REG else "spruce_pressure_plate")


def bench(x, y, z, pal, facing=0):
    p(x, y, z, stair(pal["stair"] if stair_ok(pal["stair"]) else "spruce", facing))


def flower_box(x, y, z, pal):
    put_slab(x, y, z, pal["trim"] if slab_ok(pal["trim"]) else "spruce", True)
    p(x, y + 1, z, "potted_poppy" if (x + z) % 2 else "potted_azure_bluet")


def hanging_sign(x, y, z, pal):
    p(x, y, z, pal["beam"])
    p(x, y, z + 1, pal["beam"])
    p(x, y - 1, z + 1, "chain")
    p(x, y - 2, z + 1, "spruce_hanging_sign[rotation=0,attached=true]")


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
    axis = pal["post"] + "[axis=x]" if pal["post"].endswith("log") else pal["post"]
    for i in range(3):
        p(x + i, 1, z, axis)
        if i != 1:
            p(x + i, 2, z, axis)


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
    box(x - 1, y + 3, z, x + wide + 1, y + 3, z, pal["beam"])


def bar_counter(x0, x1, y, z, pal):
    for x in I(x0, x1):
        p(x, y, z, pal["floor2"] if pal.get("floor2") else pal["floor"])
        put_slab(x, y + 1, z, pal["trim"] if slab_ok(pal["trim"]) else "spruce")
    barrel(x0, y, z - 1, "south")
    barrel(x1, y, z - 1, "south")
    p((x0 + x1) // 2, y + 1, z - 1, "brewing_stand")
    for x in I(x0, x1):
        p(x, y, z + 1, stair(pal["stair"] if stair_ok(pal["stair"]) else "spruce", 2))


def guest_room(x0, x1, z0, z1, y, pal, color="red"):
    bed(x0 + 1, y, z0 + 1, "north", color)
    p(x1 - 1, y, z1 - 1, "chest[facing=south]")
    p(x1 - 1, y + 1, z1 - 1, "lantern")
    p(x0 + 1, y, z1 - 1, pal["fence"])
    p(x0 + 1, y + 1, z1 - 1, "spruce_pressure_plate")


def stairs_run(x, y, z, pal, facing="north", steps=6):
    dx, dz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[facing]
    face = {"south": 0, "west": 1, "north": 2, "east": 3}[facing]
    name = pal["stair"] if stair_ok(pal["stair"]) else "spruce"
    for i in range(steps):
        sx, sz = x + dx * i, z + dz * i
        sy = y + i
        p(sx, sy, sz, stair(name, face))
        clear_box(sx, sy + 1, sz, sx, sy + 2, sz)
        if not occupy(sx, sy - 1, sz):
            p(sx, sy - 1, sz, pal["floor"])
    lx, lz = x + dx * steps, z + dz * steps
    p(lx, y + steps - 1, lz, pal["floor"])
    return (x, y, z)


def oak_tree(x, z, h=6, kind="oak"):
    log = kind + "_log" if kind + "_log" in REG else "oak_log"
    leaf = kind + "_leaves" if kind + "_leaves" in REG else "oak_leaves"
    post(x, 1, z, h - 2, log)
    for dx in I(-2, 2):
        for dz in I(-2, 2):
            for dy in I(0, 2):
                if abs(dx) + abs(dz) + dy <= 4:
                    pos = (x + dx, h - 2 + dy, z + dz)
                    if pos not in B:
                        p(*pos, leaves(leaf.replace("_leaves", "") if leaf.endswith("_leaves") else kind))


def cart(x, z, pal):
    p(x, 1, z, pal["fence"])
    p(x + 1, 1, z, pal["fence"])
    p(x, 1, z - 1, pal["fence"])
    p(x + 1, 1, z - 1, pal["fence"])
    put_slab(x, 2, z, pal["trim"] if slab_ok(pal["trim"]) else "spruce")
    put_slab(x + 1, 2, z, pal["trim"] if slab_ok(pal["trim"]) else "spruce")
    p(x, 1, z + 1, pal["post"] + "[axis=x]" if pal["post"].endswith("log") else pal["post"])


# --- roofs -----------------------------------------------------------------

def profile_steep(half):
    # Index 0 is the ridge; the last index is the eave.
    return list(reversed([i * 2 for i in range(half + 1)]))


def profile_broken(half):
    ys = [0]
    steep = min(3, max(2, half // 3))
    for i in range(1, half + 1):
        ys.append(ys[-1] + (2 if i <= steep else 1))
    return list(reversed(ys))


def profile_juzhe(half):
    """Concave: shallow at eave, steeper toward the ridge."""
    ys = [0]
    for i in range(1, half + 1):
        t = i / max(half, 1)
        rise = 1 if t < 0.4 else (1 if t < 0.7 else 2)
        if i <= 2:
            rise = 0 if i == 1 else 1
        ys.append(ys[-1] + rise)
    if ys[-1] < 5:
        ys[-1] = 5
    # Index 0 is the ridge; the last index is the eave.
    return list(reversed(ys))


def roof_tile(pal, i, half):
    near = i >= max(0, half - 2)
    name = weather_pick(pal, near)
    return name


def roof_mass(pal):
    tile = pal["roof"]
    if tile == "hay_block":
        return "hay_block"
    return full(tile) if full(tile) in REG else pal["beam"]


def close_gable(x0, x1, z, eave, pal, axis="z", cx=None, cz=None, prof=None, outward=1):
    """Fill the gable triangle so the interior is not visible from outside."""
    fill = pal["plaster"] if pal.get("plaster") in REG else pal["fill"]
    beam = pal["beam"]
    if axis == "z":
        cx = (x0 + x1) // 2 if cx is None else cx
        half = len(prof) - 1
        for i, yoff in enumerate(prof):
            y_top = eave + yoff
            xs = (cx,) if i == 0 else (cx - i, cx + i)
            for x in xs:
                if not (x0 - 1 <= x <= x1 + 1):
                    continue
                for t in I(eave, max(eave, y_top - 1)):
                    edge = i >= half - 1 or t == eave or x in (x0, x1, cx)
                    p(x, t, z, beam if edge else fill)
        # small gable window, then reseal around it
        # timber frame on the closed gable
        for x in I(x0, x1):
            if (x - x0) % 3 == 0:
                for t in I(eave, eave + max(2, prof[-1] - 2)):
                    if occupy(x, t, z) and "glass" not in B.get((x, t, z), ""):
                        p(x, t, z, beam)
        if x1 - x0 >= 6 and prof[-1] >= 4:
            p(cx, eave + 1, z, pal["glass"])
            p(cx, eave + 2, z, pal["glass"])
            p(cx, eave + 3, z, beam)
        # bargeboards one block beyond the gable
        zo = z + outward
        for i, yoff in enumerate(prof):
            y = eave + yoff
            for s in ((0,) if i == 0 else S):
                x = cx + s * i
                put_stair(x, y, zo, pal["trim"] if stair_ok(pal["trim"]) else pal["roof_stair"],
                          0 if outward > 0 else 2)
    else:
        cz = (z0 + z1) // 2 if cz is None else cz


def gable_roof(x0, x1, z0, z1, eave, pal, overhang=2, kind="broken", gable_over=1):
    """Ridge along Z. Closed timber gables, solid pitch, ridge cap, overhanging eaves."""
    xa, xb = x0 - overhang, x1 + overhang
    za, zb = z0 - gable_over, z1 + gable_over
    cx = (x0 + x1) // 2
    half = max(cx - xa, xb - cx)
    prof = {"steep": profile_steep, "broken": profile_broken, "juzhe": profile_juzhe}[kind](half)
    st, ridge, trim = pal["roof_stair"], pal["ridge"], pal["trim"]
    mass = roof_mass(pal)
    thatch = pal["roof"] == "hay_block"
    for z in I(za, zb):
        for i, yoff in enumerate(prof):
            y = eave + yoff
            for s in ((0,) if i == 0 else S):
                x = cx + s * i
                if not (xa <= x <= xb):
                    continue
                tile = roof_tile(pal, i, half)
                if i == 0:
                    p(x, y, z, full(ridge) if full(ridge) in REG else pal["beam"])
                    put_slab(x, y + 1, z, ridge if slab_ok(ridge) else st)
                    p(x, y + 2, z, pal["beam"])
                elif thatch:
                    p(x, y, z, "hay_block[axis=z]")
                    if y - 1 >= eave:
                        p(x, y - 1, z, "hay_block[axis=z]")
                else:
                    face = 3 if s > 0 else 1
                    stair_name = st if tile == pal["roof"] else (tile if stair_ok(tile) else st)
                    put_stair(x, y, z, stair_name, face)
                    # solid mass under the slope so the roof reads as a pitch, not a hollow stair
                    for t in I(eave, y - 1):
                        if not occupy(x, t, z) or "glass" in B.get((x, t, z), ""):
                            p(x, t, z, mass if tile == pal["roof"] else full(tile))
                if i == half:
                    # eave lip and bracket
                    put_stair(x + s, eave - 1, z, trim if stair_ok(trim) else "oak", 3 if s > 0 else 1, True)
                    p(x, eave - 1, z, pal["beam"])
                    if (z - za) % 2 == 0:
                        p(x, eave - 2, z, pal["fence"])
    # close both gable walls on the wall plane, not only the roof tip
    close_gable(x0, x1, z1, eave, pal, "z", cx, None, prof, 1)
    close_gable(x0, x1, z0, eave, pal, "z", cx, None, prof, -1)
    # ridge terminals
    p(cx, eave + prof[0] + 2, za, pal["beam"])
    p(cx, eave + prof[0] + 2, zb, pal["beam"])
    put_stair(cx, eave + prof[0] + 2, zb + 1, trim if stair_ok(trim) else st, 0)
    put_stair(cx, eave + prof[0] + 2, za - 1, trim if stair_ok(trim) else st, 2)
    GEOM["roof"] = dict(kind=kind, eave=eave, rise=prof[-1], half=half, profile=prof, axis="z")
    return eave + prof[-1]


def eaves_roof(x0, x1, z0, z1, eave, pal, overhang=2, kind="broken"):
    """Ridge along X, eaves face the street. Side gables are closed."""
    za, zb = z0 - overhang, z1 + overhang
    xa, xb = x0 - 1, x1 + 1
    cz = (z0 + z1) // 2
    half = max(cz - za, zb - cz)
    prof = {"steep": profile_steep, "broken": profile_broken, "juzhe": profile_juzhe}[kind](half)
    st, ridge, trim = pal["roof_stair"], pal["ridge"], pal["trim"]
    mass = roof_mass(pal)
    for x in I(xa, xb):
        for i, yoff in enumerate(prof):
            y = eave + yoff
            for s in ((0,) if i == 0 else S):
                z = cz + s * i
                if not (za <= z <= zb):
                    continue
                tile = roof_tile(pal, i, half)
                if i == 0:
                    p(x, y, z, full(ridge) if full(ridge) in REG else pal["beam"])
                    put_slab(x, y + 1, z, ridge if slab_ok(ridge) else st)
                    if kind != "juzhe":
                        p(x, y + 2, z, pal["beam"])
                else:
                    face = 0 if s > 0 else 2
                    stair_name = st if tile == pal["roof"] else (tile if stair_ok(tile) else st)
                    if kind == "juzhe" and i <= 2:
                        put_slab(x, y, z, pal["roof"] if slab_ok(pal["roof"]) else st, i == 1)
                        if y - 1 >= eave:
                            p(x, y - 1, z, mass)
                    else:
                        put_stair(x, y, z, stair_name, face)
                        for t in I(eave, y - 1):
                            p(x, t, z, mass)
                if i == half:
                    put_stair(x, eave - 1, z + s, trim if stair_ok(trim) else "oak", 0 if s > 0 else 2, True)
                    p(x, eave - 1, z, pal["beam"])
                    if (x - xa) % 2 == 0:
                        p(x, eave - 2, z, pal["fence"])
    # close side gables
    fill = pal["plaster"] if pal.get("plaster") in REG else pal["fill"]
    for x, outward in ((x0, -1), (x1, 1)):
        for i, yoff in enumerate(prof):
            y_top = eave + yoff
            zs = (cz,) if i == 0 else (cz - i, cz + i)
            for z in zs:
                if z0 <= z <= z1:
                    for t in I(eave, max(eave, y_top - 1)):
                        p(x, t, z, pal["beam"] if t == eave or i >= half - 1 else fill)
        if x1 - x0 >= 6:
            p(x, eave + 1, cz, pal["glass"])
            p(x, eave + 2, cz, pal["glass"])
    GEOM["roof"] = dict(kind=kind, eave=eave, rise=prof[-1], half=half, profile=prof, axis="x")
    return eave + prof[-1]


def hip_roof(x0, x1, z0, z1, eave, pal, overhang=2, kind="broken"):
    """Hipped roof: slopes rise on all four sides to a short ridge."""
    xa, xb = x0 - overhang, x1 + overhang
    za, zb = z0 - overhang, z1 + overhang
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    half = max(cx - xa, xb - cx, cz - za, zb - cz)
    prof = {"steep": profile_steep, "broken": profile_broken, "juzhe": profile_juzhe}[kind](half)
    st = pal["roof_stair"]
    mass = roof_mass(pal)
    for x in I(xa, xb):
        for z in I(za, zb):
            edge = min(x - xa, xb - x, z - za, zb - z)
            i = min(edge, half)
            y = eave + prof[len(prof) - 1 - i]
            if edge == 0:
                face = 0 if z == zb else 2 if z == za else (3 if x == xb else 1)
                put_stair(x, y, z, st, face)
            else:
                p(x, y, z, mass)
            for t in I(eave, y - 1):
                p(x, t, z, mass)
            if edge == 0 and (x + z) % 2 == 0:
                p(x, eave - 1, z, pal["fence"])
    # short ridge
    if (x1 - x0) >= (z1 - z0):
        for x in I(cx - 1, cx + 1):
            p(x, eave + prof[-1] + 1, cz, pal["beam"])
    else:
        for z in I(cz - 1, cz + 1):
            p(cx, eave + prof[-1] + 1, z, pal["beam"])
    GEOM["roof"] = dict(kind="hip-" + kind, eave=eave, rise=prof[-1], half=half, profile=prof, axis="hip")
    return eave + prof[-1]


def skirt_roof(x0, x1, z0, z1, y, pal):
    for x in I(x0 - 2, x1 + 2):
        put_stair(x, y, z1 + 2, pal["roof_stair"], 0)
        put_stair(x, y, z0 - 2, pal["roof_stair"], 2)
        put_slab(x, y - 1, z1 + 2, pal["trim"] if slab_ok(pal["trim"]) else "spruce", True)
        p(x, y - 1, z1 + 1, pal["beam"])
    for z in I(z0 - 1, z1 + 1):
        put_stair(x0 - 2, y, z, pal["roof_stair"], 1)
        put_stair(x1 + 2, y, z, pal["roof_stair"], 3)


def dormer(x, z, eave, pal, facing="south"):
    """3-wide gabled dormer that breaks the main slope."""
    dz = 1 if facing == "south" else -1
    fill = pal["plaster"] if pal.get("plaster") in REG else pal["fill"]
    for i in S:
        for y in I(eave, eave + 3):
            p(x + i, y, z, pal["beam"])
            p(x + i, y, z + dz, pal["beam"] if y == eave + 3 else fill)
        put_stair(x + i, eave + 4, z, pal["roof_stair"], 3 if i > 0 else 1)
        put_stair(x + i, eave + 4, z + dz, pal["roof_stair"], 0 if facing == "south" else 2)
    p(x, eave + 1, z + dz, pal["glass"])
    p(x, eave + 2, z + dz, pal["glass"])
    p(x, eave + 3, z + dz, pal["beam"])
    p(x, eave + 5, z, pal["beam"])
    put_slab(x, eave + 5, z + dz, pal["roof"] if slab_ok(pal["roof"]) else pal["roof_stair"])
    put_slab(x, eave, z + dz, pal["trim"] if slab_ok(pal["trim"]) else "spruce", True)


def flying_eaves(x0, x1, z0, z1, eave, pal):
    """Upturn the four eave corners."""
    corners = ((x0, z0, -1, -1), (x1, z0, 1, -1), (x0, z1, -1, 1), (x1, z1, 1, 1))
    for x, z, sx, sz in corners:
        put_slab(x + sx, eave, z + sz, pal["roof_stair"] if slab_ok(pal["roof_stair"]) else "deepslate_tile")
        put_stair(x + sx, eave + 1, z + sz, pal["roof_stair"], 0 if sz > 0 else 2)
        put_stair(x + 2 * sx, eave + 1, z + 2 * sz, pal["roof_stair"], 3 if sx > 0 else 1)
        p(x + 2 * sx, eave + 2, z + 2 * sz, "deepslate_tile_stairs[facing=south,half=bottom]" if sz > 0 else "deepslate_tile_stairs[facing=north,half=bottom]")
        put_stair(x + 2 * sx, eave + 2, z + 2 * sz, pal["roof_stair"], 0 if sz > 0 else 2)


def horse_wall(x, z0, z1, y0, pal, outward):
    """Thin white stepped horse-head wall sitting on the side wall, capped with dark tile."""
    mid = (z0 + z1) // 2
    span = max(1, (z1 - z0) // 2)
    for z in I(z0, z1):
        dist = abs(z - mid)
        # three steps: high in the middle, stepping down toward the eaves
        if dist <= max(1, span // 3):
            step = 3
        elif dist <= max(2, (2 * span) // 3):
            step = 2
        else:
            step = 1
        # Local roof height: eaves are lower, ridge is higher. Wall must clear the roof.
        roof_y = y0 + (2 if dist > span // 2 else 0)
        h = max(y0 + step, roof_y + step)
        for y in I(y0 - 3, h):
            p(x, y, z, "white_terracotta")
        # dark tile cap
        put_slab(x, h + 1, z, "deepslate_tile")
        p(x, h, z, "polished_deepslate")
        # small upturned end
        if z in (z0, z1):
            put_stair(x, h + 1, z, "deepslate_tile", 2 if z == z0 else 0)


def irimoya_roof(x0, x1, z0, z1, eave, pal, overhang=3):
    """Hip-and-gable: flared lower hip, then a closed upper gable roof."""
    xa, xb = x0 - overhang, x1 + overhang
    za, zb = z0 - overhang, z1 + overhang
    cx = (x0 + x1) // 2
    st = pal["roof_stair"]
    mass = roof_mass(pal)
    # Lower hip rises four courses and stays connected to the walls.
    hip_prof = [0, 1, 2, 4, 6]
    for x in I(xa, xb):
        for z in I(za, zb):
            edge = min(x - xa, xb - x, z - za, zb - z)
            i = min(edge, 4)
            y = eave + hip_prof[i]
            if edge <= 4:
                if edge == 0:
                    face = 0 if z == zb else 2 if z == za else (3 if x == xb else 1)
                    put_stair(x, y, z, st, face)
                elif edge < 4:
                    put_stair(x, y, z, st, 0 if z > (za + zb) // 2 else 2 if z < (za + zb) // 2 else (3 if x > cx else 1))
                else:
                    p(x, y, z, mass)
            else:
                p(x, eave + 6, z, mass)
            top = y if edge <= 4 else eave + 6
            for t in I(eave, top - 1):
                if t >= eave:
                    p(x, t, z, mass)
            if edge == 0 and (x + z) % 2 == 0:
                p(x, eave - 1, z, pal["fence"])
                p(x, eave - 2, z, pal["fence"])
    # Upper gable sits on the hip deck, inset from the eaves.
    ux0, ux1 = x0 + 1, x1 - 1
    uz0, uz1 = z0 + 2, z1 - 1
    half = max(3, (ux1 - ux0) // 2)
    prof = profile_broken(half)
    base = eave + 7
    fill = pal["plaster"] if pal.get("plaster") in REG else "white_terracotta"
    for z in I(uz0, uz1):
        for i, yoff in enumerate(prof):
            y = base + yoff
            for s in ((0,) if i == 0 else S):
                x = cx + s * i
                if not (ux0 - 1 <= x <= ux1 + 1):
                    continue
                if i == 0:
                    p(x, y, z, full(pal["ridge"]) if full(pal["ridge"]) in REG else pal["beam"])
                    put_slab(x, y + 1, z, "deepslate_tile")
                    if z % 3 == 0:
                        p(x, y + 2, z, pal["post"] + "[axis=x]" if pal["post"].endswith("log") else pal["beam"])
                else:
                    put_stair(x, y, z, st, 3 if s > 0 else 1)
                    for t in I(base, y - 1):
                        p(x, t, z, mass)
    # closed triangular gables, including the ridge column
    for z, outward in ((uz1, 1), (uz0, -1)):
        ridge_y = base + prof[0]
        for x in I(cx - half, cx + half):
            # roof height at this x is the slope; fill everything under it
            i = abs(x - cx)
            y_top = base + prof[min(i, len(prof) - 1)]
            for t in I(base, y_top):
                edge = x in (cx - half, cx + half) or t == base or i >= half - 1
                p(x, t, z, pal["beam"] if edge else fill)
        p(cx, base + 1, z, pal["glass"])
        p(cx, base + 2, z, pal["glass"])
        for t in I(base + 3, ridge_y):
            p(cx, t, z, fill)
        for i, yoff in enumerate(prof):
            y = base + yoff
            for s in ((0,) if i == 0 else S):
                put_stair(cx + s * i, y, z + outward, pal["trim"] if stair_ok(pal["trim"]) else st,
                          0 if outward > 0 else 2)
    GEOM["roof"] = dict(kind="irimoya", eave=eave, rise=7 + prof[-1], half=half,
                        profile=hip_prof + [7 + v for v in prof], axis="z")
    return base + prof[-1] + 1


# --- facades ---------------------------------------------------------------

def wall_block(pal, storey, y, yb, post=False, beam=False):
    if storey == 0 and y <= yb + 1:
        return pal["plinth"] if pal["plinth"] in REG else pal["post"]
    if post:
        return pal["post"]
    if beam:
        return pal["beam"]
    return pal["fill"]


def framed_shell(x0, x1, z0, z1, storeys, pal, jetty=0, style="franconian"):
    for s in range(storeys + 1):
        y = 0 if s == 0 else s * STOREY
        j = jetty if s >= 1 else 0
        xa = x0 - (1 if s >= 1 and jetty else 0)
        xb = x1 + (1 if s >= 1 and jetty else 0)
        box(xa, y, z0, xb, y, z1 + j, pal["floor"])
    for s in range(storeys):
        yb = 1 + s * STOREY
        yt = yb + STOREY - 1
        j = jetty if s >= 1 else 0
        xa = x0 - (1 if s >= 1 and jetty else 0)
        xb = x1 + (1 if s >= 1 and jetty else 0)
        zb = z1 + j
        posts = {xa, xb} | {x for x in I(xa, xb) if (x - xa) % 3 == 0}
        for x in I(xa, xb):
            for y in I(yb, yt):
                k = wall_block(pal, s, y, yb, x in posts, y == yt)
                p(x, y, zb, k)
                p(x, y, z0, k)
        for z in I(z0, zb):
            for y in I(yb, yt):
                for x in (xa, xb):
                    k = wall_block(pal, s, y, yb, z in (z0, zb) or (z - z0) % 3 == 0, y == yt)
                    p(x, y, z, k)
        if s >= 1:
            brace_bay(xa + 1, yb + 1, zb, pal)
            if xb - xa >= 8:
                brace_bay(xb - 4, yb + 1, zb, pal)
        if s >= 1 and jetty:
            for x in I(xa, xb):
                put_stair(x, yb - 1, zb + 1, pal["trim"] if stair_ok(pal["trim"]) else "spruce", 0, True)
                p(x, yb - 1, zb, pal["beam"])
                if (x - xa) % 2 == 0:
                    put_stair(x, yb - 1, z1, pal["trim"] if stair_ok(pal["trim"]) else "spruce", 2, True)
        # Plane +1 plinth already in wall; push plinth out one block.
        if s == 0:
            for x in I(x0, x1):
                p(x, 1, z1 + 1, pal["plinth"] if pal["plinth"] in REG else pal["post"])
            for z in I(z0, z1):
                p(x0 - 1, 1, z, pal["plinth"] if pal["plinth"] in REG else pal["post"])
                p(x1 + 1, 1, z, pal["plinth"] if pal["plinth"] in REG else pal["post"])
    GEOM["walls"] = dict(x0=x0, x1=x1, z0=z0, z1=z1, storeys=storeys, jetty=jetty)
    return 1 + storeys * STOREY


def brace_bay(x, y, z, pal, width=3, height=4):
    for i in range(min(width, height)):
        p(x + i, y + i, z, pal["beam"])
        p(x + width - 1 - i, y + i, z, pal["beam"])


def window_deep(x, y, z, pal, facing="south", h=2, street=True):
    dx, dz = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[facing]
    # Plane 0: glass recessed one block.
    for t in range(h):
        p(x - dx, y + t, z - dz, pal["glass"])
        p(x, y + t, z, None)
    # Plane +1: frame
    for t in range(h):
        p(x + dx * 0, y + t, z, pal["beam"] if t == 0 else pal["post"])
    p(x, y + h, z, pal["beam"])
    p(x, y - 1, z, pal["plinth"] if pal["plinth"] in REG else pal["beam"])
    # Plane +2: sill, flower box, open shutters, canopy
    put_slab(x + dx, y - 1, z + dz, pal["trim"] if slab_ok(pal["trim"]) else "spruce", True)
    if street:
        flower_box(x + dx, y - 1, z + dz, pal)
        trap = pal["shutter"]
        p(x + dx, y, z + dz, f"{trap}[facing={facing},open=true,half=bottom]")
        if h > 1:
            p(x + dx, y + 1, z + dz, f"{trap}[facing={facing},open=true,half=top]")
        put_stair(x + dx, y + h, z + dz, pal["roof_stair"] if stair_ok(pal["roof_stair"]) else pal["trim"],
                  {"south": 0, "west": 1, "north": 2, "east": 3}[facing])


def place_entry(x, z_wall, pal, tall=False, recessed=True):
    z = z_wall - 1 if recessed else z_wall
    h = 3 if tall else 2
    clear_box(x, 1, z, x, h, z_wall)
    door(x, 1, z, 0, pal["door"])
    if tall:
        p(x, 3, z, pal["glass"])
    p(x - 1, 1, z_wall, pal["post"])
    p(x + 1, 1, z_wall, pal["post"])
    p(x - 1, 2, z_wall, pal["post"])
    p(x + 1, 2, z_wall, pal["post"])
    p(x, h + 1, z_wall, pal["beam"])
    put_stair(x, 1, z_wall + 1, pal["stair"] if stair_ok(pal["stair"]) else "spruce", 2)
    put_slab(x, 0, z_wall + 1, pal["trim"] if slab_ok(pal["trim"]) else "spruce")
    clear_box(x, 1, z_wall + 1, x, 2, z_wall + 2)
    meta["door"] = (x, 1, z)
    return z


def porch(x, z, pal, w=2, depth=2):
    for s in S:
        post(x + s * w, 1, z + depth, 4, pal["post"])
        p(x + s * w, 1, z + depth, pal["plinth"] if pal["plinth"] in REG else pal["post"])
    box(x - w, 4, z, x + w, 4, z + depth, pal["beam"])
    for i in I(x - w, x + w):
        put_stair(i, 5, z + depth, pal["roof_stair"] if pal["roof"] != "hay_block" else "oak", 0)
        put_stair(i, 5, z + depth - 1, pal["roof_stair"] if pal["roof"] != "hay_block" else "oak", 2)
    hang(x + w, 3, z + depth, 1)
    bench(x - w + 1, 1, z + 1, pal, 1)
    bench(x + w - 1, 1, z + 1, pal, 3)


def street_props(pal, x_sign=3):
    hanging_sign(x_sign, 5, 1, pal)
    barrel(-4, 1, 2, "up")
    bench(4, 1, 2, pal, 0)
    flower_box(-3, 1, 2, pal)
    lantern_post(-6, 3, pal)
    lantern_post(6, 3, pal)


def tavern_interior(pal, x0, x1, z0, z1, level):
    bar_counter(x0 + 1, min(x0 + 4, x1 - 2), 1, z0 + 2, pal)
    fireplace(x1 - 2, 1, z0 + 1, pal)
    barrel(x0 + 1, 1, z0 + 1, "east")
    barrel(x0 + 1, 2, z0 + 1, "east")
    p(x0 + 2, 1, z0 + 1, "bookshelf")
    tables = 1 if level == 1 else 3 if level == 2 else 5 if level == 3 else 6
    spots = [(-2, -3), (2, -3), (-2, -6), (2, -6), (0, -8), (-3, -8)]
    for i, (tx, tz) in enumerate(spots[:tables]):
        if x0 < tx < x1 and z0 < tz < z1:
            table_set(tx, 1, tz, pal)
    hang(0, 4, -3, 1)
    p(0, 1, z0 + 3, "red_carpet")
    if level >= 3:
        p(x1 - 1, 1, z0 + 3, "smoker[facing=south,lit=true]")
        p(x1 - 2, 1, z0 + 3, "crafting_table")
        barrel(x1 - 1, 1, z0 + 4, "west")


def tavern_upstairs(pal, x0, x1, z0, z1, rooms=3):
    y = 7
    for i in range(rooms):
        xa = x0 + 1 + i * 3
        if xa + 2 >= x1:
            break
        guest_room(xa, min(xa + 2, x1 - 1), z0 + 1, z1 - 1, y, pal, "red" if i % 2 == 0 else "blue")
    hang(0, y + 3, (z0 + z1) // 2, 1)


def brewery_shed(x, z, pal):
    x0, x1, z0, z1 = x, x + 3, z - 3, z
    for a in I(x0, x1):
        for b in I(z0, z1):
            p(a, 0, b, pal["floor"])
            if a in (x0, x1) or b in (z0, z1):
                post(a, 1, b, 3, pal["post"])
        put_stair(a, 4, z1, pal["roof_stair"] if pal["roof"] != "hay_block" else "oak", 0)
        put_stair(a, 4, z0, pal["roof_stair"] if pal["roof"] != "hay_block" else "oak", 2)
    barrel(x + 1, 1, z - 1, "south")
    p(x + 2, 1, z - 2, "composter[level=4]")


def yard_back(pal, z_back):
    path_to = z_back
    for z in I(path_to, -1):
        for x in (-1, 0, 1):
            p(x, 0, z, pal["path"])
    well(-5, z_back + 1, pal)
    woodpile(3, z_back + 1, pal)
    brewery_shed(4, z_back + 3, pal)
    oak_tree(-7, z_back, 6, "oak")
    meta["back"] = (0, 1, z_back + 2)


def stable_stalls(x0, x1, z0, z1, pal, n=2):
    for i in range(n):
        x = x0 + i * 3
        if x + 2 > x1:
            break
        for z in I(z0, z1):
            p(x, 1, z, pal["fence"])
        p(x + 1, 1, z0, pal["fence"])
        p(x + 1, 1, z1, f"{pal['trim']}_fence_gate[facing=south,open=false]"
          if pal["trim"] + "_fence_gate" in REG else pal["fence"])
        p(x + 1, 1, z0 + 1, "hay_block")
        p(x + 2, 1, z0 + 1, "water_cauldron[level=3]")


# --- buildings -------------------------------------------------------------

def tavern_lv1(pal):
    x0, x1, z0, z1 = -3, 3, -7, 0
    fill_ground(-8, 8, -14, 6, pal)
    framed_shell(x0, x1, z0, z1, 1, pal, jetty=0)
    gable_roof(x0, x1, z0, z1, 7, pal, 2, "steep")
    place_entry(0, 0, pal, tall=False)
    window_deep(-2, 2, 0, pal)
    window_deep(2, 2, 0, pal)
    porch(0, 0, pal, 2, 2)
    street_props(pal, 2)
    tavern_interior(pal, x0, x1, z0, z1, 1)
    yard_back(pal, -12)
    meta.update(size=(x0, x1, z0, -14), ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"],
                open_entry=False)


def tavern_lv2(pal):
    x0, x1, z0, z1 = -5, 5, -9, 0
    fill_ground(-9, 9, -16, 6, pal)
    framed_shell(x0, x1, z0, z1, 2, pal, jetty=0)
    gable_roof(x0, x1, z0, z1, 13, pal, 2, "steep")
    chimney(x1 - 1, z0 + 1, 1, 18, pal)
    place_entry(0, 0, pal)
    window_deep(-3, 2, 0, pal)
    window_deep(3, 2, 0, pal)
    window_deep(-3, 8, 0, pal)
    window_deep(3, 8, 0, pal)
    porch(0, 0, pal, 2, 2)
    street_props(pal)
    tavern_interior(pal, x0, x1, z0, z1, 2)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    tavern_upstairs(pal, x0, x1, z0, z1, 2)
    yard_back(pal, -14)
    meta.update(stairs=(x1 - 1, 1, -2), size=(x0, x1, z0, -16),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def tavern_lv3(pal, style="franconian"):
    if style == "jiangnan":
        return tavern_jiangnan(pal)
    if style == "sakura":
        return tavern_sakura(pal)
    if style == "amber":
        return tavern_amber(pal)
    if style == "port":
        return tavern_port(pal)
    x0, x1, z0, z1 = -6, 6, -12, 0
    fill_ground(-10, 10, -20, 6, pal)
    framed_shell(x0, x1, z0, z1, 2, pal, jetty=1, style=style)
    eave = 13
    gable_roof(x0 - 1, x1 + 1, z0, z1 + 1, eave, pal, 2, "broken")
    skirt_roof(x0, x1, z0, z1, 6, pal)
    dormer(-3, 0, eave + 1, pal)
    dormer(3, 0, eave + 1, pal)
    chimney(x1 - 1, z0 + 1, 1, 22, pal)
    place_entry(0, 1, pal, tall=True)
    window_deep(-4, 2, 0, pal)
    window_deep(4, 2, 0, pal)
    window_deep(-4, 8, 1, pal)
    window_deep(4, 8, 1, pal)
    porch(0, 1, pal, 2, 2)
    street_props(pal)
    tavern_interior(pal, x0, x1, z0, z1, 3)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    tavern_upstairs(pal, x0 - 1, x1 + 1, z0, z1 + 1, 3)
    yard_back(pal, -18)
    table_set(-3, 1, -15, pal)
    meta.update(stairs=(x1 - 1, 1, -2), size=(x0 - 1, x1 + 1, z0, -20),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def tavern_lv4(pal):
    x0, x1, z0, z1 = -7, 7, -14, 0
    fill_ground(-12, 12, -22, 6, pal)
    framed_shell(x0, x1, z0, z1, 2, pal, jetty=1)
    main_walls = dict(GEOM.get("walls") or {})
    # Side wing
    framed_shell(x1 + 1, x1 + 5, z0 + 2, z1 - 1, 1, pal, jetty=0)
    GEOM["walls"] = main_walls
    gable_roof(x0 - 1, x1 + 1, z0, z1 + 1, 13, pal, 2, "broken")
    hip_roof(x1 + 1, x1 + 5, z0 + 2, z1 - 1, 7, pal, 2, "steep")
    skirt_roof(x0, x1, z0, z1, 6, pal)
    dormer(-3, 0, 14, pal)
    dormer(3, 0, 14, pal)
    chimney(x1 - 1, z0 + 1, 1, 24, pal)
    chimney(x0, z0 + 1, 1, 22, pal)
    place_entry(0, 1, pal, tall=True)
    for x in (-5, -2, 2, 5):
        window_deep(x, 2, 0, pal)
        window_deep(x, 8, 1, pal)
    porch(0, 1, pal, 3, 2)
    street_props(pal)
    tavern_interior(pal, x0, x1, z0, z1, 4)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    tavern_upstairs(pal, x0 - 1, x1 + 1, z0, z1 + 1, 3)
    yard_back(pal, -20)
    # cellar hatch
    p(-4, 0, -16, "spruce_trapdoor[facing=south,half=top,open=false]")
    meta.update(stairs=(x1 - 1, 1, -2), size=(x0 - 1, x1 + 5, z0, -22),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def tavern_lv5(pal):
    x0, x1, z0, z1 = -8, 8, -16, 0
    fill_ground(-14, 14, -26, 6, pal)
    framed_shell(x0, x1, z0, z1, 3, pal, jetty=1)
    main_walls = dict(GEOM.get("walls") or {})
    framed_shell(x1 + 1, x1 + 6, z0 + 3, z1 - 1, 2, pal, jetty=1)
    GEOM["walls"] = main_walls
    gable_roof(x0 - 1, x1 + 1, z0, z1 + 1, 19, pal, 2, "broken")
    hip_roof(x1, x1 + 7, z0 + 3, z1, 13, pal, 2, "broken")
    skirt_roof(x0, x1, z0, z1, 6, pal)
    for x in (-4, 0, 4):
        dormer(x, 0, 20, pal)
    chimney(x1 - 1, z0 + 1, 1, 30, pal)
    chimney(x0, z0 + 1, 1, 28, pal)
    # Clock tower
    for y in I(1, 22):
        for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
            p(x0 - 3 + dx, y, z0 + dz, pal["plinth"] if y < 4 else pal["fill"])
    gable_roof(x0 - 3, x0 - 2, z0, z0 + 1, 23, pal, 1, "steep")
    p(x0 - 2, 20, z0 - 1, "bell[attachment=SINGLE_WALL,facing=south]" if "bell" in REG else pal["beam"])
    place_entry(0, 1, pal, tall=True)
    for x in (-6, -3, 3, 6):
        window_deep(x, 2, 0, pal)
        window_deep(x, 8, 1, pal)
        window_deep(x, 14, 1, pal)
    porch(0, 1, pal, 3, 3)
    street_props(pal)
    tavern_interior(pal, x0, x1, z0, z1, 5)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    stairs_run(x1 - 1, 7, -2, pal, "north", 6)
    tavern_upstairs(pal, x0 - 1, x1 + 1, z0, z1 + 1, 4)
    yard_back(pal, -24)
    for x in (-4, 0, 4):
        table_set(x, 1, -20, pal)
    meta.update(stairs=(x1 - 1, 1, -2), size=(x0 - 3, x1 + 7, z0, -26),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def tavern_jiangnan(pal):
    x0, x1, z0, z1 = -6, 6, -12, 0
    fill_ground(-10, 10, -20, 6, pal)
    # White plaster body, recessed street veranda, dark timber columns.
    framed_shell(x0, x1, z0, -2, 2, pal, jetty=1, style="jiangnan")
    for x in I(x0, x1):
        for y in I(1, 12):
            if B.get((x, y, -2)) not in (None,) and "glass" not in B.get((x, y, -2), ""):
                if x not in (x0, x1) and (x - x0) % 3 != 0 and y not in (6, 12):
                    p(x, y, -2, "white_terracotta" if y > 2 else pal["plinth"])
        p(x, 0, -1, "spruce_planks")
        p(x, 0, 0, "spruce_planks")
        if x in (x0, x1) or (x - x0) % 3 == 0:
            p(x, 1, 0, "stone_bricks")
            post(x, 2, 0, 6, "dark_oak_log")
            p(x, 6, 0, "stripped_dark_oak_wood")
            p(x, 6, -1, "stripped_dark_oak_wood")
            p(x, 5, 0, "dark_oak_fence")
            hang(x, 5, 0, 1)
    eaves_roof(x0, x1, z0, 0, 13, pal, 3, "juzhe")
    flying_eaves(x0 - 3, x1 + 3, z0 - 3, 3, 13, pal)
    # Horse-head walls are placed after the roof so they rise above the tiles.
    horse_wall(x0 - 1, z0, 0, 16, pal, -1)
    horse_wall(x1 + 1, z0, 0, 16, pal, 1)
    for z in I(z0, -1):
        p(x0 - 1, 12, z, "white_terracotta")
        p(x1 + 1, 12, z, "white_terracotta")
    place_entry(0, -2, pal, tall=True)
    for x in (-4, -2, 2, 4):
        window_deep(x, 2, -2, pal)
        window_deep(x, 8, -1, pal)
        # lattice suggestion
        p(x, 3, -1, "dark_oak_trapdoor[facing=south,half=bottom,open=true]")
    hanging_sign(3, 6, 1, pal)
    p(4, 5, 1, "dark_oak_fence")
    lantern_post(-7, 3, pal)
    lantern_post(7, 3, pal)
    barrel(-4, 1, 2)
    bench(4, 1, 3, pal)
    tavern_interior(pal, x0, x1, z0, -2, 3)
    stairs_run(x1 - 1, 1, -4, pal, "north", 6)
    tavern_upstairs(pal, x0, x1, z0, -2, 2)
    for x in I(-1, 1):
        for z in I(-9, -7):
            p(x, 0, z, pal["path"])
            clear_box(x, 1, z, x, 12, z)
    yard_back(pal, -18)
    p(-4, 1, -15, "water_cauldron[level=3]")
    p(-3, 1, -15, "decorated_pot")
    meta.update(stairs=(x1 - 1, 1, -4), size=(x0 - 1, x1 + 1, z0, -20),
                ridge=13 + GEOM["roof"]["rise"])


def tavern_sakura(pal):
    x0, x1, z0, z1 = -6, 6, -11, 0
    fill_ground(-10, 10, -20, 6, pal)
    framed_shell(x0, x1, z0, z1, 2, pal, jetty=1, style="sakura")
    # white plaster infill so the house reads as Japanese, not a dark timber box
    walls = GEOM.get("walls") or {}
    zb = (walls.get("z1", z1) + walls.get("jetty", 1))
    for x in I(x0 - 1, x1 + 1):
        for y in I(7, 12):
            k = B.get((x, y, zb), "")
            if k and "glass" not in k and "door" not in k and x not in (x0 - 1, x1 + 1):
                if (x - x0) % 3 != 0:
                    p(x, y, zb, "white_terracotta")
    irimoya_roof(x0, x1, z0, z1, 13, pal, 3)
    # Raised engawa
    for x in I(x0 - 1, x1 + 1):
        p(x, 0, z1 + 1, "stone_bricks")
        p(x, 1, z1 + 1, "spruce_planks")
        p(x, 1, z1 + 2, "spruce_planks")
        put_slab(x, 1, z1 + 3, "spruce")
    for x in (x0 - 1, x1 + 1):
        p(x, 1, z1 + 3, "stone_bricks")
        p(x, 2, z1 + 3, "stone_brick_wall")
        p(x, 3, z1 + 3, "lantern")
    place_entry(0, 1, pal, tall=True)
    window_deep(-3, 2, 1, pal)
    window_deep(3, 2, 1, pal)
    window_deep(-3, 8, 1, pal)
    window_deep(3, 8, 1, pal)
    hanging_sign(3, 5, 3, pal)
    barrel(-4, 1, 4)
    bench(4, 1, 4, pal)
    oak_tree(-8, 4, 6, "cherry")
    oak_tree(8, 4, 6, "cherry")
    tavern_interior(pal, x0, x1, z0, z1, 3)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    tavern_upstairs(pal, x0, x1, z0, z1, 2)
    yard_back(pal, -18)
    meta.update(stairs=(x1 - 1, 1, -2), size=(x0, x1, z0, -20),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def tavern_port(pal):
    x0, x1, z0, z1 = -4, 4, -14, 0
    fill_ground(-8, 8, -22, 6, pal)
    framed_shell(x0, x1, z0, z1, 2, pal, jetty=1, style="port")
    for x in I(x0, x1):
        for y in I(1, 12):
            if B.get((x, y, z1 + (1 if y >= 7 else 0))) not in (pal["glass"], None) or True:
                zz = 1 if y >= 7 else 0
                if not (x == 0 and y <= 3):
                    p(x, y, zz, "smooth_sandstone" if y in (3, 9) else "bricks")
    gable_roof(x0 - 1, x1 + 1, z0, z1 + 1, 13, pal, 2, "broken")
    # crow-step gable
    for i, h in enumerate((18, 17, 16, 15, 14)):
        for s in S:
            x = s * i
            if abs(x) > x1 + 1:
                continue
            for y in I(13, h):
                p(x, y, z1 + 1, "bricks" if i % 2 else "smooth_sandstone")
            put_slab(x, h + 1, z1 + 1, "smooth_sandstone")
    dormer(-2, 1, 13, pal)
    dormer(2, 1, 13, pal)
    chimney(x1 - 1, z0 + 1, 1, 22, pal)
    place_entry(0, 1, pal, tall=True)
    window_deep(-3, 2, 0, pal)
    window_deep(3, 2, 0, pal)
    window_deep(-2, 8, 1, pal)
    window_deep(2, 8, 1, pal)
    porch(0, 1, pal, 2, 2)
    street_props(pal, 2)
    tavern_interior(pal, x0, x1, z0, z1, 3)
    stairs_run(x1 - 1, 1, -3, pal, "north", 6)
    tavern_upstairs(pal, x0 - 1, x1 + 1, z0, z1 + 1, 2)
    yard_back(pal, -20)
    meta.update(stairs=(x1 - 1, 1, -3), size=(x0 - 1, x1 + 1, z0, -22),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def tavern_amber(pal):
    x0, x1, z0, z1 = -6, 6, -12, 0
    fill_ground(-10, 10, -20, 6, pal)
    framed_shell(x0, x1, z0, z1, 2, pal, jetty=1, style="amber")
    eaves_roof(x0 - 1, x1 + 1, z0, z1 + 1, 13, pal, 2, "broken")
    skirt_roof(x0, x1, z0, z1, 6, pal)
    # arcade
    for x in (-4, 0, 4):
        clear_box(x, 1, 0, x, 3, 0)
        p(x, 4, 0, pal["plinth"])
        p(x, 5, 0, pal["accent"] if x == 0 else pal["fill"])
        if x:
            p(x, 2, -1, pal["glass"])
            p(x, 3, -1, pal["glass"])
    for x in I(-5, 5):
        p(x, 5, 1, pal["beam"])
        put_stair(x, 5, 2, "smooth_sandstone", 0, True)
    for x in (-5, 5):
        post(x, 1, 2, 4, pal["plinth"])
    place_entry(0, 0, pal, tall=True)
    window_deep(-4, 8, 1, pal)
    window_deep(4, 8, 1, pal)
    street_props(pal)
    tavern_interior(pal, x0, x1, z0, z1, 3)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    tavern_upstairs(pal, x0 - 1, x1 + 1, z0, z1 + 1, 2)
    for x in I(-1, 1):
        for z in I(-8, -6):
            p(x, 0, z, pal["path"])
            clear_box(x, 1, z, x, 12, z)
    yard_back(pal, -18)
    p(-5, 1, -15, "cactus")
    p(5, 1, -15, "dead_bush")
    meta.update(stairs=(x1 - 1, 1, -2), size=(x0 - 1, x1 + 1, z0, -20),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def inn_lv1(pal):
    fill_ground(-8, 8, -12, 6, pal)
    for x in (-3, 3):
        post(x, 1, -1, 3, pal["post"])
        p(x, 1, 2, pal["fence"])
        p(x, 2, 2, pal["fence"])
    eaves_roof(-3, 3, -4, 0, 4, pal, 1, "steep")
    trough(0, -2, pal)
    haystack(-2, -6)
    barrel(3, 1, -5)
    lantern_post(-5, 3, pal)
    lantern_post(5, 3, pal)
    bench(-4, 1, 2, pal)
    flower_box(4, 1, 2, pal)
    hanging_sign(2, 4, 1, pal)
    meta.update(door=(0, 1, 0), open_entry=True, size=(-3, 3, -4, -12),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])
    clear_box(0, 1, 0, 0, 2, 0)


def inn_lv2(pal):
    x0, x1, z0, z1 = -5, 5, -9, 0
    fill_ground(-9, 9, -16, 6, pal)
    framed_shell(x0, x1, z0, z1, 1, pal, jetty=0)
    eaves_roof(x0, x1, z0, z1, 7, pal, 2, "steep")
    chimney(x1 - 1, z0 + 1, 1, 12, pal)
    place_entry(0, 0, pal)
    window_deep(-3, 2, 0, pal)
    window_deep(3, 2, 0, pal)
    porch(0, 0, pal, 2, 2)
    street_props(pal)
    p(-2, 1, -3, pal["floor"])
    bar_counter(-2, 1, 1, -6, pal)
    stable_stalls(x1 + 2, x1 + 8, -8, -2, pal, 2)
    trough(x1 + 3, 1, pal)
    haystack(x1 + 4, -10)
    yard_back(pal, -14)
    meta.update(size=(x0, x1 + 8, z0, -16), ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def inn_lv3(pal):
    x0, x1, z0, z1 = -6, 6, -12, 0
    fill_ground(-11, 11, -20, 6, pal)
    framed_shell(x0, x1, z0, z1, 2, pal, jetty=1)
    eaves_roof(x0 - 1, x1 + 1, z0, z1 + 1, 13, pal, 2, "broken")
    skirt_roof(x0, x1, z0, z1, 6, pal)
    dormer(0, 1, 13, pal)
    chimney(x1 - 1, z0 + 1, 1, 22, pal)
    place_entry(0, 1, pal, tall=True)
    window_deep(-4, 2, 0, pal)
    window_deep(4, 2, 0, pal)
    window_deep(-4, 8, 1, pal)
    window_deep(4, 8, 1, pal)
    porch(0, 1, pal, 2, 2)
    street_props(pal)
    bar_counter(-3, 2, 1, -8, pal)
    stable_stalls(x0 + 1, x1 - 1, z0 + 1, -4, pal, 3)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    tavern_upstairs(pal, x0 - 1, x1 + 1, z0, z1 + 1, 2)
    yard_back(pal, -18)
    cart(6, -16, pal)
    meta.update(stairs=(x1 - 1, 1, -2), size=(x0 - 1, x1 + 1, z0, -20),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def inn_lv4(pal):
    x0, x1, z0, z1 = -7, 7, -14, 0
    fill_ground(-12, 12, -22, 6, pal)
    framed_shell(x0, x1, z0, z1, 2, pal, jetty=1)
    eaves_roof(x0 - 1, x1 + 1, z0, z1 + 1, 13, pal, 2, "broken")
    skirt_roof(x0, x1, z0, z1, 6, pal)
    dormer(-3, 1, 13, pal)
    dormer(3, 1, 13, pal)
    chimney(x1 - 1, z0 + 1, 1, 24, pal)
    chimney(x0, z0 + 1, 1, 22, pal)
    # wagon arch on the east
    clear_box(x1, 1, -2, x1, 4, 0)
    p(x1, 5, -1, pal["beam"])
    meta["wagon"] = (x1, 1, -1)
    place_entry(0, 1, pal, tall=True)
    for x in (-5, -2, 2, 5):
        window_deep(x, 2, 0, pal)
        window_deep(x, 8, 1, pal)
    porch(0, 1, pal, 3, 2)
    street_props(pal)
    bar_counter(-3, 2, 1, -10, pal)
    stable_stalls(-6, 6, -13, -8, pal, 4)
    stairs_run(-6, 1, -2, pal, "north", 6)
    tavern_upstairs(pal, x0 - 1, x1 + 1, z0, z1 + 1, 3)
    yard_back(pal, -20)
    cart(7, -17, pal)
    meta.update(stairs=(-6, 1, -2), size=(x0 - 1, x1 + 1, z0, -22),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def inn_lv5(pal):
    x0, x1, z0, z1 = -8, 8, -16, 0
    fill_ground(-14, 14, -28, 6, pal)
    framed_shell(x0, x1, z0, z1, 2, pal, jetty=1)
    eaves_roof(x0 - 1, x1 + 1, z0, z1 + 1, 13, pal, 2, "broken")
    skirt_roof(x0, x1, z0, z1, 6, pal)
    for x in (-4, 0, 4):
        dormer(x, 1, 13, pal)
    chimney(x1 - 1, z0 + 1, 1, 24, pal)
    chimney(x0, z0 + 1, 1, 22, pal)
    # gatehouse
    for y in I(1, 8):
        p(-2, y, 0, pal["plinth"] if y < 3 else pal["fill"])
        p(2, y, 0, pal["plinth"] if y < 3 else pal["fill"])
    box(-2, 8, 0, 2, 8, 0, pal["beam"])
    gable_roof(-2, 2, -1, 1, 9, pal, 1, "steep")
    clear_box(0, 1, 0, 0, 4, 1)
    meta["wagon"] = (0, 1, 0)
    place_entry(-4, 1, pal, tall=True)
    for x in (-6, 4, 6):
        window_deep(x, 2, 0, pal)
        window_deep(x, 8, 1, pal)
    porch(-4, 1, pal, 2, 2)
    street_props(pal)
    bar_counter(-3, 2, 1, -10, pal)
    stable_stalls(-7, 7, -15, -9, pal, 5)
    stairs_run(x1 - 1, 1, -2, pal, "north", 6)
    tavern_upstairs(pal, x0 - 1, x1 + 1, z0, z1 + 1, 3)
    # second courtyard
    for x in I(-8, 8):
        p(x, 1, -20, pal["fence"])
    well(0, -23, pal)
    cart(-6, -24, pal)
    yard_back(pal, -26)
    meta.update(stairs=(x1 - 1, 1, -2), door=(-4, 1, 0), size=(x0 - 1, x1 + 1, z0, -28),
                ridge=GEOM["roof"]["eave"] + GEOM["roof"]["rise"])


def facade_dress(pal, item):
    """Push street projections out: porch roof, sign bracket, flower boxes, awning."""
    walls = GEOM.get("walls") or {}
    z_front = walls.get("z1", 0) + (walls.get("jetty", 0) or 0)
    if item.get("style") == "jiangnan":
        z_front = 0
    # porch canopy
    for x in I(-2, 2):
        put_stair(x, 4, z_front + 2, pal["roof_stair"] if pal["roof"] != "hay_block" else "oak", 0)
        p(x, 4, z_front + 1, pal["beam"])
    for s in S:
        post(s * 2, 1, z_front + 2, 3, pal["post"])
    # hanging sign on a bracket
    p(3, 5, z_front + 1, pal["fence"])
    p(3, 5, z_front + 2, pal["fence"])
    p(3, 4, z_front + 2, "spruce_hanging_sign[rotation=0,attached=true]")
    # flower boxes and shutters already placed by windows; add a second projecting sill row
    for x in (-4, 4):
        if abs(x) <= (walls.get("x1", 6) or 6):
            flower_box(x, 2, z_front + 2, pal)
            p(x, 3, z_front + 2, f"{pal['shutter']}[facing=south,open=true,half=bottom]")
    # bay window on Lv3+ street face
    if item.get("level", 1) >= 3 and item.get("style") not in ("jiangnan", "sakura"):
        for x in (-5, 5):
            p(x, 8, z_front + 1, pal["glass"])
            p(x, 9, z_front + 1, pal["glass"])
            put_slab(x, 7, z_front + 1, pal["trim"] if slab_ok(pal["trim"]) else "spruce", True)
            put_stair(x, 10, z_front + 1, pal["roof_stair"] if stair_ok(pal["roof_stair"]) else pal["trim"], 0)


def build_item(item):
    B.clear()
    meta.clear()
    GEOM.clear()
    seed_for(item)
    pal = pal_of(item["style"], item["level"])
    if item["line"] == "tavern":
        {1: tavern_lv1, 2: tavern_lv2, 4: tavern_lv4, 5: tavern_lv5}.get(
            item["level"], lambda pal: tavern_lv3(pal, item["style"]))(pal)
    else:
        {1: inn_lv1, 2: inn_lv2, 3: inn_lv3, 4: inn_lv4, 5: inn_lv5}[item["level"]](pal)
    if item["id"] != 65:
        facade_dress(pal, item)
    stitch(pal)
    connect(B, verbose=False)
    clear_walk()
    restore_door(pal)
    sanitize()
    return pal, dict(B), dict(meta), dict(GEOM)


def restore_door(pal):
    door_pos = meta.get("door")
    if not door_pos or meta.get("open_entry"):
        return
    x, _, z = door_pos
    door(x, 1, z, 0, pal["door"])
    if meta.get("tall"):
        p(x, 3, z, pal["glass"])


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
    support = pal["beam"] if pal["beam"] in REG else "spruce_planks"
    for _ in range(8):
        groups = components()
        if len(groups) == 1:
            return
        main = set(groups[0])
        changed = False
        for group in groups[1:]:
            for x, y, z in group:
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
                # Only bridge a short gap. Long drops become the dark towers seen on Jiangnan.
                gap = 0
                while yy >= -1 and (x, yy, z) not in B and gap < 3:
                    gap += 1
                    yy -= 1
                if gap and gap < 3 and ((x, yy, z) in B or yy < 0):
                    for t in I(yy + 1, y - 1):
                        p(x, t, z, support if t > 0 else pal["plinth"])
                        changed = True
                if (x, yy, z) in main or yy < 0:
                    break
        if not changed:
            break


def clear_walk():
    door_pos = meta.get("door", (0, 1, 0))
    dx, _, dz = door_pos
    for z in I(dz + 1, dz + 5):
        clear_box(dx, 1, z, dx, 2, z)
    if meta.get("back"):
        bx, _, bz = meta["back"]
        clear_box(bx, 1, bz, bx, 2, bz)
    if meta.get("wagon"):
        wx, _, wz = meta["wagon"]
        clear_box(wx, 1, wz, wx, 3, wz)


def sanitize(mods=False):
    bad = []
    for pos, k in list(B.items()):
        token = k if ":" in k else k
        base, _, args = token.partition("[")
        if mods and ":" in base and not base.startswith("minecraft:"):
            if base not in MOD_PROPS:
                bad.append((pos, k, "unknown-mod"))
                continue
            props = MOD_PROPS[base]
            ok = True
            seen = set()
            for prop in args.rstrip("]").split(",") if args else []:
                if not prop:
                    continue
                a, _, b = prop.partition("=")
                if a in seen or (props and b not in props.get(a, [b])):
                    if a in props and b not in props[a]:
                        ok = False
                        break
                seen.add(a)
            if not ok:
                bad.append((pos, k, "state"))
            continue
        name = base[10:] if base.startswith("minecraft:") else base
        if name not in REG:
            bad.append((pos, k, "unknown"))
            continue
        seen = set()
        ok = True
        for prop in args.rstrip("]").split(",") if args else []:
            if not prop:
                continue
            a, _, b = prop.partition("=")
            if a in seen or b not in REG[name].get(a, []):
                ok = False
                break
            seen.add(a)
        if not ok:
            bad.append((pos, k, "state"))
    if bad:
        raise ValueError("非法方块状态: " + "; ".join(f"{p} {k} {why}" for p, k, why in bad[:12]))


def export_plan(path, blocks=None):
    blocks = B if blocks is None else blocks
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for x, y, z in sorted(blocks, key=lambda a: (a[1], a[2], a[0])):
        k = blocks[x, y, z]
        token = k if ":" in k else "minecraft:" + k
        lines.append(f"{x} {y} {z} {token}\n")
    path.write_text("".join(lines), "utf8")
    xs = [p[0] for p in blocks]
    ys = [p[1] for p in blocks]
    zs = [p[2] for p in blocks]
    return dict(blocks=len(blocks),
                dims=(max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, max(zs) - min(zs) + 1),
                bounds=((min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))))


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
    return True


def walkable_at(blocks, x, y, z):
    floor = blocks.get((x, y - 1, z), "")
    if not solid_floor(floor) and "_stairs" not in floor and "_slab" not in floor:
        if not (y == 1 and solid_floor(blocks.get((x, 0, z), ""))):
            return False
    for dy in (0, 1):
        k = blocks.get((x, y + dy, z), "")
        if not k:
            continue
        base = k.split("[")[0]
        if base.endswith("_door") or base.endswith("_fence_gate") or "carpet" in base:
            continue
        if base.endswith("_stairs") or base.endswith("_slab"):
            continue
        return False
    return True


def walk_check(blocks, start, goal, limit=80):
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
                if abs(n[0]) > limit or abs(n[2]) > limit or not (-2 <= n[1] <= 24):
                    continue
                if walkable_at(blocks, *n):
                    seen.add(n)
                    q.append(n)
    return False


def geometry_check(item, blocks, geom, info_meta):
    issues = []
    # 3-plane: at least 3 distinct Z among y>=1 blocks in the southern band
    zs = {z for (x, y, z) in blocks if y >= 1 and z >= -3}
    if len(zs) < 3:
        issues.append(f"facade Z depths {sorted(zs)}")
    # roof profile not a constant +1
    prof = (geom.get("roof") or {}).get("profile") or []
    if len(prof) >= 3:
        rises = [prof[i] - prof[i - 1] for i in range(1, len(prof))]
        if rises and all(r == 1 for r in rises):
            issues.append("roof is a single 45-degree slope")
        if geom["roof"].get("kind") == "juzhe":
            if abs(rises[0]) < abs(rises[-1]):
                issues.append("jiangnan roof is not concave")
        if geom["roof"].get("kind") == "irimoya":
            if geom["roof"]["rise"] < 6:
                issues.append("irimoya rise too small")
    else:
        issues.append("missing roof profile")
    # Lv3+ jetty: upper south wall farther south than ground wall
    if item.get("level", 0) >= 3:
        walls = geom.get("walls") or {}
        z1 = walls.get("z1", 0)
        jetty = walls.get("jetty", 0)
        if jetty < 1:
            issues.append("Lv3+ missing jetty")
        upper = [z for (x, y, z), k in blocks.items() if y == 8 and z >= z1]
        lower = [z for (x, y, z), k in blocks.items() if y == 2 and z >= z1 - 1]
        if upper and lower and max(upper) <= max(lower) and jetty < 1:
            issues.append("upper floor does not overhang")
    return issues


# --- sandbox ---------------------------------------------------------------

PLOTS = [
    # row, item id, anchor x, front z
    (1, 60, -100, -92), (1, 61, -66, -92), (1, 62, -28, -92), (1, 63, 16, -92), (1, 64, 70, -92),
    (2, 65, -104, -36), (2, 66, -70, -36), (2, 67, -30, -36), (2, 68, 16, -36), (2, 69, 72, -36),
    (3, 62, -105, 20), (3, 70, -63, 20), (3, 71, -21, 20), (3, 72, 21, 20), (3, 73, 63, 20),
    (3, 74, 105, 20),
]


def stamp(dst, src, dx, dz):
    for (x, y, z), k in src.items():
        dst[x + dx, y, z + dz] = k


def pave_street(blocks, z0, z1, x0=-120, x1=120, mats=None):
    mats = mats or ["cobblestone", "stone_bricks", "andesite", "cobblestone"]
    for x in I(x0, x1):
        for z in I(z0, z1):
            blocks[x, -1, z] = "dirt"
            blocks[x, 0, z] = mats[(x + z) % len(mats)]
        blocks[x, 0, z0] = "stone_brick_slab[type=bottom]"
        blocks[x, 0, z1] = "stone_brick_slab[type=bottom]"


def lamp_row(blocks, z, x0=-112, x1=112, step=7):
    for x in range(x0, x1 + 1, step):
        blocks[x, 1, z] = "cobblestone"
        blocks[x, 2, z] = "spruce_fence"
        blocks[x, 3, z] = "spruce_fence"
        blocks[x, 4, z] = "lantern"


def style_street(blocks, style, ax, front):
    z = front + 3
    if style == "franconian":
        blocks[ax - 3, 1, z] = "barrel[facing=up]"
        blocks[ax + 3, 1, z] = "spruce_stairs[facing=south,half=bottom]"
        blocks[ax - 5, 1, z] = "cobblestone"
        blocks[ax - 5, 2, z] = "spruce_fence"
        blocks[ax - 5, 3, z] = "lantern"
    elif style == "silver":
        blocks[ax - 4, 1, z] = "tuff_brick_wall"
        blocks[ax - 4, 2, z] = "tuff_brick_wall"
        blocks[ax - 4, 3, z] = "lantern"
        oak_at(blocks, ax + 6, z + 1, 6, "spruce")
    elif style == "jiangnan":
        for x in I(ax - 8, ax + 8):
            blocks[x, 0, z] = "water"
            blocks[x, -1, z] = "water"
        for x in I(ax - 1, ax + 1):
            blocks[x, 0, z] = "stone_bricks"
            blocks[x, 1, z] = "stone_brick_stairs[facing=south,half=bottom]" if x != ax else "stone_bricks"
        blocks[ax + 5, 1, z + 1] = "dark_oak_fence"
        blocks[ax + 5, 2, z + 1] = "lantern"
        oak_at(blocks, ax - 7, z + 2, 7, "oak")
    elif style == "port":
        for x in I(ax - 6, ax + 6):
            blocks[x, 0, front + 2] = "bricks" if x % 2 == 0 else "stone_bricks"
        blocks[ax - 3, 1, z] = "spruce_fence"
        blocks[ax - 3, 2, z] = "spruce_fence"
        blocks[ax + 3, 1, z] = "barrel[facing=up]"
        blocks[ax + 4, 1, z] = "chest[facing=south]"
    elif style == "amber":
        blocks[ax - 4, 1, z] = "sandstone"
        blocks[ax - 4, 2, z] = "potted_cactus"
        blocks[ax + 4, 1, z] = "cut_sandstone"
        oak_at(blocks, ax + 7, z + 1, 7, "jungle")
        for x in I(ax - 6, ax + 6):
            blocks[x, 0, z] = "water"
    elif style == "sakura":
        oak_at(blocks, ax - 6, z + 1, 6, "cherry")
        oak_at(blocks, ax + 6, z + 1, 6, "cherry")
        blocks[ax - 3, 1, z] = "stone_brick_wall"
        blocks[ax - 3, 2, z] = "lantern"
        for x in I(ax - 5, ax + 5):
            blocks[x, 0, z] = "gravel" if "gravel" in REG else "andesite"
        blocks[ax + 3, 1, z] = "bamboo_fence" if "bamboo_fence" in REG else "dark_oak_fence"


def oak_at(blocks, x, z, h, kind):
    log = kind + "_log" if kind + "_log" in REG else "oak_log"
    leaf = (kind if kind != "jungle" else "jungle") + "_leaves"
    if leaf not in REG:
        leaf = "oak_leaves"
    for y in I(1, h - 2):
        blocks[x, y, z] = log
    for dx in I(-2, 2):
        for dz in I(-2, 2):
            for dy in I(0, 2):
                if abs(dx) + abs(dz) + dy <= 4:
                    pos = (x + dx, h - 2 + dy, z + dz)
                    if pos not in blocks:
                        blocks[pos] = leaf + "[persistent=true]"


def build_sandbox(built):
    blocks = {}
    doors = []
    # terrain
    for x in I(-118, 118):
        for z in I(-128, 62):
            blocks[x, -1, z] = "dirt"
            blocks[x, 0, z] = "grass_block" if (x * 3 + z) % 11 else "moss_block"
    pave_street(blocks, -91, -85)
    pave_street(blocks, -35, -29)
    pave_street(blocks, 21, 29, mats=["stone_bricks", "cobblestone", "andesite"])
    lamp_row(blocks, -88)
    lamp_row(blocks, -32)
    lamp_row(blocks, 25, step=8)
    by_id = {item["id"]: item for item in CATALOG}
    for row, iid, ax, front in PLOTS:
        src, meta_i, item = built[iid]
        stamp(blocks, src, ax, front)
        door = meta_i.get("door", (0, 1, 0))
        doors.append((ax + door[0], 1, front + door[2] + 2, item))
        if row == 3:
            style_street(blocks, item["style"], ax, front)
        else:
            blocks[ax - 4, 1, front + 3] = "barrel[facing=up]"
            blocks[ax + 4, 1, front + 3] = "spruce_stairs[facing=south,half=bottom]"
            blocks[ax + 6, 1, front + 3] = "composter[level=3]"
            oak_at(blocks, ax - 9, front + 4, 6, "oak")
            oak_at(blocks, ax + 10, front - 16, 6, "oak")
            # small market stall
            blocks[ax - 6, 1, front + 4] = "spruce_fence"
            blocks[ax - 5, 1, front + 4] = "spruce_fence"
            blocks[ax - 6, 2, front + 4] = "spruce_slab[type=bottom]"
            blocks[ax - 5, 2, front + 4] = "spruce_slab[type=bottom]"
    # plaza
    for x in I(-12, 12):
        for z in I(32, 58):
            blocks[x, 0, z] = "stone_bricks" if (x + z) % 3 else "cobblestone"
    well_at(blocks, 0, 42)
    blocks[-4, 1, 40] = "oak_fence"
    blocks[-4, 2, 40] = "oak_fence"
    blocks[-3, 2, 40] = "oak_wall_sign[facing=south]" if "oak_wall_sign" in REG else "oak_sign[rotation=0]"
    blocks[4, 1, 40] = "spruce_stairs[facing=south,half=bottom]"
    blocks[5, 1, 40] = "spruce_stairs[facing=south,half=bottom]"
    return blocks, doors


def well_at(blocks, x, z):
    for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
        blocks[x + dx, 0, z + dz] = "cobblestone"
        blocks[x + dx, 1, z + dz] = "cobblestone"
    blocks[x, 0, z] = "water"
    blocks[x, -1, z] = "water"
    blocks[x - 1, 2, z] = "spruce_fence"
    blocks[x + 1, 2, z] = "spruce_fence"
    blocks[x - 1, 3, z] = "spruce_fence"
    blocks[x + 1, 3, z] = "spruce_fence"
    blocks[x, 4, z] = "spruce_planks"
    blocks[x, 3, z] = "lantern[hanging=true]"


# --- mods ------------------------------------------------------------------

def parse_state(token):
    base, _, args = token.partition("[")
    props = {}
    if args:
        for part in args.rstrip("]").split(","):
            if part:
                a, _, b = part.partition("=")
                props[a] = b
    return base, props


def fmt_state(base, props):
    if not props:
        return base
    return base + "[" + ",".join(f"{k}={v}" for k, v in props.items()) + "]"


def mod_ok(bid, props):
    if bid not in MOD_PROPS:
        raise ValueError("未核验模组方块 " + bid)
    allowed = MOD_PROPS[bid]
    for k, v in props.items():
        if allowed and k in allowed and v not in allowed[k]:
            raise ValueError(f"非法模组属性 {bid} {k}={v}")
    return fmt_state(bid, props)


def apply_mods(blocks, item):
    out = dict(blocks)
    style = item.get("style", "franconian")
    level = item.get("level", 3)
    line = item.get("line", "tavern")
    # doors
    for (x, y, z), k in list(out.items()):
        base, props = parse_state(k if ":" in k else "minecraft:" + k)
        name = base.split(":")[-1]
        facing = props.get("facing", "south")
        hinge = props.get("hinge", "left")
        if name.endswith("_door") and props.get("half") == "lower":
            if style == "jiangnan":
                out[x, y, z] = mod_ok("ultramarine:carved_wooden_door",
                                      {"facing": facing, "hinge": hinge, "open": "false", "powered": "false"})
                out.pop((x, y + 1, z), None)
            elif style == "sakura":
                if level >= 3:
                    for i, third in enumerate(("lower", "middle", "upper")):
                        out[x, y + i, z] = mod_ok("dramaticdoors:tall_macaw_spruce_paper_door",
                                                  {"facing": facing, "hinge": hinge, "open": "false", "third": third})
                else:
                    out[x, y, z] = mod_ok("mcwdoors:spruce_paper_door",
                                          {"facing": facing, "half": "lower", "hinge": hinge, "open": "false"})
                    out[x, y + 1, z] = mod_ok("mcwdoors:spruce_paper_door",
                                              {"facing": facing, "half": "upper", "hinge": hinge, "open": "false"})
            elif level >= 3:
                for i, third in enumerate(("lower", "middle", "upper")):
                    out[x, y + i, z] = mod_ok("dramaticdoors:tall_dark_oak_door",
                                              {"facing": facing, "hinge": hinge, "open": "false", "third": third})
            elif level == 2:
                out[x, y, z] = mod_ok("mcwdoors:spruce_western_door",
                                      {"facing": facing, "half": "lower", "hinge": hinge, "open": "false"})
                out[x, y + 1, z] = mod_ok("mcwdoors:spruce_western_door",
                                          {"facing": facing, "half": "upper", "hinge": hinge, "open": "false"})
            else:
                out[x, y, z] = mod_ok("mcwdoors:dark_oak_cottage_door",
                                      {"facing": facing, "half": "lower", "hinge": hinge, "open": "false"})
                out[x, y + 1, z] = mod_ok("mcwdoors:dark_oak_cottage_door",
                                          {"facing": facing, "half": "upper", "hinge": hinge, "open": "false"})
        if name.endswith("_trapdoor") and props.get("open") == "true":
            sh = "mcwwindows:dark_oak_shutter" if style in ("jiangnan", "port", "amber") else "mcwwindows:spruce_shutter"
            out[x, y, z] = mod_ok(sh, {"facing": facing, "hinge": "left", "open": "true"})
        if name in ("brown_stained_glass", "light_gray_stained_glass", "cyan_stained_glass",
                    "yellow_stained_glass", "glass"):
            if style == "jiangnan":
                out[x, y, z] = mod_ok("ultramarine:song_wooden_window",
                                      {"facing": facing if facing in ("east", "north", "south", "west") else "south",
                                       "hinge": "left", "open": "false", "powered": "false"})
            elif style == "port":
                win_face = "east" if facing in ("east", "west") else "north"
                out[x, y, z] = mod_ok("mcwwindows:bricks_window", {"facing": win_face, "part": "base"})
            elif style == "amber":
                win_face = "east" if facing in ("east", "west") else "north"
                out[x, y, z] = mod_ok("mcwwindows:sandstone_window", {"facing": win_face, "part": "base"})
            else:
                win = "mcwwindows:dark_oak_window" if style == "franconian" and level >= 3 else "mcwwindows:spruce_window"
                win_face = "east" if facing in ("east", "west") else "north"
                out[x, y, z] = mod_ok(win, {"facing": win_face, "part": "base"})
        if name == "barrel":
            out[x, y, z] = mod_ok("brewery:barrel_main",
                                  {"facing": facing if facing in ("east", "north", "south", "west") else "north",
                                   "half": "lower"})
            if (x, y + 1, z) not in out:
                out[x, y + 1, z] = mod_ok("brewery:barrel_main",
                                          {"facing": facing if facing in ("east", "north", "south", "west") else "north",
                                           "half": "upper"})
        if name == "brewing_stand":
            out[x, y, z] = mod_ok("yuushya:goods_shelf_wine", {"facing": "south"})
        if name == "candle":
            out[x, y, z] = mod_ok("supplementaries:candle_holder",
                                  {"candles": "1", "face": "floor", "facing": "north", "lit": "true"})
        if name == "lantern" and props.get("hanging") != "true":
            if style == "jiangnan":
                out[x, y, z] = mod_ok("ultramarine:red_lantern_streetlight",
                                      {"facing": "south", "lanterns": "2", "lit": "true"})
            elif style == "sakura":
                out[x, y, z] = mod_ok("yuushya:oriental_lantern", {"facing": "south"})
            else:
                out[x, y, z] = mod_ok("yuushya:medieval_lamp", {"facing": "south"})
        if name == "bookshelf":
            out[x, y, z] = mod_ok("vinery:spruce_wine_rack_big", {"facing": "south"})
        if name == "spruce_hanging_sign":
            out[x, y, z] = mod_ok("vinery:dark_cherry_hanging_sign", {})
        if name.endswith("_pressure_plate"):
            out[x, y, z] = mod_ok("brewery:table",
                                  {"facing": "south", "has_tablecloth": "true", "type": "none"})
    # timber braces on franconian upper walls
    if style == "franconian" and level >= 3:
        for (x, y, z), k in list(out.items()):
            if y >= 8 and k.endswith("mushroom_stem") or (isinstance(k, str) and "mushroom_stem" in k):
                if (x + z) % 7 == 0:
                    out[x, y, z] = mod_ok("supplementaries:timber_brace",
                                          {"flipped": "false", "has_block": "true"})
    # jiangnan extras
    if style == "jiangnan":
        zs = [z for (x, y, z) in out if y == 2]
        if zs:
            zf = max(zs)
            for x, y, z in list(out):
                if y == 1 and z == zf and out.get((x, y, z), "").endswith("stone_bricks"):
                    out[x, y, z] = mod_ok("ultramarine:carved_red_pillar_base", {})
                    if (x, 2, z) in out:
                        out[x, 2, z] = mod_ok("ultramarine:carved_red_pillar", {})
    return out


FALLBACK = {
    "mcwdoors:spruce_western_door": "minecraft:spruce_door",
    "mcwdoors:dark_oak_western_door": "minecraft:dark_oak_door",
    "mcwdoors:dark_oak_cottage_door": "minecraft:dark_oak_door",
    "mcwdoors:spruce_paper_door": "minecraft:cherry_door",
    "dramaticdoors:tall_dark_oak_door": "minecraft:dark_oak_door",
    "dramaticdoors:tall_macaw_spruce_paper_door": "minecraft:cherry_door",
    "mcwwindows:spruce_window": "minecraft:brown_stained_glass",
    "mcwwindows:dark_oak_window": "minecraft:brown_stained_glass",
    "mcwwindows:bricks_window": "minecraft:cyan_stained_glass",
    "mcwwindows:sandstone_window": "minecraft:yellow_stained_glass",
    "mcwwindows:spruce_shutter": "minecraft:spruce_trapdoor",
    "mcwwindows:dark_oak_shutter": "minecraft:dark_oak_trapdoor",
    "ultramarine:carved_wooden_door": "minecraft:dark_oak_door",
    "ultramarine:song_wooden_window": "minecraft:brown_stained_glass",
    "ultramarine:carved_red_pillar": "minecraft:dark_oak_log",
    "ultramarine:carved_red_pillar_base": "minecraft:stone_bricks",
    "ultramarine:red_lantern_streetlight": "minecraft:lantern",
    "brewery:barrel_main": "minecraft:barrel",
    "brewery:table": "minecraft:spruce_pressure_plate",
    "vinery:spruce_wine_rack_big": "minecraft:bookshelf",
    "vinery:dark_cherry_hanging_sign": "minecraft:spruce_hanging_sign",
    "yuushya:medieval_lamp": "minecraft:lantern",
    "yuushya:oriental_lantern": "minecraft:lantern",
    "supplementaries:daub_brace": "minecraft:mushroom_stem",
}


def generate_all(out_dir, repo=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    reports = []
    built = {}
    for item in CATALOG:
        pal, blocks, info_meta, geom = build_item(item)
        plan = out_dir / (item["file"] + ".plan")
        if plan.exists():
            plan.unlink()
        info = export_plan(plan, blocks)
        start = (0, 1, 4)
        goal = info_meta.get("door", (0, 1, 0))
        reached = walk_check(blocks, start, (goal[0], 1, min(4, goal[2] + 3))) or walk_check(blocks, start, goal)
        issues = geometry_check(item, blocks, geom, info_meta)
        reports.append({**item, **info, "door": info_meta.get("door"), "walk": reached,
                        "geometry": issues, "meta": info_meta, "geom": geom})
        built[item["id"]] = (blocks, info_meta, item)
        print(f"{item['file']}: {info['blocks']} blocks, dims {info['dims']}, "
              f"door {info_meta.get('door')}, walk {reached}, geom {issues or 'ok'}")
        if issues:
            print("  GEOMETRY", issues)
        if not reached:
            print("  WARNING: street-to-door walk failed", start, goal)
    # sandboxes
    sand, doors = build_sandbox(built)
    sand_path = out_dir / (SANDBOX["file"] + ".plan")
    if sand_path.exists():
        sand_path.unlink()
    sand_info = export_plan(sand_path, sand)
    missed = []
    for x, y, z, item in doors:
        if not walk_check(sand, (0, 1, 45), (x, y, z), limit=140):
            missed.append(item["file"])
    print(f"{SANDBOX['file']}: {sand_info['blocks']} blocks, missed {missed or 'none'}")
    reports.append({**SANDBOX, **sand_info, "walk_missed": missed, "doors": [
        {"file": it["file"], "pos": [x, y, z]} for x, y, z, it in doors]})
    # modded sandbox
    modded = dict(sand)
    # apply per-plot substitutions by translating back
    for row, iid, ax, front in PLOTS:
        src, meta_i, item = built[iid]
        local = {(x - ax, y, z - front): k for (x, y, z), k in sand.items()
                 if True}
        # replace only the stamped building volume
        sub = apply_mods(src, item)
        for (x, y, z), k in sub.items():
            modded[x + ax, y, z + front] = k if ":" in k else k
    # also upgrade plaza lamps
    for pos, k in list(modded.items()):
        base, props = parse_state(k if ":" in k else k)
        name = base.split(":")[-1]
        if name == "lantern" and props.get("hanging") != "true" and pos[1] >= 3:
            try:
                modded[pos] = mod_ok("yuushya:medieval_lamp", {"facing": "south"})
            except ValueError:
                pass
    B.clear()
    B.update(modded)
    sanitize(mods=True)
    mod_path = out_dir / (SANDBOX_MOD["file"] + ".plan")
    if mod_path.exists():
        mod_path.unlink()
    mod_info = export_plan(mod_path, modded)
    print(f"{SANDBOX_MOD['file']}: {mod_info['blocks']} blocks")
    reports.append({**SANDBOX_MOD, **mod_info})
    (out_dir / "upgrade_report.json").write_text(json.dumps(reports, ensure_ascii=False, indent=2), "utf8")
    (SKILL / "assets/mod_fallback.json").write_text(json.dumps(FALLBACK, ensure_ascii=False, indent=2), "utf8")
    if repo:
        pack_repo(Path(repo), out_dir)
    return reports


def pack_repo(repo, out_dir):
    plans = json.loads((repo / "plans.json").read_text("utf8"))
    titles = [item["file"] for item in CATALOG] + [SANDBOX["file"], SANDBOX_MOD["file"]]
    # drop old upgrade bins
    for title, blob in list(plans.items()):
        num = int(title.split()[0])
        if 60 <= num <= 76:
            old = repo / "plans" / blob
            if old.exists():
                old.unlink()
            plans.pop(title)
    for title in titles:
        raw = (out_dir / (title + ".plan")).read_bytes()
        blob = gzip.compress(raw, compresslevel=9, mtime=0)
        name = f"{title.split()[0]}-{hashlib.sha256(blob).hexdigest()[:12]}.bin"
        (repo / "plans" / name).write_bytes(blob)
        plans[title] = name
        print("packed", title, name, len(raw))
    # keep original key order for non-upgrades, then 75, 76, 60-74
    ordered = {}
    for k, v in json.loads((repo / "plans.json").read_text("utf8")).items():
        num = int(k.split()[0])
        if num < 60:
            ordered[k] = v
    for title in [SANDBOX["file"], SANDBOX_MOD["file"]] + [item["file"] for item in CATALOG]:
        ordered[title] = plans[title]
    (repo / "plans.json").write_text(json.dumps(ordered, ensure_ascii=False, separators=(",", ":")), "utf8")


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("work/upgrades")
    repo = None
    if "--repo" in sys.argv:
        repo = sys.argv[sys.argv.index("--repo") + 1]
    generate_all(out, repo)


if __name__ == "__main__":
    main()
