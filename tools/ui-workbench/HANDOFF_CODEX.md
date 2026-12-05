# Codex 工程交付说明 · UEG /《流浪地球》风格 UI 系统与工作台

> **交付对象**：Codex（后续主要负责 Minecraft 1.21.1 Fabric 模组机器逻辑、ScreenHandler、服务端同步与接入开发）
> **交付范围**：`tools/ui-workbench/` 完整可视化 UI 制作工作台 + Python 程序化像素素材引擎 + UEG-ML 动效语言规范 + MC 1.21.1 Java 运行时代码生成器 + **E1~E5 全量 33 台机器蓝图与成品产出（6 大机械族 Mk.1~Mk.5 共 30 台 + 3 台发电机）**
> **当前仓库状态**：已将修复版 UEG 运行时与全量 33 台机器资产同步接入 `src/main/`（含 `SimpleMachineScreenHandler` 7 通道同步与精确槽位对齐、`AnnihilationClient` 30 台独立 Screen 绑定），并同步保留 `tools/ui-workbench/output/` 完整镜像。

---

## 1. 分工边界与保护红线（务必遵守）

本次交付由前端/视觉设计侧完成整套《流浪地球》/《流浪地球2》硬科幻 FUI 体系与工作台，后续由 Codex 主导模组功能与 Java 端接入。请遵循以下边界：

1. **不要重写或简化前端工作台视觉风格**：`tools/ui-workbench/web/`（`index.html`、`styles.css`、`motion_runtime.js`、`app.js`）以及 `generator/themes.py`、`generator/texture_gen.py` 已按《流浪地球》UEG / 550W 视觉规范完成像素级校准，除非明确需求，**不要随意改动色票、45° 切角、槽位样式、动效数学公式或工作台前端样式**。
2. **单一事实来源（Single Source of Truth）**：
   - 新增/修改任何机器 UI 布局或动效，**必须先修改 `tools/ui-workbench/blueprints/<machine_id>.json`**，然后运行 `python tools/ui-workbench/generator/build_all.py` 重新生成 PNG、运行时 JSON 与 Java 代码。
   - **禁止手改 `output/` 里的生成文件**（会被下次生成覆盖）；也**禁止手画零散灰底贴图**破坏全线风格统一。
3. **槽位坐标零错位铁律**：
   - 蓝图 JSON 中的 `slot.x / slot.y` 是 **18×18 槽位外框左上角**；
   - 生成器在 `<Machine>UiSpec.java` 中自动 `+1px` 导出为 `SLOT_*_X / SLOT_*_Y`、`PLAYER_INV_X / Y`、`PLAYER_HOTBAR_Y`（即 Minecraft 16×16 物品图标的精确坐标准点）；
   - 编写 `*ScreenHandler.java` 时，**直接引用 `<Machine>UiSpec` 里的常量**，不要手写魔数坐标。

---

## 2. 项目 UI 设计标准（UEG Design System v1.0）

### 2.1 画布尺寸规范
- **默认扩展终端尺寸**：`210 × 184` px（落在 Minecraft 标准 `256 × 256` GUI 贴图左上区域内）：
  - 顶栏工程铭牌：`y = 3..20`（左侧斜切时代徽章 + 工程代号 + 右中序列化编号 + 右上状态心跳灯）
  - 核心工艺监控区：`x = 12..198, y = 25..91`
  - 物流隔离带：`x = 12..198, y = 93..102`（`LOGISTICS BAY // 36-SLOT` + 双侧警示斜纹）
  - 玩家背包区：外框起始 `(24, 104)`，MC `Slot` 坐标起始 `PLAYER_INV_X = 25, PLAYER_INV_Y = 105, PLAYER_HOTBAR_Y = 163`（左右 24px 对称侧轨带刻度尺）
- **原版紧凑规格（可选）**：`176 × 166` px（工作台顶部下拉框一键切换，MC `Slot` 坐标对齐原版 `(8, 84)` / `hotbar = 142`）。

### 2.2 时代色票体系（`generator/themes.py` → `UegTheme.java`）
| 主题 ID | 适用时代 / 等级 | 主强调色 | 视觉定位 |
| --- | --- | --- | --- |
| `e1_industrial` | E1 / **Mk.I**（6 台） | `#FF7A1A` 工业琥珀橙 | 2044 重工业试车台 / 行星发动机控制台 |
| `e2_electric` | E2 / **Mk.II**（6 台 + 发电机） | `#29D3FF` UEG 冰蓝青 | 550A / 550W 数字化电力终端 |
| `e3_nuclear` | E3 / **Mk.III**（6 台） | `#E5D429` 辐射警示黄 | 核电裂变 3 通道高能监控 |
| `e4_fusion` | E4 / **Mk.IV**（6 台） | `#66E0FF` 等离子青白 | 聚变磁约束 5 通道超导阵列 |
| `e6_annihilation` | E5 / **Mk.V**（6 台） | `#FF2E43` MOSS 湮灭红 | 终局 7 通道反物质/湮灭矩阵 |

