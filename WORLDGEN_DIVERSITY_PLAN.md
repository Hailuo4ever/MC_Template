# 基于现有项目结构的多样性随机地图生成方案（修订版 v2）

本修订版综合了团队评审反馈与当前阶段取舍，对原方案做出以下核心收敛：
1. **暂不实现第四层（不更换建筑周边的生态地表方块）**：保持 1.16.5 标准平坦地面，规避跨版本方块（如 1.17 的 `powder_snow`）和冰面移速干扰，优先保障 VLN 导航物理一致性。
2. **明确双轴对齐（垂直高度对齐 + 水平 X/Z 正交道路对齐）**：废除“缺失 `ground_level_y` 一律填 `0`”的粗放规则，按实测 NBT 锚点/地基层证据逐类标注 `placement_ground_y`、`placement_ground_source` 与 `placement_verified`；水平布局严格按 Minecraft `X/Z` 正交轴线对齐建筑包围盒、大门朝向与道路接入点。
3. **严格划分 `MC-Template` 与 `MC-VLN` 职责边界**：`MC-Template` 仅提供静态、确定性的 866 全量库与 296 候选索引（不再承担随机抽样与主题配方）；随机配额组合、空间拓扑、结构方块放置与导航校验全部归入 `MC-VLN`。
4. **补齐 1.16.5 结构方块放置器边界契约**：显式处理 `minecraft:structure_block` 残留、实体过滤、原版 `final_state` 语法瑕疵、流体风险，以及结构方块原生旋转与 Python 坐标变换的分工。

---

## 一、职责边界与数据流总览

| 项目 | 核心职责 | 不承担的工作 |
|---|---|---|
| **`MC-Template`** | 从 1.16.5 JAR 离线提取 `.nbt`；导出 `templates.json`（866 全量原始索引）、`worldgen_templates.json`（296 多样性候选静态索引，含结构形态、高度证据、放置风险标记与规范化 `keywords`）和 `metadata.json`；提供离线完整性 `verify` | 不做随机种子抽样、不维护地图主题配方、不涉及布局与放置逻辑 |
| **`MC-VLN` (`world_generation/`)** | 分批实测验收建筑放置；按“用户关键词配额 + 随机主题”抽取建筑；执行 3 种空间拓扑、`Y` 轴高度对齐与 `X/Z` 轴入口道路对齐；调用 1.16.5 放置器生成世界并构建 VLN 可通行图 | 不重复解析原始 JAR 或维护分类词典 |

```mermaid
flowchart LR
    JAR["Minecraft 1.16.5 JAR"] --> MCT["MC-Template (静态预处理)"]
    MCT --> RAW["output/templates.json (866 原始索引)"]
    MCT --> NBT["output/structures/*.nbt (共享原始 NBT)"]
    MCT --> WG["output/worldgen_templates.json (296 静态候选索引)"]

    WG --> VER["阶段二：MC-VLN 游戏内放置验收<br/>核验高度 / 旋转 / 残留块 -> 更新验证白名单"]
    VER --> SAM["阶段三：MC-VLN 配方与布局<br/>1. 素材多样性 + 2. 配额与随机组合 + 3. 三种空间拓扑与 X/Z 对齐"]
    NBT --> PLC["MC-VLN 放置器 (Structure Block 原生旋转)<br/>Y 轴对齐 + Jigsaw/StructureBlock/实体处理 + 入口连路"]
    SAM --> PLC
    PLC --> VLN["阶段四：VLN 导航图重建与路线/指令验收"]
```

---

## 二、关于“坐标轴对齐”的工程约定（垂直 `Y` 轴 + 水平 `X/Z` 轴）

> [!IMPORTANT]
> **坐标系说明**：在常规 3D / 机器人导航坐标系中常将垂直高度称为 `Z` 轴，但在 **Minecraft 与 `MC-Template` 中，垂直高度为 `+Y`（上），水平面为 `+X`（东）与 `+Z`（南）**。本方案同时强制保证**垂直高度（Minecraft `Y` 轴）对齐**与**水平轴向（Minecraft `X/Z` 轴）对齐**。

