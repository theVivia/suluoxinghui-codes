package com.annihilation.aether.client;

import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.UegPrimitives;
import com.annihilation.client.ui.UegTheme;
import net.fabricmc.fabric.api.client.screen.v1.ScreenEvents;
import net.fabricmc.fabric.api.client.screen.v1.ScreenKeyboardEvents;
import net.fabricmc.fabric.api.client.screen.v1.Screens;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.DeathScreen;
import net.minecraft.client.gui.screen.GameMenuScreen;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.screen.TitleScreen;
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
import net.minecraft.client.gui.screen.multiplayer.MultiplayerScreen;
import net.minecraft.client.gui.screen.option.GameOptionsScreen;
import net.minecraft.client.gui.screen.option.OptionsScreen;
import net.minecraft.client.gui.screen.world.CreateWorldScreen;
import net.minecraft.client.gui.screen.world.SelectWorldScreen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.client.gui.widget.TextFieldWidget;
import net.minecraft.client.sound.PositionedSoundInstance;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.slot.Slot;
import net.minecraft.text.Text;
import net.minecraft.util.Util;
import org.lwjgl.glfw.GLFW;

/**
 * 原版 Minecraft 全容器 + 全系统界面 UEG 科幻叠层（零 Mixin，通过 Fabric ScreenEvents 挂载）：
 * - 容器界面：配合重绘底图绘制 UEG 顶栏铭牌、四角收缩锁定括号、扫描线与开关音效；
 * - 系统界面（主标题 / 暂停 / 选存档 / 创建世界 / 选项与子设置 / 多人 / 死亡界面）：
 *   顶部绘制极简 UEG-OS 状态条与呼吸心跳灯、四角瞄准括号与低透明扫描线，与重绘暗钛按钮无缝融合。
 */
public final class VanillaUegOverlay {

    private static final UegTheme VANILLA_THEME = UegTheme.E2_ELECTRIC;

    public static void register() {
        ScreenEvents.AFTER_INIT.register((client, screen, scaledWidth, scaledHeight) -> {
            // 1) 为所有容器界面挂载 U(查用途) / R(查来源与配方) 快捷反查；
            // 若已安装 JEI 或 REI，则让位于 JEI/REI 原生 R/U 快捷键（玩家仍可用 K 或 [UEG 终端] 按钮打开随身终端）
            if (screen instanceof HandledScreen<?> handled) {
                boolean hasRecipeViewer = FabricLoader.getInstance().isModLoaded("jei")
                        || FabricLoader.getInstance().isModLoaded("roughlyenoughitems");
                if (!hasRecipeViewer) {
                    ScreenKeyboardEvents.afterKeyPress(screen).register((scr, key, scancode, modifiers) -> {
                        if (scr.getFocused() instanceof TextFieldWidget) {
                            return;
                        }
                        if (key == GLFW.GLFW_KEY_U || key == GLFW.GLFW_KEY_R) {
                            ItemStack hovered = findHoveredItem(client, handled);
                            if (!hovered.isEmpty()) {
                                UegPortableTerminalScreen.openForItem(scr, hovered, key == GLFW.GLFW_KEY_U);
                            }
                        }
                    });
                }
            }

            // 2) 在生存背包与创造背包底部安全区嵌入 [UEG 终端] + [科技树] 双入口按钮（彻底避开右侧药水栏与左侧配方书）
            if (screen instanceof InventoryScreen || screen instanceof CreativeInventoryScreen) {
                boolean isCreative = screen instanceof CreativeInventoryScreen;
                int panelH = isCreative ? 136 : 166;
                int termW = 58;
                int treeW = 50;
                int gap = 4;
                int totalW = termW + gap + treeW;
                int btnH = 16;
                int bx = (scaledWidth - totalW) / 2;
                int by = Math.min(scaledHeight - btnH - 4, (scaledHeight + panelH) / 2 + (isCreative ? 32 : 5));
                Screens.getButtons(screen).add(
                        ButtonWidget.builder(Text.literal("UEG 终端"), b ->
                                client.setScreen(new UegPortableTerminalScreen(screen)))
                                .dimensions(bx, by, termW, btnH)
                                .build()
                );
                Screens.getButtons(screen).add(
                        ButtonWidget.builder(Text.literal("科技树"), b ->
                                client.setScreen(new UegTechTreeScreen(screen)))
                                .dimensions(bx + termW + gap, by, treeW, btnH)
                                .build()
                );
            }

            if (screen instanceof UegMachineScreen<?> || screen instanceof CreativeInventoryScreen) {
                return;
            }
            if (screen instanceof HandledScreen<?>) {
                String containerTitle = resolveContainerTitle(screen);
                if (containerTitle == null) return;
                playUiSound(AetherSounds.UI_OPEN_BOOT, 0.42f, 1.04f);
                final long openMs = Util.getMeasuringTimeMs();
                final int[] dims = resolvePanelDims(screen);

                ScreenEvents.afterRender(screen).register((scr, context, mouseX, mouseY, tickDelta) -> {
                    int panelW = dims[0];
                    int panelH = dims[1];
                    int left = (scr.width - panelW) / 2;
                    int top = (scr.height - panelH) / 2;
                    renderContainerOverlay(context, client, containerTitle, left, top, panelW, panelH,
                            Util.getMeasuringTimeMs() - openMs);
                });
                ScreenEvents.remove(screen).register(scr -> playUiSound(AetherSounds.UI_CLOSE_SHUT, 0.35f, 1.0f));
                return;
            }

            // 全系统菜单界面（主标题 / 暂停 / 选档 / 建档 / 设置 / 多人 / 死亡）
            String sysCode = resolveSystemScreenCode(screen);
            if (sysCode == null) {
                return;
            }
            final boolean isTitle = screen instanceof TitleScreen;
            if (!isTitle) {
                playUiSound(AetherSounds.UI_OPEN_BOOT, 0.35f, 1.08f);
            }
            final long openMs = Util.getMeasuringTimeMs();

            ScreenEvents.afterRender(screen).register((scr, context, mouseX, mouseY, tickDelta) ->
                    renderSystemOverlay(context, client, sysCode, scr.width, scr.height,
                            Util.getMeasuringTimeMs() - openMs, isTitle));
            if (!isTitle) {
                ScreenEvents.remove(screen).register(scr -> playUiSound(AetherSounds.UI_CLOSE_SHUT, 0.28f, 1.0f));
            }
        });
    }

