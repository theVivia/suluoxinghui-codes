# 物品与方块 ID 表 · E0~E2（v1.9 大纲）

> 依据：`docs/annihilation-progression.md` 的 E0、E1、E2 三节。
> **只列 E0~E2 能接触到的内容**；后续时代的金属、合金、管道一律不列入。
> 状态：**已注册** = 代码里已有；**待新增** = 只在大纲里。
> 命名规则：全小写 + 下划线；方块与其 BlockItem 同 id；Java 常量 = id 全大写。
>
> **合金待定**：E2 的雷纹合金已并入通用材料表（锭/块/粒/粉/板/齿轮/线圈），配方与用途待定；
> 旧合金（铝铜/镍铬/钨钢/基础/高级）已在大纲取消，本表不列入。

---

## 通用材料

### 金属锭（8）

| 中文 | id | Java 常量 | 状态 |
| --- | --- | --- | --- |
| 铜锭 | `copper_ingot` | `COPPER_INGOT` | 已注册 |
| 锡锭 | `tin_ingot` | `TIN_INGOT` | 已注册 |
| 银锭 | `silver_ingot` | `SILVER_INGOT` | 已注册 |
| 铝锭 | `aluminium_ingot` | `ALUMINIUM_INGOT` | 已注册 |
| 铅锭 | `lead_ingot` | `LEAD_INGOT` | 已注册 |
| 锂锭 | `lithium_ingot` | `LITHIUM_INGOT` | 已注册 |
| 钢锭 | `steel_ingot` | `STEEL_INGOT` | 已注册 |
| 雷纹合金锭 | `thundervein_alloy_ingot` | `THUNDERVEIN_ALLOY_INGOT` | 待新增 |

### 金属块（8）

| 中文 | id | Java 常量 | 状态 |
| --- | --- | --- | --- |
| 铜块 | `copper_block` | `COPPER_BLOCK` | 已注册 |
| 锡块 | `tin_block` | `TIN_BLOCK` | 已注册 |
| 银块 | `silver_block` | `SILVER_BLOCK` | 已注册 |
| 铝块 | `aluminium_block` | `ALUMINIUM_BLOCK` | 已注册 |
| 铅块 | `lead_block` | `LEAD_BLOCK` | 已注册 |
| 锂块 | `lithium_block` | `LITHIUM_BLOCK` | 已注册 |
| 钢块 | `steel_block` | `STEEL_BLOCK` | 已注册 |
| 雷纹合金块 | `thundervein_alloy_block` | `THUNDERVEIN_ALLOY_BLOCK` | 待新增 |

### 金属粒（8）

| 中文 | id | Java 常量 | 状态 |
| --- | --- | --- | --- |
| 铜粒 | `copper_nugget` | `COPPER_NUGGET` | 已注册 |
| 锡粒 | `tin_nugget` | `TIN_NUGGET` | 已注册 |
| 银粒 | `silver_nugget` | `SILVER_NUGGET` | 已注册 |
| 铝粒 | `aluminium_nugget` | `ALUMINIUM_NUGGET` | 已注册 |
| 铅粒 | `lead_nugget` | `LEAD_NUGGET` | 已注册 |
| 锂粒 | `lithium_nugget` | `LITHIUM_NUGGET` | 已注册 |
| 钢粒 | `steel_nugget` | `STEEL_NUGGET` | 已注册 |
| 雷纹合金粒 | `thundervein_alloy_nugget` | `THUNDERVEIN_ALLOY_NUGGET` | 待新增 |

### 矿粉（10）

