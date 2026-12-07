package com.annihilation.aether.client;

import com.annihilation.Annihilation;
import com.annihilation.aether.core.ElementReaction;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.item.UegLoreLogItem;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.research.ClientResearchCache;
import com.annihilation.aether.research.MachineRecipeCatalog;
import com.annihilation.client.ui.UegPrimitives;
import com.annihilation.client.ui.UegTheme;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.TextFieldWidget;
import net.minecraft.client.sound.PositionedSoundInstance;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.recipe.Ingredient;
import net.minecraft.recipe.Recipe;
import net.minecraft.recipe.RecipeEntry;
import net.minecraft.registry.Registries;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.Util;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * 随身 UEG 信息终端（背包侧边按钮 + 快捷键 K + 容器内悬停物品按 U/R 直达）：
 * 1) 进度：当前破译时代 E0~E6、元素解锁数与下一阶段指引；
 * 2) 机器：30 台核心机器的分槽量化配方单速查；
 * 3) 查物：搜索任意物品，同步反查【如何获得(来源)】与【有什么用(用途)】（扫描原版工作台/熔炉 + 全部模组机器）；
 * 4) 元素：11 平等元素精炼路线 + 55 双元素反应即时查表；
 * 5) 档案：8 份 UEG 宇宙背景故事黑匣子 + 6 大生物生态与核心操作速查。
 */
public class UegPortableTerminalScreen extends Screen {

    private static final int PANEL_W = 356;
    private static final int PANEL_H = 224;
    private static final UegTheme THEME = UegTheme.E2_ELECTRIC;

    private static final String[] TABS = {"进度", "机器", "查物", "元素", "档案"};

    private final @Nullable Screen parent;
    private int activeTab = 0;
    private long openMs;

    // Tab 1: 机器查询
    private final List<MachineRecipeCatalog.MachineSummary> machines = MachineRecipeCatalog.allMachines();
    private int machineScroll = 0;
    private int selectedMachineIdx = 0;
    private int machineRecipePage = 0;

    // Tab 2: 物品来源 & 用途反查
    private TextFieldWidget searchField;
    private final List<Item> allIndexedItems = new ArrayList<>();
    private final List<Item> filteredItems = new ArrayList<>();
    private int itemScroll = 0;
    private @Nullable Item selectedItem = null;
    private final List<LookupEntry> itemSources = new ArrayList<>();
    private final List<LookupEntry> itemUsages = new ArrayList<>();
    private int lookupScroll = 0;

    // Tab 3: 元素与 55 反应
    private ElementType elPrimary = ElementType.PYRO;
    private ElementType elSecondary = ElementType.CRYO;

    // Tab 4: 宇宙背景与黑匣子档案
    private int selectedLoreIdx = 0;

    // 悬停物品提示
    private ItemStack hoveredStack = ItemStack.EMPTY;
    private @Nullable Item hoveredClickableItem = null;

    private record LookupEntry(String sourceLabel, List<ItemStack> inputs, ItemStack result, String extra) {}

    public UegPortableTerminalScreen(@Nullable Screen parent) {
        this(parent, 0, null);
    }

    public UegPortableTerminalScreen(@Nullable Screen parent, int initialTab, @Nullable Item focusItem) {
        super(Text.literal("UEG 随身信息终端"));
        this.parent = parent;
        this.activeTab = Math.max(0, Math.min(TABS.length - 1, initialTab));
        this.selectedItem = focusItem;
    }