### 2.1 垂直高度对齐（Minecraft `Y` 轴 —— 绝不一刀切填 `0`）

平地最上层地面方块位于世界 `surface_y` 时，结构原点的世界高度统一为：

`origin_y = surface_y + 1 - placement_ground_y`

实测 1.16.5 数据表明：**高度对齐是硬性刚需**。仅在 252 个正常与废弃村庄建筑中，就有 **180 个（71.4%）的 `ground_level_y` 不为 `0`**（其中 `1` 有 161 个、`2` 有 16 个、`3` 有 3 个）；其余 44 个地标与装饰物中也存在大量 `y=0` 为地下地基或室内地板的情况。

因此，`worldgen_templates.json` 废除“缺省统一填 `0`”，改为输出以下三个字段，每类结构均依据实测 NBT 证据赋初值，且初始 `placement_verified` 统一设为 `false`，经游戏内实测验收后再置为 `true`：

```json
{
  "placement_ground_y": 1,
  "placement_ground_source": "entrance_jigsaw",
  "placement_verified": false
}
```

#### 1.16.5 全量 296 个候选模板的实测高度证据表

| 类别 / 模板范围 | 数量 | `structure_kind` | `placement_ground_y` | `placement_ground_source` | 1.16.5 NBT 实测依据 |
|---|---:|---|---:|---|---|
| 正常村庄建筑 (`core_building`) | 167 | `complete_building` | `0 / 1 / 2 / 3`（取原 `ground_level_y`） | `street_connector` | 原版街道连接拼图块精确高度（`0`:56, `1`:98, `2`:11, `3`:2） |
| 废弃村庄建筑 (`abandoned_building`) | 85 | `complete_building` | `0 / 1 / 2 / 3`（取原 `ground_level_y`） | `street_connector` | 同上（`0`:16, `1`:63, `2`:5, `3`:1），需游戏内验收蜘蛛网/破损门口通行性 |
| `plains_accessory_1` | 1 | `prop` | `0` | `street_connector` | 已有 `building_entrance` 锚点在 `y=0`（地表花坛围边） |
| `taiga_decoration_1` | 1 | `prop` | **`1`** | `bottom_jigsaw` | **实测发现**：其 `minecraft:bottom` 拼图锚点位于 `[1, 1, 3]`（`y=0` 为埋地云杉木板基底，若填 `0` 会高出地面一格） |
| 其余 12 个村庄路灯/装饰 | 12 | `prop` | `0` | `bottom_jigsaw` | 均含唯一 `minecraft:bottom` 拼图锚点且位于 `y=0` |
| `pillager_outpost/watchtower*` | 2 | `complete_building` | **`1`** | `entrance_jigsaw` | 局部 `[7, 1, 13]` 含 `minecraft:entrance` 拼图锚点，`y=0` 为圆石/苔石地基层 |
| 其余 6 个前哨站帐篷/木笼/靶场/木堆 | 6 | `camp_component` | `0` | `feature_jigsaw` | 均含 `minecraft:feature` 拼图锚点且全部位于 `y=0` |
| `minecraft:igloo/top`（地表雪屋） | 1 | `complete_building` | **`1`** | `floor_layer_heuristic` | **实测发现**：`y=0` 为雪块地板与活板门，`y=1` 为地毯、床、工作台及 2 格高门洞；取 `1` 才能让地板与平地齐平、智能体平步进门 |
| `ruined_portal/*`（废弃传送门） | 13 | `standalone_landmark` | **`1`** | `base_layer_heuristic` | **实测发现**：13 个模板 `y=0` 均为下界岩/岩浆块基底垫层，`y=1` 为石砖台阶与战利品箱层；取 `1` 使下界岩垫层嵌入地表齐平（需在阶段二重点验收） |
| `shipwreck/*`（完整沉船） | 8 | `standalone_landmark` | `0` | `hull_keel_heuristic` | 无拼图锚点，`y=0` 为船底龙骨木板/楼梯，默认贴地搁浅摆放（阶段二可微调是否下沉 1 格） |