| 中文 | id | Java 常量 | 状态 |
| --- | --- | --- | --- |
| 铜粉 | `copper_dust` | `COPPER_DUST` | 已注册 |
| 铁粉 | `iron_dust` | `IRON_DUST` | 已注册 |
| 金粉 | `gold_dust` | `GOLD_DUST` | 已注册 |
| 锡粉 | `tin_dust` | `TIN_DUST` | 已注册 |
| 银粉 | `silver_dust` | `SILVER_DUST` | 已注册 |
| 铝粉 | `aluminium_dust` | `ALUMINIUM_DUST` | 已注册 |
| 铅粉 | `lead_dust` | `LEAD_DUST` | 已注册 |
| 锂粉 | `lithium_dust` | `LITHIUM_DUST` | 已注册 |
| 钢粉 | `steel_dust` | `STEEL_DUST` | 已注册 |
| 雷纹合金粉 | `thundervein_alloy_dust` | `THUNDERVEIN_ALLOY_DUST` | 待新增 |

### 板材（10）

| 中文 | id | Java 常量 | 状态 |
| --- | --- | --- | --- |
| 铜板 | `copper_plate` | `COPPER_PLATE` | 已注册 |
| 铁板 | `iron_plate` | `IRON_PLATE` | 已注册 |
| 金板 | `gold_plate` | `GOLD_PLATE` | 已注册 |
| 锡板 | `tin_plate` | `TIN_PLATE` | 已注册 |
| 银板 | `silver_plate` | `SILVER_PLATE` | 已注册 |
| 铝板 | `aluminium_plate` | `ALUMINIUM_PLATE` | 已注册 |
| 铅板 | `lead_plate` | `LEAD_PLATE` | 已注册 |
| 锂板 | `lithium_plate` | `LITHIUM_PLATE` | 已注册 |
| 钢板 | `steel_plate` | `STEEL_PLATE` | 已注册 |
| 雷纹合金板 | `thundervein_alloy_plate` | `THUNDERVEIN_ALLOY_PLATE` | 待新增 |

> 镍/铬/钨板属于 E3 及以后，不列入；旧合金板已废弃。

### 齿轮（10）

| 中文 | id | Java 常量 | 状态 |
| --- | --- | --- | --- |
| 铜齿轮 | `copper_gear` | `COPPER_GEAR` | 已注册 |
| 铁齿轮 | `iron_gear` | `IRON_GEAR` | 待新增 |
| 锡齿轮 | `tin_gear` | `TIN_GEAR` | 已注册 |
| 银齿轮 | `silver_gear` | `SILVER_GEAR` | 已注册 |
| 铝齿轮 | `aluminium_gear` | `ALUMINIUM_GEAR` | 已注册 |
| 铅齿轮 | `lead_gear` | `LEAD_GEAR` | 已注册 |
| 锂齿轮 | `lithium_gear` | `LITHIUM_GEAR` | 已注册 |
| 金齿轮 | `gold_gear` | `GOLD_GEAR` | 已注册 |
| 钢齿轮 | `steel_gear` | `STEEL_GEAR` | 已注册 |
| 雷纹合金齿轮 | `thundervein_alloy_gear` | `THUNDERVEIN_ALLOY_GEAR` | 待新增 |

> 镍/铬/钨齿轮属于 E3 及以后，不列入。

### 线圈（10）

| 中文 | id | Java 常量 | 状态 |
| --- | --- | --- | --- |
| 铜线圈 | `copper_coil` | `COPPER_COIL` | 已注册 |
| 锡线圈 | `tin_coil` | `TIN_COIL` | 已注册 |
| 银线圈 | `silver_coil` | `SILVER_COIL` | 已注册 |
| 铝线圈 | `aluminium_coil` | `ALUMINIUM_COIL` | 已注册 |
| 铅线圈 | `lead_coil` | `LEAD_COIL` | 已注册 |
| 锂线圈 | `lithium_coil` | `LITHIUM_COIL` | 已注册 |
| 铁线圈 | `iron_coil` | `IRON_COIL` | 已注册 |
| 金线圈 | `gold_coil` | `GOLD_COIL` | 已注册 |
| 钢线圈 | `steel_coil` | `STEEL_COIL` | 已注册 |
| 雷纹合金线圈 | `thundervein_alloy_coil` | `THUNDERVEIN_ALLOY_COIL` | 待新增 |

