# MC-Template 随机世界生成模块执行规范（供 GPT 直接执行）

> **执行定位**：本文档是可直接交由 GPT / Coding Agent 端到端落地实现的工程级执行规范。请严格按照本文档定义的架构边界、文件路径、数学公式、NBT 字节规范、JSON/NPZ 数据契约与验收标准完成编码与测试，**禁止自行删减约束或猜测模糊行为**。

---

## 一、任务目标与红线约束

### 1.1 核心目标
将 `MC-Template` 从“仅导出静态结构模板索引”升级为**独立闭环的 Minecraft 1.16.5 随机世界生成模块**。主项目通过在本仓库执行命令行指令（`python main.py generate ...`），即可一步获取由**同一内存体素画布（Single Source of Truth, SSOT）**同源导出的三项随机地图数据：
1. **Minecraft 1.16.5 标准世界存档目录（`world/`）**：含 `level.dat` 与 `region/r.<rx>.<rz>.mca`，可直接被游戏客户端、服务端或 MineRL `<FileWorldGenerator src="..." />` 加载。
2. **紧凑三维方块数据（`voxels.npz`）**：NumPy 压缩三维体素网格与规范化方块状态调色板，供主项目零解析直接读取。
3. **地图语义清单（`manifest.json`）**：仅包含世界元信息、建筑实例、世界坐标系入口锚点、三维/二维包围盒与正交路网拓扑。

### 1.2 职责边界与红线约束（必须严格遵守）
1. **向后兼容红线**：
   - **严禁破坏**现有的 `python main.py`（试读）、`build`、`filter`、`verify` 四个命令及输出契约。
   - **严禁修改** `output/templates.json`（866 条）、`output/worldgen_templates.json`（296 条）和 `output/metadata.json` 的既有字段与校验逻辑。
   - 既有单元测试 `tests/test_exporter.py` 与 `tests/test_structures.py` 必须 100% 原样通过。
2. **依赖与环境红线**：
   - 使用项目既有 Python 3.10 环境（`conda run -n mc-template`），**严禁新增任何第三方 pip 依赖**。仅允许使用 `requirements.txt` 已有的 `nbtlib==2.0.4`、`numpy>=1.24,<2`、`tqdm` 以及 Python 标准库（`gzip`, `zlib`, `struct`, `json`, `random`, `hashlib`, `pathlib` 等）。
3. **版本与方块 ID 红线**：
   - 目标版本严格锁定 **Minecraft Java 1.16.5（`DataVersion = 2586`）**。
   - 道路默认方块必须使用 1.16.5 原生 ID **`minecraft:grass_path`**（严禁误用 1.17+ 才改名的 `minecraft:dirt_path` 或其他跨版本方块）。
4. **模块职责切分红线**：
   - 本模块只负责：**超平坦地形铺设 + 原生建筑模板抽样/清洗/旋转放置 + 正交路网铺设 + 三端数据同源导出与离线自检**。
   - **严禁**在本模块内耦合 2D/3D 可通行导航图构建、A* 寻路连通性搜索或自然语言指令生成（这些全部交由主项目基于 `voxels.npz` 和 `manifest.json` 处理）。

---

## 二、目录结构与新增模块职责

保持现有 `src/*.py` 零侵入，在 `src/worldgen/` 下组织新增代码，并在 `main.py` 中挂载子命令：

```text
main.py                            # [修改] 新增 generate 与 verify-map 两个子命令
README.md                          # [修改] 补充世界生成 CLI 参数、三端产物格式与主项目调用示例
src/
  config.py                        # [微调] 新增 DEFAULT_MAPS_OUTPUT = PROJECT_ROOT / "output" / "maps"
  extractor.py                     # [不修改]
  nbt_reader.py                    # [不修改]
  classifier.py                    # [不修改]
  entrances.py                     # [不修改]
  exporter.py                      # [不修改]
  worldgen/                        # [新增子包]
    __init__.py                    # 暴露 generate_world(spec) 与 verify_generated_map(map_dir)
    spec.py                        # WorldSpec 数据类、默认值、--spec JSON 与 CLI 参数合并与合法性校验
    geometry.py                    # 0/90/180/270 度局部到世界坐标变换、朝向旋转映射、AABB 包围盒碰撞工具
    sampler.py                     # 独立随机源、关键词配额优先抽样、4 种主题补齐、沉船多调色板抽样
    layout.py                      # 主入口判定、朝向反解、三种正交拓扑（plaza_hub / crossroads / multi_cluster）与路网生成
    rotator.py                     # 读取模板 NBT、同坐标后写覆盖、Jigsaw/StructureBlock 清洗、方块态全属性旋转、TileEntity 转换
    canvas.py                      # VoxelCanvas 单一内存三维画布（超平坦地层初始化、平铺道路绘制、建筑贴图、TileEntity 收集）
    anvil_exporter.py              # 1.16.5 (DataVersion 2586) level.dat 与 region/r.x.z.mca 编码器及反向解码读取器
    voxel_exporter.py              # voxels.npz 压缩三维数组与调色板导出器
    manifest_exporter.py           # manifest.json 语义清单生成与写出
    verifier.py                    # 生成地图离线完整性校验（.mca 反向解码逐体素比对 voxels.npz、包围盒无碰撞、零违禁块残留）
tests/
  test_exporter.py                 # [不修改]
  test_structures.py               # [不修改]
  test_worldgen_rotator.py         # [新增] 全量 296 模板 × 4 旋转角 = 1184 次清洗旋转单测
  test_worldgen_layout.py          # [新增] 配额满足、三种拓扑零碰撞、入口朝向道路对齐单测
  test_worldgen_pipeline.py        # [新增] CLI generate / verify-map 端到端测试、同 seed 确定性测试、.mca 与 voxels.npz 逐体素一致性测试
```

---

## 三、命令行接口契约（`main.py`）

### 3.1 `python main.py generate` 参数定义

