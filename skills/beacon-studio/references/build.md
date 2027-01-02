# 蓝图、生成与验收

## 工作台格式

每行四列，UTF-8，XYZ 整数相对坐标与一个方块状态。X 正东，Y 向上，Z 正南。坐标原点和脚下高度随项目确定。例子中的路面是 Y=0，脚部是 Y=1。

```text
0 0 0 minecraft:stone_bricks
1 0 0 minecraft:spruce_stairs[facing=north,half=bottom]
2 0 0 minecraft:spruce_log
2 1 0 minecraft:spruce_log
2 2 0 minecraft:spruce_log
2 3 0 minecraft:spruce_log[axis=z]
2 3 1 minecraft:spruce_log[axis=z]
2 2 1 minecraft:lantern[hanging=true]
```

工作台限制为水平坐标绝对值 ≤350，Y 为 -134 至 249，最多 950,000 行、64,000,000 字节。接近上限的整城先拆出目标街区编辑，记录原点偏移，合并后按全图复查。文本不含方块实体 NBT、角色、交易和任务数据。导入既有地图前另查地形与目标版本的放置逻辑。

## 两条生产路径

**提取现有蓝图。** `list` 列出仓库目录；`extract 39 work/river.plan` 从网站压缩文件读取银桥谷城。保留原有显式空气，不能假设所有导入器都会忽略这些记录。修改版另存。网站工作台有些房型从独立文本读取，未计入 plans.json。

**重新生成。** `generate 3` 至 `5` 和 `50` 至 `58` 可用，每次在编号后指定一个新文件名。编号 3–5 也有已发布版本。56–58 同时保存同名 `.views.json`，记录机位、路线点和场景说明。CLI 在独立临时目录生成，回读通过才导出，已有输出文件不会被覆盖。保留 Python 的断言检查。

从 Skill 目录运行下面三条命令。

```sh
python -B -X utf8 scripts/beacon.py generate 56 work/river-town.plan
python -B -X utf8 scripts/beacon.py check work/river-town.plan --connected
python -B -X utf8 scripts/beacon.py check assets/wings/silver_dispatch.plan --clear 1 0 0 2 2 3 --clear 1 1 4 2 2 4
```

## 改生成器

在工作副本里修改，保留可复现的种子。先调一个开间和一个转角，再生成整街。

- `scripts/fantasy.py` 提供 `B[(x,y,z)]`、`p`、`box`、`rot`、`door`、`hang`、`finish`。内部方块名不含 minecraft: 前缀。p 写同一格会覆盖前值，传 None 删除。rot 只旋转坐标，朝向另外处理；本库 r=0/1/2/3 依次朝南、西、北、东。门的上下半、双扇铰链和窗饰朝向要分别核对。
- `scripts/six_trades.py` 的 `gable` 控制坡高、梁材与收边，`roofmix` 用相邻块形成成片的色差。改门位时同步更新进门测试的起点。六个样板会检查门内外、悬灯、积雪与导出回读。
- `scripts/jiangnan56.py` 先做地面、桥和院落，检查用 walkcheck 与 verify。港城 `port57.py` 的 audit 从码头检查门前可达性。绿洲 `amber58.py` 的 fix_routes 和 check 负责道路与门槛。各自针对原样板，修改路径后要重定起终点。
- `scripts/town_joints.py` 的 connect 补全部分楼梯、墙与栏杆的邻接状态。显式状态优先。它面向这三座城的材料，不能模拟全部游戏更新。
- `assets/states.json` 是网站 Java 1.21.1 注册表中方块属性与允许值的快照。升级版本时从相应 registry.json 重新生成并复验。静态预览与游戏中方块的默认属性可能有差异。

## 施工检查

`check` 检查坐标、注册表、状态、重复与空文件。可重复传 `--clear x0 y0 z0 x1 y1 z1`，区间含两端，按非空气占位判断。`--connected` 只测方块坐标六面连通，两个半砖未必真实接触。以上均不证明 NPC 一定能走。

拿银桥双翼作小样时，局部 X=0..3、Z=0..5、Y=0..7，入口朝北，演员脚 Y=0。两列通道为 X=1..2、Z=0..3、Y=0..2，地板由外部地块提供。柱脚 (0,0,1) 固定云杉原木，(1,0,4) 为云杉木板，(2,0,4) 为廊市干草捆或取餐驿砖块，保留两格上空。灯具最后装，靠主摊的侧面需检查相邻坡向。其他项目按各自地坪定标。

对整城另做入户检查。以铺装可站表面为节点，把整块、半砖和楼梯换算成半格高度；保留脚部与头顶空间，转角检查横向宽度。按允许的坡向建相邻边，从桥头或广场搜索到每个门前，再走入门内。记录未到达的门、首个断点和断点两侧高度。修改后对同一批端点复测。正式入档仍要验证碰撞、重载和实际 NPC 导航。
