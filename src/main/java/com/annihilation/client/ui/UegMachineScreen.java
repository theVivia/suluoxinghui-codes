package com.annihilation.client.ui;

import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.research.ClientResearchCache;
import com.annihilation.aether.research.MachineRecipeCatalog;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.ingame.HandledScreen;
import net.minecraft.client.sound.PositionedSoundInstance;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.Util;

import java.util.List;

/**
 * 流浪地球 / UEG 风格机器界面通用基类（Minecraft 1.21.1 Fabric）。
 *
 * 自动处理：
 * - 256×256 程序化底图绘制
 * - UEG 全息扫描遮罩开机自检动效（绝不使用 GL Scissor，避免污染世界渲染视口且同步覆盖槽位物品）
 * - 环境低透明扫描线、角标锁定高光与悬停槽位准星
 * - 子类只需覆写 renderUegWidgets() 即可接入所有动态仪表与工艺动画
 */
public abstract class UegMachineScreen<T extends ScreenHandler> extends HandledScreen<T> {

    /** 统一 UEG 遥测数据源接口（所有机器 Screen 共享，支持单路、7 路并行、能量、流体与燃烧遥测） */
    public interface TelemetrySource {
        float progress();
        default float secondaryProgress() { return 0.0f; }
        default float laneProgress(int lane) {
            if (lane == 0) return progress();
            if (lane == 1) return secondaryProgress();
            return 0.0f;
        }
        default float energyRatio() { return 0.0f; }
        default float fluidRatio() { return 0.0f; }
        default float burnRatio() { return 0.0f; }
        default long energyNow() { return 0L; }
        default long energyMax() { return 0L; }
        default int fluidMb() { return 0; }
        default int powerRate() { return 0; }
        default int altitudeY() { return 64; }
        default UegMotion.MachineStatus status() {
            if (progress() > 0.0f || secondaryProgress() > 0.0f || burnRatio() > 0.0f || powerRate() > 0) {
                return UegMotion.MachineStatus.ACTIVE;
            }
            for (int i = 2; i < 7; i++) {
                if (laneProgress(i) > 0.0f) {
                    return UegMotion.MachineStatus.ACTIVE;
                }
            }
            return UegMotion.MachineStatus.IDLE;
        }
        default String format(String template) {
            if (template == null) {
                return "";
            }
            return template
                    .replace("{progress_pct}", String.valueOf(Math.round(progress() * 100)))
                    .replace("{progress_2_pct}", String.valueOf(Math.round(secondaryProgress() * 100)))
                    .replace("{energy_pct}", String.valueOf(Math.round(energyRatio() * 100)))
                    .replace("{energy_now}", String.valueOf(energyNow()))
                    .replace("{energy_max}", String.valueOf(energyMax()))
                    .replace("{fluid_mb}", String.valueOf(fluidMb()))
                    .replace("{burn_pct}", String.valueOf(Math.round(burnRatio() * 100)))
                    .replace("{power_rate}", String.valueOf(powerRate()))
                    .replace("{altitude_y}", String.valueOf(altitudeY()));
        }
    }

    protected final Identifier backgroundTexture;
    protected final UegTheme theme;
    protected final UegMotion motion;
    private boolean bootedOnce = false;
    private long frameNowMs;

    // 右侧可折叠【分槽量化科技蓝图抽屉】状态（单页完整工艺单，清晰标出槽位/数量/流体/耗电）
    private static final int DRAWER_TAB_W = 18;
    private static final int DRAWER_TAB_H = 44;
    private static final int DRAWER_W = 166;
    private static final int CARDS_PER_PAGE = 1;
    private static final int PLAQUE_TOP_OVERHEAD = 18;
    private static final int SCREEN_MARGIN = 4;
    private boolean drawerOpen = false;
    private long drawerAnimStartMs = 0L;
    private int drawerPage = 0;
    private List<MachineRecipeCatalog.RecipeCard> cachedRecipes = List.of();
    private ItemStack hoveredDrawerStack = ItemStack.EMPTY;

    // 响应式视口自适应缩放（GUI Scale 3/4/5 或小窗口下自动居中/缩放，绝不超出屏幕边缘）
    private float uiScale = 1.0f;
    private boolean suppressSuperBackdrop = false;

    protected UegMachineScreen(
            T handler,
            PlayerInventory inventory,
            Text title,
            Identifier backgroundTexture,
            int width,
            int height,
            UegTheme theme,
            UegMotion.Spec motionSpec
    ) {
        super(handler, inventory, title);
        this.backgroundTexture = backgroundTexture;
        this.backgroundWidth = width;
        this.backgroundHeight = height;
        this.theme = theme;
        this.motion = new UegMotion(motionSpec);
    }

    @Override
    protected void init() {
        super.init();
        this.cachedRecipes = MachineRecipeCatalog.recipesFor(resolveMachineId());
        this.drawerPage = 0;
        if (!this.bootedOnce) {
            this.motion.triggerBoot();
            this.bootedOnce = true;
            playUegUiSound(AetherSounds.UI_OPEN_BOOT, 0.45f, 1.0f);
        }
        // UEG 顶栏由程序化底图与遥测组件绘制，隐藏原版左上/背包灰字避免重叠
        this.titleX = -10000;
        this.playerInventoryTitleX = -10000;
        recomputeResponsiveLayout(Util.getMeasuringTimeMs());
    }

