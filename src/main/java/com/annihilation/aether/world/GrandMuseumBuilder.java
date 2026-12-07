package com.annihilation.aether.world;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.registry.ModItems;
import net.minecraft.block.Block;
import net.minecraft.block.Blocks;
import net.minecraft.item.ItemStack;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;

import java.util.ArrayList;
import java.util.List;

/**
 * UEG 博物馆级超级巨构建造调度器（v5.6）：
 * - 加载经 3D 多视角渲染审图精修的紧凑 `.uegstruct` 蓝图，以 6,000 方块/tick 流式无卡顿实体化；
 * - 11 座分研院自动应用 0°/90°/180°/270° 旋转、11 元素特征玻璃/发光块换肤，并在中央穹顶井道叠加
 *   各元素专属悬浮艺术雕塑（熔岩托卡马克 / 冰晶雪花棱镜 / 双特斯拉线圈 / 生态温室树冠 / 虚空星盘等）；
 * - 灾后恢复模式 (`isRestoration = true`) 仅重塑建筑主体、专属雕塑与 Boss 核心，严格跳过文物宝箱防刷宝！
 */
public final class GrandMuseumBuilder {

    public static String instituteTitleZh(ElementType el) {
        return switch (el) {
            case PYRO -> "UEG [火相] 恒星托卡马克聚变分研院";
            case HYDRO -> "UEG [水相] 潮汐水文穹顶分研院";
            case CRYO -> "UEG [冰相] 极地六角冰晶棱镜分研院";
            case ELECTRO -> "UEG [雷相] 双子特斯拉脉冲阵列分研院";
            case ANEMO -> "UEG [风相] 涡轮风洞翼帆观测分研院";
            case GEO -> "UEG [地相] 阶梯巨石深钻要塞分研院";
            case DENDRO -> "UEG [木相] 螺旋生态温室世界树分研院";
            case OPTICO -> "UEG [光相] 黄金日晷镜阵光棱分研院";
            case BIRTHO -> "UEG [生相] 双螺旋基因方舟摇篮分研院";
            case DEATHO -> "UEG [凋相] 黑曜石衰变石棺隔离陵殿";
            case VOIDO -> "UEG [空相] 悬浮环轨潘宁阱星环分研院";
        };
    }

    public static void enqueueElementInstitute(ServerWorld world, BlockPos center, ElementType el, boolean isRestoration) {
        UegStructureLoader.Blueprint bespoke = UegStructureLoader.load("institute_" + el.id());
        boolean usingBespoke = bespoke != null;
        UegStructureLoader.Blueprint bp = usingBespoke ? bespoke : UegStructureLoader.load("element_institute");
        if (bp == null) return;

        int rot = usingBespoke ? 0 : (el.ordinal() % 4);
        List<MonumentBuildQueue.Primitive> ops = new ArrayList<>(32);

        // 1. 贴地玄武岩地基裙边（以太彼岸浮空分研院 OPTICO / VOIDO 跳过贴地裙边，保持悬空星环美感）
        boolean isFloatingAether = world.getRegistryKey().equals(AetherDimensions.AETHER_REALM);
        if (!isFloatingAether) {
            ops.add(new UegStructureLoader.FoundationSkirtPrimitive(bp, center, rot, 23, 18));
        }

        // 2. 流式展开 3D 审图定稿建筑蓝图（structure_void 自动跳过外部自然地形，显式结构空气强制占有清空一切自然土石/树叶/流体！）
        ops.add(new UegStructureLoader.BlueprintStreamPrimitive(bp, center, rot, el, false));

        // 3. 仅回退旧模板时叠加通用悬浮雕塑；11 座专属蓝图已自带独一无二的建筑地标与内景核心
        if (!usingBespoke) {
            appendElementCenterpieceSculpture(ops, center, el);
        }

        // 4. 博物馆文物展柜与科研补给箱（灾后恢复模式 isRestoration=true 时不重复生成，彻底防刷宝！）
        if (!isRestoration) {
            int idx = 0;
            for (UegStructureLoader.ChestMarker cm : bp.chests()) {
                BlockPos cp = UegStructureLoader.rotateOffset(center, cm.x(), cm.y(), cm.z(), rot);
                var facing = UegStructureLoader.rotateFacing(cm.facingOrd(), rot);
                final int chestIdx = idx++;
                final int kind = cm.kind();
                ops.add(new MonumentBuildQueue.MuseumChest(cp, facing, chest -> {
                    int chipNum = ((el.ordinal() + chestIdx) % 8) + 1;
                    MonumentBuildQueue.putChestItem(chest, 0, new ItemStack(AetherItems.loreChip(chipNum), 1));
                    MonumentBuildQueue.putChestItem(chest, 2, new ItemStack(AetherItems.crude(el), kind == 2 ? 16 : 10));
                    MonumentBuildQueue.putChestItem(chest, 4, new ItemStack(AetherItems.refined(el), kind == 2 ? 8 : 4));
                    if (kind == 2 || chestIdx % 3 == 0) {
                        MonumentBuildQueue.putChestItem(chest, 6, new ItemStack(AetherItems.compact(el), 1));
                    }
                    MonumentBuildQueue.putChestItem(chest, 10, new ItemStack(AetherItems.ZEOLITE_SIEVE_EMPTY, 12));
                    MonumentBuildQueue.putChestItem(chest, 12, new ItemStack(AetherItems.EMPTY_GAS_CELL, 8));
                    MonumentBuildQueue.putChestItem(chest, 14, new ItemStack(AetherItems.PHASE_ENGINE_SCRAP, kind == 2 ? 4 : 2));
                    MonumentBuildQueue.putChestItem(chest, 16, new ItemStack(ModItems.STEEL_PLATE, 8));
                    MonumentBuildQueue.putChestItem(chest, 18, new ItemStack(ModItems.FLUORITE_DUST, 8));
                }));
            }
        }

        MonumentBuildQueue.enqueue(new MonumentBuildQueue.BuildTask(
                world, instituteTitleZh(el), center, ops));
    }

