# MC-Template

MC-Template 从 Minecraft Java 版 JAR 导出原始结构 NBT 和静态索引，并可从已导出的 1.16.5 模板库生成随机世界。全量索引含 866 个模板，其中 188 个满足原有 `standalone_candidate` 条件。地图生成索引按建筑、地标与装饰规则收录 296 个候选，共用全量库的 NBT 文件。

## 环境

使用 Python 3.10。首次在新机器上创建环境时，在项目根目录运行以下 PowerShell 命令。

```powershell
conda create -n mc-template python=3.10 pip -y
conda run -n mc-template --no-capture-output python -m pip install -r requirements.txt
```

## 试读、构建与校验

把主项目使用的 Minecraft Java 版 JAR 放到 `assets/minecraft.jar`，然后运行以下命令。

```powershell
conda run -n mc-template --no-capture-output python main.py
```

也可以直接读取其他位置的 JAR。

```powershell
conda run -n mc-template --no-capture-output python main.py --jar "D:\Minecraft\versions\<版本号>\<版本号>.jar"
```

试读按 JAR 内条目顺序打印首个模板的路径和 X、Y、Z 尺寸。激活环境后，可用以下命令构建和独立校验完整库。

```powershell
conda activate mc-template
python main.py build --jar assets/minecraft.jar --output output
python main.py verify --output output
```

`build` 的默认输入为项目内的 `assets/minecraft.jar`。已有导出目录时，运行 `python main.py filter --output output` 即可离线重建候选索引与元数据。该命令先用 NBT 复核原始索引、摘要和原始统计，也支持升级仅含全量索引的旧库。三个命令的默认输出目录均为 `output/`。

| 产物 | 内容 |
|---|---|
| `structures/<namespace>/<path>.nbt` | JAR 条目的原始压缩字节 |
| `templates.json` | 以 `template_id` 字典序升序排列的完整记录数组 |
| `worldgen_templates.json` | 按同一 ID 顺序保存候选的完整原记录及放置元数据，`structure_path` 指向共用的 NBT |
| `metadata.json` | `schema_version` 为整数 1。`minecraft_version` 优先取 JAR 内 `version.json` 的 `id`，其次取 `name`，缺少该文件时为 `null`。`jar_sha256` 记录输入文件摘要，`structure_sha256` 按模板 ID 记录原始 NBT 摘要。`template_count` 和 `standalone_candidate_count` 分别为总数和候选数，`category_counts[category]` 和 `subcategory_counts[category][subcategory]` 统计全库分类 |

元数据还含候选总数 `worldgen_template_count`、按层级统计的 `worldgen_tier_counts` 和按结构形态统计的 `structure_kind_counts`。

构建在输出目录内独占临时子目录，逐个解析 JAR 条目并校验暂存索引、摘要和计数。发布时跳过字节相同的 NBT，逐文件更新其余 NBT、清理过期 NBT，最后依次原子替换全量索引、候选索引和元数据。发布中遇到文件占用等异常会回滚已修改的文件。索引和元数据均无构建时间戳，同一 JAR 重建可得到字节一致的 JSON。

`verify` 只读取导出目录，核对 ID 唯一性、排序、路径、NBT 文件集合与压缩字节摘要，重新解析每个 NBT，并核对尺寸、材料、导航、分类和汇总统计。它从全量记录再次派生候选，逐条检查字段、类型与顺序。成功返回 0，失败返回非零并打印出错的模板、文件或元数据字段。`jar_sha256` 供持有源 JAR 的调用方复核输入来源。

## 生成与校验随机地图

在 `mc-template` 环境中运行。每次生成会先写入同盘临时目录，从磁盘逐区块比对存档和体素，再发布到指定目录。首次发布使用一次目录重命名。Windows 上覆盖已有目录时，先将旧目录移至备份，再移入新目录，两次重命名之间读取目标路径可能短暂失败。第二次重命名失败时会恢复旧目录。

```powershell
python main.py generate --output-dir output/maps/demo --seed 42 --topology crossroads --building-count 12 --json-stdout
python main.py verify-map --map-dir output/maps/demo --json-stdout
```

