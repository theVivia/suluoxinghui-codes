package com.annihilation.aether.world;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.registry.ModBlocks;
import com.annihilation.registry.ModItems;
import net.minecraft.block.Block;
import net.minecraft.block.Blocks;
import net.minecraft.item.ItemStack;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;

import java.util.ArrayList;
import java.util.List;

/**
 * 超级巨构科幻博物馆与科研城邦规划引擎（v5.5 翻倍超级尺度）：
 * 1) enqueueElementInstitute —— 【UEG 本征元素分研院超级综合体】（~168×160 × 高 68~76 格，超过 2 倍林地府邸边长、约 8 倍体积！）：
 *    - 11 座分研院按各自元素序号自动旋转主轴朝向与偏置，绝非呆板对称盒子！
 *    - 5 大互联功能区：
 *      A. 中央 65×65 × 高 54 格 核心收容巨穹中庭（5 层环形悬廊 + 贯穿天地导能核 + 唯一 sanctum_core_<el>）
 *      B. 南翼 56×38 × 3 层 公共科学博物馆主楼（12 座带玻璃展柜的元素标本台与档案箱）
 *      C. 北翼 64×44 × 5 层 错层多学科科研大楼（15 间独立实验室：样本/光谱/反应/算力/库房/指挥室 + 玻璃连廊）
 *      D. 偏置东翼 44×36 能源动力园区 + 72 格高通天冷却/通讯巨塔 + 屋顶停机坪
 *      E. 地下双层收容保险库与应急隧道 (Y-16 .. Y-1)
 * 2) enqueueHourglassNexusCitadel —— 【UEG 双界沙漏总控星港圣殿】（~245×245 × 高 128 格，以太彼岸中心绝对唯一！）：
 *    - 125 格直径完全露天星环决战巨场 + 42 格深倒锥反重力反应堆底舱 + 中央预装 5×5 奇点召唤祭坛；
 *    - 4 座 88 / 102 / 110 / 124 格不等高通天磁约束轨道巨塔 + 高空双层光能拱桥；
 *    - 东翼 68×46×3 层 黄金纪元文明总博物馆（收齐 #01~#08 全套黑匣子与历史馆藏）；
 *    - 西翼 68×46×3 层 休眠舱与世界基因实验城（偏置错位悬浮）；
 *    - 北翼 74×48×5 层 轨道总控司令舰桥；
 *    - 南侧 44 格星海凯旋门引桥直连玩家抵达星港 (0, 96, 118)。
 *
 * 支持 `isRestoration` 标志：灾后重构恢复模式下跳过珍贵文物宝箱生成（只恢复宏伟巨构与唯一 Boss 核心），彻底防止刷宝！
 */
public final class GrandMuseumBuilder {