    /**
     * 响应式布局引擎：
     * 1) 视口足够时保持 1.0× 原生像素清晰度，抽屉展开仅按需向左平移，避免右侧越界；
     * 2) 高 GUI Scale（如 3/4/Auto）或小窗口下自动等比缩放到视口安全区内，确保铭牌、主机与蓝图抽屉 100% 完整可见且槽位精准可点。
     */
    protected void recomputeResponsiveLayout(long nowMs) {
        boolean hasRecipes = !this.cachedRecipes.isEmpty();
        float slide = hasRecipes ? drawerSlide01(nowMs) : 0.0f;
        int animRightExtra = hasRecipes ? (DRAWER_TAB_W + Math.round((DRAWER_W + 2) * slide)) : 0;
        int needW = this.backgroundWidth + animRightExtra;
        int needH = this.backgroundHeight + PLAQUE_TOP_OVERHEAD;

        float availW = Math.max(120.0f, this.width - SCREEN_MARGIN * 2.0f);
        float availH = Math.max(100.0f, this.height - SCREEN_MARGIN * 2.0f);
        this.uiScale = Math.min(1.0f, Math.min(availW / needW, availH / needH));

        float virtW = this.width / this.uiScale;
        float virtH = this.height / this.uiScale;

        int centeredX = Math.round((virtW - this.backgroundWidth) / 2.0f);
        int maxX = Math.max(SCREEN_MARGIN, Math.round(virtW) - SCREEN_MARGIN - needW);
        this.x = Math.max(SCREEN_MARGIN, Math.min(maxX, centeredX));

        int minY = PLAQUE_TOP_OVERHEAD + SCREEN_MARGIN;
        int idealY = Math.round((virtH - this.backgroundHeight) / 2.0f);
        int maxY = Math.max(minY, Math.round(virtH) - SCREEN_MARGIN - this.backgroundHeight);
        this.y = Math.max(minY, Math.min(maxY, idealY));
    }

    public float uegUiScale() {
        return this.uiScale;
    }

    /** 供 JEI / REI 避让区域使用：返回顶部铭牌与右侧蓝图抽屉的真实屏幕像素边界 [x, y, w, h]。 */
    public int[] getTopPlaqueScreenRect() {
        int vx = this.x;
        int vy = Math.max(0, this.y - PLAQUE_TOP_OVERHEAD);
        return new int[]{
                (int) Math.floor(vx * this.uiScale),
                (int) Math.floor(vy * this.uiScale),
                (int) Math.ceil(this.backgroundWidth * this.uiScale),
                (int) Math.ceil(PLAQUE_TOP_OVERHEAD * this.uiScale)
        };
    }

    public int[] getBlueprintDrawerScreenRect() {
        if (this.cachedRecipes.isEmpty()) {
            return null;
        }
        float slide = drawerSlide01(Util.getMeasuringTimeMs());
        int visW = Math.round(DRAWER_W * slide);
        int vx = this.x + this.backgroundWidth;
        int vy = this.y + 4;
        int vw = (visW > 0 ? visW + 2 : 0) + DRAWER_TAB_W;
        int vh = drawerHeight();
        return new int[]{
                (int) Math.floor(vx * this.uiScale),
                (int) Math.floor(vy * this.uiScale),
                (int) Math.ceil(vw * this.uiScale) + 2,
                (int) Math.ceil(vh * this.uiScale) + 2
        };
    }

    private int toVirtualX(int screenX) {
        return Math.round(screenX / this.uiScale);
    }

    private int toVirtualY(int screenY) {
        return Math.round(screenY / this.uiScale);
    }

    @Override
    public void close() {
        playUegUiSound(AetherSounds.UI_CLOSE_SHUT, 0.35f, 1.0f);
        super.close();
    }

    public net.minecraft.screen.slot.Slot uegFocusedSlot() {
        return this.focusedSlot;
    }

    public ItemStack uegHoveredDrawerStack() {
        return this.hoveredDrawerStack;
    }

    /** 从 58+ 台机器的底图路径自动提取机器 ID（无需逐一改动全部 Screen 子类） */
    protected String resolveMachineId() {
        if (this.backgroundTexture == null) {
            return "";
        }
        String p = this.backgroundTexture.getPath();
        int slash = p.lastIndexOf('/');
        if (slash >= 0) {
            p = p.substring(slash + 1);
        }
        if (p.endsWith(".png")) {
            p = p.substring(0, p.length() - 4);
        }
        return p;
    }