| 参数 | 用法 |
|---|---|
| `--library`、`--output-dir` | 默认从 `output/` 读取候选索引、元数据和结构文件。必须指定地图输出目录。覆盖非空目录需显式启用 `--overwrite` |
| `--spec` | UTF-8 JSON 请求文件，键名使用下划线，例如 `output_dir`。相对路径从运行目录解析，显式 CLI 参数优先 |
| `--seed` | 有符号 64 位整数。省略时生成非负 63 位种子，回执和清单均保存实际值 |
| `--topology` | `auto`（默认）、`crossroads`（十字街）、`plaza_hub`（广场）、`multi_cluster`（多聚落） |
| `--theme`、`--style` | 主题可取 `auto`（默认）、`single_style`、`mixed_style`、`frontier_abandoned`、`landmark_expedition`。主风格可指定 `plains`、`desert`、`savanna`、`snowy`、`taiga` |
| `--building-count`、`--quota` | 主体数量默认 10，范围 1–60。配额为关键词到非负整数的 JSON 对象，优先于主题，配额总数可抬高目标至最多 60。装饰物单独计数 |
| `--surface-y`、`--border-margin` | 地表 Y 默认 4，范围 4–200。草地边距默认 16，至少 8 格，最终边界按区块对齐 |
| `--road-block`、`--safe-lava` | 道路默认使用 1.16.5 的 `minecraft:grass_path`。启用安全熔岩选项会将模板中的熔岩替换为岩浆块 |
| `--json-stdout` | 成功时标准输出仅含 JSON 回执。失败时读取标准错误并检查退出码 |

主项目可直接传参，避免 shell 对配额 JSON 的转义。下例使用已安装本项目依赖的 Python 解释器。

```python
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

repo = Path(r"D:\Coding\MC_Template")
request = ["--output-dir", "output/maps/episode_001", "--seed", "42",
           "--quota", json.dumps({"house": 4, "library": 1, "watchtower": 1})]
result = subprocess.run([sys.executable, "main.py", "generate", *request, "--json-stdout"],
                        cwd=repo, capture_output=True, text=True, check=True)
receipt = json.loads(result.stdout)
manifest = json.loads(Path(receipt["manifest_path"]).read_text(encoding="utf-8"))
spawn = manifest["world"]["spawn_pos"]
with np.load(receipt["voxels_path"], allow_pickle=False) as vox:
    x, y, z = np.asarray(spawn) - vox["origin"]
    ground = vox["palette"][vox["grid"][x, y - 1, z]]
```

| 地图产物 | 读取约定 |
|---|---|
| `world/` | Minecraft Java 1.16.5 世界目录，含 `level.dat` 和 `region/*.mca`。可将回执的 `world_dir` 用作 MineRL 的 `FileWorldGenerator` 路径 |
| `voxels.npz` | `grid` 是轴序为 X、Y、Z 的 `uint16` 数组。减去 `int32` 世界原点 `origin` 得到数组坐标。`palette` 保存完整方块态，`block_names` 保存对应 ID，索引 0 是空气。`surface_y` 为 `int32` 标量 |
| `manifest.json` | 包含种子、模板库摘要、世界与区块边界、出生点、各模板实例及其旋转、调色板和世界坐标入口。`bbox` 和 `footprint_xz` 为闭区间。`road_network` 记录正交路段与节点，入口通过 `connected_road_segment_id` 指向支路 |

## 模板记录契约

每条记录有一个 `template_id`。`structure_path` 相对于索引所在目录，指向 JAR 中原样保留的 gzip NBT。所有 `pos` 和 `size` 均按模板未旋转时的局部 `[x, y, z]` 表示。东为 +X，南为 +Z，上为 +Y。

### 网格、计数和调色板

解析器按 NBT 的 `blocks` 顺序验证每条记录。同坐标后写的整条记录替换先写记录，包括状态索引和方块实体 NBT。统计和导航特征共用这份最终网格。

| 字段 | 含义 |
|---|---|
| `volume`、`recorded_block_count`、`overwritten_block_count` | 依次为包围盒体积、最终占用过的唯一坐标数、被覆盖的记录数。后两项相加得到原始记录条数 |
| `blocks`、`block_count` | 按有效坐标的原始方块 ID 计数。`blocks` 包含三种空气，`block_count` 排除它们。显式拼图块和显式 `structure_void` 保留原名 |
| `void_count` | 等于 `volume - recorded_block_count + blocks.get("minecraft:structure_void", 0)`。拼图块的 `final_state` 不参与材料统计 |
| `entity_count` | 根节点 `entities` 的长度，缺省为 0。方块实体保存在各自方块的 `nbt` 中，单独处理 |
| `palette_count`、`palette_variants` | 采用方案 A。每条记录都有完整数组，单调色板也含第 0 套。`len(palette_variants) == palette_count`，且 `palette_variants[i].palette_index == i` |

顶层的材料和导航字段对应第 0 套。每套变体独立保存 `blocks`、`block_count`、`void_count`。若该套的门材料、连接点或推导结果不同，`navigation_override` 提供该套的整组导航字段；值为 `null` 时复用顶层导航。下游读取示例：

