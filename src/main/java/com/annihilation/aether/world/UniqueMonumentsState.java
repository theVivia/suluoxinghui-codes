package com.annihilation.aether.world;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.network.MonumentSyncPayload;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtElement;
import net.minecraft.nbt.NbtList;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.Heightmap;
import net.minecraft.world.PersistentState;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/**
 * 全存档唯一 11+1 座巨构博物馆遗迹持久化状态：
 * - 每个世界严格仅规划与生成 11 座 169×159 元素超级分研院与科学博物馆 + 1 座 249×245 双界沙漏总控星港圣殿；
 * - 主世界 7 座（火/冰/水/雷/风/木/生），核废土旧世 2 座（地/凋），以太彼岸 2 座（光/空）+ 中心唯一终局星港圣殿；
 * - 玩家接近 210 格范围内按需一次性流式完整落成并标记 built=true，绝不重复生成、绝不跨区块切半！
 */
public class UniqueMonumentsState extends PersistentState {

    public static final String STATE_NAME = "annihilation_unique_monuments";

    public static final class MonumentRecord {
        public final String id;
        public final String nameZh;
        public final String dimensionId;
        public int x;
        public int y;
        public int z;
        public boolean built;
        public final int elementOrd; // -1 表示终局双界沙漏圣殿

        public MonumentRecord(String id, String nameZh, String dimensionId, int x, int y, int z, boolean built, int elementOrd) {
            this.id = id;
            this.nameZh = nameZh;
            this.dimensionId = dimensionId;
            this.x = x;
            this.y = y;
            this.z = z;
            this.built = built;
            this.elementOrd = elementOrd;
        }
    }

    private final Map<String, MonumentRecord> records = new LinkedHashMap<>();

    public UniqueMonumentsState() {
    }

    private void initFromSeed(long seed) {
        if (!records.isEmpty()) return;
        Random rng = new Random(seed ^ 0xAE7E2055L);

        // 1) 主世界 7 座 168×160 超级元素分研院综合体（距出生点 780~1680 格环形不重叠分布）
        ElementType[] overworldEls = {
                ElementType.PYRO, ElementType.CRYO, ElementType.HYDRO,
                ElementType.ELECTRO, ElementType.ANEMO, ElementType.DENDRO, ElementType.BIRTHO
        };
        double baseAngle = rng.nextDouble() * Math.PI * 2.0;
        for (int i = 0; i < overworldEls.length; i++) {
            ElementType el = overworldEls[i];
            double ang = baseAngle + (i * (Math.PI * 2.0 / overworldEls.length)) + (rng.nextDouble() - 0.5) * 0.22;
            double dist = 780.0 + rng.nextDouble() * 880.0;
            int mx = (int) Math.round(Math.cos(ang) * dist);
            int mz = (int) Math.round(Math.sin(ang) * dist);
            records.put("sanctum_" + el.id(), new MonumentRecord(
                    "sanctum_" + el.id(),
                    GrandMuseumBuilder.instituteTitleZh(el),
                    World.OVERWORLD.getValue().toString(),
                    mx, 72, mz, false, el.ordinal()
            ));
        }

        // 2) 核废土旧世 2 座 168×160 超级元素分研院综合体（地相、凋相）
        ElementType[] wasteEls = {ElementType.GEO, ElementType.DEATHO};
        int[][] wasteOffsets = {{520, 320}, {-520, -340}};
        for (int i = 0; i < wasteEls.length; i++) {
            ElementType el = wasteEls[i];
            int mx = wasteOffsets[i][0] + rng.nextInt(140) - 70;
            int mz = wasteOffsets[i][1] + rng.nextInt(140) - 70;
            records.put("sanctum_" + el.id(), new MonumentRecord(
                    "sanctum_" + el.id(),
                    GrandMuseumBuilder.instituteTitleZh(el),
                    AetherDimensions.WASTELAND_REMNANT.getValue().toString(),
                    mx, 74, mz, false, el.ordinal()
            ));
        }

        // 3) 能量界·以太彼岸 2 座 168×160 超级元素分研院综合体（光相、空相）
        ElementType[] aetherEls = {ElementType.OPTICO, ElementType.VOIDO};
        int[][] aetherOffsets = {{460, -320}, {-460, -320}};
        for (int i = 0; i < aetherEls.length; i++) {
            ElementType el = aetherEls[i];
            int mx = aetherOffsets[i][0] + rng.nextInt(100) - 50;
            int mz = aetherOffsets[i][1] + rng.nextInt(100) - 50;
            records.put("sanctum_" + el.id(), new MonumentRecord(
                    "sanctum_" + el.id(),
                    GrandMuseumBuilder.instituteTitleZh(el),
                    AetherDimensions.AETHER_REALM.getValue().toString(),
                    mx, 100, mz, false, el.ordinal()
            ));
        }

        // 4) 全存档绝对唯一 249×245×171 双界沙漏总控星港圣殿（以太彼岸中心 0, 96, 0）
        records.put("devourer_citadel", new MonumentRecord(
                "devourer_citadel",
                "★ 双界沙漏总控星港圣殿 (249×245)",
                AetherDimensions.AETHER_REALM.getValue().toString(),
                0, 96, 0, false, -1
        ));
        markDirty();
    }

    public static UniqueMonumentsState get(MinecraftServer server) {
        ServerWorld overworld = server.getOverworld();
        Type<UniqueMonumentsState> type = new Type<>(
                UniqueMonumentsState::new,
                UniqueMonumentsState::fromNbt,
                null
        );
        UniqueMonumentsState st = overworld.getPersistentStateManager().getOrCreate(type, STATE_NAME);
        if (st.records.isEmpty()) {
            st.initFromSeed(overworld.getSeed());
        }
        return st;
    }