| CLI 参数 | 类型 | 默认值 | 校验与行为说明 |
|---|---|---|---|
| `--library` | `Path` | `DEFAULT_OUTPUT` (`output`) | 模板库目录，必须存在已生成的 `worldgen_templates.json`、`metadata.json` 和 `structures/` |
| `--output-dir` | `Path` | 必填（或由 `--spec` 提供） | 本次生成地图数据包的输出目录 |
| `--spec` | `Path \| None` | `None` | 可选 JSON 请求文件路径；若同时传入 `--spec` 与显式 CLI 参数，**显式传入的 CLI 参数优先级高于 `--spec` 文件字段** |
| `--seed` | `int \| None` | `None` | 随机种子；未传时使用 `secrets.randbits(63)` 生成非负 63 位整数（兼容 Java `long` 有符号正数范围 `0 .. 2^63-1`），并写入 `manifest.json` |
| `--topology` | `str` | `"auto"` | 枚举：`auto`, `plaza_hub`, `crossroads`, `multi_cluster` |
| `--theme` | `str` | `"auto"` | 枚举：`auto`, `single_style`, `mixed_style`, `frontier_abandoned`, `landmark_expedition` |
| `--style` | `str \| None` | `None` | 可选：`plains`, `desert`, `savanna`, `snowy`, `taiga`；指定后主村落风格锁定为该值 |
| `--building-count` | `int` | `10` | 目标建筑与地标总数（不含自动点缀的 `prop` 路灯/花坛），范围 `1 <= count <= 60`；若 `--quota` 总和大于 `--building-count`，自动将目标总数上调为 `sum(quota.values())` |
| `--quota` | `str \| None` | `None` | JSON 对象字符串，如 `'{"house": 4, "library": 1, "watchtower": 1}'`；各值必须为非负整数 |
| `--surface-y` | `int` | `4` | 超平坦地表方块所在世界 `Y` 坐标，要求 `4 <= surface_y <= 200`（保证最大埋深 `placement_ground_y=3` 的模板 `origin_y >= 2` 不触碰 `y=0` 基岩） |
| `--road-block` | `str` | `"minecraft:grass_path"` | 铺设在 `y = surface_y` 的道路方块状态字符串 |
| `--border-margin` | `int` | `16` | 内容包围盒外扩的平坦草地边距（格），最终世界水平边界再向外对齐到 `16` 的整数倍（Chunk 边界），要求 `border_margin >= 8` |
| `--safe-lava` | `flag` | `False` | 传入 `--safe-lava` 时，模板内所有 `minecraft:lava` 替换为 `minecraft:magma_block` |
| `--overwrite` | `flag` | `False` | 若 `--output-dir` 已存在且非空：未传 `--overwrite` 时报错退出；传入时原子替换该目录 |
| `--json-stdout` | `flag` | `False` | 传入时，`stdout` **仅输出一行或多行合法 JSON 回执**，任何提示或报错信息全部输出到 `stderr` |

### 3.2 `--spec` JSON 文件格式（供主项目免转义传参）
```json
{
  "library": "output",
  "output_dir": "output/maps/episode_001",
  "seed": 20261210,
  "topology": "auto",
  "theme": "auto",
  "style": null,
  "building_count": 12,
  "quota": {
    "house": 5,
    "library": 1,
    "smith": 1,
    "watchtower": 1
  },
  "surface_y": 4,
  "road_block": "minecraft:grass_path",
  "border_margin": 16,
  "safe_lava": true,
  "overwrite": true
}
```

### 3.3 `--json-stdout` 标准输出协议与原子发布规则
1. **同盘暂存与原子发布**：在 `output_dir.parent` 下创建独占临时目录（如 `.mc-map-build-<name>-<pid>`），在临时目录内完成 `world/`、`voxels.npz`、`manifest.json` 的写出并调用 `verify_generated_map(stage_dir)` 自检通过后，再移动/替换至 `output_dir`。任何异常必须回滚并清理临时目录，返回退出码 `1`。
2. **`--json-stdout` 成功输出结构**（路径统一使用绝对路径的字符串）：
```json
{
  "status": "ok",
  "seed": 20261210,
  "topology": "crossroads",
  "theme": "mixed_style",
  "building_count": 12,
  "prop_count": 4,
  "world_bounds": {
    "min": [-80, 0, -80],
    "max": [95, 31, 95],
    "size": [176, 32, 176]
  },
  "output_dir": "D:/Coding/MC_Template/output/maps/episode_001",
  "world_dir": "D:/Coding/MC_Template/output/maps/episode_001/world",
  "voxels_path": "D:/Coding/MC_Template/output/maps/episode_001/voxels.npz",
  "manifest_path": "D:/Coding/MC_Template/output/maps/episode_001/manifest.json"
}
```

### 3.4 `python main.py verify-map` 命令
```powershell
python main.py verify-map --map-dir output/maps/episode_001 [--json-stdout]
```
仅读取磁盘上的 `<map_dir>`，执行完整的三端一致性、包围盒无碰撞与违禁块零残留校验，成功返回 `0`，失败返回 `1` 并指出具体错误项。

---

## 四、生成流水线核心算法规范

### 4.1 确定性抽样与配额求解（`src/worldgen/sampler.py`）

1. **随机状态彻底隔离**：只允许使用 `rng = random.Random(spec.seed)`，所有集合遍历前必须先 `sorted(...)`，杜绝 Python `set`/`dict` 哈希随机化导致跨进程结果漂移。
2. **主题自动决策**：
   - 当 `theme == "auto"` 时，由 `rng` 按权重抽取：`single_style` (35%)、`mixed_style` (30%)、`frontier_abandoned` (15%)、`landmark_expedition` (20%)。
   - 若用户显式传了 `--style`，主风格固定为该值；否则从 `["desert", "plains", "savanna", "snowy", "taiga"]` 中由 `rng` 抽取主风格（`mixed_style` 再抽取第 2 个不同辅风格）。
   - 若 `--quota` 中显式要求了 `"abandoned"` 或 `"portal"` / `"shipwreck"` / `"watchtower"` 等标签，即使主题是 `single_style`，显式配额部分也不受主题过滤限制（**显式配额优先级高于主题过滤**）。