### 2.3 UEG-ML 动效语言与渲染规范（`generator/motion_lang.py` ↔ `UegMotion.java` ↔ `motion_runtime.js`）
前端预览引擎与 MC 1.21.1 Java 运行时共享 **1:1 一致的数学公式**：
- **开机自检模式（`BootMode`）**：`SCAN_REVEAL`（全息扫描遮罩 + 亮光束自上而下展开）、`CENTER_EXPAND`（对称全息百叶展开）、`TELEMETRY_LOCK`（淡出暗幕 + 外扩四角准星收敛锁定）、`NONE`（无动画），默认 240~300ms + `ease_out_expo` + 角标锁定闪光。
  - **重要实现红线**：`UegMachineScreen` 严禁使用 `enableScissor` / `disableScissor`（防止跨帧 OpenGL Scissor 泄漏导致屏外黑屏，同时确保 `z = 320f` 的全息遮罩能同步覆盖 3D 槽位物品与数字）；统一按单帧时间戳 `frameNowMs` 计算，且仅首次打开触发开机动画（`bootedOnce`）。
- **遥测字体与悬停交互**：
  - `UegPrimitives.drawTelemetryText` 默认以 `0.75f` 紧凑缩放并在超宽时自动适配至 `0.5f`，避免游戏内文字压槽或溢出边框；
  - `UegMachineScreen.render` 自动在非开机期为 `focusedSlot` 绘制 `drawSlotBrackets`（`z = 300f`），并在悬停能量柱/蒸汽罐/进度器/状态灯时通过 `renderUegTooltips` 绘制 `drawUegTooltip` 流浪地球科技卡片（`z = 400f`）。
- **环境微动态**：低透明度水平扫描线限定在 `top + 22 .. top + height - 8` 与 `left + 6 .. left + width - 6` 内循环下移，不越过顶栏与 45° 切角。
- **差异化工艺进度器（8 种 `style`）**：
  - `chevron_arrow`（斜切 `>>>` 逐段扫光）
  - `crusher_jaws`（上下双齿高速啮合）
  - `press_piston`（上下液压板冲压合拢）
  - `gear_mesh`（双相位齿条推进）
  - `coil_wind`（线圈逐匝亮起）
  - `furnace_heat`（热能/电弧分级辐射柱）
  - `alloy_merge`（三~七路汇流光束脉冲）
  - `vertical_flow`（Mk.III/IV/V 3/5/7 通道垂直能量流脉冲，绑定 `lane_0`..`lane_6`）
- **状态指示灯（`MachineStatus`）**：`IDLE` / `ACTIVE` / `FULL` / `WARNING` / `ALERT`（其中 `ALERT` 采用 MOSS 双脉冲心跳曲线）。

---

## 3. 交付文件清点

```text
tools/ui-workbench/
├── README.md                           # 工作台使用说明
├── HANDOFF_CODEX.md                    # 本文档：Codex 工程交付说明与标准
├── start-workbench.bat                 # Windows 一键启动工作台（端口 8765）
├── server.py                           # 本地轻量 HTTP API 与静态服务（Python stdlib）
├── blueprints/                         # E1~E5 全量 33 台机器声明式蓝图 JSON（主编辑源）
│   ├── crusher_mk1..mk5.json           # 粉碎机 Mk.I~V（1/2/3/5/7 并行）
│   ├── plate_press_mk1..mk5.json       # 板材压制机 Mk.I~V（1/2/3/5/7 并行）
│   ├── gear_cutter_mk1..mk5.json       # 齿轮加工机 Mk.I~V（1/2/3/5/7 并行）
│   ├── coil_former_mk1..mk5.json       # 线圈成型器 Mk.I~V（1/2/3/5/7 并行）
│   ├── electric_furnace_mk1..mk5.json  # 电炉 Mk.I~V（1.5x ~ INSTANT）
│   ├── alloy_smelter_mk1..mk5.json     # 合金冶炼炉 Mk.I~V（3/4/5/6/7 原料汇流）
│   ├── thermal_generator.json          # 火力发电机 (兼容现有 furnace_generator)
│   ├── steam_generator.json            # 蒸汽发电机 (蒸汽流体柱 + 涡轮波形 + 能量柱)
│   └── wind_generator.json             # 风力发电机 (Y 轴高度遥测 + 气动波形 + 能量柱)
├── generator/
│   ├── themes.py                       # E1~E6 主题色票与几何规范
│   ├── motion_lang.py                  # UEG-ML 动效语言规范与 DSL 格式化
│   ├── presets.py                      # 33 台预设模板与 11 套新建原型工厂
│   ├── linter.py                       # 蓝图碰撞/槽位索引/越界体检器
│   ├── texture_gen.py                  # Pillow 像素级 256×256 底图 + 动态预览图 + 图集生成引擎
│   ├── java_codegen.py                 # MC 1.21.1 Fabric Java 运行时库与机器 Screen 生成器
│   └── build_all.py                    # 批量构建 CLI（生成全部素材、代码与 5 列总览图）
├── tests/test_workbench.py             # 单元测试与 HTTP API 端到端集成测试
├── web/                                # 可视化工作台前端（HTML/CSS/JS）
└── output/                             # 已生成的全套成品镜像（已同步接入 src/main/）
    ├── assets/annihilation/textures/gui/
    │   ├── ueg_atlas.png               # 公共组件精灵图集 (256×256)
    │   └── machines/*.png              # 33 台机器 256×256 MC 标准贴图
    ├── assets/annihilation/ui/*.json   # 33 份客户端运行时布局 JSON
    ├── motion-dsl/*.uegml              # 33 份可读动效语言声明
    ├── previews/                       # 33 张 3× 动态高清预览图 + 5 列 contact_sheet.png 总览图
    └── java/com/annihilation/client/ui/
        ├── UegTheme.java               # 通用色票 record
        ├── UegMotion.java              # UEG-ML 动效运行时
        ├── UegPrimitives.java          # DrawContext 像素绘制原语（含 vertical_flow / drawUegTooltip）
        ├── UegMachineScreen.java       # HandledScreen<T> 通用基类（含统一 TelemetrySource 7 通道接口）
        └── machines/                   # 33 组 <Machine>UiSpec.java + <Machine>UegScreen.java
```

