package com.annihilation.aether.world;

import com.annihilation.Annihilation;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherBlocks;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.registry.Registries;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.state.property.Property;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import org.jetbrains.annotations.Nullable;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.zip.GZIPInputStream;

/**
 * 紧凑 GZIP + RLE `.uegstruct` 巨构蓝图流式加载器（v5.6）：
 * - 直接从模组资源 `data/annihilation/monuments/<name>.uegstruct` 读取经过 3D 审图验证的建筑蓝图；
 * - 支持实时 0°/90°/180°/270° 旋转、11 元素动态占位符 (`@accent`/`@glass`/`@core`) 替换；
 * - 以流式游标接入 `MonumentBuildQueue`，每 tick 铺设 6,000 个有效方块，零爆内存、零主线程卡死！
 */
public final class UegStructureLoader {

    public record ChestMarker(int x, int y, int z, int facingOrd, int kind) {
    }

    public record Blueprint(
            int minX, int minY, int minZ,
            int sizeX, int sizeY, int sizeZ,
            String[] palette,
            short[] runVal,
            int[] runLen,
            List<ChestMarker> chests
    ) {
    }

    private static final Map<String, Blueprint> CACHE = new ConcurrentHashMap<>();

    public static @Nullable Blueprint load(String name) {
        return CACHE.computeIfAbsent(name, UegStructureLoader::readFromClasspath);
    }

