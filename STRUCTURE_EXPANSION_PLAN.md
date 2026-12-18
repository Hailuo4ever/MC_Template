# MC-Template 多样化建筑与场景结构 NBT 扩展方案（供 GPT Astra 直接执行）

> **文档定位**：本文档是面向 GPT Astra 的工程级执行规范。所有代码改动、参数化建模、BuilderMCP 视觉质检、自动化测试与模板库构建**全部在本仓库 `MC_Template` 内闭环完成**；最终产出的 `output/`（结构 `.nbt` 与三份静态 JSON 索引）可直接提交并 PR 进主项目 `MC-VLN`（`mcvln/world_generation/mc_template/library/`）。

---

## 一、背景、核心目标与工程边界

### 1.1 现状痛点
1. **可用完整建筑种类单一**：原版 Minecraft 1.16.5 JAR 虽含 866 个 `.nbt`，但林地府邸（`woodland_mansion`）、堡垒遗迹（`bastion`）、末地城（`end_city`）、海底废墟等均被拆分为零散拼装碎片，无法直接作为独立语义地标投放；当前 `worldgen_templates.json` 的 296 个候选中，主体基本局限于原版 5 种村庄的小屋/工坊/农田（另有废弃变体、沉船、废弃传送门和前哨站），**装饰物（`prop`）更是仅有 14 个**。
2. **VLN 视觉语言导航语义匮乏**：缺少现代城市与多文化高辨识度地标（学校、医院、消防站、超市、加油站、公交站、风车、钟楼、水塔、灯塔、中式亭台牌坊城门、桥梁长廊、街头设施与口袋自然景观），导致导航指令缺乏丰富的视觉参照物（如 *"Turn left at the intersection past the red fire station and stop outside the windmill"*）。

### 1.2 核心目标
1. **原版去芜存菁（仅保留 184 条完整原版结构） + 独立命名空间增量扩展**：
   - **彻底清理原版碎片与违和残破件**：从原版 866 个 JAR 结构中**剔除 682 个零散拼装部件与残破/违和模板**（包括林地府邸、堡垒遗迹、末地城、海底废墟、化石、村庄道路碎片/实体块、85 栋僵尸蜘蛛网重复破屋、6 个前哨站散装木笼靶子、13 座裸露下界岩浆传送门及 8 艘草地搁浅沉船），同步从 `output/structures/minecraft/` 物理删除这些冗余 `.nbt` 文件及空目录；
   - **仅保留 184 条干净完整的原版结构**：即 **167 条正常村庄核心建筑**（51 住宅 + 74 职业工坊 + 18 中心广场 + 13 农田 + 11 畜栏）+ **14 条正常村庄路灯/花坛装饰（`prop`）** + **3 条完整独立地面建筑**（2 座前哨站瞭望塔 `watchtower*` + 1 座地表雪屋 `igloo/top`），使 `output/structures/` 中每一个保留的 `.nbt` 都是可直接投入导航地图的完整高质量结构；
   - **增量扩展独立命名空间**：所有新增结构统一采用 **`mcvln:<category>/<subcategory>/<style>_<slug>`**，源文件纳入版本控制目录 `assets/custom_structures/`，发布产物统一输出至 `output/structures/mcvln/...` 并与上述 184 条原版结构合并写入 `output/templates.json`、`output/worldgen_templates.json` 和 `output/metadata.json`。
2. **同分类多形态差异化（严禁“同模换色”）**：
   - 每个重点建筑与景观子类创造 **2～3 个几何形态显著不同的变体**（例如平面呈一字型 / L 型 / U 型合院 / 主楼附塔，屋顶呈人字坡顶 / 折线谷仓顶 / 锯齿厂房顶 / 中式重檐飞檐 / 现代挑檐平顶 / 圆拱穹顶），而非简单替换方块材质。
3. **严格满足体积限制与主项目零摩擦接入**：
   - 严格遵守单轴 `<= 48` 硬上限及 `MC-VLN` 默认 `plaza_grid`（4×4 街区 60 栋建筑）的地块排布尺寸预算；
   - 严格锁定 **Minecraft Java 1.16.5（`DataVersion = 2586`）** 原版方块注册表（`src/worldgen/blocks_1_16_5.json`），零模组方块、零 1.17+ 跨版本方块。

---

## 二、工具链架构：`Python 参数化建筑引擎 + BuilderMCP 三维视觉闭环`