---

## 4. Codex 后续开发接入指南（Minecraft 1.21.1 Fabric）

### 4.1 首次接入公共 UI 运行时库
当需要正式在模组里启用流浪地球 UI 时：
1. 复制 `tools/ui-workbench/output/java/com/annihilation/client/ui/` → `src/main/java/com/annihilation/client/ui/`
2. 复制 `tools/ui-workbench/output/assets/annihilation/textures/gui/` → `src/main/resources/assets/annihilation/textures/gui/`
3. 运行 `.\gradlew.bat build` 验证编译（产物目标为 Java 21，运行 Gradle 需 JDK 25，参见仓库根 `README.md`）。

### 4.2 单台机器接入步骤（以现有 2 台已注册机器为例）
1. **`crusher_mk1`（现有 `Crusher_mk1ScreenHandler` + `Crusher_mk1Screen`）**：
   - 将 `Crusher_mk1ScreenHandler` 中的输入/输出槽位与玩家背包坐标改为引用 `CrusherMk1UiSpec.SLOT_IN_0_X/Y`、`SLOT_OUT_0_X/Y`、`PLAYER_INV_X/Y`、`PLAYER_HOTBAR_Y`；
   - 在 `AnnihilationClient` 中注册 `CrusherMk1UegScreen`（传入 `TelemetrySource` 适配器，注意 `progress()` / `energyRatio()` / `burnRatio()` 均返回 **`0.0f ~ 1.0f` 归一化进度比**，而不是原版像素宽度；例如 `handler.getProgress() / (float) Math.max(1, handler.getMaxProgress())`）。
2. **`thermal_generator` / `furnace_generator` 命名映射注意**：
   - 大纲 `docs/item-ids-e0-e2.md` 中火力发电机 id 为 `thermal_generator`，但代码仓库目前注册为 `furnace_generator`（`Furnace_generatorScreen`、`Furnace_generatorScreenHandler`）。
   - 蓝图 `thermal_generator.json` 已标注 `"legacy_id": "furnace_generator"`。接入时请确认是保留 `furnace_generator` 复用 `ThermalGeneratorUiSpec` 贴图，还是统一迁移注册名为 `thermal_generator`。

### 4.3 新增 E2 剩余机器或 E3~E6 新机器的标准流程
1. 复制一份相近蓝图到 `tools/ui-workbench/blueprints/<new_machine_id>.json`（或启动工作台点 `+ 新建`）；
2. 修改 `meta`（`id` / `theme` / `code` / `era_badge`）、`widgets`（槽位、进度器、能量柱、流体柱等）与 `motion`；
3. 执行批量生成：
   ```powershell
   python tools/ui-workbench/generator/build_all.py
   ```
4. 检查 `tools/ui-workbench/output/previews/<new_machine_id>_preview.png` 确认无像素重叠；
5. 将新生成的 PNG 与 `<NewMachine>UiSpec.java` / `<NewMachine>UegScreen.java` 同步至 `src/` 并完成 `ScreenHandler` + `BlockEntity` 逻辑。

---

## 5. 常用验证命令

```powershell
# 1. 启动可视化工作台（默认 http://127.0.0.1:8765）
python tools/ui-workbench/server.py --port 8765

# 2. 批量重生成全部素材、预览图、UEG-ML 与 MC 1.21.1 Java 代码
python tools/ui-workbench/generator/build_all.py

# 3. 模组构建验证（接入 Java 后）
.\gradlew.bat build
```