---

### 2.2 水平正交与入口对齐（Minecraft `X / Z` 轴）

在水平面上，**对齐 `X` 轴与 `Z` 轴同样必要**：
1. **网格与道路正交对齐**：Minecraft 结构方块仅支持绕 `Y` 轴做 `0° / 90° / 180° / 270°` 四向正交旋转。主干道与支路统一沿 `X` 轴（东西向）或 `Z` 轴（南北向）规划，能保证道路边缘平直、无锯齿斜角卡位。
2. **入口法向与道路轴向对齐**：
   - 若道路沿 **`Z` 轴（南北向）** 延伸，道路西侧建筑旋转后应使主入口 `outdoor_facing` 朝东（`+X`），东侧建筑旋转后朝西（`-X`），并在相同的 **`Z` 坐标**上将建筑入口接入主街。
   - 若道路沿 **`X` 轴（东西向）** 延伸，道路北侧建筑旋转后主入口朝南（`+Z`），南侧建筑朝北（`-Z`），并在相同的 **`X` 坐标**上对齐接入点。
   - 这样可确保每栋建筑的大门到主干道之间都有一条笔直、无遮挡的正交连接通道，保证第四阶段重建 VLN 可通行图时 100% 连通。

---

## 三、三层核心多样性设计（暂缓第四层周边地表方块替换）

### 第一层：建筑素材多样性（`MC-Template` 导出 296 个分类与风险标注模板）

1. **区分结构形态（`structure_kind`）与层级（`worldgen_tier`）**
   明确区分 296 个素材的实际物理形态，防止把帐篷、木笼或路灯当成独立房屋塞进主建筑配额：
   - `worldgen_tier`: `"core_building"` (167) / `"abandoned_building"` (85) / `"special_landmark"` (30) / `"prop"` (14)
   - `structure_kind`:
     - `"complete_building"`（255 个：167 正常村屋设施 + 85 废弃村屋设施 + 2 前哨站瞭望塔 + 1 地表雪屋）
     - `"camp_component"`（6 个：前哨站帐篷×2、木笼×2、靶场×1、木堆×1，仅供附属营地组合或点缀使用）
     - `"standalone_landmark"`（21 个：13 座废弃传送门 + 8 艘完整沉船）
     - `"prop"`（14 个：各风格村庄路灯与小型街景装饰物）

2. **静态提取放置器风险标记（供 `MC-VLN` 放置器直接读取）**
   实测 1.16.5 的 296 个模板中存在以下必须显式处理的特殊块与实体，`MC-Template` 在 `worldgen_templates.json` 中直接给出静态字段：
   - `has_structure_block`: 布尔值。**实测全部 8 个 `shipwreck/whole_ship` 均含有 3 个 `minecraft:structure_block`**（原版用于标记战利品箱生成点），其余 288 个为 `false`。
   - `has_jigsaw`: 布尔值，并附带 `invalid_final_states` 检查。**实测发现原版 `savanna_lamp_post_01` 的拼图 `final_state` 末尾多了一个右中括号**（`...west=false]]`），静态索引或放置器需做括号配平清洗。
   - `has_lava` / `has_water`: 布尔值（部分 `ruined_portal` 与铁匠铺含熔岩/水，便于 VLN 放置器开启安全模式将未封闭流动熔岩替换为岩浆块或黑曜石，防止烧死导航智能体）。
   - `entity_count`: 已有整数字段。**实测 `taiga_armorer_2` 含 2 个实体、`pillager_outpost/feature_cage1` 含 1 个实体**。
   - `palette_count`: 已有整数字段。**8 个完整沉船均为 `palette_count = 8`**，其余 288 个为 `1`。