允许并推荐 GPT Astra 采用 **“Python 参数化体素建模 + [IAFEnvoy/BuilderMCP](https://github.com/IAFEnvoy/BuilderMCP)（方块工坊）三维渲染视觉自检与精修”** 的双引擎工作流。

```mermaid
flowchart LR
    JAR["assets/minecraft.jar<br/>(1.16.5 原版纹理与模型)"] --> BMCP["BuilderMCP 桌面端 + 本机 MCP<br/>http://127.0.0.1:38741/mcp"]
    FORGE["tools/structure_forge/<br/>Python 1.16.5 参数化建筑引擎"] --> RAW["初版结构 .nbt<br/>(支持多形态变体批量生成)"]
    RAW --> BMCP
    BMCP --> SHOT["4 视角正交/等轴渲染截图<br/>isometric / front / right / top"]
    SHOT --> QA["GPT Astra 多模态视觉自检<br/>比例 / 屋顶朝向 / 辨识度 / 零紫黑块"]
    QA -- "精修 set_blocks 或调参" --> NORM["normalize_nbt.py 规范化器<br/>显式室内空气 + Jigsaw 锚点 + mtime=0"]
    NORM --> CUSTOM["assets/custom_structures/<br/>data/mcvln/structures/**/*.nbt"]
    CUSTOM --> BUILD["python main.py build / inject-custom<br/>精简保留 184 原版 + N 扩展并离线 verify"]
    BUILD --> OUT["output/<br/>structures/ + templates.json + worldgen_templates.json + metadata.json"]
```

### 2.1 BuilderMCP 接入配置与使用规范
1. **服务地址**：启动 `BuilderMCP` 桌面程序，开启读写权限，MCP 客户端接入 Streamable HTTP 端点：
   ```json
   {
     "mcpServers": {
       "buildermcp": {
         "url": "http://127.0.0.1:38741/mcp"
       }
     }
   }
   ```
2. **加载 1.16.5 原版资源包（关键防错步）**：
   - 在 BuilderMCP「资源包」中导入本仓库自带的 **`D:\Coding\MC_Template\assets\minecraft.jar`**（或授权后调用 `import_resource_pack {"path": "D:/Coding/MC_Template/assets/minecraft.jar"}`）。
   - 新建项目时**必须显式锁定 1.16.5**：`new_project {"name": "<name>", "minecraft_version": "1.16.5"}`（对应 `DataVersion = 2586`）。
   - 检索方块或配色时限定原版命名空间：`search_palette {"mod_id": "minecraft", "query": "..."}` 或 `search_palette_by_color {"color": "#A84F32", "full_block": true}`。由于只挂载了 1.16.5 JAR，任何超版本或错误状态都会立即暴露为无匹配或紫黑棋盘格！
3. **四视角视觉闭环质检（每个子类至少抽检全部变体）**：
   - 调用 `open_project {"path": "<绝对路径>.nbt"}` 打开生成的结构；
   - 依次调用 `set_camera {"preset": "isometric", "projection": "orthographic"}`、`front`、`right`、`top` 配合 `capture_screenshot {"transparent": true, "width": 1600}`；
   - 检查重点：
     1. **零紫黑棋盘格**（无缺失模型/贴图）；
     2. **楼梯、半砖、斜屋顶、飞檐朝向完全闭合**，无反向缺口或悬空方块；
     3. **第一人称平视与街角斜视语义显著**（例如医院红十字、消防站红门车库与水龙带塔、风车四叶斜翼、加油站大罩棚与油泵岛、超市橱窗与条纹遮阳篷、中式牌坊重檐等一眼可辨）；
     4. **正门与入口锚点前无栏杆、台阶高差或装饰物堵门**。

### 2.2 必须执行的 NBT 后处理规范化（弥合 BuilderMCP 与 `MC_Template` 的两个底层差异）

> [!IMPORTANT]
> 阅读 BuilderMCP 源码（`src-tauri/src/structures.rs`）可知，BuilderMCP 直接导出的 `.nbt` 存在两处与 `MC_Template` / `MC-VLN` 放置契约的差异，**所有经 BuilderMCP 编辑保存或脚本生成的 `.nbt` 必须统一过一遍 `tools/structure_forge/normalize_nbt.py`**：
> 1. **显式室内空气（`minecraft:air`）与外部留空（隐式留空 / `structure_void`）区分**：
>    - BuilderMCP 保存 `.nbt` 时默认剔除空气块（未写坐标为隐式留空）。
>    - 但在 `MC_Template` 中：`src/entrances.py` 依赖**显式 `minecraft:air`** 判定门的室内外封闭性（`_side_space` 遇到未记录坐标会判为 `"unknown"` 而非 `"air"`，且门到 `building_entrance` 拼图块之间的净空必须为显式 `AIR`）；同时当 `placement_ground_y >= 1` 时，`VoxelCanvas` 需要显式 `minecraft:air` 挖空被埋入地表以下的腔体或门洞。
>    - **规范化规则**：建筑墙体包围的室内空间、门洞及门前接入走廊、以及 `y < placement_ground_y` 需挖空的池底/地下空间**必须写入显式 `minecraft:air`**；建筑外轮廓以外的露天边角保持**未记录（隐式留空）**，避免放置时将周边自然草地或紧邻装饰切出突兀空气方框。
> 2. **根标签清洗与确定性 GZip 压缩**：
>    - 保留标准根字段 `DataVersion = Int(2586)`、`size`、`palette`（或 `palettes`）、`blocks`、`entities = List[Compound]([])`；
>    - 移除编辑器私有根标签 `BuilderMCP`；
>    - 按 `(y, z, x)` 稳定排序 `blocks` 与 `palette`，使用 `gzip.compress(raw_nbt, mtime=0)` 写出，保证跨机器重建 SHA-256 100% 字节一致。

---

## 三、体积、高度对齐、入口与主项目兼容红线契约

### 3.1 体积与分级尺寸红线（兼顾 `48` 硬上限与主项目 60 建筑 `plaza_grid` 排布）

1. **硬性放置器红线**：所有模板必须满足 `1 <= size[0] <= 48`、`1 <= size[1] <= 48`、`1 <= size[2] <= 48`（否则 `placeable == False` 会被候选库直接剔除）。
2. **主项目 `plaza_grid` 街区适配预算**（主项目默认在 4×4 方形街区放置 60 栋主体建筑 + 主体间距 `gap = 4` + 退线 `setback = 4..7`，原版 296 候选最大水平边长仅 28、90% 分位仅 15；若新建筑普遍接近 48 格会导致街区地块放不下而报错）：

| 尺寸档位 | 适用类型 | 水平占地 `[sx, sz]` 预算 | 高度 `sy` 预算 | 设计说明 |
|---|---|---|---|---|
| **S 档（街景小件 `prop`）** | 红绿灯、路牌、长椅、电话亭、售货机、报刊亭、车辆、花坛、小雕像、游乐器械、电线杆 | **`3×3` ～ `9×9`** | **`2` ～ `12`** | 贴街角 `setback = 2..3` 摆放，自动填补街区缝隙 |
| **M 档（常规主体建筑）** | 便利店、咖啡厅、面包店、餐厅、邮局、银行、公交站、加油站、别墅、联排、风车、谷仓、温室、中式凉亭、牌坊、城门 | **`9×9` ～ `20×20`** | **`7` ～ `20`** | 主力采样建筑，确保 60 栋高密度街区轻松排布 |
| **L 档（大型场馆与高耸地标）** | 学校、医院、消防站、超市、商场、市政厅、火车站、四合院、工厂、篮球场、体育馆、博物馆、古塔、钟楼、灯塔、水塔、摩天轮、口袋公园 | **`15×15` ～ `28×28`**<br/>（特大综合体严格 **`<= 32×32`**） | 场馆 **`10` ～ `24`**<br/>高塔 **`18` ～ `40`** | 既拥有震撼的天际线与大体量感，又绝不撑爆 4×4 街区与 `voxels.npz` 内存 |

### 3.2 垂直高度对齐红线（`placement_ground_y`）

平地地表位于世界 `surface_y`（默认 `surface_y = 4`，`y = 0` 为基岩，`y = 1..3` 为泥土，`y = 4` 为草方块，玩家脚部导航层 `feet_y = surface_y + 1 = 5`），模板放置原点公式固定为：

$$\text{origin\_y} = \text{surface\_y} + 1 - \text{placement\_ground\_y}$$

- **硬性范围**：**`0 <= placement_ground_y <= 3`**（严禁 `>= 4`，否则在默认 `surface_y = 4` 下会击穿或覆盖 `y = 0` 基岩层！）。
- **取值规范**：
  1. **带地板/台基/埋地水渠的所有常规建筑、场馆、桥梁、池塘（推荐 `placement_ground_y = 1`）**：
     - 局部 `y = 0` 为建筑室内地板、室外门廊散水石板或河渠水面/池底上层（放置后正好替换 `y = surface_y = 4` 的草方块，与门外铺设的 `grass_path` 支路严丝合缝齐平！）；
     - 局部 `y = 1` 为门槛与玩家脚部站立高度（对应世界 `feet_y = 5`），`y = 1` 和 `y = 2` 必须保证主入口通路至少 2 格高净空。
  2. **无埋地基底的贴地小件（`placement_ground_y = 0`）**：
     - 如长椅、路牌、红绿灯、电话亭、汽车、垃圾桶、秋千等：局部 `y = 0` 直接放置在地表草方块上方（世界 `feet_y = 5`），利用世界原有的草地作支撑。
  3. **带浅坑的喷泉/水池/荷花塘（`placement_ground_y = 2`）**：
     - 局部 `y = 0` 为池底石砖（世界 `y = 3`），局部 `y = 1` 为静态水体 `minecraft:water[level=0]` 与池岸石阶（世界 `y = 4` 与地面齐平），局部 `y = 2` 为岸上玩家站立层（世界 `feet_y = 5`）。

### 3.3 水平正面朝向与原生拼图锚点（Jigsaw）契约

为使现有 `src/entrances.py`、`src/classifier.py` 与 `src/worldgen/layout.py` **零特判原生识别**所有新模板的对齐高度和主入口朝向：

1. **统一局部朝向**：未旋转（`0°`）时，建筑**主立面与主入口统一朝南（`+Z`，即靠近 `z = sz - 1` 边界）**。
2. **主体建筑与地标（`core_building` / `special_landmark`）锚点**：
   - 在正门中轴线的**南侧包围盒最外缘** `[entry_x, placement_ground_y, sz - 1]` 放置 **1 个** `minecraft:jigsaw`：
     - 方块状态：`Properties = {"orientation": "south_up"}`
     - 方块实体 `nbt`：
       ```json
       {
         "id": "minecraft:jigsaw",
         "name": "minecraft:building_entrance",
         "pool": "minecraft:empty",
         "target": "minecraft:empty",
         "final_state": "minecraft:polished_andesite"
       }
       ```
       *(注：若 `placement_ground_y == 1`，`y = 1` 是脚部空间，因此该拼图块的 `final_state` 必须设为 `"minecraft:air"`，且其正下方 `[entry_x, 0, sz - 1]` 放置坚实地面方块如 `minecraft:stone_bricks` / `minecraft:cobblestone`！若门前有半砖/踏步，确保放置后玩家在 `approach_world_pos` 与门洞处 `feet_y` 净空畅通！)*
   - 若建筑带门（`*_door`）：门扇置于 `z = sz - 2` 或 `sz - 3`、`y = placement_ground_y`（`half=lower`）与 `placement_ground_y + 1`（`half=upper`），`facing` 为 `"north"` 或 `"south"`，门到拼图块之间的 `y` 与 `y + 1` 格全部填显式 `minecraft:air`。`entrances.py` 会自动将其识别为 **`role = "street_entrance"`，`outdoor_facing = "south"`，`ground_level_y = placement_ground_y`**！
   - 若为敞开式结构（凉亭、牌坊、城门、加油站、公交亭、篮球场入口、桥梁引道、公园入口）：无需强行装木门，保留该 `minecraft:building_entrance` 拼图块（`final_state = "minecraft:air"`，下方 `y = placement_ground_y - 1` 有坚实路面），`entrances.py` 会自动将其识别为 **`role = "street_connection"`，`outdoor_facing = "south"`，`ground_level_y = placement_ground_y`**！
3. **装饰小件（`prop`）锚点**：
   - 在 `[sx // 2, placement_ground_y, sz // 2]`（或临街侧底点）放置 1 个 `minecraft:jigsaw`：
     - `Properties = {"orientation": "down_south"}`
     - `nbt = {"id": "minecraft:jigsaw", "name": "minecraft:bottom", "pool": "minecraft:empty", "target": "minecraft:empty", "final_state": "<该坐标原本的实际方块状态>"}`
   - `classifier.py` 的 `_placement_ground` 会自动由 `bottom_jigsaw` 提取唯一对齐高度 `placement_ground_y`！

### 3.4 1.16.5 方块、多格完整性与主项目采样兼容红线

1. **1.16.5 注册表白名单**：所有方块 ID 及 `Properties` 键值对必须 100% 通过 `src/worldgen/block_registry.py`（`blocks_1_16_5.json`）校验。
   - **严禁出现**：`deepslate*`、`*copper*`、`amethyst*`、`calcite`、`tuff`、`smooth_basalt`、`moss_block`、`azalea*`、`*candle*`、`lightning_rod`、`tinted_glass`、`dirt_path`（1.16.5 叫 `minecraft:grass_path`）、`powder_snow`、`mud*`、`mangrove*`、`cherry*`、`bamboo_planks`/`bamboo_mosaic`（1.16.5 仅有原生植物 `minecraft:bamboo`，竹风建筑请用 `bamboo` + `dark_oak` / `spruce` / `birch` / `green_terracotta` 搭配）、`*_hanging_sign`。
   - **禁止残留块**：除上述合规入口/底座 `minecraft:jigsaw` 外，严禁残留 `minecraft:structure_block`、`minecraft:command_block`、`minecraft:barrier`。
   - **禁止动态实体与随机战利品**：`entities` 必须为空列表 `[]`；箱子/木桶等方块实体不得包含 `LootTable` / `LootTableSeed`；所有水/熔岩必须被实体方块四面围合静止（`level=0`），避免外溢漫流。
2. **多格方块配对红线**（现有 `tests/test_worldgen_rotator.py` 会逐角度硬性断言！）：
   - **床（`*_bed`）**：每个 `part=foot` 沿其 `facing` 方向相邻 1 格处**必须**存在同色、同 `facing` 的 `part=head`；
   - **门（`*_door`）**：每个 `half=lower` 正上方 `y + 1` **必须**存在同材质、同 `facing`、同 `hinge`、同 `open` 的 `half=upper`；
   - **双格植物**（`rose_bush`, `peony`, `lilac`, `sunflower`, `tall_grass`, `large_fern`）：`half=lower` 正上方必须配对 `half=upper`；
   - **附着方块**（`*_wall_sign`, `*_wall_banner`, `wall_torch`, `lantern[hanging=true]`, `ladder`, `*_button`, `bell`）：所依附方向必须有合法的完整支撑面，防止进游戏后掉落。
3. **主项目 `sampler.py` 风格路由与单测不变量兼容**：
   - 主项目 `mcvln` 默认配置为 `WorldSpec(topology="plaza_grid", theme="single_style", style="plains", building_count=60)`，其 `sampler.py` 按 `r["style"] in styles` 过滤 `core_building` 和 `prop`。
   - 因此，**每个新增 `core_building` 与 `prop` 子类的多形态变体必须绑定到 5 大原版风格标签 `("plains", "taiga", "desert", "savanna", "snowy")`**，且**每个子类的 `v1` 变体必须为 `"plains"`**（确保主项目默认参数无需修改即可采样到全部新增建筑类型！`v2`、`v3` 分配给 `"taiga"` / `"desert"` / `"savanna"` / `"snowy"` 或 `"plains"` 的第二形态，使不同气候主题风格协调统一）。
   - **既有采样与单测兼容保护**：
     - 由于精简剔除了 85 栋僵尸废弃村屋（`abandoned_building`），`src/worldgen/sampler.py` 在 `theme == "frontier_abandoned"` 分支必须加非空回退保护（`choose(abandoned if abandoned and theme == "frontier_abandoned" and rng.random() < 0.3 else core)`），确保 `--theme auto` 抽到该主题时平滑回退到 `core` 而不报错；
     - 严禁给 `subcategory != "house"` 的建筑打上 `"house"` 关键词（如 `courtyard_house` 使用 `"courtyard_house"`, `"siheyuan"`, `"residential"` 标签，确保 `test_quota` 中 `key == "house" -> b["subcategory"] == "house"` 恒成立）；
     - 严禁给任何新增模板打上 `"igloo"` 关键词（保护保留的唯一 `minecraft:igloo/top` 在 `quota={"igloo": 3}` 下的三向旋转单测）；
     - 任何 `subcategory == "town_center"` 的新增广场中心模板水平尺寸必须 `<= 16×16`。

---

## 四、命名空间路径规范与语义指令指称（`building_ref`）

### 4.1 模板 ID 与路径编码规则
所有自定义结构在 `assets/custom_structures/` 中存放路径为：

```text
assets/custom_structures/data/mcvln/structures/<category>/<subcategory>/<style>_<variant_slug>.nbt
```

导出至 `output/` 后：
- **`template_id`**：`mcvln:<category>/<subcategory>/<style>_<variant_slug>`
  - 示例 1：`mcvln:agriculture/windmill/plains_octagonal_windmill`
  - 示例 2：`mcvln:public/hospital/plains_cross_clinic`
  - 示例 3：`mcvln:chinese/pavilion/taiga_double_eave_pavilion`
  - 示例 4：`mcvln:prop/road_facility/plains_traffic_light`
- **`structure_path`**：`structures/mcvln/<category>/<subcategory>/<style>_<variant_slug>.nbt`
- **优势**：仅凭 `template_id` + `.nbt` 字节即可由 `classify_path` 与 `read_structure_stats` 100% 确定性还原分类、风格、层级、关键词与英文指称，`python main.py verify --output output` 完全独立离线运行，无需在 `output/` 下增加任何额外配置文件！

### 4.2 赋能主项目 `instruction` 模块的精确英文指称
主项目 `mcvln/instruction/events.py`（第 141–150 行）已原生支持从 `manifest.json` 的 `buildings[]` 读取 `building_ref` 或 `name_en`（若缺省则全部退化为笼统的 `"the building"`）。
因此，在 `worldgen_templates.json`（并由 `src/worldgen/layout.py` 透传至 `manifest.json`）中为每条候选模板提供标准英文指称字段：
- `name_en`：类别级简洁英文名（如 `"windmill"`, `"hospital"`, `"fire station"`, `"Chinese pavilion"`, `"gas station"`）；
- `building_ref`：带形态特征的完整定冠词名词短语（如 `"the stone windmill"`, `"the white hospital"`, `"the red fire station"`, `"the hexagonal Chinese pavilion"`），使同一街区出现同类别不同变体时也能生成高区分度导航指令！

---

## 五、全量建筑与场景扩展目录（分三批渐进交付，同分类多形态设计）

> [!TIP]
> **形态差异化硬性要求**：同一子类的 `v1 / v2 / v3` 严禁复用同一体素网格换材质！必须在**平面轮廓（矩形 / L 型 / U 型合院 / 八角圆筒 / 双塔对称）、屋顶结构（人字顶 / 四坡歇山飞檐 / 折线顶 / 锯齿顶 / 穹顶 / 悬挑平顶）、核心视觉符号**三个维度至少有两项明显不同。

### 5.1 第一批（Phase 1 必交基线）：20 类高辨识度核心模板 × 3 形态变体 = 60 个 NBT

严格按照需求文档第五节针对超平坦世界与视觉辨识度排序的 **20 个优先模板**依次制作：

| 序号 | 模板名称 | `category / subcategory` | `worldgen_tier` / `structure_kind` | 尺寸预算 `[sx, sy, sz]` | 对齐 `ground_y` | 3 个形态差异化变体设计规范（`v1` 必含 `plains`） | 核心 `keywords` & `name_en` |
|---:|---|---|---|---|---:|---|---|
| **01** | **风车** | `agriculture / windmill` | `core_building` / `complete_building` | `13×22×13` ～ `17×26×17` | `1` | **`v1` (`plains`)**：荷式八角石基木塔 + 四叶白色羊毛斜向十字大风翼 + 二层环廊<br/>**`v2` (`savanna`)**：圆筒红砖尖顶风车磨坊 + 木格帆翼 + 侧附谷袋卸货棚<br/>**`v3` (`taiga`)**：重木桁架方形高脚风车 + 双坡木顶 + 紧凑十字风叶 | `windmill`, `agriculture`<br/>`"windmill"` |
| **02** | **钟楼** | `landmark / clock_tower` | `special_landmark` / `complete_building` | `11×28×11` ～ `15×36×15` | `1` | **`v1` (`plains`)**：哥特砖石高尖顶四面钟楼（石英钟盘指针 + 内置 `bell` + 拱门基座）<br/>**`v2` (`desert`)**：古典砂岩柱廊方塔 + 阶梯收分 + 绿色/金合欢穹顶钟室<br/>**`v3` (`taiga`)**：校园红砖钟塔连单层拱廊门厅（不对称裙房形态） | `clock_tower`, `tower`, `landmark`<br/>`"clock tower"` |
| **03** | **水塔** | `landmark / water_tower` | `special_landmark` / `complete_building` | `11×22×11` ～ `14×28×14` | `1` | **`v1` (`plains`)**：四脚木桁架支腿 + 云杉圆桶锥顶储水罐 + 爬梯与底部阀门井<br/>**`v2` (`savanna`)**：现代工业铁块/平滑石球形水罐 + 铁栏杆格构支架 + 砖砌泵房<br/>**`v3` (`snowy`)**：欧式红砖圆筒收分城堡式水塔 + 顶部外挑木质蓄水层 | `water_tower`, `tower`, `landmark`<br/>`"water tower"` |
| **04** | **灯塔** | `landmark / lighthouse` | `special_landmark` / `complete_building` | `13×28×13` ～ `17×38×17` | `1` | **`v1` (`plains`)**：经典红白螺旋/环带圆塔 + 海晶灯全玻璃灯笼室 + 底层守塔人小屋<br/>**`v2` (`snowy`)**：石砖八角防浪高基座 + 黑白环带塔身 + 环形观景铁栏<br/>**`v3` (`desert`)**：古典砂岩三段阶梯收分方塔（亚历山大灯塔风）+ 顶部明火海晶灯室 | `lighthouse`, `tower`, `landmark`<br/>`"lighthouse"` |
| **05** | **中式凉亭** | `chinese / pavilion` | `core_building` / `complete_building` | `9×11×9` ～ `13×15×13` | `1` | **`v1` (`plains`)**：四角单檐攒尖顶红柱飞檐方亭 + 四向石阶 + 亭心石桌石凳<br/>**`v2` (`taiga`)**：重檐六角/八角琉璃瓦大亭（金合欢/黄陶瓦翘角 + 宫灯吊饰）<br/>**`v3` (`savanna`)**：歇山顶带美人靠围栏水榭方亭（底座嵌一圈浅水景槽） | `pavilion`, `chinese`<br/>`"Chinese pavilion"` |
| **06** | **牌坊** | `chinese / archway` | `special_landmark` / `complete_building` | `11×13×7` ～ `15×16×9` | `1` | **`v1` (`plains`)**：三间四柱冲天式白石雕花牌坊（中门净宽 ≥ 3 格平地直通）<br/>**`v2` (`taiga`)**：三门五楼红柱重檐彩绘木牌楼（黄/绿陶瓦五楼错落飞檐）<br/>**`v3` (`desert`)**：单间二柱一楼高挑古街石牌坊 + 石狮抱鼓石基座 | `archway`, `paifang`, `chinese`<br/>`"Chinese archway"` |
| **07** | **城门** | `road_structure / city_gate` | `special_landmark` / `complete_building` | `15×16×11` ～ `21×22×15` | `1` | **`v1` (`plains`)**：中式砖石城台大拱门（宽 3～5 格平地穿行门洞）+ 女墙箭垛 + 红柱歇山顶城楼<br/>**`v2` (`taiga`)**：欧式中世纪双圆塔夹拱门城塞（铁栏吊闸 + 顶部雉堞连廊）<br/>**`v3` (`desert`)**：平滑砂岩双拱门卫城门楼 + 平顶角台与彩陶几何腰线 | `city_gate`, `gate`, `road_structure`<br/>`"city gate"` |
| **08** | **雕像** | `landmark / statue` | `prop` / `prop`（S/M 档）及 `special_landmark` | `7×10×7` ～ `11×16×11` | `1` | **`v1` (`plains`, `prop` 7×11×7)**：阶梯石砖基座 + 持剑骑士守护者石像 + 四角灯柱<br/>**`v2` (`desert`, `prop` 7×10×7)**：现代石英与青/橙混凝土交错几何圆环雕塑<br/>**`v3` (`taiga`, `special_landmark` 11×16×11)**：大型展翅雄鹰/骏马暖铜色纪念雕像台 | `statue`, `sculpture`<br/>`"statue"` |
| **09** | **花坛** | `prop / flower_bed` | `prop` / `prop` | `5×4×5` ～ `9×6×9` | `1` | **`v1` (`plains`)**：十字对称石砖围边 + 中央小型涌泉水柱 + 四色郁金香花池<br/>**`v2` (`taiga`)**：长条阶梯云杉活板门花箱 + 灌木树叶与玫瑰丛高低叠景<br/>**`v3` (`savanna`)**：方形修剪绿篱（橡树叶）几何拼花花圃 + 街角矮路灯 | `flower_bed`, `garden_prop`, `prop`<br/>`"flower bed"` |
| **10** | **纪念碑** | `landmark / monument` | `special_landmark` / `standalone_landmark` | `11×20×11` ～ `15×28×15` | `1` | **`v1` (`plains`)**：多层石英/石砖方台 + 高耸收分方尖碑（Obelisk）+ 四角篝火铜盆<br/>**`v2` (`desert`)**：古典双柱凯旋门式纪念拱碑 + 顶部冠饰浮雕<br/>**`v3` (`snowy`)**：半圆弧形纪念柱廊背墙 + 中央高台海晶灯火炬纪念柱 | `monument`, `landmark`<br/>`"monument"` |
| **11** | **学校** | `education / school` | `core_building` / `complete_building` | `19×14×17` ～ `25×17×21` | `1` | **`v1` (`plains`)**：U 型合院两层红砖教学楼（前院升旗台旗杆 + 门厅大钟 + 整齐大排教室玻璃窗）<br/>**`v2` (`taiga`)**：L 型现代白墙蓝坡顶学校（转角玻璃楼梯塔 + 挑出雨棚门厅）<br/>**`v3` (`savanna`)**：古典对称山花三角楣学院主楼 + 屋顶中央小钟亭 | `school`, `education`<br/>`"school"` |
| **12** | **医院** | `public / hospital` | `core_building` / `complete_building` | `17×15×15` ～ `23×19×19` | `1` | **`v1` (`plains`)**：现代白色混凝土三层门诊大楼 + 醒目立面红十字徽标 + 急诊车棚雨搭 + 屋顶 H 标<br/>**`v2` (`desert`)**：T 型双翼青色玻璃带医疗中心 + 无障碍缓坡入口大厅<br/>**`v3` (`snowy`)**：社区两层红坡顶白墙医院 + 门头立体红十字灯箱与救护车位 | `hospital`, `clinic`, `public`<br/>`"hospital"` |
| **13** | **消防站** | `public / fire_station` | `core_building` / `complete_building` | `15×16×15` ～ `21×22×19` | `1` | **`v1` (`plains`)**：双跨红色高车库卷帘门消防局 + 侧边四层水龙带瞭望塔 + 警铃红白条纹<br/>**`v2` (`taiga`)**：现代灰红撞色单大跨消防站（敞开车库内含迷你红消防车体素模型）+ 二楼露台<br/>**`v3` (`savanna`)**：传统红砖双石拱车门消防队 + 坡顶老虎窗阁楼 | `fire_station`, `public`<br/>`"fire station"` |
| **14** | **超市** | `commercial / supermarket` | `core_building` / `complete_building` | `15×10×15` ～ `21×13×19` | `1` | **`v1` (`plains`)**：现代平顶黄蓝/红白灯箱门头大超市 + 落地玻璃橱窗 + 室内多层货架与收银台<br/>**`v2` (`desert`)**：街角 L 型彩色条纹遮阳篷生鲜超市 + 门外整齐蔬果木箱摊位<br/>**`v3` (`taiga`)**：高挑山形坡顶量贩仓储超市 + 双开玻璃门厅与购物车停放棚 | `supermarket`, `market`, `commercial`<br/>`"supermarket"` |
| **15** | **加油站** | `transport / gas_station` | `core_building` / `complete_building` | `15×10×15` ～ `21×12×19` | `1` | **`v1` (`plains`)**：红白包边双柱悬挑大平顶罩棚 + 双排加油机泵岛 + 后侧便利收银店<br/>**`v2` (`savanna`)**：L 型街角蓝白罩棚服务站 + 独立高耸油价路牌柱 + 侧边修车工位<br/>**`v3` (`desert`)**：66 号公路复古砖木坡顶小加油站 + 单岛双复古红油泵 | `gas_station`, `transport`<br/>`"gas station"` |
| **16** | **公交站** | `transport / bus_stop` | `prop`（候车亭）及 `core_building`（枢纽站） | `9×6×5` ～ `17×9×13` | `1` | **`v1` (`plains`, `prop` 9×6×5)**：现代钢玻悬挑公交候车亭 + 长椅 + 路线灯箱与站牌柱<br/>**`v2` (`taiga`, `prop` 9×6×6)**：云杉坡顶木构乡村巴士站亭 + 公告栏 + 邮筒<br/>**`v3` (`plains`, `core_building` 17×9×13)**：港湾式双站台公交首末站（带调度售票亭 + 停靠黄色迷你公交车） | `bus_stop`, `bus_station`, `transport`<br/>`"bus stop"` / `"bus station"` |
| **17** | **篮球场** | `sports / basketball_court` | `core_building` / `complete_building` | `15×9×23` ～ `19×12×27` | `1` | **`v1` (`plains`)**：红绿混凝土标准划线全场 + 两端白篮板红框蜘蛛网篮网 + 铁栏杆围网与长椅看台<br/>**`v2` (`savanna`)**：街头半场 3v3 蓝橙拼色球场 + 单篮架 + 彩绘背景挡墙与高杆灯<br/>**`v3` (`taiga`)**：四角钢木立柱弧形透明顶半室内风雨篮球馆 | `basketball_court`, `court`, `sports`<br/>`"basketball court"` |
| **18** | **温室** | `agriculture / greenhouse` | `core_building` / `complete_building` | `13×9×15` ～ `17×12×19` | `1` | **`v1` (`plains`)**：石砖矮墙 + 深色铁骨全透明人字坡玻璃温室 + 室内花卉农作物种植槽与挂灯<br/>**`v2` (`snowy`)**：圆拱穹顶热带植物展览温室（白色石英骨架 + 翠竹灌木水池）<br/>**`v3` (`taiga`)**：双跨连栋锯齿玻璃育苗大棚 + 木质工具门厅 | `greenhouse`, `agriculture`<br/>`"greenhouse"` |
| **19** | **谷仓** | `agriculture / barn` | `core_building` / `complete_building` | `13×13×15` ～ `19×16×21` | `1` | **`v1` (`plains`)**：经典北美红墙白边折线顶（Gambrel Roof）大谷仓 + X 型白木筋门 + 阁楼吊草口与干草堆<br/>**`v2` (`savanna`)**：木石坡顶谷仓主体 + 侧附高耸圆筒储粮塔（Silo）组合<br/>**`v3` (`taiga`)**：圆石矮基半木结构高挑双开谷仓 + 侧边敞开农具马厩廊 | `barn`, `agriculture`<br/>`"barn"` |
| **20** | **工厂** | `industrial / factory` | `core_building` / `complete_building` | `17×18×17` ～ `25×26×23` | `1` | **`v1` (`plains`)**：经典锯齿形采光天窗顶（Sawtooth Roof）红砖厂房 + 独立高耸红砖冒烟感烟囱塔<br/>**`v2` (`desert`)**：现代灰白双跨工业车间 + 外挂铁质储气罐管道 + 屋顶通风机组<br/>**`v3` (`taiga`)**：重工石砖冶炼车间（双排高炉烟管 + 侧门铁轨矿车装卸月台） | `factory`, `industrial`<br/>`"factory"` |

---

### 5.2 第二批（Phase 2 全量建筑类别与街景小件扩充）：覆盖其余 12 大类建筑 + 7 大类小型环境物体

在第一批 60 个模板跑通全链路校验后，按相同技术契约继续扩充需求文档第一、三节的其余子类（**每子类 2～3 个形态差异化变体**）：

1. **第一部分其余建筑类别全覆盖**：
   - **教育建筑（`education/*`）**：`teaching_building`（外廊式多层教学楼）、`kindergarten`（彩色积木城堡顶幼儿园 + 前院小滑梯）、`lab_building`（现代格栅立面实验楼 + 屋顶天文圆顶/通风塔）、`dormitory`（规律阵列阳台学生宿舍楼）。
   - **商业建筑（`commercial/*`）**：`shopping_mall`（双层玻璃中庭采光商场）、`convenience_store`（紧凑街角 24h 彩带门头便利店）、`restaurant`（坡顶庭院餐厅 + 户外遮阳伞餐桌）、`cafe`（绿白遮阳篷精品咖啡馆 + 二楼露台座）、`bakery`（暖色砖炉烟囱面包房 + 展示橱窗）。
   - **公共建筑（`public/*`）**：`police_station`（蓝白盾徽门头警察局 + 警车位）、`post_office`（绿/黄标志门头邮局 + 门口双邮筒）、`bank`（古典四柱三角楣石砌银行大楼 + 厚重铁门大厅）、`city_hall`（对称双翼古典穹顶市政厅）。
   - **交通建筑（`transport/*`）**：`train_station`（钟塔候车大厅 + 带雨棚铁轨站台）、`subway_station`（现代弧形玻璃钢构地铁出入口亭 + 醒目 M 牌与下行阶梯造型）、`parking_lot`（围栏划线露天停车场 + 收费岗亭抬杆 + 2～3 辆不同颜色体素小汽车）。
   - **农业建筑（`agriculture/*`）**：`watermill`（临内置水渠侧面带大木水轮的水车磨坊）、`granary`（传统圆筒锥顶防潮粮仓群）、`mill`（石砌乡村磨坊）。
   - **住宅建筑（`residential/*`）**：`villa`（现代错层露台花园别墅 / 欧式斜顶带车库别墅）、`apartment`（三至四层单元式公寓楼）、`townhouse`（双联/三联错色山墙联排住宅，`XZ <= 22`）、`high_rise`（紧凑 7～8 层现代高层住宅塔楼，`XZ 13×13..16×16, Y <= 36`）、`courtyard_house`（中式传统四合院：倒座大门影壁 + 内院十字甬道海棠树 + 正房东西厢房，`XZ 21×23..26×26`，注意**不打 `"house"` 标签**而使用 `"courtyard_house"`, `"siheyuan"`, `"residential"`）。
   - **工业建筑（`industrial/*`）**：`warehouse`（弧顶/双坡大跨度货运仓库 + 装卸平台）、`power_plant`（双曲线收分小型冷却塔 + 变压器开关站）、`mine_site`（木钢矿井提升井架 + 矿石堆与铁轨矿车）、`chimney`（独立砖石/红白航标工业高烟囱地标）。
   - **体育建筑（`sports/*`）**：`gymnasium`（大跨度折板/拱形屋顶综合体育馆）、`soccer_field`（绿羊毛白线迷你五人制围网足球场 + 双球门，`XZ <= 22×30`）、`swimming_pool`（露天蓝白瓷砖泳池 + 出发跳台 + 遮阳躺椅，`placement_ground_y = 2` 嵌水）、`sports_field`（迷你跑道与主席台看台）。
   - **娱乐建筑（`entertainment/*`）**：`cinema`（复古霓虹灯箱海报墙电影院）、`theater`（古典拱窗高舞台塔大剧院）、`amusement_park`（精致旋转木马彩篷游乐亭）、`zoo`（带自然假山围栏与观赏廊的动物园展馆）、`hotel`（弧形落客雨棚多星级酒店主楼）。
   - **文化建筑（`cultural/*`）**：`museum`（古希腊柱廊宽台阶博物馆）、`art_gallery`（现代白色悬挑几何体块艺术馆）、`memorial_hall`（庄重对称石砌纪念馆）、`exhibition_hall`（玻璃钢构折线顶展览馆）。
   - **中式建筑（`chinese/*`）**：`pagoda`（三层四角唐风塔 / 五层八角密檐飞檐古塔，`Y <= 38`）、`palace`（汉白玉石英须弥座台基 + 红墙黄瓦重檐歇山顶宫殿大殿）、`classical_garden`（粉墙黛瓦月洞门 + 假山曲桥荷池江南微缩园林，`XZ <= 26×26`）、`gate_tower`（转角重檐角楼/谯楼）。
   - **大型地标（`landmark/*`）**：`ferris_wheel`（双 A 字钢架支腿 + 彩色吊舱圆环摩天轮，`XZ <= 15×25, Y <= 34`）。

2. **第三部分：小型环境物体（`prop/*`，将候选库 `prop` 从 14 个扩充至 60+ 个）**：
   - **道路设施（`prop/road_facility`）**：`traffic_light`（L 型悬臂红黄绿三色旗帜/混凝土交通灯）、`street_sign`（十字指路木牌柱）、`direction_board`（绿底白字感龙门指示牌）、`road_barrier`（红白相间施工路障护栏）、`guardrail`（铸铁/石柱街边护栏段）。
   - **公共设施（`prop/public_facility`）**：`park_bench`（带靠背扶手双人长椅 + 旁侧路灯）、`trash_bins`（红蓝绿分类垃圾桶亭）、`mailbox`（经典立式邮筒）、`phone_booth`（英伦红色玻璃电话亭）、`bulletin_board`（带坡顶社区宣传公告栏）。
   - **商业设施（`prop/commercial_facility`）**：`vending_machine`（内嵌海晶灯发光自动售货机双联组）、`newsstand`（绿顶街角报刊亭）、`sun_umbrella`（红白十字遮阳伞配圆桌椅）、`fruit_stand`（斜顶木架彩色蔬果摊）。
   - **交通工具（`prop/vehicle`，静态高辨识度体素载具）**：`car`（紧凑轿车多色变体）、`bus`（单层/双层城市公交车，`4×5×11`）、`truck`（白色厢式卡车/红色货车）、`bicycle_rack`（公共自行车停放棚架）、`train_car`（短编组展览火车头/车厢）。
   - **景观设施（`prop/landscape_facility`）**：`flower_bed_extra`（高低花圃变体）、`fountain`（双层石雕喷泉变体，`ground_y = 1`）、`gazebo`（西式白柱穹顶小凉亭）、`mini_sculpture`（街头小雕塑）。
   - **娱乐设施（`prop/play_facility`）**：`swing_set`（A 字木架铁链双座秋千）、`slide`（儿童攀爬梯彩色滑梯）、`seesaw`（双色平衡跷跷板）、`basketball_hoop`（独立街头篮球架）。
   - **基础设施（`prop/infrastructure`）**：`utility_pole`（带横担绝缘子电线杆）、`power_tower`（格构式小型输电铁塔）、`telecom_tower`（红白相间通信基站塔）、`solar_panel`（日光传感器/深蓝玻璃倾斜光伏板阵）。

---

### 5.3 第三批（Phase 3 道路交通结构双模式 + 超平坦口袋自然环境）

> [!WARNING]
> **与主项目 `walkable_map` v1 / `layout.py` 的物理耦合说明**：
> 当前主项目 `layout.py` 将所有 `worldgen_templates.json` 候选放置在**主干道两侧的独立地块**（严禁建筑 `footprint_xz` 与道路段重叠），且 `walkable_map` v1 仅扫描固定高度 `feet_y = surface_y + 1` 的平地通行性。
> 因此，第二部分（道路与交通结构）与第四部分（自然环境）必须采用 **“路侧自包含可投放态 + 路网内嵌预留态”双模式设计**，绝不能把纯路面斑马线孤零零投放到路边草坪上！

1. **模式 A：自包含路侧/广场地标与平地可穿行结构（直接进入 `worldgen_templates.json`）**：
   - **桥梁系列（`road_structure/arch_bridge`, `stone_bridge`, `wooden_bridge`）**：
     - 模板内部自带一段横向清澈河渠（`placement_ground_y = 2`，`y = 0` 河床、`y = 1` 静态水面与河岸护坡、`y = 2` 为平地层），桥梁跨越模板内部河渠！
     - 其中 `stone_bridge` / `wooden_bridge` 提供至少 1 个**平桥面变体**（桥面支撑块位于 `y = 1`，桥面通行净空位于 `y = 2..3` 即世界 `feet_y`，使现有 `walkable_map` v1 无需爬坡也能将整座桥面识别为 `1` 可通行！），同时提供带石阶拱度的 `arch_bridge` 变体服务视觉地标与后续 3D 导航升级。
   - **长廊（`road_structure/covered_corridor`）**：中式雕花游廊 / 西式石柱拱廊（地面位于 `y = 0` `SUPPORT_BLOCKS`，`y = 1..3` 纵向全通透，主入口接支路，内部在 `walkable_map` v1 完全可走）。
   - **过街天桥展位 / 铁路道口 / 临水码头（`pedestrian_overpass`, `railway_crossing`, `riverbank_dock`）**：
     - `railway_crossing`：自带一段枕木铁轨、红白起落杆、道口警报灯与扳道房；
     - `riverbank_dock`：自带一侧静水河湾、木栈桥码头、系缆桩与停泊小木船（`placement_ground_y = 2`）；
     - `pedestrian_overpass`：两侧标准阶梯引桥 + 上层跨空走廊（桥下保持 ≥ 4 格高平地净空）。
   - **第四部分：口袋自然环境模板（`nature/*`，均按独立景观公园地块进入 `worldgen_templates.json`，尺寸 `11×11` ～ `24×24`）**：
     - `pond`（荷花池塘与垂柳曲岸，`ground_y = 2`）、`waterfall_rockery`（假山叠水微型瀑布溪流池，水体严格内收于池内不外溢）、`knoll`（层次草坡小山丘与观景台）、`boulder_cluster`（苔石安山岩巨石阵）、`mini_forest`（橡木/白桦混交林间小径）、`bamboo_grove`（1.16.5 原生翠竹林石板幽径）、`orchard`（整齐果树行与采摘木筐果园）、`pocket_park`（草坪花海长椅口袋公园）、`beach_oasis`（微缩沙滩浅水棕榈风岛屿景观）。
  - **模式 B：纯路网内嵌组件（`road_structure/inline_*`，源文件保留在 `assets/custom_structures/` 或可选收录于 `templates.json`，不混入随机路侧地块 `worldgen_templates.json`）**：
    - 包含：`inline_crosswalk`（黑白混凝土标准斑马线）、`inline_roundabout`（带中心花坛岛的十字环岛）、`inline_tunnel`（封闭拱顶穿行隧道段）、`inline_underpass`（下穿地道段，标注需 `surface_y >= 10`）、`inline_interchange`（双层正交跨线立交段）、`inline_steps_ramp`（标准高差台阶与半砖缓坡段）。
    - 这些模板两端均标准配置南北/东西对称 `minecraft:jigsaw` 道路接口；待主项目后续升级路网内嵌拼接与多层 `walkable_map` 时可直接启用，不会污染当前超平坦街区的路侧建筑抽样。

---

## 六、`MC_Template` 仓库内代码改造规范（精简原版碎片 + 扩展自定义库）

所有工程修改严格限制在 `MC_Template` 仓库内：

```text
assets/
  minecraft.jar                      # [已有] 1.16.5 原版 JAR（.gitignore 忽略，供 build 与 BuilderMCP 使用）
  custom_structures/                 # [新增，纳入 Git] data/mcvln/structures/<category>/<subcategory>/<style>_<slug>.nbt
tools/
  structure_forge/                   # [新增] 参数化建筑生成器与 BuilderMCP 导出规范化工具
    __init__.py
    primitives.py                    # 1.16.5 地基、墙体、多式屋顶(坡顶/歇山飞檐/折线/锯齿/穹顶)、门窗、楼梯生成器
    normalize_nbt.py                 # 显式室内空气填充、Jigsaw 锚点校验/注入、剥离 BuilderMCP 标签、mtime=0 GZip 写出
    catalog.py                       # 模板元数据目录（尺寸、分类、形态变体参数、英文指称 building_ref/name_en）
    build_all.py                     # 一键批量生成/刷新 assets/custom_structures/ 下全部自定义 .nbt
src/
  config.py                          # [微调] 新增 DEFAULT_CUSTOM_STRUCTURES = PROJECT_ROOT / "assets" / "custom_structures"
  classifier.py                      # [扩展] 新增 is_retained_vanilla(record) 精简规则（仅保留 184 条原版完整结构）；新增 namespace=="mcvln" 确定性分类、关键词与英文指称派生
  exporter.py                        # [扩展] build(..., custom_dir=None, prune_vanilla=False) 支持按精简规则剔除 682 个原版碎片并清理空目录；新增 inject_custom_library 增量发布
  worldgen/
    sampler.py                       # [微调] frontier_abandoned 在无废弃模板池时安全回退至 core
    layout.py                        # [微调] 若模板记录含 name_en / building_ref，透传写入 manifest.json 的建筑实例字典
main.py                              # [扩展] build 默认启用原版精简（可传 --all-vanilla 关闭）与 --custom-dir；新增 inject-custom 子命令
tests/
  test_exporter.py                   # [不修改] 确保原有合成 JAR 导出/回滚/校验单测 100% 原样通过
  test_structures.py                 # [微调] 保留 JAR 级解析断言，并增加原版精简后精确等于 184 条候选（167 core + 14 prop + 3 landmark）的断言
  test_worldgen_rotator.py           # [微调] 断言保留的原版候选为 184 条，并对全部 184 + N 条候选跑满 4 旋转角检验
  test_worldgen_layout.py            # [微调] 将原测试中已剔除的 portal 配额替换为保留或新增关键词（保留 house/library/smith/watchtower/igloo 测试）
  test_worldgen_pipeline.py          # [微调] 将原测试中已剔除的 shipwreck 配额替换为保留或新增关键词（如 watchtower / windmill）
  test_custom_structures.py          # [新增] 专项校验全部 mcvln:* 模板：1.16.5 方块注册表合法性、尺寸档位、0<=ground_y<=3、多格配对、60 栋 plaza_grid 布局压力测试与门外 approach 通行性测试
```

### 关键实现契约细则

1. **原版 184 条保留白名单精确定义（`is_retained_vanilla(record)`）**：
   对 `namespace == "minecraft"` 的记录，当且仅当满足以下任一条件时保留导出到 `output/`（其余 682 条林地府邸/堡垒/末地城/僵尸村/沉船/残破传送门/道路碎片一律不写入 `output/structures/minecraft/`）：
   - **167 条正常村庄核心建筑**：`category == "village" and not abandoned and standalone_candidate and ground_level_y is not None`；
   - **14 条正常村庄街景装饰**：`category == "village" and not abandoned and placeable and subcategory == "decoration"`；
   - **3 条原版完整独立特殊建筑**：`template_id in {"minecraft:pillager_outpost/watchtower", "minecraft:pillager_outpost/watchtower_overgrown", "minecraft:igloo/top"}`。
   - **空目录清理**：`exporter._publish` 在 `unlink()` 删除旧版遗留的 682 个过期 `.nbt` 后，自底向上清理 `output/structures/minecraft/` 下已变空的子目录（如 `woodland_mansion/`、`bastion/`、`end_city/`、`ruined_portal/`、`shipwreck/` 等），使仓库目录彻底清爽。
2. **`src/exporter.py` 向后兼容契约**：
   - Python 函数底层签名 `build(jar_path: Path, directory: Path, *, custom_dir: Path | None = None, prune_vanilla: bool = False) -> dict` 默认保持 `custom_dir=None, prune_vanilla=False`，保证 `tests/test_exporter.py` 中所有合成 `example:*` JAR 单测无需任何修改 100% 通过！
   - `main.py` 的 `build` CLI 默认开启 `prune_vanilla=True`（提供 `--all-vanilla` 可选开关）并自动加载 `DEFAULT_CUSTOM_STRUCTURES`（提供 `--no-custom` 可选开关），一步产出 **`184 原版 + N 自定义`** 的精简纯净模板库。
   - 新增 `python main.py inject-custom --output output --custom-dir assets/custom_structures`：直接基于已有 `output/` 中的 184 条原版记录与 `jar_sha256`，增量合入/刷新 `mcvln:*` 结构并执行完整 `_verify` + 原子 `_publish`，单次迭代耗时 `< 1s`。
3. **`src/classifier.py` 的 `mcvln:` 命名空间契约**：
   - 当 `namespace == "mcvln"` 时：路径严格为 `<category>/<subcategory>/<style>_<slug>`（其中 `<style>` 取 `plains | desert | savanna | snowy | taiga`；对于纯内嵌道路预留组件 `<category> == "road_structure"` 且 `<subcategory>.startswith("inline_")`，`standalone_candidate = False`，`_worldgen_class` 返回 `None`）。
   - `_worldgen_class` 对非内嵌的 `mcvln:` 模板：
     - `category == "prop"`（或显式划归街景候车亭/小雕塑的目录）返回 `("prop", "prop")`；
     - `category == "landmark"` 或 `subcategory in {"archway", "city_gate", "pagoda", ...}` 返回 `("special_landmark", "complete_building")`（无室内实心纪念碑取 `"standalone_landmark"`）；
     - 其余常规建筑与口袋公园返回 `("core_building", "complete_building")`。
   - `_keywords` 自动收录 `[tier, kind, category, subcategory, style, "custom", "mcvln", "normal"]` 及 `<slug>` 中的受控语义词根（严格排除非 `house` 子类的 `"house"` 与 `"igloo"`）。

---

## 七、向主项目 `MC-VLN` 提交 PR 的交付清单

当在 `MC_Template` 完成构建与全部测试后，向主项目 `MC-VLN` 发起 PR 时同步以下产物：

1. **核心模板库输出产物（镜像替换 `library/`，同步删除主项目中 682 个冗余原版碎片 `.nbt`）**：
   - 将 `mcvln/mcvln/world_generation/mc_template/library/structures/` 整体替换为 `MC_Template/output/structures/`（仅含精简后的 184 个 `minecraft/*` 完整结构 + 新增的 `mcvln/*` 结构）；
   - `MC_Template/output/templates.json` $\rightarrow$ `mcvln/mcvln/world_generation/mc_template/library/templates.json`
   - `MC_Template/output/worldgen_templates.json` $\rightarrow$ `mcvln/mcvln/world_generation/mc_template/library/worldgen_templates.json`
   - `MC_Template/output/metadata.json` $\rightarrow$ `mcvln/mcvln/world_generation/mc_template/library/metadata.json`
2. **主项目校验与指令指称最小同步点（确保主项目全套 `unittest` 绿灯且英文指令直呼新建筑名）**：
   - 同步 `classifier.py`（原版 184 条筛选与 `mcvln:` 分支）及 `sampler.py`（`abandoned` 非空回退保护 1 行）至 `mcvln/mcvln/world_generation/`；
   - 更新主项目 `generation/tests/` 中对旧版 `296` 数量及已剔除 `shipwreck`/`portal` 配额词的 3 处单测断言；
   - （推荐）同步 `layout.py` 中 `name_en` / `building_ref` 的透传（2 行代码），主项目 `mcvln/instruction` 无需改代码即可自动生成 *"Turn left at the intersection by the windmill"*、*"Stop outside the entrance to the hospital"* 等精确英文导航指令！

---

## 八、验收标准（Definition of Done）

GPT Astra 交付每一批次模板时，必须在本仓库依次跑通以下 6 项硬性验收：

1. **方块与属性 100% 1.16.5 合规**：所有新增 `.nbt` 的调色板方块与拼图 `final_state` 100% 通过 `src/worldgen/block_registry.py`（`blocks_1_16_5.json`）校验，零模组方块、零 1.17+ 方块。
2. **多模态视觉渲染质检通过**：在挂载了 `assets/minecraft.jar` 的 `BuilderMCP` 中抽检各子类变体的 `isometric` / `front` 四向正交截图，无紫黑缺失贴图、无反向悬空阶梯、同子类变体几何形态差异鲜明、正门入口敞亮可辨。
3. **离线模板库构建与独立校验通过**：
   ```powershell
   conda run -n mc-template --no-capture-output python main.py build --jar assets/minecraft.jar --output output
   conda run -n mc-template --no-capture-output python main.py verify --output output
   conda run -n mc-template --no-capture-output python main.py filter --output output
   ```
4. **全量四向旋转与多格完整性测试通过**：所有 `184 + N` 个候选模板 × 4 个旋转角（`0°, 90°, 180°, 270°`）全部通过门上下半格、床头床尾、双格植物、零违禁块残留测试，且 `output/structures/minecraft/` 下精确只剩 184 个 `.nbt` 文件（无未索引碎片或空目录）。
5. **高密度地图生成与磁盘区块一致性通过**：包括主项目同款 60 栋建筑高密度压力测试与配额抽样测试，且 `verify-map` 逐体素核对 `.mca` 与 `voxels.npz` 100% 一致：
   ```powershell
   conda run -n mc-template --no-capture-output python main.py generate --output-dir output/maps/test_expansion --seed 42 --building-count 60 --quota "{\"windmill\":2,\"hospital\":1,\"school\":1,\"fire_station\":1,\"supermarket\":1,\"gas_station\":1,\"pavilion\":2,\"clock_tower\":1}" --overwrite --json-stdout
   conda run -n mc-template --no-capture-output python main.py verify-map --map-dir output/maps/test_expansion --json-stdout
   ```
6. **门外接入点（`approach_world_pos`）物理可通行验证通过**：在生成的测试地图上，校验每栋新增建筑的 `approach_world_pos` 脚下（`surface_y`）为道路方块、脚部（`feet_y`）与头部（`feet_y + 1`）均为空气，且面向建筑正门方向视觉与通行无阻挡。

---

## 九、附：可直接复制发给 GPT Astra 的执行 Prompt

````markdown
请你阅读项目根目录下的 `STRUCTURE_EXPANSION_PLAN.md`、`WORLDGEN_DIVERSITY_PLAN.md` 和 `WORLDGEN_EXECUTION_PLAN.md`，严格按照 `STRUCTURE_EXPANSION_PLAN.md` 的技术契约在 `MC_Template` 仓库内执行建筑与场景结构 NBT 扩展任务（所有工作只在 `MC_Template` 内完成，不修改主项目目录）。

你可以自由结合本仓库 Python 3.10 环境（`conda run -n mc-template`）的参数化建模脚本（建议组织在 `tools/structure_forge/`）以及本机 `BuilderMCP` 服务（`http://127.0.0.1:38741/mcp`，请先导入本仓库 `assets/minecraft.jar` 作为 1.16.5 资源包并锁定 `"minecraft_version": "1.16.5"`，通过 `set_camera` + `capture_screenshot` 对建筑做多视角视觉自检与精修）。

请严格遵守以下红线：
1. **原版精简**：将 `output/` 中的原版 `minecraft:*` 结构从 866 条精简为 **184 条干净完整的结构**（167 条正常村庄核心建筑 + 14 条正常村庄路灯花坛装饰 + 3 条完整瞭望塔/地表雪屋），彻底移除其余 682 个林地府邸/堡垒/末地城碎片、僵尸破损重复村屋、陆地搁浅沉船及裸露岩浆传送门的 `.nbt` 文件与空目录；保持 `tests/test_exporter.py` 合成 JAR 单测 100% 零回归通过，并在 `sampler.py` 中对已清空的 `abandoned` 池做好安全回退；
2. 所有新增结构统一放在 `assets/custom_structures/data/mcvln/structures/<category>/<subcategory>/<style>_<slug>.nbt`，发布至 `output/`，严格锁定 Minecraft 1.16.5（`DataVersion = 2586`），全部方块状态与 `jigsaw.final_state` 必须通过 `src/worldgen/block_registry.py` (`blocks_1_16_5.json`) 校验；
3. 严守分级尺寸预算（单轴硬上限 `<= 48`；`prop` 3~9 格，常规主体建筑 9~20 格，大型场馆/高塔地标水平 `<= 28~32` 格、高度 `<= 40` 格）与 `0 <= placement_ground_y <= 3`；
4. 所有经 BuilderMCP 或脚本产出的 `.nbt` 必须经过 `normalize_nbt.py` 规范化：室内、门洞与地下挖空层填充显式 `minecraft:air`，外围露天边角保留隐式留空，正确配置原生 `minecraft:building_entrance` / `minecraft:bottom` 拼图锚点，剥离 `BuilderMCP` 私有根标签并使用 `gzip.compress(..., mtime=0)`；
5. 每个分类的多个变体（`v1/v2/v3`，其中 `v1` 必含 `plains` 风格）必须在平面轮廓、屋顶形制与立面标志物上具备真实的几何形态差异，严禁同模换色！

执行顺序：
- 第一步：完成第六节规定的 `MC_Template` 基础设施扩展（`src/classifier.py`、`src/exporter.py`、`main.py`、`tools/structure_forge/` 及 `tests/test_custom_structures.py`）；
- 第二步：优先高质量交付第五节 **Phase 1（第一批高优 20 类核心模板 × 3 形态变体 = 60 个 NBT：01 风车 → 20 工厂）**，用 BuilderMCP 截图自检建筑外观与入口；
- 第三步：在此基础上继续推进 **Phase 2（其余 12 大类建筑 + 7 大类街景 `prop` 扩充）** 与 **Phase 3（双模式道路交通结构 + 超平坦口袋自然环境模板）**；
- 第四步：运行 `python -m unittest discover -s tests -v`、`python main.py build`、`python main.py verify` 以及 60 栋建筑地图 `generate` + `verify-map` 端到端验收，确认 `output/` 可直接用于向主项目 `MC-VLN` 提交 PR。
````