    private static void playUegUiSound(net.minecraft.sound.SoundEvent sound, float volume, float pitch) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc != null && mc.getSoundManager() != null) {
            mc.getSoundManager().play(PositionedSoundInstance.master(sound, pitch, volume));
        }
    }

    private float drawerSlide01(long nowMs) {
        float t = Math.min(1.0f, Math.max(0.0f, (nowMs - this.drawerAnimStartMs) / 180.0f));
        float eased = 1.0f - (1.0f - t) * (1.0f - t) * (1.0f - t);
        return this.drawerOpen ? eased : (1.0f - eased);
    }

    private int drawerHeight() {
        return Math.min(168, this.backgroundHeight - 8);
    }

    private List<MachineRecipeCatalog.RecipeCard> visibleDrawerRecipes() {
        if (ClientResearchCache.isCreativeBypass()) {
            return this.cachedRecipes;
        }
        java.util.ArrayList<MachineRecipeCatalog.RecipeCard> out = new java.util.ArrayList<>();
        for (MachineRecipeCatalog.RecipeCard c : this.cachedRecipes) {
            if (ClientResearchCache.isUnlocked(c.requiredEra(), c.requiredElement())) {
                out.add(c);
            }
        }
        return out;
    }

    private int drawerTotalPages() {
        List<MachineRecipeCatalog.RecipeCard> vis = visibleDrawerRecipes();
        return Math.max(1, (vis.size() + CARDS_PER_PAGE - 1) / CARDS_PER_PAGE);
    }

    @Override
    protected boolean isClickOutsideBounds(double mouseX, double mouseY, int left, int top, int button) {
        if (!this.cachedRecipes.isEmpty()) {
            int tabX = left + this.backgroundWidth;
            int tabY = top + 22;
            if (mouseX >= tabX && mouseX <= tabX + DRAWER_TAB_W + (this.drawerOpen ? DRAWER_W + 4 : 0)
                    && mouseY >= top && mouseY <= top + this.backgroundHeight) {
                return false;
            }
            if (mouseX >= tabX && mouseX <= tabX + DRAWER_TAB_W && mouseY >= tabY && mouseY <= tabY + DRAWER_TAB_H) {
                return false;
            }
        }
        return super.isClickOutsideBounds(mouseX, mouseY, left, top, button);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        long nowMs = Util.getMeasuringTimeMs();
        recomputeResponsiveLayout(nowMs);
        double smx = mouseX / this.uiScale;
        double smy = mouseY / this.uiScale;
        if (button == 0 && !this.cachedRecipes.isEmpty()) {
            int slidePx = Math.round(DRAWER_W * drawerSlide01(nowMs));
            int tabX = this.x + this.backgroundWidth + (slidePx > 0 ? slidePx + 2 : 0);
            int tabY = this.y + 22;
            if (smx >= tabX && smx <= tabX + DRAWER_TAB_W && smy >= tabY && smy <= tabY + DRAWER_TAB_H) {
                this.drawerOpen = !this.drawerOpen;
                this.drawerAnimStartMs = nowMs;
                recomputeResponsiveLayout(nowMs);
                playUegUiSound(AetherSounds.UI_CLICK_BLIP, 0.5f, this.drawerOpen ? 1.15f : 0.9f);
                return true;
            }
            if (this.drawerOpen && slidePx >= DRAWER_W - 4) {
                int dx = this.x + this.backgroundWidth + 2;
                int dy = this.y + 4;
                int dh = drawerHeight();
                int footY = dy + dh - 17;
                // 上一页 ◀
                if (smx >= dx + 6 && smx <= dx + 26 && smy >= footY && smy <= footY + 13) {
                    if (this.drawerPage > 0) {
                        this.drawerPage--;
                        playUegUiSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.05f);
                    }
                    return true;
                }
                // 下一页 ▶
                if (smx >= dx + DRAWER_W - 26 && smx <= dx + DRAWER_W - 6 && smy >= footY && smy <= footY + 13) {
                    if (this.drawerPage + 1 < drawerTotalPages()) {
                        this.drawerPage++;
                        playUegUiSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.15f);
                    }
                    return true;
                }
                if (smx >= dx && smx <= dx + DRAWER_W && smy >= dy && smy <= dy + dh) {
                    return true;
                }
            }
        }
        return super.mouseClicked(smx, smy, button);
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        return super.mouseReleased(mouseX / this.uiScale, mouseY / this.uiScale, button);
    }

    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int button, double deltaX, double deltaY) {
        return super.mouseDragged(
                mouseX / this.uiScale,
                mouseY / this.uiScale,
                button,
                deltaX / this.uiScale,
                deltaY / this.uiScale
        );
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        return super.mouseScrolled(mouseX / this.uiScale, mouseY / this.uiScale, horizontalAmount, verticalAmount);
    }

    private void renderBlueprintDrawer(DrawContext context, int left, int top, int mouseX, int mouseY, long nowMs) {
        this.hoveredDrawerStack = ItemStack.EMPTY;
        if (this.cachedRecipes.isEmpty() || this.textRenderer == null) {
            return;
        }
        float slide = drawerSlide01(nowMs);
        int visW = Math.round(DRAWER_W * slide);
        int dy = top + 4;
        int dh = drawerHeight();
        int dx = left + this.backgroundWidth + 2;

        // 1. 右侧折叠标签按钮 [蓝图]
        int tabX = left + this.backgroundWidth + (visW > 0 ? visW + 2 : 0);
        int tabY = top + 22;
        boolean tabHover = UegPrimitives.isInside(mouseX, mouseY, tabX, tabY, DRAWER_TAB_W, DRAWER_TAB_H);
        context.fill(tabX, tabY, tabX + DRAWER_TAB_W, tabY + DRAWER_TAB_H, this.theme.borderDim());
        context.fill(tabX + 1, tabY + 1, tabX + DRAWER_TAB_W - 1, tabY + DRAWER_TAB_H - 1,
                tabHover ? this.theme.bgSubpanel() : this.theme.bgOuter());
        context.fill(tabX + DRAWER_TAB_W - 2, tabY + 2, tabX + DRAWER_TAB_W - 1, tabY + DRAWER_TAB_H - 2,
                this.drawerOpen ? this.theme.accentSecondary() : this.theme.accentPrimary());
        context.drawText(this.textRenderer, Text.literal("蓝"), tabX + 4, tabY + 8, this.theme.textPrimary(), true);
        context.drawText(this.textRenderer, Text.literal("图"), tabX + 4, tabY + 20, this.theme.textPrimary(), true);
        context.drawText(this.textRenderer, Text.literal(this.drawerOpen ? "◀" : "▶"),
                tabX + 6, tabY + 32, this.theme.accentPrimary(), false);

        if (visW < 18) {
            return;
        }

        // 2. 展开后的蓝图抽屉主体
        context.fill(dx, dy, dx + visW, dy + dh, this.theme.borderDim());
        context.fill(dx + 1, dy + 1, dx + visW - 1, dy + dh - 1, this.theme.bgOuter());
        context.fill(dx + 2, dy, dx + visW - 2, dy + 1, this.theme.accentPrimary());

        if (visW < DRAWER_W - 8) {
            return;
        }

        // 顶栏标题 + 算力破译等级（仅展示已探索/已破译蓝图，严禁翻页剧透未探索内容）
        List<MachineRecipeCatalog.RecipeCard> visibleCards = visibleDrawerRecipes();
        int lockedCount = Math.max(0, this.cachedRecipes.size() - visibleCards.size());
        if (this.drawerPage >= visibleCards.size()) {
            this.drawerPage = Math.max(0, visibleCards.size() - 1);
        }
        String statusStr = ClientResearchCache.isCreativeBypass()
                ? "分槽蓝图 · 创造全解"
                : ("分槽蓝图 · E" + ClientResearchCache.getMaxUnlockedEra()
                + (lockedCount > 0 ? (" | 另有" + lockedCount + "条未探索") : (" | " + ClientResearchCache.unlockedElementCount() + "/11")));
        context.fill(dx + 2, dy + 2, dx + DRAWER_W - 2, dy + 16, this.theme.bgPanel());
        drawFittedDrawerText(context, statusStr, dx + 6, dy + 5, DRAWER_W - 12, this.theme.accentPrimary(), true);

        // 单页完整量化工艺单区域（160 × 129）
        int cy = dy + 19;
        int cardH = dh - 39;
        int innerMaxW = DRAWER_W - 18;
        if (visibleCards.isEmpty()) {
            context.fill(dx + 4, cy, dx + DRAWER_W - 4, cy + cardH, 0xFF6A2828);
            context.fill(dx + 5, cy + 1, dx + DRAWER_W - 5, cy + cardH - 1, 0xFF1A1014);
            context.fill(dx + 5, cy + 1, dx + DRAWER_W - 5, cy + 3, 0xFFE05252);
            drawFittedDrawerText(context, "[未探索蓝图 · 暂不可见]", dx + 9, cy + 16, innerMaxW, 0xFFFF7070, true);
            drawWrappedDrawerText(context, "该设备的工艺蓝图尚未破译，请先在算力终端破译对应纪元与元素芯片。", dx + 9, cy + 36, innerMaxW, 0xFFE8B4B4, 0.86f, 3);
            drawFittedDrawerText(context, "1) 终端 CAT 槽装算力配件", dx + 9, cy + 72, innerMaxW, 0xFFB09A9E, false);
            drawFittedDrawerText(context, "2) I1 槽投入对应时代外壳", dx + 9, cy + 86, innerMaxW, 0xFFB09A9E, false);
        } else if (this.drawerPage >= 0 && this.drawerPage < visibleCards.size()) {
            MachineRecipeCatalog.RecipeCard c = visibleCards.get(this.drawerPage);
            boolean unlocked = true;

            context.fill(dx + 4, cy, dx + DRAWER_W - 4, cy + cardH,
                    unlocked ? this.theme.borderMid() : 0xFF6A2828);
            context.fill(dx + 5, cy + 1, dx + DRAWER_W - 5, cy + cardH - 1,
                    unlocked ? this.theme.bgSubpanel() : 0xFF1A1014);

            if (!unlocked) {
                context.fill(dx + 5, cy + 1, dx + DRAWER_W - 5, cy + 3, 0xFFE05252);
                drawFittedDrawerText(context, "[ENCRYPTED // 蓝图加密]", dx + 9, cy + 14, innerMaxW, 0xFFFF7070, true);
                String req = c.requiredElement() != null
                        ? "需破译 E" + c.requiredEra() + " + " + c.requiredElement().nameZh() + "相圣所芯片"
                        : "需在算力终端破译 E" + c.requiredEra() + " 纪元";
                drawWrappedDrawerText(context, req, dx + 9, cy + 32, innerMaxW, 0xFFE8B4B4, 0.88f, 2);
                drawFittedDrawerText(context, "1) 终端 CAT 槽装对应算力模块", dx + 9, cy + 56, innerMaxW, 0xFFB09A9E, false);
                drawFittedDrawerText(context, "2) I1 槽投入对应时代外壳/芯片", dx + 9, cy + 70, innerMaxW, 0xFFB09A9E, false);
                drawFittedDrawerText(context, "3) 等待演算完成即可全服解锁", dx + 9, cy + 84, innerMaxW, 0xFFB09A9E, false);
            } else {
                // 1) 配方名标题条（自动缩放防溢出，绝不撞右侧蓝图标签）
                context.fill(dx + 5, cy + 1, dx + DRAWER_W - 5, cy + 15, this.theme.bgPanel());
                context.fill(dx + 5, cy + 1, dx + DRAWER_W - 5, cy + 2, this.theme.accentSecondary());
                String head = "E" + c.requiredEra() + " · " + c.title();
                drawFittedDrawerText(context, head, dx + 8, cy + 4, innerMaxW, this.theme.textPrimary(), true);

                int yPos = cy + 18;
                // 2) INPUT 输入区（带槽位角标 + 真图标 + 明确 ×数量 / 不消耗）
                context.drawText(this.textRenderer, Text.literal("▼ 输入 INPUT"), dx + 8, yPos, this.theme.accentPrimary(), false);
                yPos += 10;
                if (c.inputs().isEmpty()) {
                    drawFittedDrawerText(context, "  (无固体输入)", dx + 8, yPos + 2, innerMaxW, this.theme.textSecondary(), false);
                    yPos += 14;
                } else {
                    for (int k = 0; k < Math.min(3, c.inputs().size()); k++) {
                        MachineRecipeCatalog.SlotEntry se = c.inputs().get(k);
                        drawSlotEntryRow(context, se, dx + 8, yPos, mouseX, mouseY, true);
                        yPos += 17;
                    }
                }
                if (!c.fluidIn().isEmpty()) {
                    drawFittedDrawerText(context, "💧 " + c.fluidIn(), dx + 9, yPos, innerMaxW, 0xFF66D9FF, false);
                    yPos += 10;
                }

                // 3) 工艺参数条（耗能/产能速率 + 耗时，自动适配卡片内宽）
                context.fill(dx + 7, yPos, dx + DRAWER_W - 7, yPos + 12, 0x88101C28);
                drawFittedDrawerText(context, c.powerAndTime(), dx + 9, yPos + 2, innerMaxW - 2, 0xFFFFD866, false);
                yPos += 14;

                // 4) OUTPUT 输出区（带槽位角标 + 明确产出数量）
                context.drawText(this.textRenderer, Text.literal("▲ 产出 OUTPUT"), dx + 8, yPos, 0xFF68F0A8, false);
                yPos += 10;
                int noteTopY = cy + cardH - 19;
                if (c.outputs().isEmpty() && c.fluidOut().isEmpty()) {
                    drawFittedDrawerText(context, "  (直接并网输出能源/解锁权限)", dx + 8, yPos + 1, innerMaxW, this.theme.textSecondary(), false);
                    yPos += 12;
                } else {
                    for (int k = 0; k < Math.min(2, c.outputs().size()); k++) {
                        MachineRecipeCatalog.SlotEntry se = c.outputs().get(k);
                        if (yPos + 15 <= noteTopY) {
                            drawSlotEntryRow(context, se, dx + 8, yPos, mouseX, mouseY, false);
                            yPos += 17;
                        }
                    }
                    if (!c.fluidOut().isEmpty() && yPos + 9 <= noteTopY) {
                        drawFittedDrawerText(context, "💧 " + c.fluidOut(), dx + 9, yPos, innerMaxW, 0xFF7CFFE2, false);
                    }
                }

                // 5) 底部工艺提示条（自动折行 + 微缩放，最多 2 行，100% 锁在卡片框内）
                if (!c.note().isEmpty()) {
                    drawWrappedDrawerText(context, c.note(), dx + 8, noteTopY + 1, innerMaxW, this.theme.textSecondary(), 0.78f, 2);
                }
            }
        }

        // 底部翻页栏
        int footY = dy + dh - 17;
        int totalPages = drawerTotalPages();
        context.fill(dx + 6, footY, dx + 26, footY + 13, this.theme.bgPanel());
        context.drawText(this.textRenderer, Text.literal("◀"), dx + 13, footY + 3,
                this.drawerPage > 0 ? this.theme.accentPrimary() : this.theme.borderDim(), false);

        String pageStr = "配方 " + (this.drawerPage + 1) + " / " + totalPages;
        int pw = this.textRenderer.getWidth(pageStr);
        context.drawText(this.textRenderer, Text.literal(pageStr),
                dx + (DRAWER_W - pw) / 2, footY + 3, this.theme.textPrimary(), false);

        context.fill(dx + DRAWER_W - 26, footY, dx + DRAWER_W - 6, footY + 13, this.theme.bgPanel());
        context.drawText(this.textRenderer, Text.literal("▶"), dx + DRAWER_W - 19, footY + 3,
                this.drawerPage + 1 < totalPages ? this.theme.accentPrimary() : this.theme.borderDim(), false);
    }

    /** 单行自适应绘制：宽于 maxW 时先等比缩放（最低 0.76×），仍超宽则精确裁剪，杜绝越界。 */
    private void drawFittedDrawerText(DrawContext context, String text, int x, int y, int maxW, int color, boolean shadow) {
        if (text == null || text.isEmpty() || maxW <= 8) return;
        int w = this.textRenderer.getWidth(text);
        if (w <= maxW) {
            context.drawText(this.textRenderer, Text.literal(text), x, y, color, shadow);
            return;
        }
        float scale = Math.max(0.76f, (float) maxW / (float) w);
        int scaledMaxW = Math.max(8, (int) (maxW / scale));
        String fitted = this.textRenderer.trimToWidth(text, scaledMaxW);
        int yOffset = (int) Math.round((8.0f * (1.0f - scale)) * 0.5f);
        context.getMatrices().push();
        context.getMatrices().translate(x, y + yOffset, 0);
        context.getMatrices().scale(scale, scale, 1.0f);
        context.drawText(this.textRenderer, Text.literal(fitted), 0, 0, color, shadow);
        context.getMatrices().pop();
    }

    /** 多行自适应折行绘制：按缩放后的有效宽度折行，最多渲染 maxLines 行，彻底锁在卡片框内。 */
    private void drawWrappedDrawerText(DrawContext context, String text, int x, int y, int maxW, int color, float scale, int maxLines) {
        if (text == null || text.isEmpty() || maxW <= 8 || maxLines <= 0) return;
        int scaledMaxW = Math.max(16, (int) (maxW / scale));
        List<net.minecraft.text.OrderedText> wrapped = this.textRenderer.wrapLines(Text.literal(text), scaledMaxW);
        int lineStep = Math.max(7, Math.round(9.5f * scale));
        context.getMatrices().push();
        context.getMatrices().translate(x, y, 0);
        context.getMatrices().scale(scale, scale, 1.0f);
        int count = Math.min(maxLines, wrapped.size());
        for (int i = 0; i < count; i++) {
            context.drawText(this.textRenderer, wrapped.get(i), 0, Math.round((i * lineStep) / scale), color, false);
        }
        context.getMatrices().pop();
    }

    private void drawSlotEntryRow(DrawContext context, MachineRecipeCatalog.SlotEntry se,
                                  int x, int y, int mouseX, int mouseY, boolean isInput) {
        ItemStack stack = se.stack();
        if (stack == null || stack.isEmpty()) return;
        // 槽位角标胶囊 [I1] / [CAT] / [O1]
        int tagCol = isInput ? (se.consumed() ? 0xFF1C3A54 : 0xFF1B4A34) : 0xFF284838;
        int tagTextCol = isInput ? (se.consumed() ? 0xFF8CE2FF : 0xFF7BFFB0) : 0xFF8CFFBE;
        String tag = se.slotTag();
        int tagW = Math.max(22, this.textRenderer.getWidth(tag) + 4);
        context.fill(x, y + 2, x + tagW, y + 13, tagCol);
        context.drawText(this.textRenderer, Text.literal(tag), x + 2, y + 4, tagTextCol, false);

        // 真实物品图标
        int ix = x + tagW + 3;
        drawDrawerItem(context, stack, ix, y, mouseX, mouseY);

        // 右侧明确写清：物品名 + ×数量 / (不消耗)
        String qty = se.consumed() ? (" ×" + stack.getCount()) : " 不消耗";
        int qtyColor = se.consumed() ? 0xFFFFFFFF : 0xFF70FF9E;
        int qtyW = this.textRenderer.getWidth(qty);
        int nameX = ix + 19;
        int maxNameW = Math.max(24, (DRAWER_W - 14) - (nameX - (x - 8)) - qtyW - 4);
        String name = this.textRenderer.trimToWidth(stack.getName().getString(), maxNameW);
        context.drawText(this.textRenderer, Text.literal(name), nameX, y + 4, this.theme.textPrimary(), false);
        context.drawText(this.textRenderer, Text.literal(qty), x + DRAWER_W - 16 - qtyW, y + 4, qtyColor, true);
    }

    private void drawDrawerItem(DrawContext context, ItemStack stack, int x, int y, int mouseX, int mouseY) {
        if (stack == null || stack.isEmpty()) {
            return;
        }
        context.fill(x - 1, y - 1, x + 17, y + 17, 0x66101B26);
        context.drawItem(stack, x, y);
        context.drawItemInSlot(this.textRenderer, stack, x, y);
        if (mouseX >= x && mouseX < x + 16 && mouseY >= y && mouseY < y + 16) {
            this.hoveredDrawerStack = stack;
        }
    }

    @Override
    protected void drawBackground(DrawContext context, float delta, int mouseX, int mouseY) {
        int left = this.x;
        int top = this.y;

        boolean hasTex = this.backgroundTexture != null
                && MinecraftClient.getInstance().getResourceManager().getResource(this.backgroundTexture).isPresent();
        if (hasTex) {
            context.drawTexture(this.backgroundTexture, left, top, 0, 0, this.backgroundWidth, this.backgroundHeight);
        } else {
            // 防黑紫贴图兜底：即使热重载瞬间资源未就绪也绘制干净的 UEG 深蓝暗钛面板
            context.fill(left, top, left + this.backgroundWidth, top + this.backgroundHeight, this.theme.borderDim());
            context.fill(left + 1, top + 1, left + this.backgroundWidth - 1, top + this.backgroundHeight - 1, this.theme.bgOuter());
            context.fill(left + 3, top + 3, left + this.backgroundWidth - 3, top + this.backgroundHeight - 3, this.theme.bgPanel());
            context.fill(left + 2, top, left + this.backgroundWidth - 2, top + 1, this.theme.accentPrimary());
        }
        renderChineseTitlePlaque(context, left, top);
        renderUegWidgets(context, left, top, mouseX, mouseY, delta);
        renderAmbientScanline(context, left, top, this.frameNowMs);
    }

    /**
     * 在 UEG 面板顶部正上方绘制实体汉字铭牌框（非手画像素字，直接渲染高清中文字体），
     * 边框、指示条与时代徽章严格对应当前机器的 UegTheme 配色，解决同时代工业机脸盲问题。
     */
    protected void renderChineseTitlePlaque(DrawContext context, int left, int top) {
        if (this.title == null || this.textRenderer == null) {
            return;
        }
        int textW = this.textRenderer.getWidth(this.title);
        int boxW = Math.min(this.backgroundWidth - 4, Math.max(84, textW + 22));
        int boxH = 14;
        int bx = left + (this.backgroundWidth - boxW) / 2;
        int by = Math.max(2, top - boxH - 2);

        // 外框与深色内舱（严格匹配当前 UegTheme 时代色板）
        context.fill(bx, by, bx + boxW, by + boxH, this.theme.borderDim());
        context.fill(bx + 1, by + 1, bx + boxW - 1, by + boxH - 1, this.theme.bgOuter());
        // 顶部 1px 时代主强调条与左右装饰切角块
        context.fill(bx + 2, by, bx + boxW - 2, by + 1, this.theme.accentPrimary());
        context.fill(bx + 2, by + 3, bx + 4, by + boxH - 3, this.theme.accentPrimary());
        context.fill(bx + boxW - 4, by + 3, bx + boxW - 2, by + boxH - 3, this.theme.accentSecondary());
        // 底部与主机框的 2px 连接桥接柱
        int bridgeX = left + this.backgroundWidth / 2;
        context.fill(bridgeX - 10, by + boxH, bridgeX + 10, top, this.theme.borderMid());
        context.fill(bridgeX - 8, by + boxH, bridgeX + 8, top, this.theme.bgPanel());

        // 高清居中实字汉字标题（带微阴影确保清晰可读）
        int tx = bx + (boxW - textW) / 2;
        int ty = by + 3;
        context.drawText(this.textRenderer, this.title, tx, ty, this.theme.textPrimary(), true);
    }

    private void renderBootOverlay(DrawContext context, int left, int top, long nowMs) {
        boolean booting = this.motion.isBooting(nowMs);
        float boot = this.motion.bootProgress(nowMs);
        float flash = this.motion.lockFlashAlpha(nowMs);

        if (!booting && flash <= 0.01f) {
            return;
        }

        context.getMatrices().push();
        try {
            // z = 320f：覆盖 3D 槽位物品与数量文字，但位于原版 Tooltip（z = 400）之下
            context.getMatrices().translate(0.0f, 0.0f, 320.0f);

            if (booting) {
                switch (this.motion.spec().bootMode()) {
                    case SCAN_REVEAL -> {
                        int beamY = top + Math.round(this.backgroundHeight * boot);
                        int shutterTop = Math.max(top + 2, Math.min(top + this.backgroundHeight - 2, beamY));
                        if (shutterTop < top + this.backgroundHeight - 2) {
                            context.fill(
                                    left + 2, shutterTop,
                                    left + this.backgroundWidth - 2, top + this.backgroundHeight - 2,
                                    UegTheme.withAlpha(this.theme.bgOuter(), 0.92f)
                            );
                        }
                        int glowTop = Math.max(top + 2, beamY - 5);
                        if (beamY > glowTop) {
                            context.fill(
                                    left + 4, glowTop,
                                    left + this.backgroundWidth - 4, beamY,
                                    UegTheme.withAlpha(this.theme.accentPrimary(), 0.25f)
                            );
                        }
                        context.fill(
                                left + 4, Math.max(top + 2, beamY - 1),
                                left + this.backgroundWidth - 4, Math.min(top + this.backgroundHeight - 2, beamY + 1),
                                this.theme.accentSecondary()
                        );
                    }
                    case CENTER_EXPAND -> {
                        int midY = top + this.backgroundHeight / 2;
                        int halfH = Math.max(2, Math.round((this.backgroundHeight / 2.0f) * boot));
                        int topEdge = Math.max(top + 2, midY - halfH);
                        int botEdge = Math.min(top + this.backgroundHeight - 2, midY + halfH);
                        int shutterCol = UegTheme.withAlpha(this.theme.bgOuter(), 0.92f);

                        if (topEdge > top + 2) {
                            context.fill(left + 2, top + 2, left + this.backgroundWidth - 2, topEdge, shutterCol);
                            context.fill(left + 4, topEdge, left + this.backgroundWidth - 4, Math.min(botEdge, topEdge + 1), this.theme.accentSecondary());
                        }
                        if (botEdge < top + this.backgroundHeight - 2) {
                            context.fill(left + 2, botEdge, left + this.backgroundWidth - 2, top + this.backgroundHeight - 2, shutterCol);
                            context.fill(left + 4, Math.max(topEdge, botEdge - 1), left + this.backgroundWidth - 4, botEdge, this.theme.accentSecondary());
                        }
                    }
                    case TELEMETRY_LOCK -> {
                        float veilAlpha = Math.max(0.0f, (1.0f - boot) * 0.55f);
                        if (veilAlpha > 0.01f) {
                            context.fill(
                                    left + 2, top + 2,
                                    left + this.backgroundWidth - 2, top + this.backgroundHeight - 2,
                                    UegTheme.withAlpha(this.theme.bgOuter(), veilAlpha)
                            );
                        }
                        int pad = Math.round((1.0f - boot) * 12.0f);
                        UegPrimitives.drawCornerBrackets(
                                context, left - pad, top - pad,
                                this.backgroundWidth + pad * 2, this.backgroundHeight + pad * 2,
                                10, this.theme.accentSecondary()
                        );
                    }
                    case NONE -> {
                    }
                }
            }

            if (flash > 0.01f) {
                UegPrimitives.drawCornerBrackets(
                        context, left, top, this.backgroundWidth, this.backgroundHeight,
                        8, UegTheme.withAlpha(this.theme.accentSecondary(), flash)
                );
            }
        } finally {
            context.getMatrices().pop();
        }
    }

    private void renderAmbientScanline(DrawContext context, int left, int top, long nowMs) {
        int bandTop = top + 22;
        int bandHeight = Math.max(1, this.backgroundHeight - 30);
        int scanY = this.motion.scanlineOffsetY(bandHeight, nowMs);
        if (scanY >= 0) {
            int col = UegTheme.withAlpha(this.theme.accentPrimary(), this.motion.spec().scanlineAlpha());
            int py = bandTop + scanY;
            context.fill(left + 6, py, left + this.backgroundWidth - 6, py + 1, col);
        }
    }

    /** 子类覆写此方法绘制本机器的能量柱、工艺进度、波形与动态遥测读数 */
    protected abstract void renderUegWidgets(
            DrawContext context, int left, int top, int mouseX, int mouseY, float delta
    );

    /** 子类可覆写此方法绘制仪表悬停时的 UEG 科技遥测卡片（默认空实现，不与物品 Tooltip 冲突） */
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
    }

    @Override
    public void renderBackground(DrawContext context, int mouseX, int mouseY, float delta) {
        if (!this.suppressSuperBackdrop) {
            super.renderBackground(context, mouseX, mouseY, delta);
        }
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        long nowMs = Util.getMeasuringTimeMs();
        this.frameNowMs = nowMs;
        recomputeResponsiveLayout(nowMs);

        // 全屏暗幕/模糊背景始终按原生 1:1 视口绘制
        super.renderBackground(context, mouseX, mouseY, delta);

        int smx = toVirtualX(mouseX);
        int smy = toVirtualY(mouseY);
        boolean scaled = this.uiScale < 0.999f;
        boolean booting = this.motion.isBooting(nowMs);

        if (scaled) {
            context.getMatrices().push();
            context.getMatrices().scale(this.uiScale, this.uiScale, 1.0f);
        }
        this.suppressSuperBackdrop = true;
        try {
            super.render(context, smx, smy, delta);

            if (!booting && this.motion.spec().hoverReticleEnabled() && this.focusedSlot != null) {
                context.getMatrices().push();
                try {
                    context.getMatrices().translate(0.0f, 0.0f, 300.0f);
                    UegPrimitives.drawSlotBrackets(
                            context,
                            this.x + this.focusedSlot.x - 1,
                            this.y + this.focusedSlot.y - 1,
                            18,
                            18,
                            this.theme
                    );
                } finally {
                    context.getMatrices().pop();
                }
            }

            renderBootOverlay(context, this.x, this.y, nowMs);
            renderBlueprintDrawer(context, this.x, this.y, smx, smy, nowMs);

            if (!booting && this.hoveredDrawerStack.isEmpty()
                    && this.focusedSlot == null && this.handler.getCursorStack().isEmpty()) {
                renderUegTooltips(context, this.x, this.y, smx, smy);
            }
        } finally {
            this.suppressSuperBackdrop = false;
            if (scaled) {
                context.getMatrices().pop();
            }
        }

        // 物品 Tooltip 与空槽位指引卡按原生 1:1 清晰度绘制在真实鼠标位置
        if (!booting) {
            if (!this.hoveredDrawerStack.isEmpty()) {
                context.drawItemTooltip(this.textRenderer, this.hoveredDrawerStack, mouseX, mouseY);
            } else if (this.focusedSlot != null
                    && !this.focusedSlot.hasStack()
                    && !(this.focusedSlot.inventory instanceof PlayerInventory)
                    && this.handler.getCursorStack().isEmpty()) {
                List<Text> guide = MachineRecipeCatalog.slotGuideFor(resolveMachineId(), this.focusedSlot.getIndex());
                if (!guide.isEmpty()) {
                    UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY,
                            this.width, this.height, this.theme, guide);
                }
            } else if (this.focusedSlot != null) {
                drawMouseoverTooltip(context, mouseX, mouseY);
            }
        }
    }
}
