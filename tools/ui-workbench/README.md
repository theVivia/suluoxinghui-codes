# UEG // 流浪地球风格 UI 制作工作台（Annihilation Mod）

面向 **Annihilation Sword（Fabric 1.21.1）** 的独立硬科幻 FUI 制作工作台，参考《流浪地球》/《流浪地球2》的 UEG 工程终端与 550W 控制台美学，集 **可视化拖拽编辑、实时布局体检、60fps 动效语言预览、Python 程序化像素素材生成、Minecraft 1.21.1 Java 运行时与悬停卡片代码生成** 于一体。

> 默认导出写入 `tools/ui-workbench/output/`，**不会擅自修改模组 `src/`**；当确认好方案后，也可在工作台「导出 / 接入 Mod」弹窗中预览清单并一键同步到 `src/main/`。

---

## 快速启动

### 方式 1：启动可视化工作台（推荐）
双击 `start-workbench.bat`，或在终端执行：

```powershell
cd E:\SLXHUI\suluoxinghui-codes\tools\ui-workbench
python server.py --port 8765
```

浏览器自动打开 `http://127.0.0.1:8765`：
- **E1~E5 全覆盖 33 台预设蓝图**（6 大加工机械族 × Mk.1~Mk.5 共 30 台 + 3 台发电设备；含 1/2/3/5/7 多通道并行矩阵与 3~7 原料汇流合金炉），支持关键词搜索、E1~E5 时代筛选、克隆、删除与恢复预设；
- **UEG 新建机器向导**：内置 11 套原型模板（含 Mk.1~Mk.5 1/2/3/5/7 通道机、3/7 路合金炉、燃料/蒸汽/风力发电与空白画布），实时校验 ID；
- **人性化可视化画布**：
  - 鼠标拖拽移动 + **智能对齐吸附引导线** + 选中组件**右下角黄色手柄直接调宽高**；
  - 完整 **撤销 / 重做（`Ctrl+Z` / `Ctrl+Y`，60 步历史）**、未保存红点提示与 `Ctrl+S` 快捷保存；
  - **模拟物品**（实时在槽位内显示物品与堆叠数字 `32`/`64`，提前规避数字遮挡遥测文字）与 **槽位坐标**（叠加 `#0` 索引）一键开关；
  - **实时布局体检器（Layout Linter）**：自动检测槽位索引冲突、槽位重叠、画布越界、压住面板标题等问题，点击即定位；
  - 悬停能量柱、蒸汽储罐、进度器、状态灯或槽位时，实时呈现与 MC 1.21.1 一致的 **UEG 科技感悬浮卡片**；
- **可调高度代码检查台**：支持预览并一键复制 `UEG-ML`、`Screen.java`、`UiSpec.java`、`UegMachineScreen.java`、`UegPrimitives.java`、`UegMotion.java`、`Blueprint JSON`，并支持一键下载当前机器 256×256 MC 贴图 PNG。

### 方式 2：命令行批量构建与自动化测试
```powershell
# 批量重生成全部 33 台机器素材、动态预览图、5 列总览拼图与 MC 1.21.1 Java 代码
python E:\SLXHUI\suluoxinghui-codes\tools\ui-workbench\generator\build_all.py

# 运行全套单元测试与 HTTP API 端到端集成测试
python -m unittest discover -s E:\SLXHUI\suluoxinghui-codes\tools\ui-workbench\tests -v
```

---

## 目录说明

- `blueprints/`：E1~E5 全部 33 台机器的声明式 JSON 蓝图（唯一事实源）。
- `generator/`：
  - `themes.py`：E1~E6 全时代色票与切角几何 Token（Mk.1 琥珀橙 / Mk.2 冰蓝青 / Mk.3 核电黄 / Mk.4 聚变青白 / Mk.5 湮灭红）。
  - `motion_lang.py`：UEG-ML 动效语言规范与 DSL 格式化。
  - `presets.py`：33 台预设蓝图与 11 套新建原型工厂。
  - `linter.py`：布局碰撞、索引重复与越界体检器。
  - `texture_gen.py`：Pillow 像素级 256×256 静态底图 + 公共图集 + 动态点亮预览图生成引擎（含 `vertical_flow` 多通道垂直流）。
  - `java_codegen.py`：MC 1.21.1 Fabric 动效与绘制库（无 GL Scissor 泄漏的全息扫描遮罩、`0.75f` 自动适配遥测字体、`drawUegTooltip` 科技卡片、`drawSlotBrackets` 槽位锁定框、统一 `UegMachineScreen.TelemetrySource` 7 通道接口）与每台机器 `UiSpec` / `UegScreen` 生成器。
  - `build_all.py`：批量构建 CLI 与 33 台机器 5 列家族动态总览拼图 `contact_sheet.png`。
- `web/`：可视化工作台前端（含 1:1 复现 Java 动效与 3×5 点阵字库的 `motion_runtime.js`）。
- `tests/`：`test_workbench.py` 自动化测试套件。
- `output/`：构建产物目录（贴图、图集、动态预览图、总览拼图、`.uegml` 与 MC 1.21.1 Java 代码）。