3. **规范化 `keywords` 标签数组（消除原版命名歧义）**
   在 `src/classifier.py` 中生成升序去重标签列表：
   - 包含 `worldgen_tier`、`structure_kind`、`category`、`subcategory`、`style`、`"normal"` / `"abandoned"`；
   - **严格防止跨类误匹配**：20 个文件名带 `_house` 的职业工坊（如 `armorer_house`、`fletcher_house`、`cartographer_house`、`masons_house`、`shepherds_house`）其 `subcategory` 为 `"facility"`，**绝不打上 `"house"` 标签**；
   - **词干归一化**：`butcher/butchers -> "butcher"`、`mason/masons -> "mason"`、`shepherd/shepherds -> "shepherd"`、`weaponsmith/weapon_smith -> "weaponsmith", "smith"`、`tool_smith -> "tool_smith", "smith"`、`big/large -> "large"`，以及 `"armorer"`, `"cartographer"`, `"fisher"`, `"fletcher"`, `"library"`, `"stable"`, `"tannery"`, `"temple"`, `"outpost"`, `"watchtower"`, `"tent"`, `"cage"`, `"targets"`, `"igloo"`, `"portal"`, `"giant_portal"`, `"shipwreck"`, `"mast"`, `"lamp"`。

---

### 第二层：随机组合与用户配额多样性（归入 `MC-VLN` 的 `config.py` + `templates.py`）

- **白名单门控**：默认仅从 `placement_verified == True`（阶段二已通过游戏内验收）的模板池中采样；开发验收阶段可通过配置项 `allow_unverified=True` 按需放开。
- **用户关键词配额 + 随机种子补齐**：
  - 用户可指定精确配额（如 `{"house": 5, "library": 1, "watchtower": 1}`），系统优先满足；
  - 剩余槽位由 `seed` 驱动随机主题（单一风格村落 / 双风格混搭聚落 / 含废弃建筑的边疆聚落 / 多地标探索聚落）自动补齐主体建筑、营地组件与路灯装饰。
- **无放回优先与错角复用**：同一关键词下优先无放回抽取唯一模板；当请求数量超过可用唯一模板数（例如 `plains` 仅有 2 个 `farm`）时才允许有放回复用，并强制优先分配不同的正交旋转角。

---

### 第三层：空间布局多样性（归入 `MC-VLN` 的 `layout.py`）

保留三种面向导航任务的随机正交拓扑（按 `seed` 选择或配置指定）：
1. **中心广场型（`plaza_hub`）**：中心放置 `town_center`，四周建筑旋转使 `outdoor_facing` 正对中心环路，外围布置农田、畜栏与远景地标。
2. **十字/主街型（`crossroads`）**：沿 `X` 轴与 `Z` 轴生成正交主干道，两侧建筑按 `X/Z` 轴线对齐入口接入点并加入随机间距抖动，路口点缀 `prop` 路灯。
3. **多聚落簇型（`multi_cluster`）**：划分 2~3 个相隔开阔空地的建筑簇（例如“主村落簇 + 哨塔与帐篷营地簇 + 远端传送门/沉船地标”），用正交折线道路连通各簇，服务长距离跨区 VLN 指令。

> **暂不实现第四层（周边生态地表方块替换）**：全图统一保持 1.16.5 标准平坦地面方块，不替换建筑周边的沙子、雪块、浮冰或灰化土；仅在建筑入口与主街之间铺设与地面齐平的 1.16.5 常规道路方块（如 `minecraft:grass_path` 或 `minecraft:cobblestone`），确保智能体移动速度恒定、视觉边界清晰。

---

## 四、1.16.5 放置器（`MC-VLN placer.py`）关键技术契约

针对团队评审指出的结构方块旋转、残留块与多调色板问题，明确以下实现规范：

1. **旋转职责单一化（交给 Minecraft 原生处理，禁止双重旋转）**
   - `layout.py` 在 Python 侧**只做包围盒尺寸 `[sx, sz]` 与入口锚点局部坐标的水平几何旋转推算**（用于碰撞检测、道路连线和反推结构方块放置原点），**绝不在 Python 代码中手动修改方块状态里的 `facing` / `hinge` / `axis`**。
   - 实际放置时直接向 Minecraft 1.16.5 结构方块（`Structure Block`）传入原生旋转参数（`NONE` / `CLOCKWISE_90` / `CLOCKWISE_180` / `COUNTERCLOCKWISE_90`），由 Minecraft 引擎原生完成所有楼梯、门、箱子、栅栏、床的朝向变换。
