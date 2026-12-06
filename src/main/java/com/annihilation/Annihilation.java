package com.annihilation;

import com.annihilation.recipe.ModRecipeType;
import com.annihilation.registry.ModBlockEntities;
import com.annihilation.registry.ModBlocks;
import com.annihilation.registry.ModFluids;
import com.annihilation.registry.ModItemGroups;
import com.annihilation.registry.ModItems;
import com.annihilation.network.FissionScramPayload;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerChunkEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import com.annihilation.registry.ModMachines;
import com.annihilation.registry.ModScreenHandlers;
import com.annihilation.world.ModOreFeatures;
import net.fabricmc.api.ModInitializer;
import net.minecraft.util.Identifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * 模组入口。
 *
 * 注册顺序很重要：
 * 1. ModItems  — 物品（含护甲材料、锻造锤）；
 * 2. ModBlocks — 方块与其 BlockItem，并把 BlockItem 追加进材料标签页；
 * 3. ModItemGroups — 创造模式标签页（此时物品列表已确定）；
 * 4. ModOreFeatures — 把 10 个矿物 placed_feature 注入主世界生物群系。
 */
public class Annihilation implements ModInitializer {

    public static final String MOD_ID = "annihilation";

    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

    @Override
    public void onInitialize() {
        ModItems.register();
        ModFluids.register();
        ModBlocks.register();
        ModMachines.register();
        ModBlockEntities.register();
        ModScreenHandlers.register();
        com.annihilation.aether.AetherInit.init();
        ModItemGroups.register();
        com.annihilation.aether.AetherInit.postItemGroupsInit();
        ModOreFeatures.register();
        ModRecipeType.registerRecipeTypes();
        ServerTickEvents.END_SERVER_TICK.register(
                com.annihilation.Block.Machines.ReactorPoisonScheduler::tick);
        ServerTickEvents.END_SERVER_TICK.register(
                com.annihilation.Block.Machines.ReactorSphereClearScheduler::tick);
        ServerChunkEvents.CHUNK_LOAD.register(
                com.annihilation.Block.Machines.ReactorSphereClearScheduler::onChunkLoad);

        PayloadTypeRegistry.playC2S().register(FissionScramPayload.ID, FissionScramPayload.CODEC);
        ServerPlayNetworking.registerGlobalReceiver(FissionScramPayload.ID, (payload, context) -> {
            if (context.player().getWorld().getBlockEntity(payload.pos())
                    instanceof com.annihilation.Block.Machines.Entity.FissionReactorControllerBlockEntity reactor) {
                reactor.toggleEmergencyStop();
            }
        });

        LOGGER.info("Annihilation loaded: {} items, {} blocks",
                ModItems.ITEMS.size(), ModBlocks.registeredCount());
    }

    public static Identifier id(String path) {
        return Identifier.of(MOD_ID, path);
    }
}
