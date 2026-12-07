package com.annihilation.aether.client;

import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.UegPrimitives;
import com.annihilation.client.ui.UegTheme;
import net.fabricmc.fabric.api.client.screen.v1.ScreenEvents;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.screen.ingame.AnvilScreen;
import net.minecraft.client.gui.screen.ingame.BlastFurnaceScreen;
import net.minecraft.client.gui.screen.ingame.BrewingStandScreen;
import net.minecraft.client.gui.screen.ingame.CraftingScreen;
import net.minecraft.client.gui.screen.ingame.CreativeInventoryScreen;
import net.minecraft.client.gui.screen.ingame.FurnaceScreen;
import net.minecraft.client.gui.screen.ingame.GenericContainerScreen;
import net.minecraft.client.gui.screen.ingame.HandledScreen;
import net.minecraft.client.gui.screen.ingame.InventoryScreen;
import net.minecraft.client.gui.screen.ingame.SmokerScreen;
import net.minecraft.client.sound.PositionedSoundInstance;
import net.minecraft.text.Text;
import net.minecraft.util.Util;

/**
 * 原版 Minecraft 常用容器 UI 科幻叠层（零 Mixin，通过 Fabric ScreenEvents 挂载）：
 * - 配合 assets/minecraft/textures/gui/container/*.png 的 UEG 深空暗钛重绘底图；
 * - 打开时播放 ui_open_boot.ogg，关闭时播放 ui_close_shut.ogg；
 * - 顶部绘制 UEG 中文铭牌、四角定位括号与低透明全息扫描线，让原版与模组 UI 浑然一体。
 */
public final class VanillaUegOverlay {

    private static final UegTheme VANILLA_THEME = UegTheme.E2_ELECTRIC;

    public static void register() {
        ScreenEvents.AFTER_INIT.register((client, screen, scaledWidth, scaledHeight) -> {
            if (!(screen instanceof HandledScreen<?>)) {
                return;
            }
            if (screen instanceof UegMachineScreen<?> || screen instanceof CreativeInventoryScreen) {
                return;
            }
            String uegTitle = resolveUegTitle(screen);
            if (uegTitle == null) {
                return;
            }

            playUiSound(AetherSounds.UI_OPEN_BOOT, 0.42f, 1.04f);
            final long openMs = Util.getMeasuringTimeMs();
            final int[] dims = resolvePanelDims(screen);

            ScreenEvents.afterRender(screen).register((scr, context, mouseX, mouseY, tickDelta) -> {
                int panelW = dims[0];
                int panelH = dims[1];
                int left = (scr.width - panelW) / 2;
                int top = (scr.height - panelH) / 2;
                long nowMs = Util.getMeasuringTimeMs();
                renderVanillaOverlay(context, client, uegTitle, left, top, panelW, panelH, nowMs - openMs);
            });

            ScreenEvents.remove(screen).register(scr -> playUiSound(AetherSounds.UI_CLOSE_SHUT, 0.35f, 1.0f));
        });
    }

    private static String resolveUegTitle(Screen screen) {
        if (screen instanceof InventoryScreen) return "UEG // 单兵战术终端";
        if (screen instanceof CraftingScreen) return "UEG // 精密蓝图工作台";
        if (screen instanceof FurnaceScreen) return "UEG // 基础热力熔炉";
        if (screen instanceof BlastFurnaceScreen) return "UEG // 高温冶金高炉";
        if (screen instanceof SmokerScreen) return "UEG // 恒温生物烘焙炉";
        if (screen instanceof GenericContainerScreen) return "UEG // 标准物流货舱";
        if (screen instanceof AnvilScreen) return "UEG // 精密结构修整台";
        if (screen instanceof BrewingStandScreen) return "UEG // 生化试剂酿造台";
        return null;
    }

    private static int[] resolvePanelDims(Screen screen) {
        if (screen instanceof GenericContainerScreen gcs) {
            int rows = gcs.getScreenHandler().getRows();
            return new int[]{176, 114 + rows * 18};
        }
        return new int[]{176, 166};
    }

    private static void renderVanillaOverlay(
            DrawContext context, MinecraftClient client, String title,
            int left, int top, int panelW, int panelH, long elapsedMs
    ) {
        if (client.textRenderer == null) {
            return;
        }
        // 1. 顶部 UEG 实体汉字铭牌
        int textW = client.textRenderer.getWidth(title);
        int boxW = Math.min(panelW - 4, Math.max(96, textW + 20));
        int boxH = 13;
        int bx = left + (panelW - boxW) / 2;
        int by = Math.max(2, top - boxH - 2);

        context.fill(bx, by, bx + boxW, by + boxH, VANILLA_THEME.borderDim());
        context.fill(bx + 1, by + 1, bx + boxW - 1, by + boxH - 1, VANILLA_THEME.bgOuter());
        context.fill(bx + 2, by, bx + boxW - 2, by + 1, VANILLA_THEME.accentPrimary());
        context.fill(bx + 2, by + 3, bx + 4, by + boxH - 3, VANILLA_THEME.accentPrimary());
        context.fill(bx + boxW - 4, by + 3, bx + boxW - 2, by + boxH - 3, VANILLA_THEME.accentSecondary());
        context.drawText(client.textRenderer, Text.literal(title), bx + (boxW - textW) / 2, by + 3,
                VANILLA_THEME.textPrimary(), true);

        // 2. 四角定位括号（开机 260ms 内从外侧收缩锁定）
        float boot = Math.min(1.0f, elapsedMs / 260.0f);
        float ease = 1.0f - (1.0f - boot) * (1.0f - boot) * (1.0f - boot);
        int pad = Math.round((1.0f - ease) * 8.0f);
        int bracketCol = boot < 1.0f
                ? VANILLA_THEME.accentSecondary()
                : UegTheme.withAlpha(VANILLA_THEME.accentPrimary(), 0.72f);
        UegPrimitives.drawCornerBrackets(context, left - pad - 1, top - pad - 1,
                panelW + pad * 2 + 2, panelH + pad * 2 + 2, 7, bracketCol);

        // 3. 低透明全息环境扫描线
        int bandH = Math.max(1, panelH - 12);
        int scanY = (int) ((elapsedMs / 36L) % bandH);
        int lineCol = UegTheme.withAlpha(VANILLA_THEME.accentPrimary(), 0.12f);
        context.fill(left + 4, top + 6 + scanY, left + panelW - 4, top + 7 + scanY, lineCol);
    }

    private static void playUiSound(net.minecraft.sound.SoundEvent sound, float volume, float pitch) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc != null && mc.getSoundManager() != null) {
            mc.getSoundManager().play(PositionedSoundInstance.master(sound, pitch, volume));
        }
    }

    private VanillaUegOverlay() {
    }
}