2. **`jigsaw` 与 `structure_block` 清理**
   - **拼图块（`minecraft:jigsaw`）**：按 `final_state` 还原为目标方块状态（对 `savanna_lamp_post_01` 等末尾多余 `]` 做括号容错修正）；若在送入结构方块加载前将 NBT 中的 `jigsaw` 预替换为未旋转的 `final_state` 方块状态，结构方块加载时会自动将其随整体结构一并正确旋转。
   - **结构方块标记（`minecraft:structure_block`）**：针对 8 个沉船模板内部的 3 个 `DATA` 模式结构方块，放置时统一替换为 `minecraft:air`（水下沉船在陆地搁浅场景下替换为空气），严禁在世界中残留紫黑结构方块。
3. **实体过滤（`ignoreEntities`）**
   - 结构方块放置默认开启 **`ignoreEntities = true`（不加载 NBT 实体）**，屏蔽 `taiga_armorer_2` 与 `feature_cage1` 等自带实体，确保导航环境纯静态、多次回放 100% 确定一致。
4. **多调色板选择（`palettes`）**
   - 针对 `palette_count = 8` 的完整沉船：若结构方块按固定种子或默认只取某一套调色板，可在 `MC-VLN` 放置前于内存/缓存中将选定的 `palettes[palette_index]` 提取为单 `palette` 临时 NBT 再交由结构方块加载，即可精确控制每次生成的沉船木材品种。

---

## 五、四阶段渐进实施路线

### 第一阶段：在 `MC-Template` 建立 296 静态候选库（当前立即执行）
- 保持 `output/templates.json`（866 条）不变；
- 在 `src/classifier.py` 与 `src/exporter.py` 中生成并校验 `output/worldgen_templates.json`（296 条），补齐 `worldgen_tier`、`structure_kind`、`placement_ground_y`、`placement_ground_source`、`placement_verified`（初始为 `false`）、放置器风险布尔标记（`has_structure_block`、`has_jigsaw`、`has_lava`、`has_water`）以及规范化 `keywords`；
- 支持 `build`、`verify` 与无须源 JAR 的 `filter` 重生成命令，跑通全部单元测试。

### 第二阶段：在 `MC-VLN` 完成游戏内分批放置验收
- 编写自动化网格试摆脚本，在 1.16.5 平坦世界中按 `167 正常村庄建筑` → `85 废弃村庄建筑` → `30 特殊地标与前哨站组件` → `14 街景装饰物` 依次以 4 种旋转角实际放置；
- 逐类核验：地基是否齐平无悬空、门口是否平步可进、无 `jigsaw`/`structure_block` 残留、无实体或失控熔岩，验收通过后更新验证状态（`placement_verified = true`）或维护已验证白名单。

### 第三阶段：在 `MC-VLN` 实现三层多样性随机地图生成
- 基于已验证模板池，依次实现 `config.py` + `templates.py`（用户关键词配额 + 随机种子补齐）、`layout.py`（广场/十字街/多聚落三种拓扑 + `X/Z` 轴正交入口对齐 + 间距碰撞检测）和 `placer.py`（平地 `Y` 轴对齐 + 结构方块原生旋转放置 + 1.16.5 常规平铺道路连接）。

### 第四阶段：接入 VLN 导航任务构建与回放验收
- 从放置完成的世界体素重新提取 2D/3D 可通行导航图，验证所有目标建筑入口与主路网的连通性，结合模板 `keywords` 与空间方位生成导航路线和指令，并在 Minecraft 1.16.5 中执行智能体实际回放验收。

---

## 六、附：现阶段发给 GPT Astra 修改 `MC-Template`（第一阶段）的精确指令