```python
variant = record["palette_variants"][palette_index]
navigation = variant["navigation_override"] or record
entrances = navigation["entrances"]
```

### 分类与筛选

`category` 表示原版资源族，`subcategory` 表示路径和名称能识别的用途。如 `village/plains/houses/plains_large_farm_1` 取 `village/farm`。`style` 记录可识别的村庄风格。`suitable_environments` 记录有资源族依据的环境标签，缺少依据时为空数组。未知用途标为 `unknown`，仍保留原 ID。

`placeable` 检查尺寸三轴是否都在当前放置器的 48 格限制内。`standalone_candidate` 在此基础上选择村屋、农田、畜栏、设施、广场、完整船体和传送门作为独立地标候选。道路、收尾段、实体、装饰、拼装部件以及未知用途仅收录。`selection_reasons` 保留尺寸判定和用途。`allowed_rotations` 的单位为度，允许绕 Y 轴旋转 0、90、180、270 度。实际摆放还需检查目标地形、空间和通路。

每条记录都含布尔字段 `abandoned`。村庄路径中有独立的 `zombie` 目录段时取 `true`，其余取 `false`。废弃变体保留原分类，`standalone_candidate` 为 `false`，筛选理由包含 `abandoned_village_variant`。1.16.5 的 102 条 `village/house` 中，51 条正常村屋可直接采样，另 51 条可用 `abandoned == true` 查询。`minecraft:igloo/top` 为 7×5×8 的地表雪屋，沿用雪屋拼装族的 `igloo/component` 分类。

### 地图生成候选

| `worldgen_tier` | 数量 | `structure_kind` 与用途 |
|---|---:|---|
| `core_building` | 167 | 正常村庄的房屋、设施、农田、畜栏和广场，均为 `complete_building` |
| `abandoned_building` | 85 | 有地面对齐证据的废弃村庄建筑，均为 `complete_building` |
| `special_landmark` | 30 | 2 座瞭望塔和 1 座雪屋为 `complete_building`，6 个前哨站配件为 `camp_component`，13 座传送门和 8 艘完整沉船为 `standalone_landmark` |
| `prop` | 14 | 路灯、花坛等街景装饰，形态为 `prop` |

`keywords` 是升序去重的精确标签，涵盖层级、形态、类别、用途、风格与废弃状态，以及 `mason`、`smith`、`giant_portal` 等规范化名称。例如 `plains_armorer_house_1` 可按 `facility` 或 `armorer` 检索，`house` 只匹配住宅分类。

候选的放置原点取 `origin_y = surface_y + 1 - placement_ground_y`。`placement_ground_source` 记录取值依据，依次查原始高度和高度唯一的 bottom、entrance、feature 拼图。地表雪屋、废弃传送门、完整沉船分别按地板层、基底层、船底龙骨取 1、1、0。离线构建的 `placement_verified` 均为 `false`，游戏内通行性由 MC-VLN 验收。

`has_jigsaw`、`has_structure_block`、`has_lava`、`has_water` 汇总所有调色板的实际方块。`malformed_final_state_count` 统计顶层拼图中缺失、空白或方括号失配的状态。`generate` 选择调色板后会修复路灯状态多余的右括号，清理沉船标记，并同步旋转坐标与方块属性。模板中的动态实体会被忽略。

### 门、拼图和入口证据

- `doors` 保留有效网格上每个门方块的坐标、材料、`half`、`facing`、`hinge` 和布尔型 `open`。`jigsaws` 保留每个拼图方块的坐标、`orientation`、`name`、`pool`、`target` 和完整 `final_state`。缺失的可选属性为 `null`。
- `entrances` 中的门候选以门下半格为单位。相邻、同高、同材质、同朝向且铰链左右相配的完整门扇合为一条。`door_positions` 列出各扇下半格，可据此从 `doors` 读取每扇的开合状态。无门的街道连接点使用空数组。
- `door_facing` 保存原始门朝向。`outdoor_facing` 根据街道连接点的水平朝向，或门两侧的边界连通证据推导；证据不足或冲突时为 `null`。`connector_positions` 按坐标指回完整的 `jigsaws` 记录。
- `side_connectivity` 按门的两个法向保存结果，数组顺序与 `door_positions` 一致。在门槛高度，检查脚部和头部两格空气能否水平四连通至侧边界。所有门都视为屏障，避免连通性穿过待判的门。结果包括 `outside`、`enclosed`、`blocked`、`unknown`。隐式留空和显式 `structure_void` 要保留世界原块，按未知处理。该算法只用空气作净空，楼梯、攀爬、装饰物的精确碰撞与游戏中实际寻路交由下游判断。