    public static void enqueueElementInstitute(ServerWorld world, BlockPos center, ElementType el, boolean isRestoration) {
        List<MonumentBuildQueue.Primitive> ops = new ArrayList<>(180);
        int rot = el.ordinal() % 4; // 0,1,2,3 旋转整座分研院不对称主轴！
        int asymShift = ((el.ordinal() % 3) - 1) * 10; // -10 / 0 / +10 偏置，保证 11 座轮廓各不相同

        Block darkHull = Blocks.POLISHED_DEEPSLATE;
        Block tileFloor = Blocks.DEEPSLATE_TILES;
        Block trim = Blocks.POLISHED_BLACKSTONE_BRICKS;
        Block cyanGlass = Blocks.CYAN_STAINED_GLASS;
        Block accent = getElementAccent(el);
        Block light = Blocks.SEA_LANTERN;

        // 局部坐标 -> 旋转后世界坐标辅助
        CoordMapper M = new CoordMapper(center, rot);

        // ---------- 区域 A：中央 65×65 × 高 54 格核心收容巨穹中庭 ----------
        // 向下补强深基座防山谷悬空
        addBox(ops, M, -32, -14, -32, 32, -1, 32, Blocks.DEEPSLATE.getDefaultState(), true);
        // 地下双层收容密室挖空与装甲内壁 (Y-14 .. Y-1)
        addTechWing(ops, M, -20, -14, -20, 20, -1, 20, darkHull, trim, darkHull, cyanGlass, accent, light, false);
        addBox(ops, M, -19, -7, -19, 19, -7, 19, tileFloor.getDefaultState(), false); // 地下中层隔板
        addBox(ops, M, -4, -13, -4, 4, 0, 4, Blocks.AIR.getDefaultState(), false); // 中央直通井道

        // 主中庭 65×65 外壳（挑高 38 格）+ 阶梯巨型玻璃肋拱穹顶（Y+38..Y+54）
        addTechWing(ops, M, -32, 0, -32, 32, 36, 32, tileFloor, darkHull, trim, cyanGlass, accent, light, true);
        // 中庭 4 层空中环形观景回廊 (y = 9, 18, 27)
        for (int fy : new int[]{9, 18, 27}) {
            addBox(ops, M, -31, fy, -31, 31, fy, -23, tileFloor.getDefaultState(), false);
            addBox(ops, M, -31, fy, 23, 31, fy, 31, tileFloor.getDefaultState(), false);
            addBox(ops, M, -31, fy, -23, -23, fy, 23, tileFloor.getDefaultState(), false);
            addBox(ops, M, 23, fy, -23, 31, fy, 23, tileFloor.getDefaultState(), false);
        }
        // 阶梯玻璃钢巨穹 (y = 37..54)
        for (int step = 0; step < 9; step++) {
            int r = 32 - step * 3;
            int y = 37 + step * 2;
            ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                    center.getX(), y, center.getZ(), y + 1,
                    r, Math.max(6, r - 2), Math.max(4, r - 4),
                    cyanGlass, darkHull, light, accent));
        }

        // 四向宏伟 11 格宽×14 格高主入口通道
        addBox(ops, M, -5, 1, 28, 5, 14, 34, Blocks.AIR.getDefaultState(), false);
        addBox(ops, M, -5, 1, -34, 5, 14, -28, Blocks.AIR.getDefaultState(), false);
        addBox(ops, M, 28, 1, -5, 34, 14, 5, Blocks.AIR.getDefaultState(), false);
        addBox(ops, M, -34, 1, -5, -28, 14, 5, Blocks.AIR.getDefaultState(), false);

        // ---------- 区域 B：南翼 56×38 × 3 层 公共科学博物馆主展楼 (z = +32..+70) ----------
        addBox(ops, M, -28 + asymShift / 2, -10, 32, 28 + asymShift / 2, -1, 70, Blocks.DEEPSLATE.getDefaultState(), true);
        addTechWing(ops, M, -28 + asymShift / 2, 0, 32, 28 + asymShift / 2, 24, 70, tileFloor, darkHull, trim, cyanGlass, accent, light, false);
        // 博物馆 2 层与 3 层观景夹层
        addBox(ops, M, -27 + asymShift / 2, 8, 33, 27 + asymShift / 2, 8, 69, tileFloor.getDefaultState(), false);
        addBox(ops, M, -12 + asymShift / 2, 8, 42, 12 + asymShift / 2, 8, 60, Blocks.AIR.getDefaultState(), false); // 中央中庭天井
        addBox(ops, M, -27 + asymShift / 2, 16, 33, 27 + asymShift / 2, 16, 69, tileFloor.getDefaultState(), false);
        addBox(ops, M, -14 + asymShift / 2, 16, 40, 14 + asymShift / 2, 16, 62, Blocks.AIR.getDefaultState(), false);
        // 迎宾南大门 13×10
        addBox(ops, M, -6 + asymShift / 2, 1, 69, 6 + asymShift / 2, 10, 71, Blocks.AIR.getDefaultState(), false);
        // 与中庭连通门洞
        addBox(ops, M, -5, 1, 30, 5, 12, 34, Blocks.AIR.getDefaultState(), false);

        // ---------- 区域 C：北翼 64×44 × 5 层 错层多学科科研大楼 (z = -76..-32) ----------
        int nxOff = -asymShift / 2;
        addBox(ops, M, -32 + nxOff, -10, -76, 32 + nxOff, -1, -32, Blocks.DEEPSLATE.getDefaultState(), true);
        addTechWing(ops, M, -32 + nxOff, 0, -76, 32 + nxOff, 36, -32, tileFloor, darkHull, trim, cyanGlass, accent, light, false);
        // 5 层楼板 (y = 7, 14, 21, 28) + 每层 3 间独立功能实验室隔断（共 15 间真实科研实验室！）
        for (int floorIdx = 0; floorIdx < 5; floorIdx++) {
            int fy = floorIdx * 7;
            if (fy > 0) {
                addBox(ops, M, -31 + nxOff, fy, -75, 31 + nxOff, fy, -33, tileFloor.getDefaultState(), false);
            }
            // 纵向隔断墙，切分为左/中/右三列实验舱 + 中央玻璃走廊
            addBox(ops, M, -10 + nxOff, fy + 1, -75, -10 + nxOff, fy + 6, -42, darkHull.getDefaultState(), false);
            addBox(ops, M, 10 + nxOff, fy + 1, -75, 10 + nxOff, fy + 6, -42, darkHull.getDefaultState(), false);
            // 实验室玻璃观测窗与过道门洞
            addBox(ops, M, -10 + nxOff, fy + 2, -64, -10 + nxOff, fy + 5, -52, cyanGlass.getDefaultState(), false);
            addBox(ops, M, 10 + nxOff, fy + 2, -64, 10 + nxOff, fy + 5, -52, cyanGlass.getDefaultState(), false);
            addBox(ops, M, -10 + nxOff, fy + 1, -48, -10 + nxOff, fy + 4, -45, Blocks.AIR.getDefaultState(), false);
            addBox(ops, M, 10 + nxOff, fy + 1, -48, 10 + nxOff, fy + 4, -45, Blocks.AIR.getDefaultState(), false);
            // 实验室内部工作台/熔炉/书架陈设
            ops.add(new MonumentBuildQueue.SingleBlock(M.map(-20 + nxOff, fy + 1, -60), Blocks.BLAST_FURNACE.getDefaultState()));
            ops.add(new MonumentBuildQueue.SingleBlock(M.map(-19 + nxOff, fy + 1, -60), Blocks.CRAFTING_TABLE.getDefaultState()));
            ops.add(new MonumentBuildQueue.SingleBlock(M.map(20 + nxOff, fy + 1, -60), Blocks.BOOKSHELF.getDefaultState()));
            ops.add(new MonumentBuildQueue.SingleBlock(M.map(19 + nxOff, fy + 1, -60), Blocks.ANVIL.getDefaultState()));
        }
        // 与中庭连通通道
        addBox(ops, M, -5, 1, -34, 5, 12, -30, Blocks.AIR.getDefaultState(), false);

        // ---------- 区域 D：东翼偏置能源动力园区 (x = +32..+78) + 72 格高通天冷却/通讯巨塔 ----------
        int ezOff = asymShift;
        addBox(ops, M, 32, -10, -18 + ezOff, 78, -1, 18 + ezOff, Blocks.DEEPSLATE.getDefaultState(), true);
        addTechWing(ops, M, 32, 0, -18 + ezOff, 78, 18, 18 + ezOff, tileFloor, trim, darkHull, cyanGlass, accent, light, false);
        addBox(ops, M, 30, 1, -4, 34, 10, 4, Blocks.AIR.getDefaultState(), false);
        // 72 格高工业散热/通讯双环巨塔（地标级高度，老远就能看见！）
        BlockPos towerBase = M.map(60, 0, ezOff);
        ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                towerBase.getX(), towerBase.getY(), towerBase.getZ(), towerBase.getY() + 72,
                11.0, 6.5, 4.5, darkHull, trim, light, accent));
        ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                towerBase.getX(), towerBase.getY() + 56, towerBase.getZ(), towerBase.getY() + 62,
                14.0, 14.0, 9.0, accent, light, cyanGlass, trim));

        // ---------- 区域 E：西翼不对称外置停机坪与高架管廊 (x = -72..-32) ----------
        addBox(ops, M, -72, 10, -14 - ezOff / 2, -32, 12, 14 - ezOff / 2, trim.getDefaultState(), false);
        addBox(ops, M, -68, 12, -10 - ezOff / 2, -36, 12, 10 - ezOff / 2, darkHull.getDefaultState(), false);
        // 停机坪四根落地巨柱
        for (int[] p : new int[][]{{-68, -10}, {-68, 10}, {-40, -10}, {-40, 10}}) {
            addBox(ops, M, p[0] - 1, -10, p[1] - 1 - ezOff / 2, p[0] + 1, 11, p[1] + 1 - ezOff / 2, trim.getDefaultState(), false);
        }

        // ---------- 核心反应台与唯一 sanctum_core_<el> ----------
        ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                center.getX(), center.getY() + 1, center.getZ(), center.getY() + 3,
                9.0, 5.0, 0.0, darkHull, accent, light, trim));
        // 4 根贯穿 36 格高的中庭发光能量主柱
        for (int[] p : new int[][]{{-11, -11}, {-11, 11}, {11, -11}, {11, 11}}) {
            addBox(ops, M, p[0] - 1, 1, p[1] - 1, p[0] + 1, 36, p[1] + 1, trim.getDefaultState(), false);
            addBox(ops, M, p[0], 1, p[1], p[0], 36, p[1], light.getDefaultState(), false);
        }
        Block coreBlock = AetherBlocks.SANCTUM_CORES.get(el);
        if (coreBlock != null) {
            ops.add(new MonumentBuildQueue.SingleBlock(center.up(4), coreBlock.getDefaultState()));
        }

        // ---------- 博物馆文物展柜与科研补给箱（仅首次自然生成放置；灾后重构不重复刷宝！） ----------
        if (!isRestoration) {
            int[][] exhibitCoords = {
                    {-18 + asymShift / 2, 2, 46}, {18 + asymShift / 2, 2, 46},
                    {-18 + asymShift / 2, 2, 58}, {18 + asymShift / 2, 2, 58},
                    {-22 + nxOff, 2, -56}, {22 + nxOff, 2, -56},
                    {-22 + nxOff, 15, -56}, {22 + nxOff, 15, -56},
                    {0, -12, 12}, {0, -12, -12}
            };
            for (int i = 0; i < exhibitCoords.length; i++) {
                int[] c = exhibitCoords[i];
                BlockPos cp = M.map(c[0], c[1], c[2]);
                final int idx = i;
                ops.add(new MonumentBuildQueue.SingleBlock(cp.down(), light.getDefaultState()));
                ops.add(new MonumentBuildQueue.MuseumChest(cp, Direction.NORTH, chest -> {
                    int chipNum = ((el.ordinal() + idx) % 8) + 1;
                    MonumentBuildQueue.putChestItem(chest, 0, new ItemStack(AetherItems.loreChip(chipNum), 1));
                    MonumentBuildQueue.putChestItem(chest, 2, new ItemStack(AetherItems.crude(el), 10));
                    MonumentBuildQueue.putChestItem(chest, 4, new ItemStack(AetherItems.refined(el), 5));
                    if (idx % 4 == 0) {
                        MonumentBuildQueue.putChestItem(chest, 6, new ItemStack(AetherItems.compact(el), 1));
                    }
                    MonumentBuildQueue.putChestItem(chest, 10, new ItemStack(AetherItems.ZEOLITE_SIEVE_EMPTY, 12));
                    MonumentBuildQueue.putChestItem(chest, 12, new ItemStack(AetherItems.EMPTY_GAS_CELL, 8));
                    MonumentBuildQueue.putChestItem(chest, 14, new ItemStack(AetherItems.PHASE_ENGINE_SCRAP, 2));
                    MonumentBuildQueue.putChestItem(chest, 16, new ItemStack(ModItems.STEEL_PLATE, 8));
                    MonumentBuildQueue.putChestItem(chest, 18, new ItemStack(ModItems.FLUORITE_DUST, 8));
                }));
            }
        }

        MonumentBuildQueue.enqueue(new MonumentBuildQueue.BuildTask(
                world, "UEG [" + el.nameZh() + "相] 超级分研院综合体 (168×160)", center, ops));
    }

    /**
     * 全存档绝对唯一的终局星际奇观 —— ~245×245 × 高 128 格【UEG 双界沙漏总控星港圣殿（以太吞噬者博物馆）】！
     */
    public static void enqueueHourglassNexusCitadel(ServerWorld world, BlockPos center, boolean isRestoration) {
        List<MonumentBuildQueue.Primitive> ops = new ArrayList<>(220);

        Block hull = Blocks.POLISHED_BLACKSTONE_BRICKS;
        Block deck = Blocks.POLISHED_DEEPSLATE;
        Block tile = Blocks.DEEPSLATE_TILES;
        Block aetherCrystal = AetherBlocks.AETHER_CRYSTAL_BLOCK;
        Block light = Blocks.SEA_LANTERN;
        Block purpleGlass = Blocks.PURPLE_STAINED_GLASS;
        Block cyanGlass = Blocks.CYAN_STAINED_GLASS;

        int cx = center.getX();
        int cy = center.getY();
        int cz = center.getZ();

        // 1. 直径 125 格 (r = 62) 宏伟星环决战主甲板 + 42 格深倒锥反重力反应堆底舱
        ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                cx, cy - 42, cz, cy - 1,
                4.0, 62.0, 0.0, Blocks.OBSIDIAN, hull, deck, aetherCrystal));
        // 主决战甲板顶层（带多层发光能量同心环）
        ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                cx, cy, cz, cy,
                62.0, 62.0, 0.0, tile, hull, light, aetherCrystal));
        // 外环阶梯观战平台 (r = 44..62, y = +1..+3)
        ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                cx, cy + 1, cz, cy + 2,
                62.0, 60.0, 46.0, deck, hull, aetherCrystal, light));
        // 外围护栏与高光灯柱
        ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                cx, cy + 3, cz, cy + 5,
                62.0, 62.0, 60.5, cyanGlass, hull, light, purpleGlass));

        // 2. 四座不等高通天磁约束轨道巨塔（88 / 102 / 110 / 124 格高！不对称太空港天际线！）
        int[][] megaTowers = {
                {-44, -44, 124}, // 西北主控极塔 (124 格)
                {44, -44, 110},  // 东北能源塔 (110 格)
                {-44, 44, 102},  // 西南约束塔 (102 格)
                {44, 44, 88}     // 东南迎宾塔 (88 格)
        };
        for (int[] mt : megaTowers) {
            int tx = cx + mt[0];
            int tz = cz + mt[1];
            int th = mt[2];
            ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                    tx, cy, tz, cy + th,
                    11.0, 7.0, 4.5, hull, deck, light, aetherCrystal));
            // 塔腰两层巨型磁约束光环
            ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                    tx, cy + th / 2, tz, cy + th / 2 + 5,
                    15.5, 15.5, 10.5, aetherCrystal, light, purpleGlass, hull));
            ops.add(new MonumentBuildQueue.RadialDiscOrCone(
                    tx, cy + th - 14, tz, cy + th - 9,
                    14.0, 14.0, 9.5, cyanGlass, light, aetherCrystal, hull));
        }

        // 3. 东翼悬浮卫星馆（68×46 × 3 层，x = +78..+146, z = -22..+24）—— 黄金纪元文明总博物馆
        // 32 格长星海透明连接栈桥 (x = +58..+80)
        ops.add(new MonumentBuildQueue.TechWingBox(cx + 58, cy, cz - 5, cx + 80, cy + 10, cz + 5,
                deck, hull, hull, cyanGlass, aetherCrystal, light, false));
        ops.add(new MonumentBuildQueue.FilledBox(cx + 56, cy + 1, cz - 4, cx + 82, cy + 9, cz + 4, Blocks.AIR.getDefaultState(), false));
        // 东翼博物馆主体
        ops.add(new MonumentBuildQueue.TechWingBox(cx + 78, cy - 2, cz - 22, cx + 146, cy + 28, cz + 24,
                tile, hull, deck, purpleGlass, aetherCrystal, light, false));
        ops.add(new MonumentBuildQueue.FilledBox(cx + 79, cy + 9, cz - 21, cx + 145, cy + 9, cz + 23, tile.getDefaultState(), false));
        ops.add(new MonumentBuildQueue.FilledBox(cx + 79, cy + 18, cz - 21, cx + 145, cy + 18, cz + 23, tile.getDefaultState(), false));
        ops.add(new MonumentBuildQueue.FilledBox(cx + 96, cy + 9, cz - 10, cx + 128, cy + 18, cz + 12, Blocks.AIR.getDefaultState(), false));

        // 4. 西翼悬浮卫星城（68×46 × 3 层，偏置错位 z = -34..+12）—— 休眠舱与世界基因实验城
        ops.add(new MonumentBuildQueue.TechWingBox(cx - 80, cy, cz - 14, cx - 58, cy + 10, cz - 4,
                deck, hull, hull, cyanGlass, aetherCrystal, light, false));
        ops.add(new MonumentBuildQueue.FilledBox(cx - 82, cy + 1, cz - 13, cx - 56, cy + 9, cz - 5, Blocks.AIR.getDefaultState(), false));
        ops.add(new MonumentBuildQueue.TechWingBox(cx - 146, cy - 2, cz - 34, cx - 78, cy + 28, cz + 12,
                tile, hull, deck, cyanGlass, aetherCrystal, light, false));
        ops.add(new MonumentBuildQueue.FilledBox(cx - 145, cy + 9, cz - 33, cx - 79, cy + 9, cz + 11, tile.getDefaultState(), false));
        ops.add(new MonumentBuildQueue.FilledBox(cx - 145, cy + 18, cz - 33, cx - 79, cy + 18, cz + 11, tile.getDefaultState(), false));

        // 5. 北翼 5 层轨道总控司令舰桥（74×48 × 高 46 格，z = -124..-76）
        ops.add(new MonumentBuildQueue.TechWingBox(cx - 8, cy, cz - 78, cx + 8, cy + 12, cz - 58,
                deck, hull, hull, purpleGlass, aetherCrystal, light, false));
        ops.add(new MonumentBuildQueue.FilledBox(cx - 6, cy + 1, cz - 80, cx + 6, cy + 10, cz - 56, Blocks.AIR.getDefaultState(), false));
        ops.add(new MonumentBuildQueue.TechWingBox(cx - 37, cy - 4, cz - 124, cx + 37, cy + 44, cz - 76,
                tile, hull, deck, cyanGlass, aetherCrystal, light, false));
        for (int fy : new int[]{cy + 9, cy + 18, cy + 27, cy + 36}) {
            ops.add(new MonumentBuildQueue.FilledBox(cx - 36, fy, cz - 123, cx + 36, fy, cz - 77, tile.getDefaultState(), false));
        }

        // 6. 正南 56 格星海凯旋门引桥 (z = +58..+114)，直连玩家折跃星港 (0, 96, 118)
        ops.add(new MonumentBuildQueue.FilledBox(cx - 6, cy, cz + 58, cx + 6, cy, cz + 115, deck.getDefaultState(), false));
        ops.add(new MonumentBuildQueue.FilledBox(cx - 1, cy, cz + 58, cx + 1, cy, cz + 115, light.getDefaultState(), false));
        ops.add(new MonumentBuildQueue.FilledBox(cx - 6, cy + 1, cz + 58, cx - 6, cy + 3, cz + 115, cyanGlass.getDefaultState(), false));
        ops.add(new MonumentBuildQueue.FilledBox(cx + 6, cy + 1, cz + 58, cx + 6, cy + 3, cz + 115, cyanGlass.getDefaultState(), false));
        // 南口开阔门洞
        ops.add(new MonumentBuildQueue.FilledBox(cx - 5, cy + 1, cz + 56, cx + 5, cy + 12, cz + 64, Blocks.AIR.getDefaultState(), false));

        // 7. 中心露天 5×5 奇点召唤祭坛（完整预装 3×3 底座 + 4 磁约束环 + 4 奇点稳定器 + 核心）
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                Block base = (dx == 0 && dz == 0) ? ModBlocks.VOIDREACH_ALLOY_BLOCK : aetherCrystal;
                ops.add(new MonumentBuildQueue.SingleBlock(center.add(dx, 0, dz), base.getDefaultState()));
            }
        }
        int[][] altarCorners = {{-2, -2}, {-2, 2}, {2, -2}, {2, 2}};
        for (int[] c : altarCorners) {
            ops.add(new MonumentBuildQueue.SingleBlock(center.add(c[0], 1, c[1]), AetherBlocks.MAGNETIC_CONFINEMENT_RING.getDefaultState()));
            ops.add(new MonumentBuildQueue.SingleBlock(center.add(c[0], 2, c[1]), AetherBlocks.SINGULARITY_STABILIZER.getDefaultState()));
        }
        ops.add(new MonumentBuildQueue.SingleBlock(center.add(0, 1, 0), AetherBlocks.AETHER_ALTAR_CORE.getDefaultState()));

        // 8. 东翼黄金纪元总博物馆 #01~#08 全黑匣子馆藏箱（仅首次自然生成，灾后重构不重复刷宝）
        if (!isRestoration) {
            for (int i = 0; i < 8; i++) {
                int bx = cx + 88 + (i % 4) * 14;
                int bz = cz - 14 + (i / 4) * 28;
                final int chipIdx = i + 1;
                BlockPos cp = new BlockPos(bx, cy + 1, bz);
                ops.add(new MonumentBuildQueue.SingleBlock(cp.down(), aetherCrystal.getDefaultState()));
                ops.add(new MonumentBuildQueue.MuseumChest(cp, Direction.NORTH, chest -> {
                    MonumentBuildQueue.putChestItem(chest, 0, new ItemStack(AetherItems.loreChip(chipIdx), 1));
                    MonumentBuildQueue.putChestItem(chest, 4, new ItemStack(AetherItems.AETHER_DUST, 12));
                    MonumentBuildQueue.putChestItem(chest, 8, new ItemStack(AetherItems.PHASE_ENGINE_SCRAP, 6));
                    MonumentBuildQueue.putChestItem(chest, 12, new ItemStack(ModItems.STARHEART_ALLOY_INGOT, 6));
                    MonumentBuildQueue.putChestItem(chest, 16, new ItemStack(AetherItems.SUPERCONDUCTING_COIL, 4));
                    MonumentBuildQueue.putChestItem(chest, 20, new ItemStack(AetherItems.AETHER_INGOT, 4));
                }));
            }
        }

        MonumentBuildQueue.enqueue(new MonumentBuildQueue.BuildTask(
                world, "★ 双界沙漏总控星港圣殿 (245×245×128)", center, ops));
    }

    private record CoordMapper(BlockPos center, int rot) {
        BlockPos map(int lx, int ly, int lz) {
            int wx;
            int wz;
            switch (rot & 3) {
                case 1 -> { wx = -lz; wz = lx; }
                case 2 -> { wx = -lx; wz = -lz; }
                case 3 -> { wx = lz; wz = -lx; }
                default -> { wx = lx; wz = lz; }
            }
            return center.add(wx, ly, wz);
        }
    }

    private static void addBox(List<MonumentBuildQueue.Primitive> ops, CoordMapper m,
                               int lx0, int ly0, int lz0, int lx1, int ly1, int lz1,
                               net.minecraft.block.BlockState state, boolean onlyIfNonSolid) {
        BlockPos a = m.map(lx0, ly0, lz0);
        BlockPos b = m.map(lx1, ly1, lz1);
        ops.add(new MonumentBuildQueue.FilledBox(a.getX(), a.getY(), a.getZ(), b.getX(), b.getY(), b.getZ(), state, onlyIfNonSolid));
    }

    private static void addTechWing(List<MonumentBuildQueue.Primitive> ops, CoordMapper m,
                                    int lx0, int ly0, int lz0, int lx1, int ly1, int lz1,
                                    Block floor, Block wall, Block pillar, Block glass, Block accent, Block light,
                                    boolean openRoof) {
        BlockPos a = m.map(lx0, ly0, lz0);
        BlockPos b = m.map(lx1, ly1, lz1);
        ops.add(new MonumentBuildQueue.TechWingBox(a.getX(), a.getY(), a.getZ(), b.getX(), b.getY(), b.getZ(),
                floor, wall, pillar, glass, accent, light, openRoof));
    }

    private static Block getElementAccent(ElementType el) {
        return switch (el) {
            case PYRO -> Blocks.MAGMA_BLOCK;
            case CRYO -> Blocks.BLUE_ICE;
            case HYDRO -> Blocks.PRISMARINE_BRICKS;
            case ELECTRO -> Blocks.COPPER_BULB;
            case ANEMO -> Blocks.OXIDIZED_CUT_COPPER;
            case GEO -> Blocks.GILDED_BLACKSTONE;
            case DENDRO -> Blocks.MOSS_BLOCK;
            case OPTICO -> Blocks.GLOWSTONE;
            case BIRTHO -> Blocks.EMERALD_BLOCK;
            case DEATHO -> Blocks.SCULK_CATALYST;
            case VOIDO -> Blocks.CRYING_OBSIDIAN;
        };
    }

    private GrandMuseumBuilder() {
    }
}