    public static void enqueueHourglassNexusCitadel(ServerWorld world, BlockPos center, boolean isRestoration) {
        UegStructureLoader.Blueprint bp = UegStructureLoader.load("hourglass_nexus");
        if (bp == null) return;

        List<MonumentBuildQueue.Primitive> ops = new ArrayList<>(24);

        // structure_void 自动跳过外部虚空，同时显式结构空气强制清空室内与 120 格决战场内可能挡路的任何自然浮岛方块！
        ops.add(new UegStructureLoader.BlueprintStreamPrimitive(bp, center, 0, null, false));

        // 东翼黄金纪元总博物馆 #01~#08 完整黑匣子藏馆箱（恢复模式跳过）
        if (!isRestoration) {
            for (UegStructureLoader.ChestMarker cm : bp.chests()) {
                BlockPos cp = center.add(cm.x(), cm.y(), cm.z());
                var facing = UegStructureLoader.rotateFacing(cm.facingOrd(), 0);
                final int chipIdx = Math.max(1, Math.min(8, (cm.kind() - 10) + 1));
                ops.add(new MonumentBuildQueue.MuseumChest(cp, facing, chest -> {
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
                world, "★ 双界沙漏总控星港圣殿与黄金纪元总博物馆 (249×245×171)", center, ops));
    }

    /** 在中央中庭挑空区 (Y+14..Y+28) 为 11 种元素各自构筑极具辨识度的悬浮雕塑！ */
    private static void appendElementCenterpieceSculpture(List<MonumentBuildQueue.Primitive> ops, BlockPos center, ElementType el) {
        int cx = center.getX();
        int cy = center.getY();
        int cz = center.getZ();
        Block accent = UegStructureLoader.elementAccentBlock(el);
        Block glass = UegStructureLoader.elementGlassBlock(el);

        switch (el) {
            case PYRO, ELECTRO -> {
                // 悬浮聚变托卡马克双光环雕塑
                ops.add(new MonumentBuildQueue.RadialDiscOrCone(cx, cy + 17, cz, cy + 19, 8.0, 8.0, 5.5, accent, Blocks.SMOOTH_QUARTZ, Blocks.SEA_LANTERN, glass));
                ops.add(new MonumentBuildQueue.RadialDiscOrCone(cx, cy + 23, cz, cy + 24, 5.5, 5.5, 3.5, Blocks.SEA_LANTERN, accent, glass, Blocks.SMOOTH_QUARTZ));
            }
            case CRYO, OPTICO -> {
                // 双锥菱形水晶棱镜雕塑
                ops.add(new MonumentBuildQueue.RadialDiscOrCone(cx, cy + 14, cz, cy + 21, 1.5, 6.5, 0.0, glass, accent, Blocks.SEA_LANTERN, Blocks.SMOOTH_QUARTZ));
                ops.add(new MonumentBuildQueue.RadialDiscOrCone(cx, cy + 22, cz, cy + 29, 6.5, 1.5, 0.0, glass, accent, Blocks.SEA_LANTERN, Blocks.SMOOTH_QUARTZ));
            }
            case DENDRO, BIRTHO -> {
                // 悬浮双层生态绿洲球体
                ops.add(new MonumentBuildQueue.RadialDiscOrCone(cx, cy + 15, cz, cy + 17, 6.5, 7.5, 0.0, Blocks.MOSS_BLOCK, Blocks.SMOOTH_QUARTZ, Blocks.SEA_LANTERN, accent));
                ops.add(new MonumentBuildQueue.RadialDiscOrCone(cx, cy + 18, cz, cy + 24, 6.0, 2.0, 0.0, Blocks.OAK_LEAVES, accent, Blocks.SEA_LANTERN, glass));
            }
            default -> {
                // 悬浮星盘三环同心雕塑（水/风/地/凋/空）
                ops.add(new MonumentBuildQueue.RadialDiscOrCone(cx, cy + 16, cz, cy + 17, 8.5, 8.5, 6.8, Blocks.SMOOTH_QUARTZ, accent, Blocks.SEA_LANTERN, glass));
                ops.add(new MonumentBuildQueue.RadialDiscOrCone(cx, cy + 21, cz, cy + 22, 6.0, 6.0, 4.4, accent, Blocks.SEA_LANTERN, glass, Blocks.SMOOTH_QUARTZ));
                ops.add(new MonumentBuildQueue.RadialDiscOrCone(cx, cy + 26, cz, cy + 27, 3.2, 3.2, 0.0, Blocks.SEA_LANTERN, accent, AetherBlocks.AETHER_CRYSTAL_BLOCK, glass));
            }
        }
    }

    private GrandMuseumBuilder() {
    }
}
