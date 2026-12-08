package com.annihilation.aether.world;

import net.fabricmc.fabric.api.event.lifecycle.v1.ServerChunkEvents;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.Heightmap;
import net.minecraft.world.World;
import net.minecraft.world.chunk.ChunkSection;
import net.minecraft.world.chunk.WorldChunk;

/**
 * 破碎废土主世界地形生成钩子（《湮灭：重启世界》核心世界观落地）：
 * - 玩家降生的主世界在沙漏裂隙灾变后已高度荒芜并局部撕裂：
 *   1) 地表植被全面枯萎（树叶、野草、花卉消失，保留干枯原木树干确保开局 E0 正常采木不卡关）；
 *   2) 原生草方块/菌丝/灰化土退化为粗泥、砂砾、凝灰岩与贫瘠泥土构成的灾变荒壳；
 *   3) 出生点安全区（26m）外出现蜿蜒的灾变地壳裂沟（深 4~11 格，露出岩层与矿物）；
 *   4) 远离出生点（>64m）的局部震中出现直穿基岩的狭长【破碎虚空裂隙】；
 * - 地下全部原版与模组矿脉、深水区以及 UEG 唯一巨构遗迹保持完整；
 * - 终局搭建【世界环境库还原终端】+【世界基因库复苏终端】后，双环将从基地向外逐环（至 96m）将此破碎世界复原为生机勃勃的正常主世界！
 */
public final class ShatteredOverworldHandler {

    private static final double SPAWN_SAFE_RADIUS_SQ = 26.0 * 26.0;
    private static final double VOID_RIFT_MIN_DIST_SQ = 64.0 * 64.0;

    public static void register() {
        ServerChunkEvents.CHUNK_GENERATE.register(ShatteredOverworldHandler::onChunkGenerate);
    }

