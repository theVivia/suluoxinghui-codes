package com.annihilation.aether;

import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.item.UegOmniWrenchItem;
import com.annihilation.aether.machine.AetherMachineKind;
import com.annihilation.aether.network.ElementVisualPayload;
import com.annihilation.aether.network.MonumentSyncPayload;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherEntities;
import com.annihilation.aether.registry.AetherFluids;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.research.ResearchProgressState;
import com.annihilation.aether.research.ResearchSyncPayload;
import com.annihilation.aether.weapon.AetherChargeHelper;
import com.annihilation.aether.weapon.AnnihilationArmorItem;
import com.annihilation.aether.wire.UegWireSpoolItem;
import com.annihilation.aether.wire.WireNetworkState;
import com.annihilation.aether.wire.WireNetworkSyncPayload;
import com.annihilation.aether.world.AetherWorldgen;
import com.annihilation.aether.world.MonumentBuildQueue;
import com.annihilation.aether.world.UniqueMonumentsState;
import net.fabricmc.fabric.api.entity.event.v1.ServerEntityWorldChangeEvents;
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
        UegWireSpoolItem.initInteractionHook();
        UegOmniWrenchItem.initInteractionHook();

        PayloadTypeRegistry.playS2C().register(ResearchSyncPayload.ID, ResearchSyncPayload.CODEC);
        PayloadTypeRegistry.playS2C().register(ElementVisualPayload.ID, ElementVisualPayload.CODEC);
        PayloadTypeRegistry.playS2C().register(MonumentSyncPayload.ID, MonumentSyncPayload.CODEC);
        PayloadTypeRegistry.playS2C().register(WireNetworkSyncPayload.ID, WireNetworkSyncPayload.CODEC);

        ServerPlayConnectionEvents.JOIN.register((handler, sender, server) -> {
            ServerPlayerEntity player = handler.player;
            ResearchProgressState state = ResearchProgressState.get(player.getServerWorld());
            state.syncTo(player);
            UniqueMonumentsState.get(server).syncTo(player);
            WireNetworkState.get(player.getServerWorld()).syncTo(player, player.getServerWorld());

            if (state.markStarterGranted(player.getUuid())) {
                ItemStack terminal = new ItemStack(AetherBlocks.MACHINES.get(AetherMachineKind.DATA_RESEARCH_TERMINAL));
                ItemStack bootDisc = new ItemStack(AetherItems.POD_BOOT_DISC);
                ItemStack rations = new ItemStack(net.minecraft.item.Items.BREAD, 16);
                if (!player.getInventory().insertStack(terminal)) {
                    player.dropItem(terminal, false);
                }
                if (!player.getInventory().insertStack(bootDisc)) {
                    player.dropItem(bootDisc, false);
                }
                if (!player.getInventory().insertStack(rations)) {
                    player.dropItem(rations, false);
                }
                player.sendMessage(Text.literal("✦ [UEG 休眠舱复苏] 欢迎回到灾变后的破碎主世界！已发放算力终端、启动光盘与 16 份应急口粮")
                        .formatted(Formatting.AQUA, Formatting.BOLD), false);
                player.sendMessage(Text.literal("  放入启动光盘(0耗能,6秒)解锁 E1；按 K 随时查工艺。终局建造环境库+基因库双环即可复原主世界！")
                        .formatted(Formatting.GRAY), false);
            }
        });

        ServerEntityWorldChangeEvents.AFTER_PLAYER_CHANGE_WORLD.register((player, origin, destination) ->
                WireNetworkState.get(destination).syncTo(player, destination));

        ElementReactionEngine.setChargeReceiver(AetherChargeHelper::restorePlayerWeapons);
        ServerTickEvents.END_SERVER_TICK.register(ElementReactionEngine::tick);
        ServerTickEvents.END_SERVER_TICK.register(AnnihilationArmorItem::tickServerPlayers);
        ServerTickEvents.END_SERVER_TICK.register(srv -> {
            UniqueMonumentsState.get(srv).tickServer(srv);
            MonumentBuildQueue.tick(srv);
            WireNetworkState.tickServer(srv);
        });
    }

    public static void postItemGroupsInit() {
        AetherItems.registerCreativeTab();
    }

    private AetherInit() {
    }
}