````markdown
请严格遵循“MC-Template 仅负责离线静态模板索引与校验，不承担随机抽样与布局”的职责边界，在不破坏现有 `output/templates.json`（866 条）记录 schema、构建幂等性、原子发布回滚和既有单元测试的前提下，为 `MC-Template` 实现第一阶段改造：导出并校验 296 条多样性静态候选库 `output/worldgen_templates.json`。

### 1. `output/worldgen_templates.json` 收录范围与新增静态字段
从 `templates.json` 确定性派生（按 `template_id` 升序排列，复用相同 `structure_path`，不复制 `.nbt`），1.16.5 共收录 **296 条**（全部满足 `placeable == True`），每条记录保留原字段（不篡改原 `ground_level_y`），并新增以下静态元数据字段：

1. **层级 `worldgen_tier` 与结构形态 `structure_kind`**：
   - 167 条正常村庄建筑（`placeable and standalone_candidate and ground_level_y is not None`）：
     `worldgen_tier = "core_building"`, `structure_kind = "complete_building"`
   - 85 条废弃村庄建筑（`placeable and category == "village" and abandoned and ground_level_y is not None and subcategory in {"house", "facility", "town_center", "farm", "animal_pen"}`）：
     `worldgen_tier = "abandoned_building"`, `structure_kind = "complete_building"`
   - 30 条特殊地标与营地组件（`worldgen_tier = "special_landmark"`）：
     - `category == "pillager_outpost"` 中排除 `base_plate` 与 `feature_plate` 后的 8 条：`watchtower` 与 `watchtower_overgrown` 的 `structure_kind = "complete_building"`，其余 6 条（`feature_cage1/2`、`feature_tent1/2`、`feature_logs`、`feature_targets`）的 `structure_kind = "camp_component"`；
     - `template_id == "minecraft:igloo/top"`（1 条）：`structure_kind = "complete_building"`；
     - `category == "ruined_portal"`（13 条）：`structure_kind = "standalone_landmark"`；
     - `category == "shipwreck" and subcategory == "whole_ship"`（8 条）：`structure_kind = "standalone_landmark"`。
   - 14 条村庄装饰物（`placeable and category == "village" and subcategory == "decoration"`）：
     `worldgen_tier = "prop"`, `structure_kind = "prop"`。

2. **有据可查的地面对齐三元组（严禁无依据统一填 `0`）**：
   - `placement_ground_y` 与 `placement_ground_source`：
     - 若原 `ground_level_y is not None`（含 167 正常村屋、85 废弃村屋及 `plains_accessory_1`）：取 `ground_level_y`，`placement_ground_source` 取原 `ground_level_source`（如 `"street_connector"`）；
     - 若 `jigsaws` 中含 `name == "minecraft:bottom"` 且高度唯一（覆盖其余 13 个村庄路灯/装饰，其中 `taiga_decoration_1` 为 `1`，其余 12 个为 `0`）：取该拼图块的 `pos[1]`，`placement_ground_source = "bottom_jigsaw"`；
     - 若 `jigsaws` 中含 `name == "minecraft:entrance"` 且高度唯一（覆盖 `watchtower` 与 `watchtower_overgrown`，高度为 `1`）：取该拼图块的 `pos[1]`，`placement_ground_source = "entrance_jigsaw"`；
     - 若 `jigsaws` 中含 `name == "minecraft:feature"` 且高度唯一（覆盖 6 个前哨站 `camp_component`，高度为 `0`）：取该拼图块的 `pos[1]`，`placement_ground_source = "feature_jigsaw"`；
     - `minecraft:igloo/top`（`y=0` 为雪块地板、`y=1` 为门洞与室内地面）：`placement_ground_y = 1`, `placement_ground_source = "floor_layer_heuristic"`；
     - `category == "ruined_portal"`（`y=0` 为下界岩垫层、`y=1` 为台阶与箱子层）：`placement_ground_y = 1`, `placement_ground_source = "base_layer_heuristic"`；
     - `category == "shipwreck" and subcategory == "whole_ship"`（`y=0` 为船底龙骨）：`placement_ground_y = 0`, `placement_ground_source = "hull_keel_heuristic"`。
   - `placement_verified`：离线构建统一输出布尔值 `False`（留待下游 `MC-VLN` 第二阶段游戏内实测验收）。