3. **两阶段抽样算法**：
   - **阶段 1（满足显式 `--quota`）**：
     - 对 `quota` 中所有 `count > 0` 的关键词，先在 296 条 `worldgen_templates.json` 中检索 `keyword in record["keywords"]`（若匹配数为 0，立即抛出清晰的 `ValueError` 指明无效或无匹配的关键词）。
     - 按匹配候选集大小**升序**处理各配额项（稀缺标签优先分配）。
     - 同一配额项内：优先从尚未被选中的候选池（且尽量契合当前主题风格）中无放回抽样；若候选池耗尽（如请求 `{"igloo": 3}` 但全库只有 1 个 `igloo/top`），允许有放回复用，但在分配旋转建议时优先错开旋转角。
     - 注意：若 `quota` 显式请求了 `"prop"` 或 `"lamp"`，将其计入装饰队列或按请求放置；常规建筑配额计入主体布局列表。
   - **阶段 2（按主题补齐剩余 `building_count` 槽位 + 自动抽取 `prop`）**：
     - `single_style`：从主风格的 `core_building`（`complete_building`）中补齐；若拓扑为 `plaza_hub` 且尚未包含 `town_center`，优先补入 1 个主风格的 `town_center`。
     - `mixed_style`：从主、辅两种风格的 `core_building` 中混合补齐。
     - `frontier_abandoned`：70% 主风格 `core_building` + 30% 同风格 `abandoned_building`。
     - `landmark_expedition`：主体为 `core_building`，并至少补入 1~2 个 `special_landmark`（如 `watchtower` + 1~2 个配套 `camp_component` 帐篷/木笼/靶场，或 `ruined_portal` / `whole_ship` / `igloo`）。
     - **路灯/街景小件（`prop`）**：不占用 `building_count` 主建筑名额，按 `min(8, max(2, building_count // 3))` 自动抽取同风格 `worldgen_tier == "prop"` 模板用于路口/街边点缀。
4. **调色板索引确定**：
   - 若 `record["palette_count"] == 1`，`palette_index = 0`。
   - 若 `record["palette_count"] > 1`（8 艘完整沉船 `palette_count == 8`），由 `rng.randrange(record["palette_count"])` 确定唯一 `palette_index`（复用同一模板时优先选不同 `palette_index`）。

---

### 4.2 几何变换、入口对齐与三种正交拓扑布局（`geometry.py` & `layout.py`）

#### 4.2.1 局部到世界坐标旋转数学契约（必须严格一致）
Minecraft 水平坐标系：**东为 `+X`，南为 `+Z`，上为 `+Y`**。俯视 XZ 平面时，`+X` 向右、`+Z` 向下，绕 `+Y` 轴顺时针旋转角 $R \in \{0, 90, 180, 270\}$：