    private static void onChunkGenerate(ServerWorld world, WorldChunk chunk) {
        if (world.getRegistryKey() != World.OVERWORLD) {
            return;
        }
        long seed = world.getSeed();
        int chunkStartX = chunk.getPos().getStartX();
        int chunkStartZ = chunk.getPos().getStartZ();
        int bottomY = world.getBottomY();
        int topY = world.getTopY() - 1;
        BlockPos.Mutable m = new BlockPos.Mutable();
        boolean modified = false;

        for (int lx = 0; lx < 16; lx++) {
            int wx = chunkStartX + lx;
            for (int lz = 0; lz < 16; lz++) {
                int wz = chunkStartZ + lz;
                int surfY = chunk.sampleHeightmap(Heightmap.Type.WORLD_SURFACE, lx, lz);
                if (surfY <= bottomY + 4) {
                    continue;
                }
                int scanTop = Math.min(topY, surfY + 4);
                int scanFloor = Math.max(bottomY + 1, surfY - 18);

                // 1. 剥离地表一切活体植被（树叶、野草、花朵、藤蔓等），保留枯死原木树干确保开局 E0 木材可获取
                int solidTopY = scanFloor;
                boolean hitWater = false;
                for (int y = scanTop; y >= scanFloor; y--) {
                    m.set(wx, y, wz);
                    BlockState st = chunk.getBlockState(m);
                    if (st.isAir()) {
                        continue;
                    }
                    if (!st.getFluidState().isEmpty()) {
                        hitWater = true;
                        solidTopY = y;
                        break;
                    }
                    if (isDeadFloraToStrip(st)) {
                        if (setBlockRaw(chunk, lx, y, lz, Blocks.AIR.getDefaultState())) {
                            modified = true;
                        }
                        continue;
                    }
                    if (st.isIn(BlockTags.LOGS)) {
                        // 保留立柱枯木树干，继续向下寻找脚下土壤
                        continue;
                    }
                    solidTopY = y;
                    break;
                }

                // 2. 将生机表土（草方块/灰化土/菌丝/苔藓等）转化为灾变荒壳（粗泥/砂砾/凝灰岩/贫瘠泥土）
                if (!hitWater && solidTopY > bottomY + 4) {
                    m.set(wx, solidTopY, wz);
                    BlockState topState = chunk.getBlockState(m);
                    if (isLushSoil(topState)) {
                        BlockState barren = pickBarrenCrust(wx, wz, seed);
                        if (setBlockRaw(chunk, lx, solidTopY, lz, barren)) {
                            modified = true;
                        }
                        // 极稀疏点缀枯萎灌木增强末世荒芜质感
                        if (hash01(wx * 31 + 7, wz * 37 + 13, seed ^ 0x55AA1234L) < 0.012
                                && chunk.getBlockState(m.set(wx, solidTopY + 1, wz)).isAir()) {
                            if (setBlockRaw(chunk, lx, solidTopY + 1, lz, Blocks.DEAD_BUSH.getDefaultState())) {
                                modified = true;
                            }
                        }
                    }
                }

                // 3. 出生点安全区（半径 26m）外生成灾变地壳裂沟与局部直穿基岩的破碎虚空裂隙
                double distSq = (double) wx * wx + (double) wz * wz;
                if (distSq <= SPAWN_SAFE_RADIUS_SQ || hitWater || solidTopY < 52) {
                    continue;
                }

                double ridge = tectonicRidge(wx, wz, seed);
                if (distSq > VOID_RIFT_MIN_DIST_SQ && ridge > 0.875) {
                    // 狭长破碎虚空裂隙：直穿基岩（直接写 ChunkSection，严格跳过带 BlockEntity 的地牢箱/刷怪笼，绝对杜绝死锁！）
                    for (int y = solidTopY + 1; y >= bottomY; y--) {
                        m.set(wx, y, wz);
                        BlockState cur = chunk.getBlockState(m);
                        if (cur.isAir() || cur.hasBlockEntity()) {
                            continue;
                        }
                        if (!cur.getFluidState().isEmpty()) {
                            if (setBlockRaw(chunk, lx, y, lz, Blocks.DEEPSLATE.getDefaultState())) {
                                modified = true;
                            }
                            continue;
                        }
                        if (setBlockRaw(chunk, lx, y, lz, Blocks.AIR.getDefaultState())) {
                            modified = true;
                        }
                    }
                } else if (distSq > VOID_RIFT_MIN_DIST_SQ && ridge > 0.845) {
                    // 虚空裂隙外缘碎裂深板岩断壁
                    int depth = 4 + (int) Math.round((ridge - 0.845) / 0.03 * 8.0);
                    for (int dy = 0; dy < depth && solidTopY - dy > bottomY + 3; dy++) {
                        int ty = solidTopY - dy;
                        m.set(wx, ty, wz);
                        BlockState cur = chunk.getBlockState(m);
                        if (!cur.getFluidState().isEmpty() || cur.hasBlockEntity()) break;
                        if (setBlockRaw(chunk, lx, ty, lz, Blocks.AIR.getDefaultState())) {
                            modified = true;
                        }
                    }
                    int rimY = Math.max(bottomY + 3, solidTopY - depth);
                    m.set(wx, rimY, wz);
                    BlockState rimCur = chunk.getBlockState(m);
                    if (!rimCur.isAir() && !rimCur.hasBlockEntity()) {
                        Block rimBlock = hash01(wx, wz, seed ^ 0x9911L) < 0.25 ? Blocks.COBBLED_DEEPSLATE : Blocks.TUFF;
                        if (setBlockRaw(chunk, lx, rimY, lz, rimBlock.getDefaultState())) {
                            modified = true;
                        }
                    }
                } else if (ridge > 0.725) {
                    // 地表蜿蜒灾变地壳裂沟（深 3~9 格，破碎地貌极具辨识度且不吞没矿脉）
                    double norm = (ridge - 0.725) / 0.12;
                    int depth = 3 + (int) Math.round(Math.min(1.0, norm) * 6.0);
                    for (int dy = 0; dy < depth && solidTopY - dy > bottomY + 6; dy++) {
                        int ty = solidTopY - dy;
                        m.set(wx, ty, wz);
                        BlockState cur = chunk.getBlockState(m);
                        if (!cur.getFluidState().isEmpty() || cur.hasBlockEntity()) break;
                        if (setBlockRaw(chunk, lx, ty, lz, Blocks.AIR.getDefaultState())) {
                            modified = true;
                        }
                    }
                    int floorY = Math.max(bottomY + 6, solidTopY - depth);
                    m.set(wx, floorY, wz);
                    BlockState floorSt = chunk.getBlockState(m);
                    if (!floorSt.isAir() && floorSt.getFluidState().isEmpty() && !floorSt.hasBlockEntity()) {
                        Block floorB = hash01(wx, wz, seed ^ 0x3377L) < 0.45 ? Blocks.GRAVEL : Blocks.COBBLESTONE;
                        if (setBlockRaw(chunk, lx, floorY, lz, floorB.getDefaultState())) {
                            modified = true;
                        }
                    }
                }
            }
        }
        if (modified) {
            chunk.setNeedsSaving(true);
        }
    }