> 镍/铬/钨线圈属于 E3 及以后，不列入。

### 管道（4）

| 中文 | id | Java 常量 | 状态 |
| --- | --- | --- | --- |
| 物品管道 | `item_pipe` | `ITEM_PIPE` | 待新增 |
| 流体管道 | `fluid_pipe` | `FLUID_PIPE` | 待新增 |
| 气体管道 | `gas_pipe` | `GAS_PIPE` | 待新增 |
| 电力管道 | `energy_pipe` | `ENERGY_PIPE` | 待新增 |

> 只有基础管道属于 E0~E2；Mk.II~IV 是后续时代升级，不列入。

---

## E0 · 手工锻造

**定位**：工作台 + 熔炉 + 四件手工工具，没有机器。

| 中文 | id | Java 常量 | 类型 | 状态 |
| --- | --- | --- | --- | --- |
| 锻造锤 | `forging_hammer` | `FORGING_HAMMER` | 工具 | 已注册 |
| 铁钳 | `pliers` | `PLIERS` | 工具 | 已注册 |
| 锉刀 | `file` | `FILE` | 工具 | 已注册 |

---

## E1 · 蒸汽：第一台机器

**定位**：四台 Mk.I 机器，把手工活变成机器加工。

| 中文 | id | Java 常量 | 类型 | 状态 |
| --- | --- | --- | --- | --- |
| 粉碎机 Mk.I | `crusher_mk1` | `CRUSHER_MK1` | 方块 | 已注册 |
| 板材压制机 Mk.I | `plate_press_mk1` | `PLATE_PRESS_MK1` | 方块 | 待新增 |
| 齿轮加工机 Mk.I | `gear_cutter_mk1` | `GEAR_CUTTER_MK1` | 方块 | 待新增 |
| 线圈成型器 Mk.I | `coil_former_mk1` | `COIL_FORMER_MK1` | 方块 | 待新增 |

---

## E2 · 电气化

**定位**：雷纹合金 + Mk.II 机器 + 三种发电机。

### 机器（7）

| 中文 | id | Java 常量 | 类型 | 状态 |
| --- | --- | --- | --- | --- |
| 粉碎机 Mk.II | `crusher_mk2` | `CRUSHER_MK2` | 方块 | 待新增 |
| 电炉 Mk.I | `electric_furnace_mk1` | `ELECTRIC_FURNACE_MK1` | 方块 | 待新增 |
| 合金冶炼炉 Mk.I | `alloy_smelter_mk1` | `ALLOY_SMELTER_MK1` | 方块 | 待新增 |
| 蒸汽发电机 | `steam_generator` | `STEAM_GENERATOR` | 方块 | 待新增 |
| 火力发电机 | `thermal_generator` | `THERMAL_GENERATOR` | 方块 | 已注册 |
| 风力发电机 | `wind_generator` | `WIND_GENERATOR` | 方块 | 待新增 |
| 板材压制机 Mk.II | `plate_press_mk2` | `PLATE_PRESS_MK2` | 方块 | 待新增 |

### 流体（1）

| 中文 | id | Java 常量 | 类型 | 状态 |
| --- | --- | --- | --- | --- |
| 蒸汽 | `steam` | `STEAM` | 流体 | 待新增 |

---

## 汇总

| 部分 | 条目 | 已注册 | 待新增 | 原版 |
| --- | --- | --- | --- | --- |
| 通用（锭/块/粒/粉/板/齿轮/线圈/管道） | 68 | 56 | 12 | 0 |
| E0 工具 | 3 | 3 | 0 | 0 |
| E1 机器 | 4 | 1 | 3 | 0 |
| E2 机器 | 7 | 1 | 6 | 0 |
| E2 流体 | 1 | 0 | 1 | 0 |
| **合计** | **83** | **61** | **22** | **0** |
