package com.annihilation.aether.client;

import com.annihilation.aether.client.render.AetherDevourerEntityModel;
import com.annihilation.aether.client.render.AetherDevourerEntityRenderer;
import com.annihilation.aether.client.render.IsotopeWraithEntityModel;
import com.annihilation.aether.client.render.IsotopeWraithEntityRenderer;
import com.annihilation.aether.client.render.PhaseJellyEntityModel;
import com.annihilation.aether.client.render.PhaseJellyEntityRenderer;
import com.annihilation.aether.client.render.PyroclastAutomatonEntityModel;
import com.annihilation.aether.client.render.PyroclastAutomatonEntityRenderer;
import com.annihilation.aether.client.render.SanctumGuardianEntityModel;
import com.annihilation.aether.client.render.SanctumGuardianEntityRenderer;
import com.annihilation.aether.client.render.UegChargingDockBlockEntityRenderer;
import com.annihilation.aether.client.render.VoidspawnEntityModel;
import com.annihilation.aether.client.render.VoidspawnEntityRenderer;
import com.annihilation.aether.network.ElementVisualPayload;
import com.annihilation.aether.network.MonumentSyncPayload;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherEntities;
import com.annihilation.aether.registry.AetherFluids;
import com.annihilation.aether.research.ClientResearchCache;
import com.annihilation.aether.research.ResearchSyncPayload;
import com.annihilation.aether.wire.WireNetworkSyncPayload;
import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.render.fluid.v1.FluidRenderHandlerRegistry;
import net.fabricmc.fabric.api.client.render.fluid.v1.SimpleFluidRenderHandler;
import net.fabricmc.fabric.api.client.rendering.v1.EntityModelLayerRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.client.gui.screen.ingame.HandledScreens;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.block.entity.BlockEntityRendererFactories;
import net.minecraft.client.util.InputUtil;
import org.lwjgl.glfw.GLFW;

public final class AetherClientInit {