3. **1.16.5 放置器风险提示字段**（综合所有 `palette_variants` 的 `blocks` 与顶层 `jigsaws` 计算）：
   - `has_structure_block`: 任一调色板含 `"minecraft:structure_block"` 时为 `True`（8 个完整沉船均为 `True`）；
   - `has_jigsaw`: 任一调色板含 `"minecraft:jigsaw"` 时为 `True`；
   - `malformed_final_state_count`: 统计 `jigsaws` 中 `final_state` 为空或方括号不配平（如 `savanna_lamp_post_01` 末尾多余 `]`）的条数，提醒放置器清洗；
   - `has_lava` / `has_water`: 任一调色板含 `"minecraft:lava"` 或 `"minecraft:water"` 时分别为 `True`。

4. **去歧义的规范化 `keywords` 字符串列表**（升序去重）：
   - 包含 `worldgen_tier`、`structure_kind`、`category`、`subcategory`、`style`（非空时）、`"abandoned"` 或 `"normal"`；
   - 归一化词元：`butcher/butchers -> "butcher"`，`mason/masons -> "mason"`，`shepherd/shepherds -> "shepherd"`，`weaponsmith` 或 `weapon+smith -> "weaponsmith", "smith"`，`tool+smith -> "tool_smith", "smith"`，`big/large -> "large"`，以及 `"armorer"`, `"cartographer"`, `"fisher"`, `"fletcher"`, `"library"`, `"stable"`, `"tannery"`, `"temple"`, `"outpost"`, `"watchtower"`, `"tent"`, `"cage"`, `"targets"`, `"logs"`, `"igloo"`, `"portal"`, `"giant_portal"`, `"shipwreck"`, `"mast"`, `"lamp"`, `"small"`, `"medium"`；
   - **严格约束**：`subcategory == "facility"` 中文件名带 `_house` 的职业工坊严禁包含 `"house"` 标签。

### 2. 构建、回滚、离线校验与无 JAR 重筛（`src/exporter.py` & `main.py`）
1. `metadata.json` 新增 `"worldgen_template_count"`（1.16.5 为 `296`）、`"worldgen_tier_counts"` 与 `"structure_kind_counts"`。
2. `_publish` 原子替换列表中将 `Path("worldgen_templates.json")` 放在 `Path("templates.json")` 之后、`Path("metadata.json")` **之前**，保证 `metadata.json` 替换失败时完整回滚全部已修改文件。
3. `_verify` 增加对 `worldgen_templates.json` 的独立校验（允许合成测试包产生空列表 `[]`），核对其与 `templates.json` 派生结果逐字段严格一致（区分 JSON 布尔与整数），并核对新增的 `metadata.json` 统计项。
4. `main.py` 仅新增静态重筛命令 `python main.py filter --output output`（无须源 JAR，从已校验的 `output/` 原子重生成 `worldgen_templates.json` 与 `metadata.json`），**不添加随机抽样 `sample` 命令**。

### 3. 单测、文档与产物更新
1. 在 `tests/test_exporter.py` 补充：`worldgen_templates.json` 构建幂等、篡改检出、`fail_last_replace` 回滚、无 JAR 下 `filter` 与 `verify` 闭环测试。
2. 在 `tests/test_structures.py` 的 `VanillaStructureTests` 补充 1.16.5 断言：`worldgen_template_count == 296`，四层计数 `167 / 85 / 30 / 14`，`taiga_decoration_1` / `watchtower` / `igloo/top` / `ruined_portal` 的 `placement_ground_y == 1`，8 个完整沉船 `has_structure_block is True`，`savanna_lamp_post_01` 的 `malformed_final_state_count == 1`，且 `"house"` 关键词不误匹配 `"facility"` 工坊。
3. 更新 `README.md`，运行 `python -m unittest discover -s tests -v`、`python main.py build`、`python main.py verify`，并按原排除规则同步更新 `MC_Template-1.16.5.zip`。
````