    private static String resolveContainerTitle(Screen screen) {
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

    private static String resolveSystemScreenCode(Screen screen) {
        if (screen instanceof TitleScreen) return "湮灭：以太纪元";
        if (screen instanceof GameMenuScreen) return "UEG // 休眠态暂停控制台";
        if (screen instanceof SelectWorldScreen) return "UEG // 星区档案索引";
        if (screen instanceof CreateWorldScreen) return "UEG // 新星区创世参数";
        if (screen instanceof OptionsScreen || screen instanceof GameOptionsScreen) return "UEG // 终端系统参数";
        if (screen instanceof MultiplayerScreen) return "UEG // 跨星域联机中继";
        if (screen instanceof DeathScreen) return "UEG // 生命体征中断";
        return null;
    }

    private static ItemStack findHoveredItem(MinecraftClient client, HandledScreen<?> screen) {
        if (screen instanceof UegMachineScreen<?> ueg) {
            if (!ueg.uegHoveredDrawerStack().isEmpty()) {
                return ueg.uegHoveredDrawerStack();
            }
            Slot fs = ueg.uegFocusedSlot();
            return fs != null ? fs.getStack() : ItemStack.EMPTY;
        }
        int[] dims = (screen instanceof CreativeInventoryScreen)
                ? new int[]{195, 136}
                : resolvePanelDims(screen);
        int left = (screen.width - dims[0]) / 2;
        int top = (screen.height - dims[1]) / 2;
        double mx = client.mouse.getX() * (double) screen.width / Math.max(1, client.getWindow().getWidth());
        double my = client.mouse.getY() * (double) screen.height / Math.max(1, client.getWindow().getHeight());
        for (Slot slot : screen.getScreenHandler().slots) {
            if (slot.hasStack() && mx >= left + slot.x && mx < left + slot.x + 16
                    && my >= top + slot.y && my < top + slot.y + 16) {
                return slot.getStack();
            }
        }
        return ItemStack.EMPTY;
    }

    private static int[] resolvePanelDims(Screen screen) {
        if (screen instanceof GenericContainerScreen gcs) {
            int rows = gcs.getScreenHandler().getRows();
            return new int[]{176, 114 + rows * 18};
        }
        return new int[]{176, 166};
    }

    private static void renderSystemOverlay(
            DrawContext context, MinecraftClient client, String sysCode,
            int sw, int sh, long elapsedMs, boolean isTitle
    ) {
        if (client.textRenderer == null) return;
        // 1. 顶部极简深空状态栏（不遮挡标题或选项文字）
        int barH = 14;
        context.fill(0, 0, sw, barH, isTitle ? 0x99091018 : 0xAA0A121C);
        context.fill(0, barH - 1, sw, barH, 0x882ED4FF);

        // 左侧心跳指示灯 + UEG-OS 系统代号
        float pulse = 0.55f + 0.45f * (float) Math.sin(elapsedMs / 340.0);
        int ledCol = UegTheme.withAlpha(0xFF4BFFAE, pulse);
        context.fill(6, 4, 11, 9, ledCol);
        context.drawText(client.textRenderer, Text.literal(sysCode), 16, 3, 0xFFD9F4FF, true);

        // 右侧轨道遥测状态
        String rightTag = isTitle ? "ORBITAL LINK // ONLINE" : "UEG TERMINAL ACTIVE";
        int rw = client.textRenderer.getWidth(rightTag);
        context.drawText(client.textRenderer, Text.literal(rightTag), sw - rw - 8, 3, 0xFF66C8E8, false);

        // 2. 四角精致战术瞄准括号
        float boot = Math.min(1.0f, elapsedMs / 240.0f);
        float ease = 1.0f - (1.0f - boot) * (1.0f - boot);
        int margin = 6 + Math.round((1.0f - ease) * 6.0f);
        UegPrimitives.drawCornerBrackets(context, margin, barH + margin,
                sw - margin * 2, sh - barH - margin * 2, 9, 0x992ED4FF);

        // 3. 极淡环境全息扫描线
        int bandH = Math.max(1, sh - barH - 8);
        int scanY = barH + (int) ((elapsedMs / 44L) % bandH);
        context.fill(margin + 2, scanY, sw - margin - 2, scanY + 1, 0x162ED4FF);
    }

    private static void renderContainerOverlay(
            DrawContext context, MinecraftClient client, String title,
            int left, int top, int panelW, int panelH, long elapsedMs
    ) {
        if (client.textRenderer == null) return;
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

        float boot = Math.min(1.0f, elapsedMs / 260.0f);
        float ease = 1.0f - (1.0f - boot) * (1.0f - boot) * (1.0f - boot);
        int pad = Math.round((1.0f - ease) * 8.0f);
        int bracketCol = boot < 1.0f
                ? VANILLA_THEME.accentSecondary()
                : UegTheme.withAlpha(VANILLA_THEME.accentPrimary(), 0.72f);
        UegPrimitives.drawCornerBrackets(context, left - pad - 1, top - pad - 1,
                panelW + pad * 2 + 2, panelH + pad * 2 + 2, 7, bracketCol);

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
