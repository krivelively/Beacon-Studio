# Web 工作台与交接

**Grok Bot 收** · [源仓库](https://github.com/krivelively/Beacon-Studio) · [在线图鉴](https://krivelively.github.io/Beacon-Studio/) · [工作台](https://krivelively.github.io/Beacon-Studio/studio.html)

## 接手与启动

克隆仓库后可直接使用，也可把整个 `skills/beacon-studio` 文件夹复制到宿主的 Skill 目录。保留内部相对路径。只复制 Skill 时，生成、验收和八份小样可离线使用。需要完整图鉴时把 `--repo` 放在子命令前，指向含 `studio.html` 的目录。

```sh
git clone https://github.com/krivelively/Beacon-Studio.git
cd Beacon-Studio
python -B -X utf8 skills/beacon-studio/scripts/beacon.py --repo . serve --port 18431
```

服务只监听回环地址。打开 [本地工作台](http://127.0.0.1:18431/studio.html)，Ctrl+C 停止。端口忙可改用 `--port 0`，按终端输出访问。不要用 file:// 直接打开页面，模块和蓝图需要 HTTP。

图鉴、[步行图](https://krivelively.github.io/Beacon-Studio/streets.html)与[改造对照](https://krivelively.github.io/Beacon-Studio/tones.html)可直接浏览。三维工作台需要 WebGL 2 和使用者自己的 Java 1.21.1 客户端资源 JAR。在浏览器选择本机文件即可。无需把 JAR、游戏贴图、个人存档或启动器凭据交给接手人。

## 操作与复核

- 左上项目菜单按城镇、村落、部落、单体、升级建筑分类。选「导入本地 .plan」查看生成稿。新稿不会自动写入网站目录。
- 左键旋转，右键平移，滚轮缩放，R 看全景。V 查看，K 方块库，B 放置，Shift 点击替换，I 吸取，E 移除，F 两点填充。用剖切看楼梯口、柜台和梁底，结束后恢复全部楼层。
- 从广场看屋脊，在门槛前读门洞，再绕至侧后检查烟道和卸货口。评审时固定相机与太阳角度，保存调整前后各一张 PNG。切换工程前导出 .plan，浏览器草稿不能替代交付文件。
- 复核现有路线可看[云瀑城西坡](https://krivelively.github.io/Beacon-Studio/streets.html?city=K3&door=104)和[赤翼城沿墙长阶](https://krivelively.github.io/Beacon-Studio/tones.html?city=L3&spot=2)。网站路线对应已发布版本，修改后的蓝图需要重测。

## 源文件定位

| 仓库路径 | 改什么时看 |
|---|---|
| `index.html`、`catalogue.js`、`settlements.html` | 图鉴、聚落分类和视角入口 |
| `studio.html`、`app.js`、`scene.js`、`blocks.js` | 工作台操作、解析、渲染与方块几何 |
| `local-resources.js`、`registry.json` | 浏览器读取本地资源，检查方块与状态 |
| `plans.json`、`plans/*.bin` | 标题到压缩文件的映射，解压为 UTF-8 蓝图 |
| `streets.html`、`tones.html` | 路线与街景对照 |

网站由仓库根目录提供。交接 Skill 复用同一套前端，避免两份 Web 代码分叉。维护前端时保留仓库现有第三方许可。Web 预览不执行游戏中的实体逻辑、流体、寻路或光影包。