1. **尺寸变换**（原尺寸 $(S_x, S_y, S_z)$）：
   - $R \in \{0, 180\} \implies (S'_x, S'_y, S'_z) = (S_x, S_y, S_z)$
   - $R \in \{90, 270\} \implies (S'_x, S'_y, S'_z) = (S_z, S_y, S_x)$
2. **局部整数格点 $(x, y, z) \in [0, S_x-1] \times [0, S_y-1] \times [0, S_z-1]$ 旋转后局部坐标 $(x', y', z')$**：
   - $R = 0$: $(x', y', z') = (x, y, z)$
   - $R = 90$: $(x', y', z') = (S_z - 1 - z, y, x)$
   - $R = 180$: $(x', y', z') = (S_x - 1 - x, y, S_z - 1 - z)$
   - $R = 270$: $(x', y', z') = (z, y, S_x - 1 - x)$
3. **水平方向字符串顺时针旋转映射**：
   - 单次顺时针 $90^\circ$：`north -> east -> south -> west -> north`；`up` 与 `down` 不变。
   - 旋转 $R$ 度即连续应用 $(R // 90) \pmod 4$ 次单步映射。
4. **世界坐标换算**：
   - 垂直原点严格按 `worldgen_templates.json` 中的实测对齐高度计算：
     `origin_y = spec.surface_y + 1 - record["placement_ground_y"]`
   - 设旋转后建筑在世界中的最小角放置原点为 `(origin_x, origin_y, origin_z)`，则任意局部点旋转后对应的世界坐标为：
     `(wx, wy, wz) = (origin_x + x', origin_y + y', origin_z + z')`
   - 建筑世界闭区间包围盒为：
     `min = [origin_x, origin_y, origin_z]`, `max = [origin_x + S'_x - 1, origin_y + S'_y - 1, origin_z + S'_z - 1]`。

#### 4.2.2 主入口选取与道路接入点计算
读取选定变体的导航信息：`nav = record["palette_variants"][palette_index]["navigation_override"] or record`。
1. **主入口优先级**：
   - 第 1 优先：`nav["entrances"]` 中 `role == "street_entrance"` 且 `outdoor_facing in {"north", "east", "south", "west"}` 的条目。
   - 第 2 优先：`role == "street_connection"` 且 `outdoor_facing` 有效的条目。
   - 第 3 优先：`role == "exterior_candidate"` 且 `outdoor_facing` 有效的条目。
   - 兜底（如沉船、废弃传送门、前哨站木笼/靶场等无外门或 `damaged` 模板）：在未旋转包围盒上合成一条虚拟正面入口 `role = "virtual_front"`，默认未旋转 `outdoor_facing = "south"`，锚点取南侧底边中心 `[S_x // 2, record["placement_ground_y"], S_z - 1]`。
2. **根据道路方位自动反解旋转角 $R$**：
   - 若地块要求建筑正面朝向世界方向 $D_{\text{target}} \in \{\text{north}, \text{east}, \text{south}, \text{west}\}$，而主入口未旋转时的 `outdoor_facing` 为 $D_0$，则唯一旋转角 $R = (( \text{idx}(D_{\text{target}}) - \text{idx}(D_0) ) \bmod 4) \times 90$（其中 `idx`: `north=0, east=1, south=2, west=3`）。
3. **门外接入点 `approach_world_pos`（支路终点）**：
   - 设主入口旋转后的参考世界坐标（若有 `connector_positions` 优先取首个连接点旋转后世界坐标，否则取 `pos` 旋转后世界坐标）为 `(ex, ey, ez)`，旋转后 `outdoor_facing` 单位向量为 `(dx, dz)`。
   - 沿 `(dx, dz)` 向建筑包围盒外侧推进，取**刚好踏出建筑 `footprint_xz` 包围盒外的第 1 格**：
     - `outdoor_facing == "north"` (`dz = -1`): `approach_xz = (ex, bbox_min_z - 1)`
     - `outdoor_facing == "south"` (`dz = +1`): `approach_xz = (ex, bbox_max_z + 1)`
     - `outdoor_facing == "west"` (`dx = -1`): `approach_xz = (bbox_min_x - 1, ez)`
     - `outdoor_facing == "east"` (`dx = +1`): `approach_xz = (bbox_max_x + 1, ez)`
   - `approach_world_pos = [approach_x, spec.surface_y + 1, approach_z]`（脚部可站立坐标，其正下方 `y = spec.surface_y` 铺设道路方块）。

#### 4.2.3 三种正交拓扑布局器（`layout.py`）
当 `topology == "auto"` 时，若 `building_count >= 12` 从三种拓扑中等概率抽取；若 `building_count < 6` 优先从 `plaza_hub` 与 `crossroads` 中抽取。

1. **`crossroads`（十字主街型）**：
   - 以原点 `(0, 0)` 为十字路口中心，生成东西向（沿 `X` 轴，`z in [-1, 1]`，宽 3 格）和南北向（沿 `Z` 轴，`x in [-1, 1]`，宽 3 格）两条正交主干道。
   - 建筑沿四条街臂两侧排布：街边退线距离 `setback` 取 `3~6` 格（由 `rng` 微抖动），相邻建筑包围盒间距至少 `4` 格；面向主干道自动设置 $D_{\text{target}}$，并生成从 `approach_world_pos` 垂直连向主干道中心线的正交支路（spur，宽 2 格，`prop` 小件可贴近街角 1~2 格摆放且无需单独铺支路或仅铺 1 格连接）。
   - 主干道长度按实际排布的最远建筑自动裁剪（外延 4 格收尾）。
2. **`plaza_hub`（中心广场型）**：
   - 若抽样列表中含有 `subcategory == "town_center"`，将其置于原点中央，围绕其包围盒外扩 3 格构建矩形环路（宽 3 格）；若无 `town_center`，则在中央构建 `11×11` 环形/实心广场路网。
   - 四周沿环路北、南、西、东四条外侧边正交排布核心建筑（正面朝向环路）；若建筑较多（`> 8`），从环路四角或四边中点向外延伸辐射主街排布外层建筑（农田、畜栏、独立地标优先放外层）。
3. **`multi_cluster`（多聚落簇型）**：
   - 将建筑划分为 2~3 个功能簇（例如：簇 1 主村落核心、簇 2 边疆废弃区或前哨站瞭望塔+营地组件区、簇 3 远端传送门/沉船地标区）。
   - 各簇中心相距 `36 ~ 60` 格（保证簇间有清晰的开阔草地分隔），簇内采用迷你十字街或单主街排布，簇与簇之间用宽 3 格的正交 `L` 型主干道（最多 1 个直角拐弯节点）连通。
4. **硬性几何不变量（布局器必须保证）**：
   - **零建筑重叠**：任意两个建筑/小件实例的二维投影 `footprint_xz` 之间至少间隔 `>= 2` 格（主体建筑之间 `>= 4` 格），严禁任何包围盒相交。
   - **道路不侵入建筑**：所有主干道、环路及支路的水平格点集合严禁与任何建筑实例的 `footprint_xz` 相交（这样道路绝不会覆盖建筑墙体、门槛或门前自带台阶）。
   - **出生点安全**：`spawn_pos = [sx, spec.surface_y + 1, sz]` 选在主路网中心节点（若 `plaza_hub` 中央放了 `town_center`，则选在南侧环路中心节点），确保出生点及上方两格为纯空气且脚下为坚实道路方块。

---

### 4.3 原版 NBT 清洗、方块态全属性旋转与画布合成（`rotator.py` & `canvas.py`）

#### 4.3.1 规范化方块状态表示
统一使用确定性字符串格式作为画布调色板键：
- 无属性方块：`"minecraft:stone"`
- 含属性方块：属性键按**字典序升序**排列，格式 `"minecraft:oak_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]"`。
- 提供双向无损工具函数：`parse_block_state(state_str) -> (name: str, props: dict[str, str])` 与 `format_block_state(name: str, props: dict[str, str]) -> str`。

#### 4.3.2 模板 NBT 清洗规则（严格按顺序执行）
1. **解析与覆盖去重**：读取 `.nbt` 原文件，按 `blocks` 列表顺序构建有效网格 `final_grid[pos] = block_compound`（同坐标后写记录覆盖先写记录，与 `src/nbt_reader.py` 完全一致）。未出现在 `final_grid` 中的局部坐标为隐式留空，**跳过不写**。
2. **调色板选取**：单调色板取 `root["palette"]`；多调色板取 `root["palettes"][palette_index]`。
3. **特殊块过滤与替换**：
   - `name == "minecraft:structure_void"`：**跳过不写**（保留画布已有超平坦泥土/草地或空气）。
   - `name in {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}`：统一规范化为 `"minecraft:air"` 写入画布（用于挖空室内空间），不携带 TileEntity。
   - `name == "minecraft:structure_block"`（8 艘完整沉船内的 3 个 `DATA` 块）：统一替换为 `"minecraft:air"` 写入画布，**丢弃其 `nbt` 方块实体**。
   - `name == "minecraft:jigsaw"`：
     - 读取 `block["nbt"]["final_state"]` 字符串并做清洗：去除首尾空白；若末尾存在多余的 `]`（如原版 `savanna_lamp_post_01` 的 `"...west=false]]"`），循环剥离末尾多余 `]` 直至左右方括号配平；若为空或无法解析出合法 `namespace:block` 名称，回退为 `"minecraft:air"`。
     - 解析清洗后的 `final_state` 得到替换后的 `(name, props)`（若替换结果恰好为 `"minecraft:structure_void"` 则同样跳过不写），**丢弃原 `minecraft:jigsaw` 的 `nbt` 方块实体**。
   - 若 `spec.safe_lava is True` 且 `name == "minecraft:lava"`：替换为 `("minecraft:magma_block", {})`。

#### 4.3.3 方块状态全属性旋转规则（绕 `+Y` 顺时针旋转 $R \in \{0, 90, 180, 270\}$）
设旋转四分之一圈次数 $k = (R // 90) \bmod 4$。当 $k > 0$ 时，对 `props` 执行以下精确变换（已覆盖 1.16.5 全库 296 模板的全部 37 类属性键）：
1. **`facing`**：若值在 `("north", "east", "south", "west")` 中，按顺时针循环移动 $k$ 步；若为 `"up"` 或 `"down"`，保持不变。
2. **`axis`**：当 $k \in \{1, 3\}$（即 $90^\circ$ 或 $270^\circ$）时，`"x"` 与 `"z"` 互换；`"y"` 保持不变。
3. **水平四向连接属性（`north`, `east`, `south`, `west`）**：
   - 若 `props` 中存在这四个键中的任意键（如栅栏、玻璃板、铁栏杆、圆石/砂岩墙、藤蔓等，值可能为 `"true"/"false"` 或 `"none"/"low"/"tall"`），提取现有四向键值对 `{d: props[d]}`，将每个方向键 $d$ 顺时针旋转 $k$ 步得到新键 $d'$，写回 `props[d'] = old_val`（例如旋转 $90^\circ$ 时，原 `north` 的连接值赋给新 `east`，原 `east` 赋给新 `south`，原 `south` 赋给新 `west`，原 `west` 赋给新 `north`）。
4. **`rotation`（`0..15` 整数字符串，站立旗帜/告示牌兼容）**：若存在且为整数，更新为 `str((int(props["rotation"]) + 4 * k) % 16)`。
5. **手性不变量（严禁错误翻转）**：`hinge`（`"left"` / `"right"`）与 `shape`（楼梯 `"straight"`, `"inner_left"`, `"inner_right"`, `"outer_left"`, `"outer_right"`）在纯旋转（无镜像）下手性不变，**必须原样保留**；若遇到大箱子 `type in ("left", "right")`（纯旋转同样保持手性不变），原样保留。

#### 4.3.4 方块实体（TileEntities）转换与实体屏蔽
1. **忽略动态实体**：模板 NBT 根节点的 `entities` 列表（如 `taiga_armorer_2` 村民、`feature_cage1` 铁傀儡）**一律不加载**。
2. **保留合法方块实体**：对于非 `jigsaw`、非 `structure_block` 且原本带有 `block["nbt"]` 的方块（实测涵盖 `banner`, `barrel`, `bed`, `bell`, `blast_furnace`, `brewing_stand`, `campfire`, `chest`, `furnace`, `lectern`, `sign`, `smoker` 共 12 类）：
   - 深拷贝 `block["nbt"]` Compound；
   - 写入世界整数坐标：`te["x"] = nbtlib.Int(wx)`, `te["y"] = nbtlib.Int(wy)`, `te["z"] = nbtlib.Int(wz)`；
   - 移除 `LootTable` 与 `LootTableSeed` 键（若存在），确保所有箱子/木桶在多次加载时内容固定为空、无随机战利品副作用；
   - 若同一世界坐标被后贴的方块覆盖，同步移除或替换该坐标旧的 TileEntity。

#### 4.3.5 `VoxelCanvas` 画布尺寸与绘制顺序
1. **区块对齐边界**：
   - 计算所有建筑包围盒与所有路网包围盒的并集 `[content_min_x, content_max_x] × [content_min_z, content_max_z]`，向外扩展 `spec.border_margin` 格。
   - 再向下/向上取整对齐到 16×16 Chunk 边界：`min_chunk_x = floor(raw_min_x / 16)`, `max_chunk_x = floor(raw_max_x / 16)`，则 `world_min_x = min_chunk_x * 16`, `world_max_x = max_chunk_x * 16 + 15`（`Z` 轴同理）。
   - 垂直高度 `size_y`：取 `max(32, ((max_building_top_y + 16) // 16) * 16)`，且不超过 `256`（对齐到 16 格 Section 整数倍，通常为 `32` 或 `48`，大幅减小 `voxels.npz` 体积并加速导出）。
2. **严格绘制顺序**：
   - 第一步：全画布初始化 `"minecraft:air"`（调色板索引 `0` 必须固定为 `"minecraft:air"`）；填充 `y = 0` 为 `"minecraft:bedrock"`，`y = 1 .. surface_y - 1` 为 `"minecraft:dirt"`，`y = surface_y` 为 `"minecraft:grass_block[snowy=false]"`。
   - 第二步：在 `y = surface_y` 层将所有主干道、环路与支路的覆盖格点绘制为规范化后的 `spec.road_block`（默认 `"minecraft:grass_path"`），并保证其 `y = surface_y + 1` 为空气。
   - 第三步：按建筑实例顺序将清洗并旋转后的结构贴入画布。

---

## 五、三端产物字节级规范

### 5.1 产物一：Minecraft 1.16.5 世界存档（`world/`）

#### 5.1.1 `world/level.dat`（GZip 压缩 NBT，根含 `"Data"` Compound）
必须包含以下关键字段（严格使用对应的 `nbtlib` 类型 `Byte` / `Int` / `Long` / `String` / `Double` / `Float`）：
- `DataVersion`: `Int(2586)`
- `version`: `Int(19133)`
- `Version`: `Compound({"Id": Int(2586), "Name": String("1.16.5"), "Snapshot": Byte(0)})`
- `LevelName`: `String(f"mc_template_{spec.seed}")`
- `initialized`: `Byte(1)`
- `SpawnX`: `Int(spawn_x)`, `SpawnY`: `Int(spawn_y)`, `SpawnZ`: `Int(spawn_z)`, `SpawnAngle`: `Float(0.0)`
- `GameType`: `Int(1)`（创造或生存均可被下游 Mission 覆盖，默认 `1` 方便直接用客户端打开观察）, `Difficulty`: `Int(0)`（和平）, `DifficultyLocked`: `Byte(0)`, `hardcore`: `Byte(0)`, `allowCommands`: `Byte(1)`
- `Time`: `Long(6000)`, `DayTime`: `Long(6000)`, `clearWeatherTime`: `Int(1000000)`, `rainTime`: `Int(0)`, `raining`: `Byte(0)`, `thunderTime`: `Int(0)`, `thundering`: `Byte(0)`
- `GameRules`: `Compound`（注意：Minecraft `level.dat` 中 `GameRules` 的所有值均为 **`nbtlib.String`**！）：
  - `"doDaylightCycle": String("false")`
  - `"doWeatherCycle": String("false")`
  - `"doMobSpawning": String("false")`
  - `"doFireTick": String("false")`
  - `"mobGriefing": String("false")`
  - `"randomTickSpeed": String("0")`
  - `"doPatrolSpawning": String("false")`
  - `"doTraderSpawning": String("false")`
- `WorldGenSettings`: 1.16.5 标准超平坦配置，层高严格与 `spec.surface_y` 对齐（`1` 层 `bedrock` + `surface_y - 1` 层 `dirt` + `1` 层 `grass_block`），确保玩家走向画布外新生成区块时地面绝对齐平：
  - `seed`: `Long(spec.seed)`
  - `generate_features`: `Byte(0)`
  - `bonus_chest`: `Byte(0)`
  - `dimensions`: 包含 `"minecraft:overworld"`（`type: "minecraft:overworld"`, `generator`: `{"type": "minecraft:flat", "settings": {"biome": "minecraft:plains", "lakes": Byte(0), "features": Byte(0), "layers": [{"block": "minecraft:bedrock", "height": Int(1)}, {"block": "minecraft:dirt", "height": Int(spec.surface_y - 1)}, {"block": "minecraft:grass_block", "height": Int(1)}], "structures": {"structures": Compound({})}}}`）。

#### 5.1.2 `world/region/r.<rx>.<rz>.mca`（1.16.5 Anvil 区域与区块格式）
1. **区域坐标与文件头**：
   - 区块 `(cx, cz)` 归属区域 `rx = cx >> 5`, `rz = cz >> 5`；区块在区域内的局部索引 `header_idx = (cx & 31) + ((cz & 31) << 5)`（`0..1023`）。
   - 文件前 `4096` 字节为 Location 表（1024 个大端 `uint32`：高 24 位为起始 4KB 扇区偏移 `>= 2`，低 8 位为占用扇区数）；`4096..8191` 字节为 Timestamp 表（为保证确定性，统一填 `0`）。
   - 每个区块负载为：`4` 字节大端长度 `len(compressed) + 1` + `1` 字节压缩类型 `2`（zlib） + `zlib.compress(raw_chunk_nbt)`，末尾以 `\x00` 补齐至 `4096` 字节整数倍。
2. **1.16.5 区块 NBT 结构（对应 `ChunkSerializer` `DataVersion = 2586`）**：
   - 根 Compound：`{"DataVersion": Int(2586), "Level": Compound(...)}`
   - `Level` 字段：
     - `xPos`: `Int(cx)`, `zPos`: `Int(cz)`
     - `LastUpdate`: `Long(0)`, `InhabitedTime`: `Long(0)`
     - `Status`: `String("full")`
     - `isLightOn`: `Byte(0)`（关键：设为 `0` 让服务端加载区块时自动运行 `WorldLightManager` 计算精确天空光与方块光，避免黑块）
     - `Biomes`: `IntArray([1] * 1024)`（1.16.5 三维生物群系网格 `4×4×64 = 1024` 个 `plains` ID `1`）
     - `Entities`: `List[Compound]([])`
     - `TileEntities`: `List[Compound]([...])`（归属该区块 `cx*16 <= x < cx*16+16, cz*16 <= z < cz*16+16` 的方块实体列表）
     - `TileTicks`: `List[Compound]([])`, `LiquidTicks`: `List[Compound]([])`
     - `Structures`: `Compound({"Starts": Compound({}), "References": Compound({})})`
     - `Sections`: `List[Compound]`，遍历每个非全空气的 16×16×16 子区段 `section_y`（`0 <= section_y < size_y // 16`）：
       - `Y`: `Byte(section_y)`
       - `Palette`: `List[Compound]`，每个元素为 `{"Name": String(block_name)}`（有属性时加 `"Properties": Compound({k: String(v)})`）。断言 `len(Palette) <= 256`。
       - `BlockStates`: `LongArray`，**必须使用 1.16.5 不跨 64 位字边界（non-spanning）编码**：
         - 令 `bits = max(4, (len(Palette) - 1).bit_length())`
         - 每个 `int64` 容纳 `per_long = 64 // bits` 个方块状态索引（绝不跨 `long` 拼接！）
         - 总长度 `num_longs = (4096 + per_long - 1) // per_long`
         - 区段内 4096 个方块展平顺序为 **`index = (ly * 16 + lz) * 16 + lx`**（`ly` 最外层，`lz` 中间层，`lx` 最内层，`0 <= lx, ly, lz < 16`）
         - 第 `index` 个方块写入 `long_idx = index // per_long` 的低位偏移 `bit_offset = (index % per_long) * bits`：
           `words[long_idx] |= np.uint64(palette_idx) << np.uint64(bit_offset)`
         - 最后通过 `nbtlib.LongArray(words.view(np.int64))` 封装。
     - `Heightmaps`: `Compound`，编码 `WORLD_SURFACE`（最高非空气格 `y + 1`）与 `MOTION_BLOCKING`（最高非空气且阻挡运动/含流体格 `y + 1`），256 列顺序 `col = lz * 16 + lx`，每值 `9` bits，同样采用 1.16.5 不跨字打包（`per_long = 64 // 9 = 7`，固定 `37` 个 `int64`）。

> **性能要求**：`anvil_exporter.py` 中 16×16×16 区段局部调色板映射与 64 位打包必须使用 NumPy 向量化（如 `np.unique(..., return_inverse=True)` 与位运算），单张 10~15 栋建筑地图导出 `.mca` 耗时应控制在 `< 0.5s`。同时在 `anvil_exporter.py` 中实现对应的反向解码函数 `decode_region_blocks(...)`，供 `verifier.py` 和单元测试直接读取磁盘 `.mca` 还原三维网格。

---

### 5.2 产物二：三维方块数据（`voxels.npz`）

使用 `np.savez_compressed(path, ...)` 写出，严禁包含任何需要 `allow_pickle=True` 的 Python 对象数组：
- `grid`: `np.ndarray`，`dtype=np.uint16`，形状 `(size_x, size_y, size_z)`，轴序严格对应 `(X, Y, Z)`。世界坐标 `(wx, wy, wz)` 对应 `grid[wx - origin[0], wy - origin[1], wz - origin[2]]`。
- `origin`: `np.ndarray`，`dtype=np.int32`，形状 `(3,)`，固定为 `[world_min_x, 0, world_min_z]`。
- `palette`: `np.ndarray`，Unicode 字符串数组（`<U...`），形状 `(P,)`，`palette[0] == "minecraft:air"`，无冗余未使用状态或按确定性顺序排列。
- `block_names`: `np.ndarray`，Unicode 字符串数组，形状 `(P,)`，`block_names[i] == palette[i].split("[", 1)[0]`。
- `surface_y`: `np.ndarray`，`dtype=np.int32`，标量（`np.int32(spec.surface_y)`）。

---

### 5.3 产物三：地图语义清单（`manifest.json`）

UTF-8 编码、2 空格缩进、末尾换行。必须包含且仅包含以下规范化结构（不输出任何导航图字段）：

```json
{
  "schema_version": 1,
  "minecraft_version": "1.16.5",
  "data_version": 2586,
  "seed": 20261210,
  "library_jar_sha256": "<来自模板库 metadata.json 的 jar_sha256>",
  "topology": "crossroads",
  "theme": "mixed_style",
  "spec": {
    "building_count": 10,
    "quota": {"house": 4},
    "style": null,
    "surface_y": 4,
    "road_block": "minecraft:grass_path",
    "border_margin": 16,
    "safe_lava": false
  },
  "world": {
    "surface_y": 4,
    "feet_y": 5,
    "spawn_pos": [0, 5, 0],
    "bounds": {
      "min": [-64, 0, -64],
      "max": [79, 31, 79],
      "size": [144, 32, 144]
    },
    "chunk_bounds": {
      "min_chunk": [-4, -4],
      "max_chunk": [4, 4]
    },
    "superflat_layers": [
      {"block": "minecraft:bedrock", "y_range": [0, 0]},
      {"block": "minecraft:dirt", "y_range": [1, 3]},
      {"block": "minecraft:grass_block[snowy=false]", "y_range": [4, 4]}
    ],
    "road_block": "minecraft:grass_path"
  },
  "files": {
    "world_dir": "world",
    "voxels_path": "voxels.npz"
  },
  "buildings": [
    {
      "instance_id": "bldg_001",
      "template_id": "minecraft:village/plains/houses/plains_small_house_7",
      "worldgen_tier": "core_building",
      "structure_kind": "complete_building",
      "category": "village",
      "subcategory": "house",
      "style": "plains",
      "abandoned": false,
      "keywords": ["complete_building", "core_building", "house", "normal", "plains", "small", "village"],
      "rotation": 90,
      "palette_index": 0,
      "placement_ground_y": 0,
      "placement_ground_source": "street_connector",
      "origin": [12, 5, -18],
      "size": [8, 7, 7],
      "bbox": {
        "min": [12, 5, -18],
        "max": [19, 11, -12]
      },
      "footprint_xz": {
        "min": [12, -18],
        "max": [19, -12]
      },
      "primary_entrance_id": "bldg_001_ent_0",
      "entrances": [
        {
          "entrance_id": "bldg_001_ent_0",
          "is_primary": true,
          "role": "street_entrance",
          "world_pos": [15, 6, -17],
          "door_world_positions": [[15, 6, -17], [16, 6, -17]],
          "connector_world_positions": [[15, 5, -18]],
          "door_facing": "south",
          "outdoor_facing": "north",
          "approach_world_pos": [15, 5, -19],
          "connected_road_segment_id": "road_spur_001"
        }
      ]
    }
  ],
  "road_network": {
    "road_block": "minecraft:grass_path",
    "surface_y": 4,
    "main_width": 3,
    "spur_width": 2,
    "nodes": [
      {"node_id": "node_000", "kind": "intersection", "world_pos": [0, 5, 0]},
      {"node_id": "node_001", "kind": "spur_junction", "world_pos": [15, 5, -24]},
      {"node_id": "node_002", "kind": "building_approach", "world_pos": [15, 5, -19], "building_id": "bldg_001"}
    ],
    "segments": [
      {
        "segment_id": "road_main_001",
        "kind": "main",
        "axis": "x",
        "from_node": "node_west",
        "to_node": "node_east",
        "width": 3,
        "centerline": [[-48, 5, -24], [48, 5, -24]],
        "bbox_xz": {"min": [-48, -25], "max": [48, -23]},
        "target_building_id": null
      },
      {
        "segment_id": "road_spur_001",
        "kind": "spur",
        "axis": "z",
        "from_node": "node_001",
        "to_node": "node_002",
        "width": 2,
        "centerline": [[15, 5, -24], [15, 5, -19]],
        "bbox_xz": {"min": [15, -24], "max": [16, -19]},
        "target_building_id": "bldg_001"
      }
    ]
  }
}
```

> **注意**：`buildings` 数组同时收录主体建筑/地标与街景装饰小件 `prop`（可通过 `worldgen_tier == "prop"` 或 `structure_kind == "prop"` 区分），保证世界内每一个非地形非道路的放置结构在 `manifest.json` 中都有据可查、包围盒 100% 透明！

---

## 六、独立离线校验器规范（`src/worldgen/verifier.py`）

`verify_generated_map(map_dir: Path) -> dict` 必须从磁盘独立读取 `manifest.json`、`voxels.npz`、`world/level.dat` 与 `world/region/*.mca`，逐项验证：
1. **文件与元数据完整性**：`manifest.json` 必填键齐全、`data_version == 2586`；`level.dat` 可被 `gzip + nbtlib` 正常解析且 `Data.DataVersion == 2586`、超平坦层总高等于 `surface_y + 1`。
2. **违禁块零残留**：`voxels.npz` 的 `block_names` 中严禁出现 `"minecraft:jigsaw"`、`"minecraft:structure_block"`、`"minecraft:structure_void"`；当 `spec.safe_lava` 为 `True` 时严禁出现 `"minecraft:lava"`。
3. **几何与语义一致性**：
   - 所有 `buildings` 的 `bbox` 均严格落在 `world.bounds` 内部，且任意两栋建筑的 `footprint_xz` 无重叠；
   - 每个主体建筑的主入口 `approach_world_pos` 位于其 `footprint_xz` 外侧相邻 1 格，脚下 `[ax, surface_y, az]` 为道路方块（对于连有支路的主体建筑）；
   - `spawn_pos` 位于 `world.bounds` 内，其 `[sx, sy, sz]` 与 `[sx, sy + 1, sz]` 在 `voxels.npz` 中均为 `"minecraft:air"`，脚下 `[sx, sy - 1, sz]` 非空气。
4. **`.mca` 与 `voxels.npz` 全画布逐格一致性（核心校验）**：
   - 从 `world/region/*.mca` 解码 `chunk_bounds` 覆盖的所有区块与 Section（解析 64-bit 不跨字 `BlockStates` 与 `Palette`），还原出完整三维方块状态网格；
   - 与 `voxels.npz` 中的 `palette[grid]` 做**全画布 100% 逐体素比对**，任何 1 格不一致立即抛出 `ValueError`；
   - 核对所有 `.mca` 中的 `TileEntities` 坐标均落在对应 Chunk 范围内且不存在 `minecraft:jigsaw` 或 `minecraft:structure_block` 类型的残余方块实体。

---

## 七、分阶段实施步骤与测试验收清单

请按以下 4 个阶段顺序编码，每完成一阶段即运行对应测试：

### 阶段 1：实现 `geometry.py` 与 `rotator.py` 并通过全库 1,184 次旋转单测
- 编写 `tests/test_worldgen_rotator.py`：
  - 若本地存在 `output/worldgen_templates.json`（或 `assets/minecraft.jar`），遍历全部 **296 个候选模板 × 4 个旋转角（0, 90, 180, 270）= 1,184 次实例化**；
  - 断言：无任何解析或括号异常（特别是 `savanna_lamp_post_01` 正确还原为 `minecraft:acacia_fence[...]`）；输出方块中 `jigsaw`、`structure_block`、`structure_void` 数量为 `0`；所有完整门的下半格正上方必为同朝向、同铰链的上半格；所有床的 `foot` 格沿 `facing` 方向正前方 1 格必为 `head` 格；`safe_lava=True` 时 `minecraft:lava` 全部变为 `minecraft:magma_block`。
  - 同时提供基于合成 NBT fixture 的单元测试，保证无 JAR 环境下单测同样可运行。

### 阶段 2：实现 `spec.py`、`sampler.py`、`layout.py` 与 `canvas.py`
- 编写 `tests/test_worldgen_layout.py`：
  - 测试显式关键词配额（如 `{"house": 5, "library": 1, "smith": 1, "watchtower": 1, "portal": 1}`）100% 精确满足，且 `"house"` 配额绝不误抽 `facility` 工坊；
  - 测试配额超出唯一模板数时（如 `{"igloo": 3}`）允许复用并优先错开旋转角，未知关键词抛出明确 `ValueError`；
  - 分别测试 `plaza_hub`、`crossroads`、`multi_cluster` 三种拓扑在多组随机种子与不同 `building_count`（1、8、20、35）下的布局：断言任意两建筑包围盒零重叠、道路不侵入任何建筑 `footprint_xz`、每栋主体建筑主入口 `outdoor_facing` 正对连接支路。

### 阶段 3：实现三端导出器（`anvil_exporter.py`、`voxel_exporter.py`、`manifest_exporter.py`）与 `verifier.py`
- 重点核对 1.16.5 `BlockStates` 不跨 64 位字打包与解包的互逆性（测试 `bits = 4, 5, 6, 7, 8` 各种调色板大小下的打包与解包 100% 还原）。
- 测试 `TileEntities` 世界坐标偏移与 `LootTable` 剔除。

### 阶段 4：接入 `main.py` CLI、端到端测试与文档收尾
- 在 `main.py` 中注册 `generate` 与 `verify-map` 子命令。
- 编写 `tests/test_worldgen_pipeline.py`：
  - 测试 CLI `generate --spec ... --json-stdout` 输出纯 JSON 且 `verify-map` 返回 `0`；
  - **确定性重放测试**：相同 `seed` 与参数在两个不同目录生成两次，`manifest.json`（除输出路径字段外，注意 `manifest.json` 内的 `files` 只存相对路径 `"world"` 与 `"voxels.npz"`，使得两次生成的 `manifest.json` 字节 100% 一致！）、`voxels.npz` 解压数组及 `.mca` 解码区块数据 **100% 一致**；
  - **异常与原子回滚测试**：传入非法配额或未传 `--overwrite` 写入非空目录时返回非零退出码，不破坏已有目录且不残留 `.mc-map-build-*` 临时目录。
- 更新 `README.md`，增补 `generate` / `verify-map` 用法、主项目 Python `subprocess` 调用示例及 `voxels.npz` / `manifest.json` 读取示例（保持与现有 `README.md` 简洁严谨的技术文档风格一致）。

### 最终验收命令（必须全部零错误通过）
```powershell
# 1. 运行全套新旧单元测试（含 866/296 原始测试与新增世界生成测试）
conda run -n mc-template --no-capture-output python -m unittest discover -s tests -v

# 2. 验证既有静态库校验不受影响
conda run -n mc-template --no-capture-output python main.py verify --output output

# 3. 端到端随机生成与独立校验实测（覆盖三种拓扑）
conda run -n mc-template --no-capture-output python main.py generate --seed 20261210 --topology crossroads --building-count 12 --quota "{\"house\": 5, \"library\": 1, \"watchtower\": 1}" --output-dir output/maps/smoke_crossroads --overwrite --json-stdout
conda run -n mc-template --no-capture-output python main.py verify-map --map-dir output/maps/smoke_crossroads

conda run -n mc-template --no-capture-output python main.py generate --seed 20261211 --topology plaza_hub --building-count 10 --output-dir output/maps/smoke_plaza --overwrite --json-stdout
conda run -n mc-template --no-capture-output python main.py verify-map --map-dir output/maps/smoke_plaza

conda run -n mc-template --no-capture-output python main.py generate --seed 20261212 --topology multi_cluster --theme landmark_expedition --building-count 15 --safe-lava --output-dir output/maps/smoke_clusters --overwrite --json-stdout
conda run -n mc-template --no-capture-output python main.py verify-map --map-dir output/maps/smoke_clusters
```
（实测验收通过后清理 `output/maps/smoke_*` 临时测试产物，保持工作区干净。）
