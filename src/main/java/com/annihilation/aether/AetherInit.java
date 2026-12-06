package com.annihilation.aether;

import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherEntities;
import com.annihilation.aether.registry.AetherFluids;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.weapon.AetherChargeHelper;
import com.annihilation.aether.weapon.AnnihilationArmorItem;
import com.annihilation.aether.world.AetherWorldgen;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;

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
