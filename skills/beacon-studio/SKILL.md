---
name: beacon-studio
description: 使用灯塔沙盘 Beacon Studio Web 工作台设计、改建和检查 Minecraft Java 1.21.1 城镇、村落、部落与单体建筑。适用于选择建筑风格、生成或提取 .plan、处理山城入户与坡道、设计屋顶和门面、验收建筑净空及制作同机位对照。
---

# 灯塔沙盘 · Grok Bot 收

先确认交付是新蓝图、修改现有地块，还是只做评审。已有建筑优先提取原稿，记录入口朝向、路面 Y 和不能动的坐标。保留原件，向新文件输出。

## 选择入口

- 先看 [风格谱系](references/styles.md)。按地形、行业、屋面和入户的组合选原型。改风格时先改轮廓和用途，再换材料。
- 需要网页编辑、剖切、试光或同机位对照时，读 [Web 工作台](references/web.md)。可直接打开[线上沙盘](https://krivelively.github.io/Beacon-Studio/studio.html)。
- 需要生成、修改或验收文件时，读 [蓝图与施工](references/build.md)。工具只需 Python 3.10+ 标准库，使用 UTF-8，不用启动游戏。

下列命令从 Skill 目录执行。脚本存放在其他位置时，把 `scripts/beacon.py` 换成实际路径。生成和检查可独立运行，列目录、提取、启动本地网站需要 [Beacon-Studio 仓库](https://github.com/krivelively/Beacon-Studio)。

```sh
python -B -X utf8 scripts/beacon.py generate 50 work/mill.plan
python -B -X utf8 scripts/beacon.py check work/mill.plan --connected
python -B -X utf8 scripts/beacon.py check assets/wings/silver_arcade.plan --clear 1 0 0 2 2 3
python -B -X utf8 scripts/beacon.py list
python -B -X utf8 scripts/beacon.py extract 39 work/silver.plan
python -B -X utf8 scripts/beacon.py serve
```

## 从路面到屋脊

1. 先画从公共入口到门前、开门、到柜台或楼梯的连续空区。坡地逐段处理，不给每栋房子单独垫高整个平台。门前检查脚下、头顶和转弯。
2. 在轮廓、墙体进退、门窗、檐底、屋脊、室内工作区之间建立用途关系。沿同一街道比较相邻三栋，从背面再看一次。街角、临水、沿坡三种地块不共用同一底座。
3. 将新稿写入独立 `.plan`，检查属性、重复坐标和约定净空。分离的岛屿或独栋群可以有多个组件。六面连通不能代替走路或方块支撑测试。
4. 汇报文件、入口方向、尺寸、可达性证据和未测项。区分离线数据检查、Web 预览与游戏实测。按本次要求决定是否另行导入存档或发布。