| `entrances[].role` | 判断依据 |
|---|---|
| `street_entrance` | 完整门与唯一最近的建筑入口或街道池连接点匹配；检查水平朝向、邻近高度和进门方向上的净空，也识别嵌在门框旁的连接点 |
| `street_connection` | 有水平街道连接证据，但缺少能唯一配对的门扇，例如农田边界。道路模板自身的延伸插口不作建筑入口 |
| `exterior_candidate` | 门的一侧通向包围盒外，另一侧封闭 |
| `interior`、`upper_level` | 两侧均封闭的门可标为室内门。已知对齐层时，未配对的完整门若满足 `pos[1] >= ground_level_y + 3`，优先标为高层。高出 0–2 格的门保留连通性判定 |
| `damaged`、`unknown` | 下半门缺少一致的上半门或关键属性，或现有证据不足以推导室外侧。孤立上半门仅留在 `doors` 供审查 |

`entrance_status` 汇总模板级证据，依次采用 `street_connected`、`exterior_candidate`、`unknown`。连接点可用于布局，游戏内能否通行仍取决于放置后的地形。

高层标签依据相对高度。1.16.5 的 `savanna_cartographer_1` 门下半格在局部 Y=3，对齐层为 0；`savanna_butchers_shop_2` 的两处门下半格在 Y=4，对齐层为 1。它们都位于阈值上，标为 `upper_level`。街道侧的位置仍可从各自的 `street_connection` 读取。

### 地面对齐与放置

`ground_level_y` 是与地表上方脚部格对齐的局部 Y。平地最上层地面方块位于世界 `surface_y` 时，模板原点的世界 Y 为 `surface_y + 1 - ground_level_y`。下表以 `surface_y = 64` 为例。

| 模板 | `ground_level_y` | 原点世界 Y | 放置结果 |
|---|---:|---:|---|
| `plains_small_house_7` | 0 | 65 | 门前台阶和外圈显式空气在 Y=65，门下半格在 Y=66 |
| `plains_small_house_8` | 2 | 63 | 耕地在 Y=64，小麦和门前台阶在 Y=65，门下半格在 Y=66 |

原版街道的路面在局部 Y=0，建筑入口拼图块在 Y=1。房屋侧水平入口与街道插口同高，因此每个锚点都取 `feet_y = pos[1]`，包括最终还原为台阶的锚点。`ground_level_evidence` 保存其 `pos`、`feet_y` 和 `basis="street_connector"`。识别入口时接受原版雪地牧羊人小屋的拼写 `minecraft:buidling_entrance`，`jigsaws[].name` 保留原文。多个锚点同高时采用该高度，高度冲突时返回 `null`。无街道证据时，仅采用高度一致、靠近底部且有支撑依据的外门候选。证据不足时 `ground_level_y` 和 `ground_level_source` 均为 `null`。楼梯和半砖的精确落脚高度由游戏碰撞决定。

放置结构时，使用各拼图块的完整 `final_state` 替换 `minecraft:jigsaw`，保留方块状态属性，并随模板一起旋转位置和朝向。`minecraft:structure_void` 以及模板未记录的坐标保留世界原块，显式空气会挖空对应位置。缺失或无法解析的 `final_state` 回退为空气。小屋 1 的门前 `[0,0,3]` 应还原为橡木台阶，室内 `[3,0,3]` 应还原为橡木木板。

运行 `python -m unittest discover -s tests -v` 可复核构建幂等性、篡改检出和发布失败回滚。放入目标 1.16.5 JAR 后，测试还会检查全库 866 次单遍解析、调色板、同坐标覆盖和门角色。村庄 `houses/` 下的 221 个模板与 `town_centers/` 下的 32 个模板均有唯一的街道对齐高度，其中 `plains_accessory_1` 保留装饰分类，按其街道锚点取高度 0。

## 目录

```text
assets/                  输入资源，默认读取 minecraft.jar
src/
  config.py              项目根目录和默认输入、输出路径
  extractor.py           枚举 JAR 中的原生结构条目
  nbt_reader.py          校验尺寸、方块坐标和状态索引，逐调色板统计材料
  classifier.py          按资源族、用途和放置尺寸筛选模板
  entrances.py           关联门扇、街道连接点、边界连通性与地面对齐层
  exporter.py            暂存、发布和独立校验结构库
  worldgen/              抽样、布局、体素合成、Anvil 导出及地图校验
output/
  structures/            按命名空间和资源路径保存的原始 .nbt 文件
  templates.json         模板索引
  worldgen_templates.json  地图生成静态候选索引
  metadata.json          游戏版本与模板库统计
  maps/                  按请求生成的独立地图包
main.py                  命令行入口
requirements.txt         离线预处理依赖
```