    /**
     * 区块生成期零死锁直写：直接修改 ChunkSection 调色板并刷新高度图，
     * 严禁触发 WorldChunk.setBlockState -> onStateReplaced -> world.getChunk 重入死锁！
     */
    private static boolean setBlockRaw(WorldChunk chunk, int lx, int y, int lz, BlockState state) {
        int secIdx = chunk.getSectionIndex(y);
        ChunkSection[] sections = chunk.getSectionArray();
        if (secIdx < 0 || secIdx >= sections.length) {
            return false;
        }
        ChunkSection sec = sections[secIdx];
        if (sec == null) {
            return false;
        }
        BlockState prev = sec.getBlockState(lx, y & 15, lz);
        if (prev == state || prev.hasBlockEntity()) {
            return false;
        }
        sec.setBlockState(lx, y & 15, lz, state, false);
        chunk.getHeightmap(Heightmap.Type.WORLD_SURFACE).trackUpdate(lx, y, lz, state);
        chunk.getHeightmap(Heightmap.Type.MOTION_BLOCKING).trackUpdate(lx, y, lz, state);
        chunk.getHeightmap(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES).trackUpdate(lx, y, lz, state);
        chunk.getHeightmap(Heightmap.Type.OCEAN_FLOOR).trackUpdate(lx, y, lz, state);
        return true;
    }

    private static boolean isDeadFloraToStrip(BlockState st) {
        if (st.isIn(BlockTags.LEAVES) || st.isIn(BlockTags.FLOWERS) || st.isIn(BlockTags.SAPLINGS)) {
            return true;
        }
        Block b = st.getBlock();
        return b == Blocks.SHORT_GRASS || b == Blocks.TALL_GRASS
                || b == Blocks.FERN || b == Blocks.LARGE_FERN
                || b == Blocks.VINE || b == Blocks.SUGAR_CANE
                || b == Blocks.SWEET_BERRY_BUSH || b == Blocks.BAMBOO
                || b == Blocks.BAMBOO_SAPLING || b == Blocks.MOSS_CARPET
                || b == Blocks.PINK_PETALS || b == Blocks.AZALEA
                || b == Blocks.FLOWERING_AZALEA || b == Blocks.BIG_DRIPLEAF
                || b == Blocks.SMALL_DRIPLEAF || b == Blocks.SPORE_BLOSSOM
                || b == Blocks.SNOW;
    }

    private static boolean isLushSoil(BlockState st) {
        Block b = st.getBlock();
        return b == Blocks.GRASS_BLOCK || b == Blocks.MYCELIUM || b == Blocks.PODZOL
                || b == Blocks.MOSS_BLOCK || b == Blocks.ROOTED_DIRT;
    }

    private static BlockState pickBarrenCrust(int wx, int wz, long seed) {
        double patch = Math.sin(wx * 0.085 + (seed & 0xFF)) * 0.5
                + Math.cos(wz * 0.085 - ((seed >> 8) & 0xFF)) * 0.5;
        double jitter = hash01(wx, wz, seed ^ 0x2468ACE1L);
        double v = (patch * 0.5 + 0.5) * 0.65 + jitter * 0.35;
        if (v < 0.48) return Blocks.COARSE_DIRT.getDefaultState();
        if (v < 0.68) return Blocks.GRAVEL.getDefaultState();
        if (v < 0.84) return Blocks.TUFF.getDefaultState();
        return Blocks.DIRT.getDefaultState();
    }

    /** 确定性平滑构造裂谷噪声（0~1，高值形成蜿蜒狭长的地质断裂带）。 */
    private static double tectonicRidge(int wx, int wz, long seed) {
        double ox = ((seed & 0x3FFL) - 512) * 0.01;
        double oz = (((seed >> 10) & 0x3FFL) - 512) * 0.01;
        double x = wx * 0.024 + ox;
        double z = wz * 0.024 + oz;
        double warpX = Math.sin(z * 1.35 + x * 0.45) * 1.45;
        double warpZ = Math.cos(x * 1.25 - z * 0.55) * 1.45;
        double w1 = Math.sin((x + warpX) * 1.15 + (z + warpZ) * 0.85);
        double w2 = Math.cos((x - warpZ) * 0.62 - (z + warpX) * 1.08);
        // 绝对值趋近 0 的等值线即为尖锐狭窄的构造裂隙带
        double ridgeA = 1.0 - Math.abs(w1 * 0.65 + w2 * 0.35);
        // 调制包络让裂隙呈间歇段落分布，而非满地图网格
        double mask = 0.5 + 0.5 * Math.sin(wx * 0.0085 - wz * 0.0072 + ox);
        return ridgeA * (0.68 + 0.32 * mask);
    }

    private static double hash01(int x, int z, long seed) {
        long h = (x * 0x9E3779B97F4A7C15L) ^ (z * 0xBF58476D1CE4E5B9L) ^ seed;
        h ^= (h >>> 30);
        h *= 0xBF58476D1CE4E5B9L;
        h ^= (h >>> 27);
        h *= 0x94D049BB133111EBL;
        h ^= (h >>> 31);
        return (h & 0xFFFFFFL) / (double) 0x1000000L;
    }

    private ShatteredOverworldHandler() {
    }
}
