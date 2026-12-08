package com.annihilation.aether.world;

import com.annihilation.Annihilation;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.registry.UegDecorBlocks;
import net.minecraft.block.Block;
import net.minecraft.block.Blocks;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.Heightmap;
import net.minecraft.world.World;

/**
 * 模组两大世界观正典自定义维度与安全跨维折跃引擎：
 * 1) annihilation:wasteland_remnant —— 【核废土旧世】(E2-E3)：沙漏翻面灾变残骸，高浓度铀/钨/钴/萤石矿脉，坐落 地/凋 两座 169×159 超级分研院；
 * 2) annihilation:aether_realm      —— 【能量界·以太彼岸】(E4-E6)：镜像能量宇宙浮岛星海，坐落全存档唯一的 249×245 双界沙漏总控星港圣殿与 光/空 两座 169×159 超级分研院。
 */
public final class AetherDimensions {

    public static final RegistryKey<World> WASTELAND_REMNANT =
            RegistryKey.of(RegistryKeys.WORLD, Annihilation.id("wasteland_remnant"));

    public static final RegistryKey<World> AETHER_REALM =
            RegistryKey.of(RegistryKeys.WORLD, Annihilation.id("aether_realm"));

    public static void teleportPlayer(ServerPlayerEntity player, RegistryKey<World> targetDim) {
        MinecraftServer server = player.getServer();
        if (server == null) return;

        // 若当前已处于目标维度，自动返回主世界
        RegistryKey<World> destKey = player.getWorld().getRegistryKey().equals(targetDim)
                ? World.OVERWORLD
                : targetDim;
        ServerWorld dest = server.getWorld(destKey);
        if (dest == null) {
            player.sendMessage(Text.literal("⚠ 目标维度尚未加载：" + destKey.getValue()).formatted(Formatting.RED), false);
            return;
        }

        double tx;
        double ty;
        double tz;
        float yaw = 0.0f;

        if (destKey.equals(AETHER_REALM)) {
            // 先确保以太彼岸中心 (0, 96, 0) 的唯一 249×245×171 双界沙漏总控星港圣殿进入流式建造，并安全降落在南侧星海接驳台
            UniqueMonumentsState state = UniqueMonumentsState.get(server);
            state.ensureMonumentBuilt(dest, "devourer_citadel");
            BlockPos dock = new BlockPos(0, 96, 118);
            ensureSafeLandingPad(dest, dock, AetherBlocks.AETHER_REALM_GATE_CONTROLLER);
            tx = dock.getX() + 0.5;
            ty = dock.getY() + 1.1;
            tz = dock.getZ() + 0.5;
            yaw = 180.0f; // 正面朝北仰望 249×245×171 双界沙漏总控星港圣殿！
        } else if (destKey.equals(WASTELAND_REMNANT)) {
            dest.getChunk(0, 0);
            int topY = dest.getTopY(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, 0, 0);
            int safeY = Math.max(66, Math.min(180, topY));
            BlockPos pad = new BlockPos(0, safeY, 0);
            ensureSafeLandingPad(dest, pad, AetherBlocks.WASTELAND_GATE_CONTROLLER);
            tx = pad.getX() + 0.5;
            ty = pad.getY() + 1.1;
            tz = pad.getZ() + 0.5;
        } else {
            BlockPos sp = player.getSpawnPointPosition();
            if (sp == null || !World.OVERWORLD.equals(player.getSpawnPointDimension())) {
                sp = dest.getSpawnPos();
            }
            dest.getChunk(sp.getX() >> 4, sp.getZ() >> 4);
            int topY = Math.max(dest.getTopY(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, sp.getX(), sp.getZ()), sp.getY());
            tx = sp.getX() + 0.5;
            ty = topY + 1.0;
            tz = sp.getZ() + 0.5;
        }

        player.teleport(dest, tx, ty, tz, yaw, 0.0f);
        dest.playSound(null, BlockPos.ofFloored(tx, ty, tz), AetherSounds.AETHER_PULSE, SoundCategory.PLAYERS, 1.4f, 1.25f);
        dest.spawnParticles(ParticleTypes.REVERSE_PORTAL, tx, ty + 1.0, tz, 48, 0.8, 1.0, 0.8, 0.15);

        String dimName = destKey.equals(AETHER_REALM)
                ? "【能量界 · 以太彼岸】— 前方即是全档唯一 249×245 双界沙漏总控星港圣殿（另含 光/空 2 座 169×159 超级分研院，按 K 开星图导航）"
                : (destKey.equals(WASTELAND_REMNANT)
                ? "【核废土旧世】— 3× 铀/钨/钴/萤石富矿带，坐落 地/凋 2 座 169×159 超级分研院（按 K 开星图导航）"
                : "【主世界 · 失落地球】— 分布 火/冰/水/雷/风/木/生 7 座 169×159 超级分研院（按 K 开星图导航）");
        player.sendMessage(Text.literal("✦ 跨维折跃完成 → " + dimName).formatted(Formatting.AQUA, Formatting.BOLD), false);
    }

    private static void ensureSafeLandingPad(ServerWorld world, BlockPos center, Block returnGate) {
        Block deck = UegDecorBlocks.UEG_REINFORCED_DECK != null ? UegDecorBlocks.UEG_REINFORCED_DECK : Blocks.DEEPSLATE_TILES;
        Block rimBlk = UegDecorBlocks.UEG_TITANIUM_PLATING != null ? UegDecorBlocks.UEG_TITANIUM_PLATING : Blocks.POLISHED_DEEPSLATE;
        Block lampBlk = UegDecorBlocks.UEG_FLOOR_GUIDE_LIGHT != null ? UegDecorBlocks.UEG_FLOOR_GUIDE_LIGHT : Blocks.SEA_LANTERN;
        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                boolean rim = Math.abs(dx) == 3 || Math.abs(dz) == 3;
                Block floor = rim ? rimBlk : deck;
                if (Math.abs(dx) == 3 && Math.abs(dz) == 3) {
                    floor = lampBlk;
                }
                world.setBlockState(center.add(dx, 0, dz), floor.getDefaultState(), Block.NOTIFY_LISTENERS);
                for (int dy = 1; dy <= 4; dy++) {
                    world.setBlockState(center.add(dx, dy, dz), Blocks.AIR.getDefaultState(), Block.NOTIFY_LISTENERS | Block.FORCE_STATE);
                }
            }
        }
        // 在接驳台边缘放置一座返程折跃门，确保玩家绝不会滞留异界
        world.setBlockState(center.add(0, 1, 2), returnGate.getDefaultState(), Block.NOTIFY_LISTENERS);
    }

    private AetherDimensions() {
    }
}