    public static void openForItem(@Nullable Screen parent, ItemStack stack) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc == null || stack == null || stack.isEmpty()) return;
        mc.setScreen(new UegPortableTerminalScreen(parent, 2, stack.getItem()));
    }

    @Override
    protected void init() {
        super.init();
        this.openMs = Util.getMeasuringTimeMs();
        playSound(AetherSounds.UI_OPEN_BOOT, 0.45f, 1.05f);

        if (allIndexedItems.isEmpty()) {
            // 优先收录全部本模组物品 + 常见原版工业原料
            List<Item> modList = new ArrayList<>();
            List<Item> vanillaList = new ArrayList<>();
            for (Item item : Registries.ITEM) {
                Identifier id = Registries.ITEM.getId(item);
                if (Annihilation.MOD_ID.equals(id.getNamespace())) {
                    modList.add(item);
                } else {
                    vanillaList.add(item);
                }
            }
            modList.sort(Comparator.comparing(i -> i.getName().getString()));
            allIndexedItems.addAll(modList);
            allIndexedItems.addAll(vanillaList);
        }

        int left = (this.width - PANEL_W) / 2;
        int top = (this.height - PANEL_H) / 2;
        this.searchField = new TextFieldWidget(this.textRenderer, left + 10, top + 34, 118, 16, Text.literal("搜索物品"));
        this.searchField.setPlaceholder(Text.literal("输入名称筛选..."));
        this.searchField.setChangedListener(s -> {
            itemScroll = 0;
            rebuildFilteredItems(s);
        });
        this.addDrawableChild(this.searchField);

        if (this.selectedItem == null && this.client != null && this.client.player != null) {
            ItemStack main = this.client.player.getMainHandStack();
            if (!main.isEmpty()) {
                this.selectedItem = main.getItem();
            }
        }
        rebuildFilteredItems("");
        if (this.selectedItem == null && !filteredItems.isEmpty()) {
            this.selectedItem = filteredItems.get(0);
        }
        if (this.selectedItem != null) {
            rebuildItemLookup(this.selectedItem);
        }
        updateWidgetVisibility();
    }

    private void updateWidgetVisibility() {
        if (this.searchField != null) {
            boolean show = (this.activeTab == 2);
            this.searchField.setVisible(show);
            this.searchField.active = show;
        }
    }

    private void rebuildFilteredItems(String query) {
        filteredItems.clear();
        String q = query == null ? "" : query.trim().toLowerCase(Locale.ROOT);
        for (Item item : allIndexedItems) {
            if (q.isEmpty()) {
                // 默认空搜仅展示模组物品（干净高效）
                if (Annihilation.MOD_ID.equals(Registries.ITEM.getId(item).getNamespace())) {
                    filteredItems.add(item);
                }
            } else {
                String zh = item.getName().getString().toLowerCase(Locale.ROOT);
                String id = Registries.ITEM.getId(item).getPath().toLowerCase(Locale.ROOT);
                if (zh.contains(q) || id.contains(q)) {
                    filteredItems.add(item);
                }
            }
        }
        if (this.selectedItem != null && !filteredItems.contains(this.selectedItem) && q.isEmpty()) {
            filteredItems.add(0, this.selectedItem);
        }
    }

    private void rebuildItemLookup(Item target) {
        itemSources.clear();
        itemUsages.clear();
        lookupScroll = 0;
        if (target == null) return;

        // 1) 扫描全部 MachineRecipeCatalog 机器工艺单
        Set<String> seenSrc = new LinkedHashSet<>();
        Set<String> seenUse = new LinkedHashSet<>();
        for (MachineRecipeCatalog.MachineSummary ms : machines) {
            for (MachineRecipeCatalog.RecipeCard c : MachineRecipeCatalog.recipesFor(ms.id())) {
                List<ItemStack> ins = new ArrayList<>();
                boolean matchesIn = false;
                for (MachineRecipeCatalog.SlotEntry se : c.inputs()) {
                    if (!se.stack().isEmpty()) {
                        ins.add(se.stack());
                        if (se.stack().isOf(target)) matchesIn = true;
                    }
                }
                ItemStack firstOut = c.outputs().isEmpty() ? ItemStack.EMPTY : c.outputs().get(0).stack();
                boolean matchesOut = false;
                for (MachineRecipeCatalog.SlotEntry se : c.outputs()) {
                    if (se.stack().isOf(target)) matchesOut = true;
                }
                String key = ms.id() + ":" + c.title();
                if (matchesOut && seenSrc.add(key)) {
                    itemSources.add(new LookupEntry(ms.nameZh() + " · " + c.title(), ins,
                            firstOut.isEmpty() ? new ItemStack(target) : firstOut, c.powerAndTime()));
                }
                if (matchesIn && seenUse.add(key)) {
                    itemUsages.add(new LookupEntry(ms.nameZh() + " · " + c.title(), ins,
                            firstOut, c.note()));
                }
            }
        }

        // 2) 扫描客户端实时 RecipeManager（全部工作台 / 熔炉 / 模组自定义合成表）
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc != null && mc.world != null) {
            var registries = mc.world.getRegistryManager();
            for (RecipeEntry<?> entry : mc.world.getRecipeManager().values()) {
                Recipe<?> recipe = entry.value();
                ItemStack out = recipe.getResult(registries);
                if (out == null || out.isEmpty()) continue;

                List<ItemStack> sampleInputs = new ArrayList<>();
                boolean usesTarget = false;
                for (Ingredient ing : recipe.getIngredients()) {
                    ItemStack[] matching = ing.getMatchingStacks();
                    if (matching.length > 0) {
                        if (sampleInputs.size() < 4) {
                            sampleInputs.add(matching[0]);
                        }
                        for (ItemStack m : matching) {
                            if (m.isOf(target)) {
                                usesTarget = true;
                                break;
                            }
                        }
                    }
                }
                String rTypeName = formatRecipeType(Registries.RECIPE_TYPE.getId(recipe.getType()));
                if (out.isOf(target) && itemSources.size() < 18) {
                    itemSources.add(new LookupEntry(rTypeName, sampleInputs, out.copy(), ""));
                }
                if (usesTarget && itemUsages.size() < 24) {
                    itemUsages.add(new LookupEntry(rTypeName, sampleInputs, out.copy(), ""));
                }
            }
        }
    }

    private static String formatRecipeType(@Nullable Identifier typeId) {
        if (typeId == null) return "合成";
        String path = typeId.getPath();
        return switch (path) {
            case "crafting" -> "工作台合成";
            case "smelting" -> "熔炉烧炼";
            case "blasting" -> "高炉冶炼";
            case "smoking" -> "烟熏炉";
            case "smithing" -> "锻造台";
            case "stonecutting" -> "切石机";
            default -> {
                if (path.startsWith("alloy_smelter")) yield "合金冶炼炉";
                if (path.startsWith("crusher")) yield "工业粉碎机";
                if (path.startsWith("plate_press")) yield "金属压板机";
                if (path.startsWith("gear_cutter")) yield "精密切齿机";
                if (path.startsWith("coil_former")) yield "电磁绕线机";
                if (path.startsWith("electric_furnace")) yield "工业电炉";
                if (path.equals("centrifuge")) yield "工业离心机";
                if (path.equals("fuel_assembler")) yield "燃料组装机";
                yield path;
            }
        };
    }

    @Override
    public void close() {
        playSound(AetherSounds.UI_CLOSE_SHUT, 0.35f, 1.0f);
        if (this.client != null) {
            this.client.setScreen(this.parent);
        }
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    @Override
    public void renderBackground(DrawContext context, int mouseX, int mouseY, float delta) {
        // 阻止 MC 1.21.1 Screen.render() 二次绘制原版/网格背景盖住终端面板
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        this.hoveredStack = ItemStack.EMPTY;
        this.hoveredClickableItem = null;
        // 单层深空半透明暗幕（清晰无模糊，绝不盖住前景终端）
        context.fill(0, 0, this.width, this.height, 0xB8050A12);

        int left = (this.width - PANEL_W) / 2;
        int top = (this.height - PANEL_H) / 2;

        // 外框与深空主面板
        context.fill(left, top, left + PANEL_W, top + PANEL_H, THEME.borderDim());
        context.fill(left + 1, top + 1, left + PANEL_W - 1, top + PANEL_H - 1, THEME.bgOuter());
        context.fill(left + 2, top, left + PANEL_W - 2, top + 2, THEME.accentPrimary());
        UegPrimitives.drawCornerBrackets(context, left - 2, top - 2, PANEL_W + 4, PANEL_H + 4, 8, THEME.accentSecondary());

        // 顶栏标题 + 5 页签
        context.fill(left + 2, top + 2, left + PANEL_W - 2, top + 26, THEME.bgPanel());
        context.drawText(this.textRenderer, Text.literal("UEG 随身信息终端"), left + 10, top + 10, THEME.accentPrimary(), true);

        int tabX = left + 112;
        for (int i = 0; i < TABS.length; i++) {
            int bx = tabX + i * 44;
            boolean sel = (i == activeTab);
            boolean hov = UegPrimitives.isInside(mouseX, mouseY, bx, top + 5, 41, 18);
            context.fill(bx, top + 5, bx + 41, top + 23, sel ? THEME.accentPrimary() : (hov ? THEME.borderMid() : THEME.borderDim()));
            context.fill(bx + 1, top + 6, bx + 40, top + 22, sel ? 0xFF14344B : THEME.bgSubpanel());
            int tw = this.textRenderer.getWidth(TABS[i]);
            context.drawText(this.textRenderer, Text.literal(TABS[i]), bx + (41 - tw) / 2, top + 10,
                    sel ? 0xFFFFFFFF : THEME.textSecondary(), sel);
        }
        // 右上关闭 [×]
        int closeX = left + PANEL_W - 20;
        boolean closeHov = UegPrimitives.isInside(mouseX, mouseY, closeX, top + 5, 15, 16);
        context.fill(closeX, top + 5, closeX + 15, top + 21, closeHov ? 0xFF8C2D2D : THEME.borderDim());
        context.drawText(this.textRenderer, Text.literal("×"), closeX + 5, top + 9, 0xFFFFB0B0, false);

        // 内容区
        switch (activeTab) {
            case 0 -> renderProgressTab(context, left, top);
            case 1 -> renderMachinesTab(context, left, top, mouseX, mouseY);
            case 2 -> renderItemLookupTab(context, left, top, mouseX, mouseY);
            case 3 -> renderElementsTab(context, left, top, mouseX, mouseY);
            case 4 -> renderLoreTab(context, left, top, mouseX, mouseY);
        }

        // 低透明扫描线
        long elapsed = Util.getMeasuringTimeMs() - openMs;
        int scanY = top + 28 + (int) ((elapsed / 42L) % (PANEL_H - 34));
        context.fill(left + 4, scanY, left + PANEL_W - 4, scanY + 1, 0x162ED4FF);

        super.render(context, mouseX, mouseY, delta);

        if (!this.hoveredStack.isEmpty()) {
            context.drawItemTooltip(this.textRenderer, this.hoveredStack, mouseX, mouseY);
        }
    }

    /* ---------- Tab 0: 进度总览与操作速查 ---------- */
    private void renderProgressTab(DrawContext ctx, int left, int top) {
        int x = left + 12;
        int y = top + 34;
        int era = ClientResearchCache.getMaxUnlockedEra();
        int elCnt = ClientResearchCache.unlockedElementCount();
        boolean creative = ClientResearchCache.isCreativeBypass();

        ctx.fill(x, y, left + PANEL_W - 12, y + 48, THEME.bgSubpanel());
        ctx.drawText(this.textRenderer, Text.literal("当前破译进度：E" + era + " / E6" + (creative ? "  (创造全解)" : "")),
                x + 8, y + 8, THEME.accentSecondary(), true);
        ctx.drawText(this.textRenderer, Text.literal("11 平等元素破译：" + elCnt + " / 11  |  下一目标：" + nextEraGoal(era)),
                x + 8, y + 22, THEME.textPrimary(), false);

        // 7 时代进度条
        for (int e = 0; e <= 6; e++) {
            int bx = x + 8 + e * 46;
            boolean ok = creative || e <= era;
            ctx.fill(bx, y + 35, bx + 42, y + 43, ok ? THEME.accentPrimary() : THEME.borderDim());
            ctx.drawText(this.textRenderer, Text.literal("E" + e), bx + 15, y + 35, ok ? 0xFF06131E : THEME.textSecondary(), false);
        }

        // 核心机制 6 条极简速查卡
        int gy = y + 58;
        ctx.fill(x, gy, left + PANEL_W - 12, top + PANEL_H - 12, THEME.bgSubpanel());
        ctx.drawText(this.textRenderer, Text.literal("核心操作速查"), x + 8, gy + 7, THEME.accentPrimary(), true);
        String[] tips = {
                "1. 快捷查物：任意界面悬停物品按 U 查用途 / 按 R 查来源，按 K 随时开终端",
                "2. 算力破译：放终端投入启动光盘(0耗电)解 E1；CAT槽装 Mk.I~IV 配件解 E2~E6",
                "3. 管道操作：空手普通右键看实时电量/流率；空手潜行右键切 [自动/抽取/断开]",
                "4. E2 核裂变：做雷纹外壳即可建核裂变电站；乏燃料棒酸浸+萃取可再生浓缩铀与凋相",
                "5. 元素平等：EP 塔按群系平等抽取全部 11 元素，水(1×)/冷却液(2×)/液态以太(4×)",
                "6. 避坑警示：木/生/凋进电炉会变废灰(需冻干机)；以太塔断冷却会刷噬元生物"
        };
        for (int i = 0; i < tips.length; i++) {
            ctx.drawText(this.textRenderer, Text.literal(tips[i]), x + 8, gy + 22 + i * 16, THEME.textPrimary(), false);
        }
    }

    private static String nextEraGoal(int era) {
        return switch (era) {
            case 0 -> "将休眠舱启动光盘放入算力终端，破译 E1";
            case 1 -> "冶炼钢外壳与雷纹合金，装算力配件 Mk.I 破译 E2 核电";
            case 2 -> "建核裂变与制酸/酸浸产线，装 Mk.II 破译 E3 聚变与元素";
            case 3 -> "建托卡马克聚变堆与 EP 捕集塔，装 Mk.III 破译 E4 以太";
            case 4 -> "高空捕集反物质并虹吸以太，装 Mk.IV 破译 E5-E6 终局";
            default -> "压制湮灭奇点，击败以太吞噬者并封堵双界连接点";
        };
    }

    /* ---------- Tab 1: 机器分槽量化配方查询 ---------- */
    private void renderMachinesTab(DrawContext ctx, int left, int top, int mouseX, int mouseY) {
        int listX = left + 10;
        int listY = top + 34;
        int listW = 136;
        int rowH = 15;
        int visible = 11;

        ctx.fill(listX, listY, listX + listW, top + PANEL_H - 12, THEME.bgSubpanel());
        for (int i = 0; i < visible; i++) {
            int idx = machineScroll + i;
            if (idx >= machines.size()) break;
            MachineRecipeCatalog.MachineSummary ms = machines.get(idx);
            int ry = listY + 3 + i * rowH;
            boolean sel = (idx == selectedMachineIdx);
            boolean hov = UegPrimitives.isInside(mouseX, mouseY, listX + 2, ry, listW - 4, rowH - 1);
            if (sel || hov) {
                ctx.fill(listX + 2, ry, listX + listW - 2, ry + rowH - 1, sel ? 0xFF17405C : 0xFF122638);
            }
            String txt = "E" + ms.era() + " " + ms.nameZh();
            ctx.drawText(this.textRenderer, Text.literal(this.textRenderer.trimToWidth(txt, listW - 8)),
                    listX + 5, ry + 3, sel ? 0xFFFFFFFF : THEME.textPrimary(), false);
        }

        // 右侧分槽量化工艺单
        int rx = listX + listW + 8;
        int rw = PANEL_W - (rx - left) - 10;
        int rh = PANEL_H - 46;
        ctx.fill(rx, listY, rx + rw, listY + rh, THEME.bgSubpanel());

        MachineRecipeCatalog.MachineSummary cur = machines.get(Math.min(selectedMachineIdx, machines.size() - 1));
        List<MachineRecipeCatalog.RecipeCard> cards = MachineRecipeCatalog.recipesFor(cur.id());
        ctx.fill(rx, listY, rx + rw, listY + 16, THEME.bgPanel());
        ctx.drawText(this.textRenderer, Text.literal(cur.nameZh() + "（点图标可反查用途）"), rx + 6, listY + 4, THEME.accentPrimary(), true);

        if (cards.isEmpty()) {
            ctx.drawText(this.textRenderer, Text.literal("暂无登记配方"), rx + 8, listY + 26, THEME.textSecondary(), false);
            return;
        }
        machineRecipePage = Math.max(0, Math.min(cards.size() - 1, machineRecipePage));
        MachineRecipeCatalog.RecipeCard c = cards.get(machineRecipePage);
        boolean unlocked = ClientResearchCache.isUnlocked(c.requiredEra(), c.requiredElement());

        if (!unlocked) {
            ctx.drawText(this.textRenderer, Text.literal("[加密] 需在算力终端破译 E" + c.requiredEra()),
                    rx + 10, listY + 32, 0xFFFF7878, true);
        } else {
            int y = listY + 22;
            ctx.drawText(this.textRenderer, Text.literal("E" + c.requiredEra() + " · " + c.title()), rx + 8, y, THEME.textPrimary(), true);
            y += 14;
            ctx.drawText(this.textRenderer, Text.literal("▼ 输入"), rx + 8, y, THEME.accentPrimary(), false);
            y += 10;
            for (MachineRecipeCatalog.SlotEntry se : c.inputs()) {
                drawEntryRow(ctx, se, rx + 8, y, rw - 16, mouseX, mouseY, true);
                y += 18;
            }
            if (!c.fluidIn().isEmpty()) {
                ctx.drawText(this.textRenderer, Text.literal("💧 " + c.fluidIn()), rx + 10, y, 0xFF66D9FF, false);
                y += 11;
            }
            ctx.fill(rx + 6, y, rx + rw - 6, y + 12, 0x88101C28);
            ctx.drawText(this.textRenderer, Text.literal(c.powerAndTime()), rx + 9, y + 2, 0xFFFFD866, false);
            y += 15;
            ctx.drawText(this.textRenderer, Text.literal("▲ 产出"), rx + 8, y, 0xFF68F0A8, false);
            y += 10;
            for (MachineRecipeCatalog.SlotEntry se : c.outputs()) {
                drawEntryRow(ctx, se, rx + 8, y, rw - 16, mouseX, mouseY, false);
                y += 18;
            }
            if (!c.fluidOut().isEmpty()) {
                ctx.drawText(this.textRenderer, Text.literal("💧 " + c.fluidOut()), rx + 10, y, 0xFF7CFFE2, false);
            }
            ctx.drawText(this.textRenderer, Text.literal(c.note()), rx + 8, listY + rh - 26, THEME.textSecondary(), false);
        }

        // 底部翻页
        int fy = listY + rh - 15;
        ctx.fill(rx + 6, fy, rx + 28, fy + 12, THEME.bgPanel());
        ctx.drawText(this.textRenderer, Text.literal("◀"), rx + 14, fy + 2, machineRecipePage > 0 ? THEME.accentPrimary() : THEME.borderDim(), false);
        String ps = "配方 " + (machineRecipePage + 1) + " / " + cards.size();
        ctx.drawText(this.textRenderer, Text.literal(ps), rx + (rw - this.textRenderer.getWidth(ps)) / 2, fy + 2, THEME.textPrimary(), false);
        ctx.fill(rx + rw - 28, fy, rx + rw - 6, fy + 12, THEME.bgPanel());
        ctx.drawText(this.textRenderer, Text.literal("▶"), rx + rw - 20, fy + 2, machineRecipePage + 1 < cards.size() ? THEME.accentPrimary() : THEME.borderDim(), false);
    }

    private void drawEntryRow(DrawContext ctx, MachineRecipeCatalog.SlotEntry se, int x, int y, int w, int mouseX, int mouseY, boolean isIn) {
        ItemStack st = se.stack();
        if (st.isEmpty()) return;
        int tagW = Math.max(22, this.textRenderer.getWidth(se.slotTag()) + 4);
        ctx.fill(x, y + 2, x + tagW, y + 13, isIn ? (se.consumed() ? 0xFF1C3A54 : 0xFF1B4A34) : 0xFF284838);
        ctx.drawText(this.textRenderer, Text.literal(se.slotTag()), x + 2, y + 4, isIn ? 0xFF8CE2FF : 0xFF8CFFBE, false);
        drawInteractiveItem(ctx, st, x + tagW + 3, y, mouseX, mouseY);
        String qty = se.consumed() ? (" ×" + st.getCount()) : " 不消耗";
        int qw = this.textRenderer.getWidth(qty);
        int nx = x + tagW + 22;
        String name = this.textRenderer.trimToWidth(st.getName().getString(), Math.max(24, w - (nx - x) - qw - 4));
        ctx.drawText(this.textRenderer, Text.literal(name), nx, y + 4, THEME.textPrimary(), false);
        ctx.drawText(this.textRenderer, Text.literal(qty), x + w - qw, y + 4, se.consumed() ? 0xFFFFFFFF : 0xFF70FF9E, true);
    }

    /* ---------- Tab 2: 物品来源 & 用途反查 ---------- */
    private void renderItemLookupTab(DrawContext ctx, int left, int top, int mouseX, int mouseY) {
        int listX = left + 10;
        int listY = top + 54;
        int listW = 118;
        int rowH = 18;
        int visible = 8;

        ctx.fill(listX, listY, listX + listW, top + PANEL_H - 12, THEME.bgSubpanel());
        for (int i = 0; i < visible; i++) {
            int idx = itemScroll + i;
            if (idx >= filteredItems.size()) break;
            Item it = filteredItems.get(idx);
            int ry = listY + 3 + i * rowH;
            boolean sel = (it == selectedItem);
            boolean hov = UegPrimitives.isInside(mouseX, mouseY, listX + 2, ry, listW - 4, rowH - 1);
            if (sel || hov) {
                ctx.fill(listX + 2, ry, listX + listW - 2, ry + rowH - 1, sel ? 0xFF17405C : 0xFF122638);
            }
            ItemStack st = new ItemStack(it);
            ctx.drawItem(st, listX + 4, ry + 1);
            String nm = this.textRenderer.trimToWidth(st.getName().getString(), listW - 26);
            ctx.drawText(this.textRenderer, Text.literal(nm), listX + 22, ry + 5, sel ? 0xFFFFFFFF : THEME.textPrimary(), false);
        }

        // 右侧：来源 + 用途双栏
        int rx = listX + listW + 8;
        int ry0 = top + 34;
        int rw = PANEL_W - (rx - left) - 10;
        int rh = PANEL_H - 46;
        ctx.fill(rx, ry0, rx + rw, ry0 + rh, THEME.bgSubpanel());

        if (selectedItem == null) {
            ctx.drawText(this.textRenderer, Text.literal("在左侧选择或搜索任意物品"), rx + 10, ry0 + 20, THEME.textSecondary(), false);
            return;
        }
        ItemStack selStack = new ItemStack(selectedItem);
        ctx.fill(rx, ry0, rx + rw, ry0 + 22, THEME.bgPanel());
        drawInteractiveItem(ctx, selStack, rx + 5, ry0 + 3, mouseX, mouseY);
        ctx.drawText(this.textRenderer, selStack.getName(), rx + 25, ry0 + 7, THEME.accentSecondary(), true);
        String countInfo = "来源 " + itemSources.size() + " | 用途 " + itemUsages.size();
        ctx.drawText(this.textRenderer, Text.literal(countInfo), rx + rw - this.textRenderer.getWidth(countInfo) - 6, ry0 + 7, THEME.textSecondary(), false);

        // 合并展示列表支持滚轮浏览
        List<Object> rows = new ArrayList<>();
        rows.add("§b▼ 如何获得 / 来源 (" + itemSources.size() + ")");
        if (itemSources.isEmpty()) {
            rows.add("§7  自然采集 / 遗迹掉落 / 生物产出");
        } else {
            rows.addAll(itemSources);
        }
        rows.add("§a▲ 有什么用 / 用途 (" + itemUsages.size() + ")");
        if (itemUsages.isEmpty()) {
            rows.add("§7  终局成品 / 装备 / 建筑装饰或直接右键使用");
        } else {
            rows.addAll(itemUsages);
        }

        int maxVisRows = 7;
        lookupScroll = Math.max(0, Math.min(Math.max(0, rows.size() - maxVisRows), lookupScroll));
        int y = ry0 + 26;
        for (int i = 0; i < maxVisRows; i++) {
            int ridx = lookupScroll + i;
            if (ridx >= rows.size()) break;
            Object row = rows.get(ridx);
            if (row instanceof String header) {
                ctx.drawText(this.textRenderer, Text.literal(header), rx + 6, y + 5, 0xFFFFFFFF, false);
            } else if (row instanceof LookupEntry le) {
                ctx.fill(rx + 4, y, rx + rw - 4, y + 20, 0x660E1B28);
                ctx.drawText(this.textRenderer, Text.literal(this.textRenderer.trimToWidth(le.sourceLabel(), 92)),
                        rx + 7, y + 6, THEME.textPrimary(), false);
                int ix = rx + 102;
                for (int k = 0; k < Math.min(3, le.inputs().size()); k++) {
                    drawInteractiveItem(ctx, le.inputs().get(k), ix + k * 18, y + 2, mouseX, mouseY);
                }
                ctx.drawText(this.textRenderer, Text.literal("→"), rx + rw - 38, y + 6, THEME.accentSecondary(), false);
                if (!le.result().isEmpty()) {
                    drawInteractiveItem(ctx, le.result(), rx + rw - 24, y + 2, mouseX, mouseY);
                }
            }
            y += 21;
        }
    }

    /* ---------- Tab 3: 11 平等元素与 55 双元素反应速查 ---------- */
    private void renderElementsTab(DrawContext ctx, int left, int top, int mouseX, int mouseY) {
        int gx = left + 12;
        int gy = top + 34;
        ctx.drawText(this.textRenderer, Text.literal("左键选元素 A，右键选元素 B（即时查 55 反应）"), gx, gy, THEME.textSecondary(), false);
        gy += 14;
        for (int i = 0; i < ElementType.VALUES.length; i++) {
            ElementType el = ElementType.VALUES[i];
            int bx = gx + (i % 6) * 55;
            int by = gy + (i / 6) * 24;
            boolean isA = (el == elPrimary);
            boolean isB = (el == elSecondary);
            ctx.fill(bx, by, bx + 51, by + 20, (isA || isB) ? el.primaryColor() : THEME.borderDim());
            ctx.fill(bx + 1, by + 1, bx + 50, by + 19, THEME.bgSubpanel());
            ctx.fill(bx + 2, by + 4, bx + 5, by + 16, el.primaryColor());
            String tag = el.nameZh() + (isA ? "[A]" : (isB ? "[B]" : ""));
            ctx.drawText(this.textRenderer, Text.literal(tag), bx + 8, by + 6, 0xFFFFFFFF, isA || isB);
        }

        // 元素 A 提纯路线卡片
        int cy = gy + 54;
        ctx.fill(gx, cy, left + PANEL_W - 12, cy + 46, THEME.bgSubpanel());
        ctx.drawText(this.textRenderer, Text.literal("元素 A：" + elPrimary.nameZh() + " (" + elPrimary.nameEn() + ")  |  精炼路线：" + elPrimary.route().labelZh()),
                gx + 8, cy + 7, elPrimary.primaryColor(), true);
        drawInteractiveItem(ctx, new ItemStack(AetherItems.crude(elPrimary)), gx + 10, cy + 23, mouseX, mouseY);
        ctx.drawText(this.textRenderer, Text.literal("→"), gx + 32, cy + 27, THEME.accentPrimary(), false);
        drawInteractiveItem(ctx, new ItemStack(AetherItems.refined(elPrimary)), gx + 44, cy + 23, mouseX, mouseY);
        ctx.drawText(this.textRenderer, Text.literal("→"), gx + 66, cy + 27, THEME.accentPrimary(), false);
        drawInteractiveItem(ctx, new ItemStack(AetherItems.compact(elPrimary)), gx + 78, cy + 23, mouseX, mouseY);
        ctx.drawText(this.textRenderer, Text.literal("神兵："), gx + 112, cy + 27, THEME.textSecondary(), false);
        drawInteractiveItem(ctx, new ItemStack(AetherItems.ELEMENT_BLADES.get(elPrimary)), gx + 144, cy + 23, mouseX, mouseY);
        drawInteractiveItem(ctx, new ItemStack(AetherItems.ELEMENT_RAILBOWS.get(elPrimary)), gx + 166, cy + 23, mouseX, mouseY);
        drawInteractiveItem(ctx, new ItemStack(AetherItems.ELEMENT_ARTIFACTS.get(elPrimary)), gx + 188, cy + 23, mouseX, mouseY);

        // 55 反应结果卡
        int ry = cy + 54;
        ctx.fill(gx, ry, left + PANEL_W - 12, top + PANEL_H - 12, THEME.bgSubpanel());
        ElementReaction rxn = ElementReaction.lookup(elPrimary, elSecondary);
        if (rxn == null) {
            ctx.drawText(this.textRenderer, Text.literal("请右键点击另一个不同元素，查看双元素反应"), gx + 10, ry + 18, THEME.textSecondary(), false);
        } else {
            ctx.drawText(this.textRenderer,
                    Text.literal(elPrimary.nameZh() + " + " + elSecondary.nameZh() + "  →  " + rxn.nameZh() + " (" + rxn.nameEn() + ")"),
                    gx + 10, ry + 10, THEME.accentSecondary(), true);
            ctx.drawText(this.textRenderer,
                    Text.literal("机制类型：" + rxn.archetype().labelZh()
                            + "  |  伤害倍率：" + String.format("%.2f×", rxn.damageMultiplier())
                            + "  |  范围：" + String.format("%.1fm", rxn.radius())),
                    gx + 10, ry + 26, THEME.textPrimary(), false);
            ctx.drawText(this.textRenderer,
                    Text.literal("战斗用法：先用任意武器挂上 [" + elPrimary.nameZh() + "] 印记，再用 [" + elSecondary.nameZh() + "] 命中即触发，并可击破以太吞噬者相位盾！"),
                    gx + 10, ry + 42, THEME.textSecondary(), false);
        }
    }

    /* ---------- Tab 4: 宇宙背景与黑匣子档案 ---------- */
    private void renderLoreTab(DrawContext ctx, int left, int top, int mouseX, int mouseY) {
        int listX = left + 10;
        int listY = top + 34;
        int listW = 112;
        String[] chapters = {
                "01 镜像双宇宙", "02 双界沙漏引擎", "03 沙漏翻面灾变", "04 休眠舱与火种",
                "05 合金阶梯铁律", "06 十一平等圣所", "07 聚变与湮灭核", "08 封堵双界彼岸",
                "生态 六大异变体"
        };
        ctx.fill(listX, listY, listX + listW, top + PANEL_H - 12, THEME.bgSubpanel());
        for (int i = 0; i < chapters.length; i++) {
            int ry = listY + 4 + i * 18;
            boolean sel = (i == selectedLoreIdx);
            boolean hov = UegPrimitives.isInside(mouseX, mouseY, listX + 2, ry, listW - 4, 16);
            if (sel || hov) {
                ctx.fill(listX + 2, ry, listX + listW - 2, ry + 16, sel ? 0xFF17405C : 0xFF122638);
            }
            ctx.drawText(this.textRenderer, Text.literal(chapters[i]), listX + 6, ry + 4, sel ? 0xFFFFFFFF : THEME.textPrimary(), false);
        }

        int rx = listX + listW + 8;
        int rw = PANEL_W - (rx - left) - 10;
        ctx.fill(rx, listY, rx + rw, top + PANEL_H - 12, THEME.bgSubpanel());

        String title;
        List<String> paragraphs;
        if (selectedLoreIdx < 8 && AetherItems.loreChip(selectedLoreIdx + 1) instanceof UegLoreLogItem chip) {
            title = "UEG 档案 #" + (selectedLoreIdx + 1) + " · " + chip.titleZh();
            paragraphs = chip.paragraphs();
        } else {
            title = "失落地球 · 六大独立生物生态档案";
            paragraphs = List.of(
                    "以太吞噬者 (E6 Boss)：双界沙漏翻面畸变而成的四环巨构，需用 11 元素双相反应破盾。",
                    "上古圣所守卫者：驻守各地 11 座元素圣所，击败掉落对应元素统御芯片与相位引擎残骸。",
                    "噬元生物：啃食电网的亚空间窃电蛭，在以太塔断冷却或末地生成，掉落以太粉尘。",
                    "相位织网水母 (高山) / 熔核锻造傀儡 (恶地·下界) / 衰变辐射畸变体 (沼泽·核废土)：分别产出风/光粗相、硫/钨粉、铀粉与凋相精粹。"
            );
        }

        ctx.fill(rx, listY, rx + rw, listY + 18, THEME.bgPanel());
        ctx.drawText(this.textRenderer, Text.literal(title), rx + 7, listY + 5, THEME.accentPrimary(), true);

        int y = listY + 26;
        for (String p : paragraphs) {
            var wrapped = this.textRenderer.wrapLines(Text.literal(p), rw - 16);
            for (var line : wrapped) {
                if (y > top + PANEL_H - 22) break;
                ctx.drawText(this.textRenderer, line, rx + 8, y, THEME.textPrimary(), false);
                y += 11;
            }
            y += 6;
        }
    }

    private void drawInteractiveItem(DrawContext ctx, ItemStack stack, int x, int y, int mouseX, int mouseY) {
        if (stack == null || stack.isEmpty()) return;
        ctx.fill(x - 1, y - 1, x + 17, y + 17, 0x66101B26);
        ctx.drawItem(stack, x, y);
        ctx.drawItemInSlot(this.textRenderer, stack, x, y);
        if (mouseX >= x && mouseX < x + 16 && mouseY >= y && mouseY < y + 16) {
            this.hoveredStack = stack;
            this.hoveredClickableItem = stack.getItem();
        }
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        int mx = (int) mouseX;
        int my = (int) mouseY;
        int left = (this.width - PANEL_W) / 2;
        int top = (this.height - PANEL_H) / 2;

        // 点任何物品图标直接跳转到「查物」反查来源与用途！
        if (button == 0 && this.hoveredClickableItem != null && activeTab != 2) {
            this.selectedItem = this.hoveredClickableItem;
            rebuildItemLookup(this.selectedItem);
            this.activeTab = 2;
            updateWidgetVisibility();
            playSound(AetherSounds.UI_CLICK_BLIP, 0.5f, 1.15f);
            return true;
        }
        if (button == 0 && this.hoveredClickableItem != null && activeTab == 2 && this.hoveredClickableItem != this.selectedItem) {
            this.selectedItem = this.hoveredClickableItem;
            rebuildItemLookup(this.selectedItem);
            playSound(AetherSounds.UI_CLICK_BLIP, 0.5f, 1.15f);
            return true;
        }

        // 关闭按钮
        if (button == 0 && UegPrimitives.isInside(mx, my, left + PANEL_W - 20, top + 5, 15, 16)) {
            this.close();
            return true;
        }

        // 顶部 5 页签切换
        int tabX = left + 112;
        for (int i = 0; i < TABS.length; i++) {
            if (button == 0 && UegPrimitives.isInside(mx, my, tabX + i * 44, top + 5, 41, 18)) {
                this.activeTab = i;
                updateWidgetVisibility();
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.1f);
                return true;
            }
        }

        if (activeTab == 1) {
            int listX = left + 10, listY = top + 34, listW = 136;
            for (int i = 0; i < 11; i++) {
                int idx = machineScroll + i;
                if (idx >= machines.size()) break;
                if (button == 0 && UegPrimitives.isInside(mx, my, listX + 2, listY + 3 + i * 15, listW - 4, 14)) {
                    selectedMachineIdx = idx;
                    machineRecipePage = 0;
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.05f);
                    return true;
                }
            }
            int rx = listX + listW + 8, rw = PANEL_W - (rx - left) - 10, fy = listY + (PANEL_H - 46) - 15;
            if (button == 0 && UegPrimitives.isInside(mx, my, rx + 6, fy, 22, 12) && machineRecipePage > 0) {
                machineRecipePage--;
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.0f);
                return true;
            }
            if (button == 0 && UegPrimitives.isInside(mx, my, rx + rw - 28, fy, 22, 12)) {
                machineRecipePage++;
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.12f);
                return true;
            }
        } else if (activeTab == 2) {
            int listX = left + 10, listY = top + 54, listW = 118;
            for (int i = 0; i < 8; i++) {
                int idx = itemScroll + i;
                if (idx >= filteredItems.size()) break;
                if (button == 0 && UegPrimitives.isInside(mx, my, listX + 2, listY + 3 + i * 18, listW - 4, 17)) {
                    this.selectedItem = filteredItems.get(idx);
                    rebuildItemLookup(this.selectedItem);
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.08f);
                    return true;
                }
            }
        } else if (activeTab == 3) {
            int gx = left + 12, gy = top + 48;
            for (int i = 0; i < ElementType.VALUES.length; i++) {
                int bx = gx + (i % 6) * 55;
                int by = gy + (i / 6) * 24;
                if (UegPrimitives.isInside(mx, my, bx, by, 51, 20)) {
                    if (button == 1) {
                        elSecondary = ElementType.VALUES[i];
                    } else {
                        elPrimary = ElementType.VALUES[i];
                    }
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.15f);
                    return true;
                }
            }
        } else if (activeTab == 4) {
            int listX = left + 10, listY = top + 34, listW = 112;
            for (int i = 0; i < 9; i++) {
                if (button == 0 && UegPrimitives.isInside(mx, my, listX + 2, listY + 4 + i * 18, listW - 4, 16)) {
                    selectedLoreIdx = i;
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.05f);
                    return true;
                }
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        int dir = verticalAmount > 0 ? -1 : 1;
        int left = (this.width - PANEL_W) / 2;
        if (activeTab == 1) {
            machineScroll = Math.max(0, Math.min(Math.max(0, machines.size() - 11), machineScroll + dir));
            return true;
        }
        if (activeTab == 2) {
            if (mouseX < left + 132) {
                itemScroll = Math.max(0, Math.min(Math.max(0, filteredItems.size() - 8), itemScroll + dir * 2));
            } else {
                lookupScroll = Math.max(0, lookupScroll + dir);
            }
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, horizontalAmount, verticalAmount);
    }

    private static void playSound(net.minecraft.sound.SoundEvent sound, float vol, float pitch) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc != null && mc.getSoundManager() != null) {
            mc.getSoundManager().play(PositionedSoundInstance.master(sound, pitch, vol));
        }
    }
}