    public static void initClient() {
        HandledScreens.register(AetherBlocks.AETHER_MACHINE_SCREEN_HANDLER, AetherMachineUegScreen::new);
        AetherTooltipRegistry.register();
        VanillaUegOverlay.register();
        ElementOverheadRenderer.register();
        WireWorldRenderer.register();
        BlockEntityRendererFactories.register(AetherBlocks.UEG_CHARGING_DOCK_BLOCK_ENTITY, UegChargingDockBlockEntityRenderer::new);

        KeyBinding openTerminalKey = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.annihilation.open_terminal",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_K,
                "category.annihilation.ueg"
        ));
        KeyBinding openTechTreeKey = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.annihilation.open_tech_tree",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_H,
                "category.annihilation.ueg"
        ));
        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (openTerminalKey.wasPressed()) {
                if (client.player != null && client.currentScreen == null) {
                    client.setScreen(new UegPortableTerminalScreen(null));
                }
            }
            while (openTechTreeKey.wasPressed()) {
                if (client.player != null && client.currentScreen == null) {
                    client.setScreen(new UegTechTreeScreen(null));
                }
            }
        });

        ClientPlayNetworking.registerGlobalReceiver(ResearchSyncPayload.ID, (payload, context) ->
                context.client().execute(() -> ClientResearchCache.update(payload.maxUnlockedEra(), payload.elementMask())));
        ClientPlayNetworking.registerGlobalReceiver(ElementVisualPayload.ID, (payload, context) ->
                context.client().execute(() -> ElementOverheadRenderer.handlePayload(payload)));
        ClientPlayNetworking.registerGlobalReceiver(MonumentSyncPayload.ID, (payload, context) ->
                context.client().execute(() -> ClientMonumentCache.update(payload.entries())));
        ClientPlayNetworking.registerGlobalReceiver(WireNetworkSyncPayload.ID, (payload, context) ->
                context.client().execute(() -> ClientWireCache.update(payload.dimensionId(), payload.edges())));
        ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> {
            ClientResearchCache.reset();
            ElementOverheadRenderer.clear();
            ClientMonumentCache.reset();
            ClientWireCache.clear();
            WireWorldRenderer.clear();
        });

        // 4 种现代化工与高维流体半透明着色渲染（液态以太采用原设星钢靛蓝 #63688F）
        FluidRenderHandlerRegistry.INSTANCE.register(
                AetherFluids.LIQUID_AETHER, AetherFluids.FLOWING_LIQUID_AETHER,
                SimpleFluidRenderHandler.coloredWater(0x63688F));
        FluidRenderHandlerRegistry.INSTANCE.register(
                AetherFluids.SULFURIC_ACID, AetherFluids.FLOWING_SULFURIC_ACID,
                SimpleFluidRenderHandler.coloredWater(0xD4E838));
        FluidRenderHandlerRegistry.INSTANCE.register(
                AetherFluids.HYDROFLUORIC_ACID, AetherFluids.FLOWING_HYDROFLUORIC_ACID,
                SimpleFluidRenderHandler.coloredWater(0x78FFE6));
        FluidRenderHandlerRegistry.INSTANCE.register(
                AetherFluids.P507_EXTRACTANT, AetherFluids.FLOWING_P507_EXTRACTANT,
                SimpleFluidRenderHandler.coloredWater(0xFF9E38));

        BlockRenderLayerMap.INSTANCE.putFluids(
                RenderLayer.getTranslucent(),
                AetherFluids.LIQUID_AETHER, AetherFluids.FLOWING_LIQUID_AETHER,
                AetherFluids.SULFURIC_ACID, AetherFluids.FLOWING_SULFURIC_ACID,
                AetherFluids.HYDROFLUORIC_ACID, AetherFluids.FLOWING_HYDROFLUORIC_ACID,
                AetherFluids.P507_EXTRACTANT, AetherFluids.FLOWING_P507_EXTRACTANT
        );

        // 48 种 UEG 建筑与 3D 装饰方块的镂空/半透明渲染层 + 输能中继塔/接线柱/无线供能桩
        BlockRenderLayerMap.INSTANCE.putBlock(AetherBlocks.UEG_POWER_PYLON, RenderLayer.getCutout());
        BlockRenderLayerMap.INSTANCE.putBlock(AetherBlocks.UEG_RELAY_POST, RenderLayer.getCutout());
        BlockRenderLayerMap.INSTANCE.putBlock(AetherBlocks.UEG_WIRELESS_POWER_HUB, RenderLayer.getCutout());
        for (net.minecraft.block.Block b : com.annihilation.aether.registry.UegDecorBlocks.CUTOUT_BLOCKS) {
            BlockRenderLayerMap.INSTANCE.putBlock(b, RenderLayer.getCutout());
        }
        for (net.minecraft.block.Block b : com.annihilation.aether.registry.UegDecorBlocks.TRANSLUCENT_BLOCKS) {
            BlockRenderLayerMap.INSTANCE.putBlock(b, RenderLayer.getTranslucent());
        }

        // 6 大独立建模生物自定义模型层与发光渲染器（含作者原版 373 立方体以太吞噬者 Geo 渲染器）
        EntityModelLayerRegistry.registerModelLayer(VoidspawnEntityModel.LAYER, VoidspawnEntityModel::getTexturedModelData);
        EntityModelLayerRegistry.registerModelLayer(SanctumGuardianEntityModel.LAYER, SanctumGuardianEntityModel::getTexturedModelData);
        EntityModelLayerRegistry.registerModelLayer(AetherDevourerEntityModel.LAYER, AetherDevourerEntityModel::getTexturedModelData);
        EntityModelLayerRegistry.registerModelLayer(PhaseJellyEntityModel.LAYER, PhaseJellyEntityModel::getTexturedModelData);
        EntityModelLayerRegistry.registerModelLayer(PyroclastAutomatonEntityModel.LAYER, PyroclastAutomatonEntityModel::getTexturedModelData);
        EntityModelLayerRegistry.registerModelLayer(IsotopeWraithEntityModel.LAYER, IsotopeWraithEntityModel::getTexturedModelData);

        EntityRendererRegistry.register(AetherEntities.VOIDSPAWN, VoidspawnEntityRenderer::new);
        EntityRendererRegistry.register(AetherEntities.SANCTUM_GUARDIAN, SanctumGuardianEntityRenderer::new);
        EntityRendererRegistry.register(AetherEntities.AETHER_DEVOURER, AetherDevourerEntityRenderer::new);
        EntityRendererRegistry.register(AetherEntities.PHASE_JELLY, PhaseJellyEntityRenderer::new);
        EntityRendererRegistry.register(AetherEntities.PYROCLAST_AUTOMATON, PyroclastAutomatonEntityRenderer::new);
        EntityRendererRegistry.register(AetherEntities.ISOTOPE_WRAITH, IsotopeWraithEntityRenderer::new);
    }

    private AetherClientInit() {
    }
}
