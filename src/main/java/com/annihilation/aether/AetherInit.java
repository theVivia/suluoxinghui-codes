package com.annihilation.aether;

import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.machine.AetherMachineKind;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherEntities;
import com.annihilation.aether.registry.AetherFluids;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.research.ResearchProgressState;
import com.annihilation.aether.research.ResearchSyncPayload;
import com.annihilation.aether.weapon.AetherChargeHelper;
import com.annihilation.aether.weapon.AnnihilationArmorItem;
import com.annihilation.aether.world.AetherWorldgen;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.item.ItemStack;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

/**
 * 《以太纪元 × 现代重工业》模块总引导入口（由 Annihilation 主类按严格注册时序调用）。
 */
public final class AetherInit {

    public static void init() {
        AetherSounds.register();
        AetherFluids.register();
        AetherEntities.register();
        AetherItems.register();
        AetherBlocks.register();
        AetherWorldgen.register();

        PayloadTypeRegistry.playS2C().register(ResearchSyncPayload.ID, ResearchSyncPayload.CODEC);

        ServerPlayConnectionEvents.JOIN.register((handler, sender, server) -> {
            ServerPlayerEntity player = handler.player;
            ResearchProgressState state = ResearchProgressState.get(player.getServerWorld());
            state.syncTo(player);

            if (state.markStarterGranted(player.getUuid())) {
                ItemStack terminal = new ItemStack(AetherBlocks.MACHINES.get(AetherMachineKind.DATA_RESEARCH_TERMINAL));
                ItemStack bootDisc = new ItemStack(AetherItems.POD_BOOT_DISC);
                if (!player.getInventory().insertStack(terminal)) {
                    player.dropItem(terminal, false);
                }
                if (!player.getInventory().insertStack(bootDisc)) {
                    player.dropItem(bootDisc, false);
                }
                player.sendMessage(Text.literal("✦ [UEG 休眠舱紧急复苏] 已发放基础版【UEG 数据衍化算力终端】与《休眠舱启动光盘》！")
                        .formatted(Formatting.AQUA, Formatting.BOLD), false);
                player.sendMessage(Text.literal("  放置终端并放入启动光盘（0 耗电，6 秒）即可破译 E1 蓝图；打开任意机器右侧 [蓝图] 抽屉可随时查看进度。")
                        .formatted(Formatting.GRAY), false);
            }
        });

        ElementReactionEngine.setChargeReceiver(AetherChargeHelper::restorePlayerWeapons);
        ServerTickEvents.END_SERVER_TICK.register(ElementReactionEngine::tick);
        ServerTickEvents.END_SERVER_TICK.register(AnnihilationArmorItem::tickServerPlayers);
    }

    public static void postItemGroupsInit() {
        AetherItems.registerCreativeTab();
    }

    private AetherInit() {
    }
}