    private static @Nullable Blueprint readFromClasspath(String name) {
        String path = "/data/annihilation/monuments/" + name + ".uegstruct";
        try (InputStream raw = UegStructureLoader.class.getResourceAsStream(path)) {
            if (raw == null) {
                Annihilation.LOGGER.error("[UEG Monument] Missing blueprint resource: {}", path);
                return null;
            }
            try (DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(raw)))) {
                byte[] magic = in.readNBytes(4);
                if (magic.length != 4 || magic[0] != 'U' || magic[1] != 'E' || magic[2] != 'G' || magic[3] != 'S') {
                    Annihilation.LOGGER.error("[UEG Monument] Invalid magic in {}", path);
                    return null;
                }
                int ver = in.readUnsignedShort();
                if (ver != 1) {
                    Annihilation.LOGGER.error("[UEG Monument] Unsupported blueprint version {} in {}", ver, path);
                    return null;
                }
                int minX = in.readShort();
                int minY = in.readShort();
                int minZ = in.readShort();
                int sizeX = in.readUnsignedShort();
                int sizeY = in.readUnsignedShort();
                int sizeZ = in.readUnsignedShort();

                int palCount = in.readUnsignedShort();
                String[] palette = new String[palCount];
                for (int i = 0; i < palCount; i++) {
                    int slen = in.readUnsignedShort();
                    palette[i] = new String(in.readNBytes(slen), StandardCharsets.UTF_8);
                }

                int runCount = in.readInt();
                short[] runVal = new short[runCount];
                int[] runLen = new int[runCount];
                for (int i = 0; i < runCount; i++) {
                    runVal[i] = in.readShort();
                    runLen[i] = in.readInt();
                }

                int chestCount = in.readUnsignedShort();
                List<ChestMarker> chests = new ArrayList<>(chestCount);
                for (int i = 0; i < chestCount; i++) {
                    int cx = in.readShort();
                    int cy = in.readShort();
                    int cz = in.readShort();
                    int facing = in.readUnsignedByte();
                    int kind = in.readUnsignedByte();
                    chests.add(new ChestMarker(cx, cy, cz, facing, kind));
                }
                return new Blueprint(minX, minY, minZ, sizeX, sizeY, sizeZ, palette, runVal, runLen, chests);
            }
        } catch (Exception e) {
            Annihilation.LOGGER.error("[UEG Monument] Failed to load blueprint {}: {}", path, e.getMessage());
            return null;
        }
    }

    /** 流式 RLE 蓝图原语：按 Y 由底至顶流式展开至世界，自动跳过空气覆写空气，并支持旋转与元素动态换肤！ */
    public static final class BlueprintStreamPrimitive implements MonumentBuildQueue.Primitive {
        private final Blueprint bp;
        private final BlockPos center;
        private final int rot;
        private final BlockState[] resolved;
        private final boolean skipAirRuns;
        private final long sliceArea;

        private int runIdx = 0;
        private int runOff = 0;
        private long flatIdx = 0;
        private boolean done = false;

        public BlueprintStreamPrimitive(Blueprint bp, BlockPos center, int rot,
                                        @Nullable ElementType elementTheme, boolean skipAirRuns) {
            this.bp = bp;
            this.center = center;
            this.rot = rot & 3;
            this.skipAirRuns = skipAirRuns;
            this.sliceArea = (long) bp.sizeX() * (long) bp.sizeZ();
            this.resolved = resolvePalette(bp.palette(), elementTheme, this.rot);
        }

        @Override
        public int step(ServerWorld world, int budget) {
            int used = 0;
            int minYWorld = world.getBottomY();
            int maxYWorld = world.getTopY();
            BlockPos.Mutable m = new BlockPos.Mutable();

            while (used < budget && runIdx < bp.runVal().length) {
                int pIdx = bp.runVal()[runIdx] & 0xFFFF;
                int len = bp.runLen()[runIdx];
                BlockState state = (pIdx < resolved.length) ? resolved[pIdx] : null;

                // null = minecraft:structure_void (建筑外部自然留白)，O(1) 整段跳过绝不破坏外部自然地貌！
                if (state == null) {
                    int rem = len - runOff;
                    flatIdx += rem;
                    runIdx++;
                    runOff = 0;
                    continue;
                }

                boolean isAir = state.isAir();
                if (isAir && skipAirRuns) {
                    int rem = len - runOff;
                    flatIdx += rem;
                    runIdx++;
                    runOff = 0;
                    continue;
                }

                // 处理当前 RLE 段内的建筑实心方块与显式结构空气（强制占有并清空室内自然土石/草木/流体！）
                while (runOff < len && used < budget) {
                    long curFlat = flatIdx;
                    int iy = (int) (curFlat / sliceArea);
                    int remSlice = (int) (curFlat - iy * sliceArea);
                    int iz = remSlice / bp.sizeX();
                    int ix = remSlice - iz * bp.sizeX();

                    int lx = bp.minX() + ix;
                    int ly = bp.minY() + iy;
                    int lz = bp.minZ() + iz;
                    int wy = center.getY() + ly;

                    if (wy >= minYWorld && wy < maxYWorld) {
                        int wx;
                        int wz;
                        switch (rot) {
                            case 1 -> { wx = center.getX() - lz; wz = center.getZ() + lx; }
                            case 2 -> { wx = center.getX() - lx; wz = center.getZ() - lz; }
                            case 3 -> { wx = center.getX() + lz; wz = center.getZ() - lx; }
                            default -> { wx = center.getX() + lx; wz = center.getZ() + lz; }
                        }
                        m.set(wx, wy, wz);
                        BlockState existing = world.getBlockState(m);
                        if (isAir) {
                            // 显式建筑结构空气：只要原世界非纯空气（含水/岩浆/泥土/石头/树木/草丛），一律强制置空！
                            if (!existing.isAir() || !existing.getFluidState().isEmpty()) {
                                world.setBlockState(m, Blocks.AIR.getDefaultState(), Block.NOTIFY_LISTENERS | Block.FORCE_STATE);
                                used++;
                            }
                        } else if (existing != state) {
                            world.setBlockState(m, state, Block.NOTIFY_LISTENERS | Block.FORCE_STATE);
                            used++;
                        }
                    }

                    flatIdx++;
                    runOff++;
                }

                if (runOff >= len) {
                    runIdx++;
                    runOff = 0;
                }
            }

            if (runIdx >= bp.runVal().length) {
                done = true;
            }
            return used;
        }

        @Override
        public boolean isDone() {
            return done;
        }
    }

    /**
     * 精准建筑轮廓贴地地基裙边（取代粗暴的大方块深板岩盒）：
     * - 仅在蓝图 Y=0 地面层存在实心块的正下方（并避开中心地下金库圆域）向下补足抗震玄武岩基座直至落地；
     * - 既保证山地/河岸生成零悬空，又绝不侵入地下双层金库或破坏建筑外围自然山林。
     */
    public static final class FoundationSkirtPrimitive implements MonumentBuildQueue.Primitive {
        private final List<int[]> columns = new ArrayList<>();
        private final BlockPos center;
        private final int rot;
        private final int maxDepth;
        private final BlockState skirtState;
        private int colIdx = 0;

        public FoundationSkirtPrimitive(Blueprint bp, BlockPos center, int rot, int excludeCenterRadius, int maxDepth) {
            this.center = center;
            this.rot = rot & 3;
            this.maxDepth = maxDepth;
            this.skirtState = com.annihilation.aether.registry.UegDecorBlocks.UEG_BASALT_STRUCTURAL_SHOE != null
                    ? com.annihilation.aether.registry.UegDecorBlocks.UEG_BASALT_STRUCTURAL_SHOE.getDefaultState()
                    : Blocks.DEEPSLATE.getDefaultState();

            int targetIy = -bp.minY();
            if (targetIy >= 0 && targetIy < bp.sizeY()) {
                long sliceArea = (long) bp.sizeX() * (long) bp.sizeZ();
                long targetStart = targetIy * sliceArea;
                long targetEnd = targetStart + sliceArea;
                int exclSq = excludeCenterRadius * excludeCenterRadius;

                boolean[] isSolidPal = new boolean[bp.palette().length];
                for (int i = 0; i < bp.palette().length; i++) {
                    String s = bp.palette()[i];
                    isSolidPal[i] = !"minecraft:air".equals(s) && !"minecraft:structure_void".equals(s)
                            && !"minecraft:water".equals(s);
                }

                long cursor = 0;
                for (int r = 0; r < bp.runVal().length && cursor < targetEnd; r++) {
                    int len = bp.runLen()[r];
                    long segEnd = cursor + len;
                    if (segEnd > targetStart) {
                        int pIdx = bp.runVal()[r] & 0xFFFF;
                        if (pIdx < isSolidPal.length && isSolidPal[pIdx]) {
                            long lo = Math.max(cursor, targetStart);
                            long hi = Math.min(segEnd, targetEnd);
                            for (long pos = lo; pos < hi; pos++) {
                                int rem = (int) (pos - targetStart);
                                int iz = rem / bp.sizeX();
                                int ix = rem - iz * bp.sizeX();
                                int lx = bp.minX() + ix;
                                int lz = bp.minZ() + iz;
                                if (lx * lx + lz * lz > exclSq) {
                                    columns.add(new int[]{lx, lz});
                                }
                            }
                        }
                    }
                    cursor = segEnd;
                }
            }
        }

        @Override
        public int step(ServerWorld world, int budget) {
            int used = 0;
            int minYWorld = world.getBottomY();
            BlockPos.Mutable m = new BlockPos.Mutable();
            while (used < budget && colIdx < columns.size()) {
                int[] col = columns.get(colIdx++);
                BlockPos top = rotateOffset(center, col[0], 0, col[1], rot);
                for (int dy = 1; dy <= maxDepth; dy++) {
                    int wy = top.getY() - dy;
                    if (wy < minYWorld) break;
                    m.set(top.getX(), wy, top.getZ());
                    BlockState cur = world.getBlockState(m);
                    if (cur.isSolidBlock(world, m) && cur.getFluidState().isEmpty()) {
                        break;
                    }
                    world.setBlockState(m, skirtState, Block.NOTIFY_LISTENERS);
                    used++;
                }
            }
            return used;
        }

        @Override
        public boolean isDone() {
            return colIdx >= columns.size();
        }
    }

    public static BlockPos rotateOffset(BlockPos center, int lx, int ly, int lz, int rot) {
        return switch (rot & 3) {
            case 1 -> center.add(-lz, ly, lx);
            case 2 -> center.add(-lx, ly, -lz);
            case 3 -> center.add(lz, ly, -lx);
            default -> center.add(lx, ly, lz);
        };
    }

    public static Direction rotateFacing(int facingOrd, int rot) {
        Direction base = switch (facingOrd & 3) {
            case 1 -> Direction.SOUTH;
            case 2 -> Direction.WEST;
            case 3 -> Direction.EAST;
            default -> Direction.NORTH;
        };
        Direction d = base;
        for (int i = 0; i < (rot & 3); i++) {
            d = d.rotateYClockwise();
        }
        return d;
    }

    private static BlockRotation toBlockRotation(int rot) {
        return switch (rot & 3) {
            case 1 -> BlockRotation.CLOCKWISE_90;
            case 2 -> BlockRotation.CLOCKWISE_180;
            case 3 -> BlockRotation.COUNTERCLOCKWISE_90;
            default -> BlockRotation.NONE;
        };
    }

    private static BlockState[] resolvePalette(String[] palette, @Nullable ElementType el, int rot) {
        BlockRotation blockRot = toBlockRotation(rot);
        BlockState[] out = new BlockState[palette.length];
        for (int i = 0; i < palette.length; i++) {
            String raw = palette[i];
            BlockState st;
            if ("minecraft:structure_void".equals(raw)) {
                out[i] = null;
                continue;
            }
            if ("@accent".equals(raw)) {
                st = elementAccentBlock(el).getDefaultState();
            } else if ("@glass".equals(raw)) {
                st = elementGlassBlock(el).getDefaultState();
            } else if ("@core".equals(raw)) {
                Block core = (el != null) ? AetherBlocks.SANCTUM_CORES.get(el) : AetherBlocks.AETHER_ALTAR_CORE;
                out[i] = (core != null ? core : Blocks.SEA_LANTERN).getDefaultState();
                continue;
            } else {
                st = parseBlockState(raw);
            }
            out[i] = (blockRot == BlockRotation.NONE) ? st : st.rotate(blockRot);
        }
        return out;
    }

    private static BlockState parseBlockState(String raw) {
        int br = raw.indexOf('[');
        String baseId = (br >= 0) ? raw.substring(0, br) : raw;
        Identifier id = Identifier.tryParse(baseId);
        Block blk = (id != null) ? Registries.BLOCK.get(id) : Blocks.AIR;
        BlockState st = blk.getDefaultState();
        if (br >= 0 && raw.endsWith("]")) {
            String props = raw.substring(br + 1, raw.length() - 1);
            for (String kv : props.split(",")) {
                int eq = kv.indexOf('=');
                if (eq <= 0) continue;
                String k = kv.substring(0, eq).trim();
                String v = kv.substring(eq + 1).trim();
                Property<?> prop = blk.getStateManager().getProperty(k);
                if (prop != null) {
                    st = applyProperty(st, prop, v);
                }
            }
        }
        return st;
    }

    private static <T extends Comparable<T>> BlockState applyProperty(BlockState st, Property<T> prop, String value) {
        return prop.parse(value).map(parsed -> st.with(prop, parsed)).orElse(st);
    }

    public static Block elementAccentBlock(@Nullable ElementType el) {
        if (el == null) return AetherBlocks.AETHER_CRYSTAL_BLOCK;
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

    public static Block elementGlassBlock(@Nullable ElementType el) {
        if (el == null) return Blocks.CYAN_STAINED_GLASS;
        return switch (el) {
            case PYRO -> Blocks.ORANGE_STAINED_GLASS;
            case CRYO -> Blocks.LIGHT_BLUE_STAINED_GLASS;
            case HYDRO -> Blocks.BLUE_STAINED_GLASS;
            case ELECTRO -> Blocks.YELLOW_STAINED_GLASS;
            case ANEMO -> Blocks.CYAN_STAINED_GLASS;
            case GEO -> Blocks.BROWN_STAINED_GLASS;
            case DENDRO -> Blocks.GREEN_STAINED_GLASS;
            case OPTICO -> Blocks.WHITE_STAINED_GLASS;
            case BIRTHO -> Blocks.LIME_STAINED_GLASS;
            case DEATHO -> Blocks.GRAY_STAINED_GLASS;
            case VOIDO -> Blocks.PURPLE_STAINED_GLASS;
        };
    }

    private UegStructureLoader() {
    }
}