    public void tickServer(MinecraftServer server) {
        if (server.getTicks() % 40 != 0) return;
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            ServerWorld world = player.getServerWorld();
            String dimId = world.getRegistryKey().getValue().toString();
            for (MonumentRecord rec : records.values()) {
                if (rec.built || !rec.dimensionId.equals(dimId)) continue;
                double dx = player.getX() - rec.x;
                double dz = player.getZ() - rec.z;
                if (dx * dx + dz * dz <= 210.0 * 210.0) {
                    if (ensureMonumentBuilt(world, rec.id)) {
                        player.sendMessage(Text.literal("★ 星图探测锁定唯一超级巨构：" + rec.nameZh
                                        + " (" + rec.x + ", " + rec.y + ", " + rec.z + ")，正在流式实体化...")
                                .formatted(Formatting.AQUA, Formatting.BOLD), false);
                        syncAll(server);
                    }
                }
            }
        }
    }

    public MonumentRecord findNearestInDimension(ServerWorld world, BlockPos pos, double maxRadius) {
        String dimId = world.getRegistryKey().getValue().toString();
        MonumentRecord best = null;
        double bestDistSq = maxRadius * maxRadius;
        for (MonumentRecord r : records.values()) {
            if (!r.dimensionId.equals(dimId)) continue;
            double dx = pos.getX() - r.x;
            double dz = pos.getZ() - r.z;
            double dSq = dx * dx + dz * dz;
            if (dSq <= bestDistSq) {
                bestDistSq = dSq;
                best = r;
            }
        }
        return best;
    }

    public boolean ensureMonumentBuilt(ServerWorld world, String id) {
        MonumentRecord rec = records.get(id);
        if (rec == null || rec.built) return false;
        if (!world.getRegistryKey().getValue().toString().equals(rec.dimensionId)) return false;

        int buildY = rec.y;
        if (!rec.dimensionId.equals(AetherDimensions.AETHER_REALM.getValue().toString())) {
            world.getChunk(rec.x >> 4, rec.z >> 4);
            int surfaceY = world.getTopY(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, rec.x, rec.z);
            buildY = Math.max(62, Math.min(160, surfaceY));
            rec.y = buildY;
        }
        BlockPos center = new BlockPos(rec.x, buildY, rec.z);
        if (rec.elementOrd < 0) {
            GrandMuseumBuilder.enqueueHourglassNexusCitadel(world, center, false);
        } else {
            GrandMuseumBuilder.enqueueElementInstitute(world, center, ElementType.byOrdinalSafe(rec.elementOrd), false);
        }
        rec.built = true;
        markDirty();
        return true;
    }

    /** 灾后应急恢复：按原坐标重新流式构建整座超级巨构与 Boss 核心（isRestoration=true，不重复刷宝箱） */
    public boolean restoreMonument(ServerWorld world, String id) {
        MonumentRecord rec = records.get(id);
        if (rec == null) return false;
        if (!world.getRegistryKey().getValue().toString().equals(rec.dimensionId)) return false;
        BlockPos center = new BlockPos(rec.x, rec.y, rec.z);
        if (rec.elementOrd < 0) {
            GrandMuseumBuilder.enqueueHourglassNexusCitadel(world, center, true);
        } else {
            GrandMuseumBuilder.enqueueElementInstitute(world, center, ElementType.byOrdinalSafe(rec.elementOrd), true);
        }
        rec.built = true;
        markDirty();
        return true;
    }

    public MonumentSyncPayload toPayload() {
        List<MonumentSyncPayload.Entry> list = new ArrayList<>(records.size());
        for (MonumentRecord r : records.values()) {
            list.add(new MonumentSyncPayload.Entry(r.id, r.nameZh, r.dimensionId, r.x, r.y, r.z, r.built, r.elementOrd));
        }
        return new MonumentSyncPayload(list);
    }

    public void syncTo(ServerPlayerEntity player) {
        ServerPlayNetworking.send(player, toPayload());
    }

    public void syncAll(MinecraftServer server) {
        MonumentSyncPayload payload = toPayload();
        for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
            ServerPlayNetworking.send(p, payload);
        }
    }

    @Override
    public NbtCompound writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registryLookup) {
        NbtList list = new NbtList();
        for (MonumentRecord r : records.values()) {
            NbtCompound c = new NbtCompound();
            c.putString("id", r.id);
            c.putString("name", r.nameZh);
            c.putString("dim", r.dimensionId);
            c.putInt("x", r.x);
            c.putInt("y", r.y);
            c.putInt("z", r.z);
            c.putBoolean("built", r.built);
            c.putInt("el", r.elementOrd);
            list.add(c);
        }
        nbt.put("monuments", list);
        return nbt;
    }

    private static UniqueMonumentsState fromNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup lookup) {
        UniqueMonumentsState st = new UniqueMonumentsState();
        NbtList list = nbt.getList("monuments", NbtElement.COMPOUND_TYPE);
        for (int i = 0; i < list.size(); i++) {
            NbtCompound c = list.getCompound(i);
            String rawName = c.getString("name");
            if (rawName != null) {
                rawName = rawName.replace("(245×245)", "(249×245)").replace("(69×69)", "(249×245)").replace("(37×37)", "(169×159)");
            }
            MonumentRecord rec = new MonumentRecord(
                    c.getString("id"),
                    rawName,
                    c.getString("dim"),
                    c.getInt("x"),
                    c.getInt("y"),
                    c.getInt("z"),
                    c.getBoolean("built"),
                    c.getInt("el")
            );
            st.records.put(rec.id, rec);
        }
        return st;
    }
}
