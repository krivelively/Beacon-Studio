# 灯塔沙盘 · Beacon Studio

## [Grok Bot 收 · 灯塔沙盘 Web 工具和建筑风格 Skill](skills/beacon-studio/SKILL.md)

接手时先读 [风格谱系](skills/beacon-studio/references/styles.md) 和 [工作台用法](skills/beacon-studio/references/web.md)。整个 [beacon-studio 文件夹](skills/beacon-studio) 可以独立复制，含 12 个可重建样板、8 份双翼建筑和 [蓝图校验工具](skills/beacon-studio/references/build.md)。网站目录和前端保留在仓库根目录。

在仓库根目录用 Python 3.10+ 执行下列命令，生成水碾坊并启动本地工作台。打开终端给出的地址，在左上菜单导入 `work/mill.plan`。三维预览需自行选择 Java 1.21.1 客户端资源 JAR。

```sh
python -B -X utf8 skills/beacon-studio/scripts/beacon.py generate 50 work/mill.plan
python -B -X utf8 skills/beacon-studio/scripts/beacon.py serve
```

[打开建筑图鉴](https://krivelively.github.io/Beacon-Studio/)　·　[进入三维工作台](https://krivelively.github.io/Beacon-Studio/studio.html)

[查看四城街景](https://krivelively.github.io/Beacon-Studio/?life=G3&scene=10#life)　·　[阅读湖城公告](https://krivelively.github.io/Beacon-Studio/?life=H3&scene=1#life)　·　[参观夜间星晶庭](https://krivelively.github.io/Beacon-Studio/?life=G3&scene=2#life)

## [八城改造前后对照](https://krivelively.github.io/Beacon-Studio/tones.html)

八座城镇共 21 组同机位街景。拖动分界线对照改造前后的屋顶、墙面和坡地，也可以点击「改造前」或「改造后」查看完整画面。选择城市和机位后，可直接复制地址分享。查看街景对照无需载入客户端材质。

从[赤翼城南桥](https://krivelively.github.io/Beacon-Studio/tones.html?city=L3&spot=0)看向住宅街，或近看[沿墙长阶](https://krivelively.github.io/Beacon-Studio/tones.html?city=L3&spot=2)。云瀑城与风铃坂也重整了临街高台、花池与挡土墙。

## [八城步行图](https://krivelively.github.io/Beacon-Studio/streets.html)

选择城市，点击青色门点即可查看从起点到门前的路线、距离与高差。可以拖动平移、缩放，也可以复制地址分享指定路线，例如[云瀑城西坡](https://krivelively.github.io/Beacon-Studio/streets.html?city=K3&door=104)。查看步行图无需加载客户端材质。

八座城重新铺设了主街、支巷和坡道。按蓝图中的地面、台阶、转弯平台和头顶净空检查，1,206 扇门均可沿铺装步行到达，不需要跳跃或爬梯。双开门按两扇统计。图鉴照片保留原有机位，最新道路以三维蓝图和步行图为准。

## 升级建筑样板

工作台左上「建筑蓝图」的「升级建筑」分类收录返工后的 15 份单体蓝图，以及两份总沙盘：`75 升级建筑总沙盘`（原版精修）和 `76 升级建筑总沙盘（1.21.1 模组精装版）`。入口一律朝南。三维预览仍先选本机 1.21.1 客户端 JAR，可同时或之后追加已核验的 NeoForge 模组 JAR；未加载模组时，76 号沙盘会用原版方块替代显示。生成命令：

```sh
python -B -X utf8 skills/beacon-studio/scripts/upgrade_city.py skills/beacon-studio/assets/upgrades --repo .
python -B -X utf8 skills/beacon-studio/scripts/beacon.py check skills/beacon-studio/assets/upgrades/75\ 升级建筑总沙盘.plan
python -B -X utf8 skills/beacon-studio/scripts/beacon.py check skills/beacon-studio/assets/upgrades/76\ 升级建筑总沙盘（1.21.1\ 模组精装版）.plan --mods skills/beacon-studio/assets/mod_blocks_1211.json
```

## 按建筑类型浏览

| 图鉴 | 收录内容 |
|---|---|
| [城镇](https://krivelively.github.io/Beacon-Studio/?category=town) | 圣洛迦城、赤翼城、云瀑城、风铃坂、云脊要塞、银桥谷城、镜湖盆城、银冠城，共 1,102 栋 |
| [村落](https://krivelively.github.io/Beacon-Studio/?category=village) | 雪松牧村、溪桥村、苹果湾村、银杉村，共 35 栋 |
| [部落](https://krivelively.github.io/Beacon-Studio/?category=tribe) | 霜角山部、双河谷部、湖心林部、河湾部落，共 145 栋 |
| [单体建筑](https://krivelively.github.io/Beacon-Studio/?category=building) | 3 栋西幻街屋、3 栋日系幻想建筑、2 栋独立地标和 16 种民居，可切换外观、檐下、背面 |

城镇有八张地图，村落和部落各有四张，合计收录 1,282 栋建筑。三个分类各有三组早期风格小样。切换分类时保留高山、河谷、盆地或银杉河谷的选择。银杉河谷的田地在各自地图的视角栏中。工作台的蓝图菜单也可按这四类筛选。

图鉴可直接查看。工作台可调整光影、剖切楼层、改建和导出 .plan 蓝图。

## [圣洛迦城 · 长廊街区](https://krivelively.github.io/Beacon-Studio/?category=town&region=M3)

沿广场西街走过双层拱廊、书铺与钟楼，往北穿过红瓦街巷，河边有木廊和屋顶露台。363 栋街屋、主教堂和修道院共计 365 栋。31 处井台与庭院、桥梁和城防设施另计。蓝图共 947,604 格，主要展示建筑外观，部分店铺设有门厅与柜台。

图鉴有 16 个实拍视角，使用 Java 1.21.1、Voxy 和 iterationT 光影。点击「下载蓝图」可直接保存 .plan 文件。工作台采用浏览器光照，门默认关闭。

[西街钟楼](https://krivelively.github.io/Beacon-Studio/?category=town&region=M3&angle=court)　·　[河岸](https://krivelively.github.io/Beacon-Studio/?category=town&region=M3&angle=banks)　·　[西街夜灯](https://krivelively.github.io/Beacon-Studio/?category=town&region=M3&angle=night)　·　[打开三维蓝图](https://krivelively.github.io/Beacon-Studio/studio.html?study=M3&view=detail&spot=0)

## [赤翼城 · 西幻河湾](https://krivelively.github.io/Beacon-Studio/?category=town&region=L3)

沿南桥过河，穿过双塔城门，在山腰的街市向西走，经过双尖塔教堂就能看到赤龙盘踞的烽火塔。向东登上三孔高架桥，再上两段石阶，就是金冠王堡。王堡广场比桥面高 114 格。

181 栋建筑包括 165 栋木框住宅与店铺、10 座独立城防塔、2 座风车、1 座水磨和 3 处主要地标。模型包含 949,600 个方块，赤龙、风车、钟面和水轮为静态造景。网页有 13 个视角和 5 条可切换的步行路线。

[玫瑰花窗](https://krivelively.github.io/Beacon-Studio/?category=town&region=L3&angle=rose)　·　[赤翼烽塔](https://krivelively.github.io/Beacon-Studio/?category=town&region=L3&angle=dragon)　·　[过桥登堡](https://krivelively.github.io/Beacon-Studio/studio.html?study=L3&gate=0)

## [云瀑城 · 三峰海崖王城](https://krivelively.github.io/Beacon-Studio/?category=town&region=K3)

双灯塔之间是港口的长码头。穿过下城，沿石阶上行 122 格就是王宫广场。西侧山脊是红顶修院，东峰的金色星环标出了观星台。三条支路分别通向西侧山脊、下城河桥和云瀑长桥。

[月夜](https://krivelively.github.io/Beacon-Studio/?category=town&region=K3&angle=night)　·　[峡谷长桥](https://krivelively.github.io/Beacon-Studio/?category=town&region=K3&angle=water)　·　[从港口登顶](https://krivelively.github.io/Beacon-Studio/studio.html?study=K3&gate=0)　·　[步行到观星台](https://krivelively.github.io/Beacon-Studio/studio.html?study=K3&gate=1)

全图有 151 栋住宅与商铺，加上王宫、修院、观星台、三座风车、五座独立塔楼与两座港口灯塔，共 164 处建筑。附属塔、桥头堡、城门、摊位和船只未另计。更新后的蓝图共 949,600 格。海面远景和远山由工作台渲染，地形是连续表层。风车、星环与帆船为静态造景。图鉴无需客户端，打开大型蓝图建议用支持硬件加速的电脑。

## [风铃坂 · 日系幻想山城](https://krivelively.github.io/Beacon-Studio/?category=town&region=J3)

南桥到钟堂广场高差 45 格。四圈街巷围绕山丘，南坡是风铃集市，东坡的溪水经过三处木桥，西坡有风车和气球泊台。全图含 59 栋住宅与店铺、钟堂、风车、泊台，共 62 处建筑。八片麦田、城门、墙塔和摊位另计。

[南门石桥](https://krivelively.github.io/Beacon-Studio/?category=town&region=J3&angle=gate)　·　[月夜](https://krivelively.github.io/Beacon-Studio/?category=town&region=J3&angle=night)　·　[俯视图](https://krivelively.github.io/Beacon-Studio/?category=town&region=J3&angle=top)　·　[从南桥登顶](https://krivelively.github.io/Beacon-Studio/studio.html?study=J3&gate=0)

图鉴提供 11 个预览角度，点「看高清大图」可直接查看原图。进入三维工作台后可选择四个城门，也能沿支路从集市走向溪桥。路线按静态蓝图采样，气球与风车为静态造景。下方的室内对照和四城街景保留原有案例。

## [西幻街屋 · 石瓦街](https://krivelively.github.io/Beacon-Studio/?category=building&family=oldtown)

三栋独立蓝图可以切换整栋、檐下、后坡和[屋顶细节](https://krivelively.github.io/Beacon-Studio/?category=building&family=oldtown&homes=tiles)。赤翼城内的 165 栋民居与商铺也改用了分层瓦面、木框窗、石基和后置灯光。

| 建筑 | 方块数 | 看点 |
|---|---:|---|
| [灰炉锻坊](https://krivelively.github.io/Beacon-Studio/studio.html?model=S6) | 11,593 | 高脊板岩屋、低檐铁匠棚、外置砖炉和木吊臂 |
| [苔石书院](https://krivelively.github.io/Beacon-Studio/studio.html?model=S7) | 19,005 | 铜绿檐口、石扶壁、塔楼和竖向长窗 |
| [旧桶酒馆](https://krivelively.github.io/Beacon-Studio/studio.html?model=S8) | 16,057 | 红褐陶瓦与深灰横翼、木廊和木桶招牌 |

## [日系幻想单体](https://krivelively.github.io/Beacon-Studio/?category=building&family=fantasy)

点「环看昼夜」即可左右拖动，或按方向键查看 24 个角度。切换晴昼和月夜时保留视角。预览使用三维沙盘预先拍摄的画面，无需游戏文件。点「三维蓝图」可自由移动、剖切和导出。

- [星砂调合屋](https://krivelively.github.io/Beacon-Studio/studio.html?model=S3)的帽尖垂着一颗星。穿过条纹雨棚，调合台在圆厅中央，右边通往玻璃温室。
- [风见云驿](https://krivelively.github.io/Beacon-Studio/studio.html?model=S4)把风车和邮驿搭在一座浮岛上。从二层木栈台能走到气球吊篮。风帆和气球为静态造景。
- [宵樱汤宿](https://krivelively.github.io/Beacon-Studio/studio.html?model=S5&time=night)在樱树间架了一座朱桥。穿过蓝色门帘，左侧通往露天汤池，右侧连着四层望楼。

店铺和飞行意象参考[吉卜力公园魔女之谷](https://ghibli-park.jp/about/majonotani.html)，格窗与通道参考[京都町家图解](https://plus.kyoto.travel/entry/kyomachiya)，屋檐反曲和椽木参考[铃鹿明神社的建筑解说](https://suzuka.or.jp/diary/2022/05/3606/)。三栋均为原创幻想设计。

## 四城的货物从哪里来

[银桥吊运埠](https://krivelively.github.io/Beacon-Studio/?life=G3&scene=10#life)　·　[三拱果市](https://krivelively.github.io/Beacon-Studio/?life=H3&scene=10#life)　·　[北关驮站](https://krivelively.github.io/Beacon-Studio/?life=F3&scene=10#life)　·　[布街夜灯](https://krivelively.github.io/Beacon-Studio/?life=V3&scene=11#life)

从桥面下到吊货的河埠，从湖堤穿过果市到栈桥，从北关山路拐入驮站，或沿东街的布棚走到商会。每张大城图都有一条短步道，沿街预览的下拉框里可以切回四条主街。蓝图中的货物、机械和摊位都是静态造景。

河埠木吊机借鉴[布鲁日起重机广场](https://www.visitbruges.be/en/things-to-do/culture-and-heritage/kraanplein-en-sint-jansplein-crane-square-and-st-johns-square)。湖堤市场的石拱借鉴[奇平卡姆登市场厅](https://historicengland.org.uk/listing/the-list/list-entry/1078442)，山路货栈参考[瑞士山口驮运](https://hls-dhs-dss.ch/de/articles/007968/2011-04-18/)。这些建筑按幻想城镇的比例和动线设计。

## 屋檐下的生活

[室内图鉴](https://krivelively.github.io/Beacon-Studio/?inside=0#rooms)　·　[紫晶讲堂](https://krivelively.github.io/Beacon-Studio/?inside=1#rooms)　·　[四楼星仪室](https://krivelively.github.io/Beacon-Studio/studio.html?study=V3&room=V3-02-0&level=3&time=gold)

图鉴收录 28 组室内实景，按城镇、村落和部落分别展示。点「改造前」和「现在」可同机位对照。点「走进这间屋」进入三维沙盘。地标导航里的「室内导览」可以按栋号和楼层切换，在「换视角」里依次查看正面、斜侧和回望视角。

[雪峰大炉厅](https://krivelively.github.io/Beacon-Studio/?inside=16#rooms)　·　[金秤与契据廊](https://krivelively.github.io/Beacon-Studio/?inside=17#rooms)　·　[双河舆图厅](https://krivelively.github.io/Beacon-Studio/?inside=20#rooms)　·　[湖畔寝宫](https://krivelively.github.io/Beacon-Studio/?inside=27#rooms)

银杉河谷 90 栋、三境 336 栋民居、75 栋公共建筑和 9 座庄园主楼，共 510 栋、1,045 层，含 35 处挑空回廊和 535 段层间木梯。三境的主楼以 -M 编号，侧塔、附房、城墙、田地和独立房型样本沿用原设计。布置按用途和开间复用构件，床铺、陶罐和光照使用网页近似效果，柜台和货物未绑定交易逻辑。

## 从城门到市集

[银桥谷城南门](https://krivelively.github.io/Beacon-Studio/studio.html?study=G3&gate=0)　·　[会馆与摊棚](https://krivelively.github.io/Beacon-Studio/?life=G3&scene=7#life)　·　[四城街巷](https://krivelively.github.io/Beacon-Studio/?life=G3&scene=8#life)

原有四城各有 12 个街景机位。可以从四座城门任选一处进城，也可以点「沿步道走」，拖动滑块或用加减键分段前进。主街通向商会市集，支路串联作坊和仓库，较窄的土路通往住宅和田地。路线以原始蓝图为准，预览不模拟车身碰撞。

云脊要塞有山路木材场，银桥谷城沿东街修了洗衣渠，镜湖盆城有带果架的长廊，银冠城把织机和染缸放在晾布架下。街道设计参考[亨利镇保护区评估中的沿街用地](https://www.southoxon.gov.uk/wp-content/uploads/sites/2/2023/01/HenleyCAA_19January2023.pdf#page=17)和[弗赖堡老城的水渠](https://visit.freiburg.de/en/freiburger-baechle)。

## 屋檐与山墙

[16 栋民居的檐下近照](https://krivelively.github.io/Beacon-Studio/?homes=eaves#housing)　·　[银桥谷城领主庄园](https://krivelively.github.io/Beacon-Studio/?region=G3&angle=court)

在房型区切换整栋外观、檐下仰视和[后坡与背檐](https://krivelively.github.io/Beacon-Studio/?homes=rear#housing)。点图片进入工作台。主檐向外挑，转角处用深色木梁包住椽头，倒置楼梯承接墙柱。三座领主庄园分别采用双山墙、错层石板屋脊和红瓦尖塔。

造型参考了[威斯敏斯特大厅木拱架](https://www.parliament.uk/about/living-heritage/building/palace/westminsterhall/architecture/the-hammer-beam-roof-/)、[博讷主庭院的木廊与老虎窗](https://musee.hospices-de-beaune.com/sites/musee/files/2022-06/Dossier%20de%20pr%C3%A9sentation%20-%20H%C3%B4tel-Dieu%20de%20Beaune%20-%20Hospices%20Civils%20de%20Beaune_0.pdf#page=5)和[布鲁日钟楼与市集大厅](https://press.visitbruges.be/en/experiencing-bruges/storylines/unesco-world-heritage/belfry)。塔尖、层高和瓦色按幻想中世纪风格设计。

## 第一次使用三维工作台

1. 用支持 WebGL 2 的桌面浏览器打开工作台，选择自己安装的 Java 版 1.21.1 客户端 JAR。常见位置是游戏目录中的 `versions/1.21.1/1.21.1.jar`。NeoForge 玩家可以选择对应版本的游戏客户端或完整资源 JAR。
2. 浏览器只在本机读取方块资源，不上传和执行 JAR。可勾选本机缓存，之后从操作帮助里清除。方块目录按 1.21.1 NeoForge 环境的 1,060 项登记数据生成。
3. 左键旋转，右键平移，滚轮缩放。按 K 选取方块，B 放置，E 移除，R 回到全景。使用右上角导出保存自己的修改。切换到其他设备前请导出蓝图。

工作台模拟日照和局部发光。特殊实体模型和动态贴图采用简化预览。蓝图用于设计，未模拟流体、重力、寻路或红石更新。完整大地图适合开启硬件加速的电脑。

## 静态部署

从仓库根目录启动静态 HTTP 服务即可运行。GitHub Pages 从 main 分支根目录发布。蓝图按需加载，`plans.json` 指向 gzip 压缩的蓝图文件。仓库不包含客户端 JAR、原版材质包或游戏存档。

感谢 Three.js、Lucide 与 JSZip。各自许可见库名对应的 LICENSE 文件。

非官方 Minecraft 项目，与 Mojang 和 Microsoft 无隶属关系，未获其认可。
