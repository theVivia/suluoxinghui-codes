package com.annihilation.aether.client;

import com.annihilation.Annihilation;
import com.annihilation.Block.Machines.PipeBlock;
import com.annihilation.aether.block.DimensionalGateBlock;
import com.annihilation.aether.block.MonumentRestorationBeaconBlock;
import com.annihilation.aether.block.SanctumCoreBlock;
import com.annihilation.aether.block.UegChargingDockBlock;
import com.annihilation.aether.wire.UegPowerPylonBlock;
import com.annihilation.aether.wire.UegRelayPostBlock;
import com.annihilation.aether.wire.UegWirelessPowerHubBlock;
import com.annihilation.aether.wire.UegWireSpoolItem;
import com.annihilation.aether.core.ElementReaction;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.item.ElementMaterialItem;
import com.annihilation.aether.item.UegLoreLogItem;
import com.annihilation.aether.item.UegOmniWrenchItem;
import com.annihilation.aether.machine.AetherMachineBlock;
import com.annihilation.aether.network.MonumentSyncPayload;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.registry.UegDecorBlocks;
import com.annihilation.aether.research.ClientResearchCache;
import com.annihilation.aether.research.MachineRecipeCatalog;
import com.annihilation.aether.weapon.AnnihilationArmorItem;
import com.annihilation.aether.weapon.AnnihilationSwordItem;
import com.annihilation.aether.weapon.ElementalArtifactItem;
import com.annihilation.aether.weapon.ElementalBladeItem;
import com.annihilation.aether.weapon.ElementalRailbowItem;
import com.annihilation.aether.weapon.EnergyRecoveryCoreItem;
import com.annihilation.aether.weapon.PoweredCombatItem;
import com.annihilation.client.ui.UegPrimitives;
import com.annihilation.client.ui.UegTheme;
import com.annihilation.item.CraftingToolItem;
import com.annihilation.registry.ModItems;
import net.minecraft.block.Block;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.TextFieldWidget;
import net.minecraft.client.resource.language.I18n;
import net.minecraft.client.sound.PositionedSoundInstance;
import net.minecraft.item.BlockItem;
import net.minecraft.item.BucketItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.SpawnEggItem;
import net.minecraft.recipe.Ingredient;
import net.minecraft.recipe.Recipe;
import net.minecraft.recipe.RecipeEntry;
import net.minecraft.recipe.ShapedRecipe;
import net.minecraft.recipe.ShapelessRecipe;
import net.minecraft.registry.Registries;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.Util;
import org.jetbrains.annotations.Nullable;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * 随身 UEG 信息终端（v5.5 升级版）：
 * 1) 进度：破译纪元 E0~E6、自动换行目标提示、核心操作与神兵充能速查；
 * 2) 机器：30 台核心机器分槽量化配方单；
 * 3) 查物：真正 JEI 风格 3×3 工作台合成网格 + 机器分槽工艺单 + 充能武器专属充能说明（支持来源/用途切换与翻页）；
 * 4) 元素：11 平等元素精炼路线 + 55 双元素反应即时查表；
 * 5) 星图：全存档唯一 11+1 座巨构博物馆遗迹精确维度与 (X, Z) 坐标导航；
 * 6) 档案：8 份 UEG 宇宙背景故事黑匣子 + 生态/Boss 档案。
 */
public class UegPortableTerminalScreen extends Screen {

    private static final int PANEL_W = 396;
    private static final int PANEL_H = 244;
    private static final UegTheme THEME = UegTheme.E2_ELECTRIC;

    private static final String[] TABS = {"进度", "机器", "查物", "元素", "星图", "档案"};

    private final @Nullable Screen parent;
    private int activeTab = 0;
    private long openMs;

    // Tab 1: 机器查询
    private final List<MachineRecipeCatalog.MachineSummary> machines = MachineRecipeCatalog.allMachines();
    private int machineScroll = 0;
    private int selectedMachineIdx = 0;
    private int machineRecipePage = 0;

    // Tab 2: 物品来源 & 用途反查（真 3×3 九宫格 + 分槽机台卡片）
    private TextFieldWidget searchField;
    private final List<Item> allIndexedItems = new ArrayList<>();
    private final List<Item> filteredItems = new ArrayList<>();
    private int itemScroll = 0;
    private @Nullable Item selectedItem = null;
    private final List<LookupRecipe> itemSources = new ArrayList<>();
    private final List<LookupRecipe> itemUsages = new ArrayList<>();
    private boolean lookupShowUsages = false;
    private final @Nullable Boolean initialForceShowUsages;
    private int lookupPage = 0;

    // Tab 3: 元素与 55 反应
    private ElementType elPrimary = ElementType.PYRO;
    private ElementType elSecondary = ElementType.CRYO;

    // Tab 4: 星图遗迹滚轮
    private int monumentScroll = 0;

    // Tab 5: 宇宙背景与黑匣子档案
    private int selectedLoreIdx = 0;

    // 悬停物品提示
    private ItemStack hoveredStack = ItemStack.EMPTY;
    private @Nullable Item hoveredClickableItem = null;

    // 响应式视口自适应缩放（任何 GUI Scale / 窗口分辨率下完整适配不裁切）
    private float uiScale = 1.0f;
    private int panelLeft = 0;
    private int panelTop = 0;

    private record LookupRecipe(
            String title,
            boolean isCraftingGrid,
            ItemStack[][] grid3x3Variants,
            List<MachineRecipeCatalog.SlotEntry> machineInputs,
            List<MachineRecipeCatalog.SlotEntry> machineOutputs,
            ItemStack primaryResult,
            String extraLine,
            List<String> infoLines
    ) {
        boolean isInfoCard() {
            return infoLines != null && !infoLines.isEmpty();
        }
    }

    public UegPortableTerminalScreen(@Nullable Screen parent) {
        this(parent, 0, null, null);
    }

    public UegPortableTerminalScreen(@Nullable Screen parent, int initialTab, @Nullable Item focusItem) {
        this(parent, initialTab, focusItem, null);
    }

    public UegPortableTerminalScreen(@Nullable Screen parent, int initialTab, @Nullable Item focusItem, @Nullable Boolean forceShowUsages) {
        super(Text.literal("UEG 随身信息终端"));
        this.parent = parent;
        this.activeTab = Math.max(0, Math.min(TABS.length - 1, initialTab));
        this.selectedItem = focusItem;
        this.initialForceShowUsages = forceShowUsages;
    }

    public static void openForItem(@Nullable Screen parent, ItemStack stack) {
        openForItem(parent, stack, false);
    }

    public static void openForItem(@Nullable Screen parent, ItemStack stack, boolean showUsages) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc == null || stack == null || stack.isEmpty()) return;
        mc.setScreen(new UegPortableTerminalScreen(parent, 2, stack.getItem(), showUsages));
    }

    @Override
    protected void init() {
        super.init();
        this.openMs = Util.getMeasuringTimeMs();
        playSound(AetherSounds.UI_OPEN_BOOT, 0.45f, 1.05f);

        if (allIndexedItems.isEmpty()) {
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

        recomputeResponsiveLayout();
        this.searchField = new TextFieldWidget(this.textRenderer, this.panelLeft + 10, this.panelTop + 34, 126, 16, Text.literal("搜索物品"));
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
            rebuildItemLookup(this.selectedItem, this.initialForceShowUsages);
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

    private List<MachineRecipeCatalog.MachineSummary> visibleMachines() {
        if (ClientResearchCache.isCreativeBypass()) {
            return machines;
        }
        int maxEra = ClientResearchCache.getMaxUnlockedEra();
        List<MachineRecipeCatalog.MachineSummary> out = new ArrayList<>();
        for (MachineRecipeCatalog.MachineSummary ms : machines) {
            if (ms.era() <= maxEra) {
                out.add(ms);
            }
        }
        return out;
    }

    private boolean isElementUnlocked(ElementType el) {
        if (ClientResearchCache.isCreativeBypass()) return true;
        return (ClientResearchCache.getElementMask() & (1 << el.ordinal())) != 0;
    }

    private boolean isItemDiscovered(Item item) {
        if (item == null || ClientResearchCache.isCreativeBypass()) return true;
        Identifier id = Registries.ITEM.getId(item);
        if (!Annihilation.MOD_ID.equals(id.getNamespace())) {
            return true;
        }
        // 1) 背包已持有过该物品
        if (this.client != null && this.client.player != null) {
            var inv = this.client.player.getInventory();
            for (int i = 0; i < inv.size(); i++) {
                if (inv.getStack(i).isOf(item)) {
                    return true;
                }
            }
        }
        // 2) E0 基础工具、算力终端、启动光盘与基础金属材料始终可见
        String p = id.getPath();
        if (p.equals("forging_hammer") || p.equals("file") || p.equals("pliers")
                || p.equals("data_research_terminal") || p.equals("startup_disc")
                || p.equals("steel_ingot") || p.equals("steel_block") || p.equals("steel_nugget")
                || p.equals("steel_plate") || p.equals("steel_gear") || p.equals("steel_coil")
                || p.equals("steel_dust") || p.equals("copper_nugget")
                || p.endsWith("_ore")) {
            return true;
        }
        for (String bm : new String[]{"iron_", "copper_", "gold_", "tin_", "silver_", "aluminium_", "lead_", "nickel_", "cobalt_", "chromium_", "tungsten_"}) {
            if (p.startsWith(bm) && (p.endsWith("_ingot") || p.endsWith("_dust") || p.endsWith("_block")
                    || p.endsWith("_nugget") || p.endsWith("_plate") || p.endsWith("_gear") || p.endsWith("_coil"))) {
                return true;
            }
        }
        // 3) 出现在已破译的机器工艺单中
        for (MachineRecipeCatalog.MachineSummary ms : visibleMachines()) {
            for (MachineRecipeCatalog.RecipeCard c : MachineRecipeCatalog.recipesFor(ms.id())) {
                if (!ClientResearchCache.isUnlocked(c.requiredEra(), c.requiredElement())) continue;
                for (MachineRecipeCatalog.SlotEntry se : c.inputs()) {
                    if (se.matches(item)) return true;
                }
                for (MachineRecipeCatalog.SlotEntry se : c.outputs()) {
                    if (se.matches(item)) return true;
                }
            }
        }
        // 4) 已在原版配方书中解锁了该物品的合成配方
        if (this.client != null && this.client.player != null && this.client.world != null) {
            var book = this.client.player.getRecipeBook();
            var regs = this.client.world.getRegistryManager();
            for (RecipeEntry<?> entry : this.client.world.getRecipeManager().values()) {
                if (book.contains(entry)) {
                    ItemStack out = entry.value().getResult(regs);
                    if (out != null && out.isOf(item)) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    private void rebuildFilteredItems(String query) {
        filteredItems.clear();
        String q = query == null ? "" : query.trim().toLowerCase(Locale.ROOT);
        for (Item item : allIndexedItems) {
            if (!isItemDiscovered(item)) continue;
            if (q.isEmpty()) {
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
        if (this.selectedItem != null && isItemDiscovered(this.selectedItem)
                && !filteredItems.contains(this.selectedItem) && q.isEmpty()) {
            filteredItems.add(0, this.selectedItem);
        }
    }

    private void rebuildItemLookup(Item target) {
        rebuildItemLookup(target, null);
    }

    private void rebuildItemLookup(Item target, @Nullable Boolean forceShowUsages) {
        itemSources.clear();
        itemUsages.clear();
        lookupPage = 0;
        if (target == null) return;

        // 1) 扫描已破译的 MachineRecipeCatalog 机器工艺单（严禁剧透未探索纪元/元素蓝图）
        Set<String> seenSrc = new LinkedHashSet<>();
        Set<String> seenUse = new LinkedHashSet<>();
        for (MachineRecipeCatalog.MachineSummary ms : visibleMachines()) {
            for (MachineRecipeCatalog.RecipeCard c : MachineRecipeCatalog.recipesFor(ms.id())) {
                if (!ClientResearchCache.isUnlocked(c.requiredEra(), c.requiredElement())) {
                    continue;
                }
                boolean matchesIn = false;
                for (MachineRecipeCatalog.SlotEntry se : c.inputs()) {
                    if (se.matches(target)) {
                        matchesIn = true;
                        break;
                    }
                }
                boolean matchesOut = false;
                ItemStack firstOut = c.outputs().isEmpty() ? ItemStack.EMPTY : c.outputs().get(0).stack();
                for (MachineRecipeCatalog.SlotEntry se : c.outputs()) {
                    if (se.matches(target)) {
                        matchesOut = true;
                        break;
                    }
                }
                String key = ms.id() + ":" + c.title();
                String extra = c.powerAndTime() + (c.fluidIn().isEmpty() ? "" : (" | " + c.fluidIn()));
                LookupRecipe lr = new LookupRecipe(
                        ms.nameZh() + " · " + c.title(),
                        false,
                        null,
                        c.inputs(),
                        c.outputs(),
                        firstOut.isEmpty() ? new ItemStack(target) : firstOut,
                        extra,
                        List.of()
                );
                if (matchesOut && seenSrc.add(key)) {
                    itemSources.add(lr);
                }
                if (matchesIn && seenUse.add(key)) {
                    itemUsages.add(lr);
                }
            }
        }

        // 2) 扫描客户端实时 RecipeManager（保留 Shaped/Shapeless 全部 Tag 变体用于序列帧轮播）
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc != null && mc.world != null) {
            var registries = mc.world.getRegistryManager();
            for (RecipeEntry<?> entry : mc.world.getRecipeManager().values()) {
                Recipe<?> recipe = entry.value();
                ItemStack out = recipe.getResult(registries);
                if (out == null || out.isEmpty()) continue;

                boolean usesTarget = false;
                for (Ingredient ing : recipe.getIngredients()) {
                    for (ItemStack m : ing.getMatchingStacks()) {
                        if (m.isOf(target)) {
                            usesTarget = true;
                            break;
                        }
                    }
                    if (usesTarget) break;
                }
                boolean producesTarget = out.isOf(target);
                if (!producesTarget && !usesTarget) continue;
                // 生存模式严格防剧透：未解锁的模组配方不提前显示在查物列表中
                if (!ClientResearchCache.isCreativeBypass() && Annihilation.MOD_ID.equals(entry.id().getNamespace())) {
                    boolean unlockedInBook = mc.player != null && mc.player.getRecipeBook().contains(entry);
                    if (!unlockedInBook && !isItemDiscovered(out.getItem())) {
                        continue;
                    }
                }

                String rTypeName = formatRecipeType(Registries.RECIPE_TYPE.getId(recipe.getType()));
                LookupRecipe lr;
                if (recipe instanceof ShapedRecipe shaped) {
                    ItemStack[][] grid = new ItemStack[9][];
                    int rw = shaped.getWidth();
                    int rh = shaped.getHeight();
                    var ings = shaped.getIngredients();
                    for (int gy = 0; gy < Math.min(3, rh); gy++) {
                        for (int gx = 0; gx < Math.min(3, rw); gx++) {
                            int idx = gy * rw + gx;
                            if (idx < ings.size()) {
                                ItemStack[] matches = ings.get(idx).getMatchingStacks();
                                if (matches.length > 0) {
                                    ItemStack[] copies = new ItemStack[matches.length];
                                    for (int m = 0; m < matches.length; m++) copies[m] = matches[m].copy();
                                    grid[gy * 3 + gx] = copies;
                                }
                            }
                        }
                    }
                    lr = new LookupRecipe("工作台有序合成 (" + rw + "×" + rh + ")", true, grid,
                            List.of(), List.of(), out.copy(), "按图示 3×3 位置摆放", List.of());
                } else if (recipe instanceof ShapelessRecipe shapeless) {
                    ItemStack[][] grid = new ItemStack[9][];
                    var ings = shapeless.getIngredients();
                    for (int k = 0; k < Math.min(9, ings.size()); k++) {
                        ItemStack[] matches = ings.get(k).getMatchingStacks();
                        if (matches.length > 0) {
                            ItemStack[] copies = new ItemStack[matches.length];
                            for (int m = 0; m < matches.length; m++) copies[m] = matches[m].copy();
                            grid[k] = copies;
                        }
                    }
                    lr = new LookupRecipe("工作台无序合成", true, grid,
                            List.of(), List.of(), out.copy(), "任意槽位放入即可合成", List.of());
                } else {
                    List<MachineRecipeCatalog.SlotEntry> ins = new ArrayList<>();
                    var ings = recipe.getIngredients();
                    for (int k = 0; k < Math.min(4, ings.size()); k++) {
                        ItemStack[] matches = ings.get(k).getMatchingStacks();
                        if (matches.length > 0) {
                            List<ItemStack> vs = new ArrayList<>(matches.length);
                            for (ItemStack m : matches) vs.add(m.copy());
                            ins.add(new MachineRecipeCatalog.SlotEntry("I" + (k + 1), vs, true));
                        }
                    }
                    List<MachineRecipeCatalog.SlotEntry> outs = List.of(
                            new MachineRecipeCatalog.SlotEntry("O1", out.copy(), true));
                    lr = new LookupRecipe(rTypeName, false, null, ins, outs, out.copy(), "", List.of());
                }

                if (producesTarget && itemSources.size() < 28) {
                    itemSources.add(lr);
                }
                if (usesTarget && itemUsages.size() < 36) {
                    itemUsages.add(lr);
                }
            }
        }

        // 3) 补充精确的结构化「非合成来源」与「非合成用途」百科卡（杜绝偷懒占位文）
        appendNonCraftingSources(target);
        appendNonCraftingUsages(target);

        if (forceShowUsages != null) {
            lookupShowUsages = forceShowUsages;
        } else if (itemSources.isEmpty() && !itemUsages.isEmpty()) {
            lookupShowUsages = true;
        } else {
            lookupShowUsages = false;
        }
    }

    private LookupRecipe infoCard(String title, Item target, List<String> lines) {
        return new LookupRecipe(title, false, null, List.of(), List.of(), new ItemStack(target), "", lines);
    }

    private void appendNonCraftingSources(Item target) {
        Identifier id = Registries.ITEM.getId(target);
        String ns = id.getNamespace();
        String path = id.getPath();

        if (!Annihilation.MOD_ID.equals(ns)) {
            if (itemSources.isEmpty()) {
                itemSources.add(infoCard("原版世界获取", target, List.of(
                        "所属：Minecraft 原版自然生成 / 采掘 / 生物掉落或交易获取。",
                        "提示：本物品在当前工业链中可作为基础原料或燃料参与后续加工。"
                )));
            }
            return;
        }

        if (path.endsWith("_ore")) {
            boolean deep = path.startsWith("deepslate_");
            boolean wastelandRich = path.contains("uranium") || path.contains("tungsten")
                    || path.contains("cobalt") || path.contains("fluorite");
            List<String> lines = new ArrayList<>();
            lines.add("采掘位置：" + (deep ? "主世界深板岩层（Y < 0 地下矿脉）" : "主世界地下矿脉") + "，使用铁镐或更高阶镐开采。");
            if (wastelandRich) {
                lines.add("富矿加成：前往【核废土旧世】（E2 折跃门）可开采 3× 富集矿脉！");
            }
            lines.add("加工建议：优先投入【粉碎机 Mk.I~V】获取 2× 矿粉再烧炼，也可直接入熔炉/电炉烧锭。");
            itemSources.add(infoCard("自然矿脉开采", target, lines));
        } else if (target == AetherItems.POD_BOOT_DISC) {
            itemSources.add(infoCard("开局自动发放", target, List.of(
                    "获取方式：新建存档首次进入世界时，自动发放到玩家背包。",
                    "配套物品：同时赠送 1 台【UEG 数据衍化算力终端】，落地即可零耗能启动 E1。"
            )));
        } else if (path.endsWith("_mastery_chip")) {
            ElementType el = ElementType.byId(path.replace("_mastery_chip", ""));
            String elZh = el != null ? el.nameZh() : "对应";
            String dim = (el == ElementType.GEO || el == ElementType.DEATHO) ? "核废土旧世"
                    : ((el == ElementType.OPTICO || el == ElementType.VOIDO) ? "能量界·以太彼岸" : "主世界");
            itemSources.add(infoCard("超级分研院 Boss 与地下金库", target, List.of(
                    "获取位置：" + dim + " 唯一【" + elZh + "相 UEG 超级分研院】。",
                    "获取方式：击败分研院镇守 Boss【圣所守卫者】(950 HP) 掉落，或开启地下双层防爆金库展柜。",
                    "快速寻路：点击上方 [星图] 页签直接查看本存档该分研院的精确 (X, Z) 坐标。"
            )));
        } else if (target == AetherItems.ROGUE_PHASE_CORE) {
            itemSources.add(infoCard("终局 Boss 讨伐必掉", target, List.of(
                    "获取位置：【能量界·以太彼岸】(0, 96, 0) 唯一【双界沙漏总控星港圣殿（249×245）】。",
                    "触发条件：在 120 格天体星盘决战巨场中央 5×5 祭坛放入 4 磁约束环 + 4 奇点稳定器 + 1 湮灭奇点，击败 4200 HP 三阶段 Boss【以太吞噬者】必掉。"
            )));
        } else if (target == AetherItems.PHASE_ENGINE_SCRAP) {
            itemSources.add(infoCard("精英生物掉落 & 博物馆宝箱", target, List.of(
                    "战斗掉落：击杀【噬元生物】、【相位浮灵】等以太生态精英生物掉落。",
                    "探索搜刮：探索 11 座分研院公共科学博物馆与星港东翼黄金纪元总博物馆展柜宝箱。"
            )));
        } else if (target instanceof UegLoreLogItem chip) {
            itemSources.add(infoCard("黄金纪元博物馆展柜收藏", target, List.of(
                    "获取位置：11 座元素分研院博物馆与星港东翼【黄金纪元总博物馆】（完整收藏 #01~#08 黑匣子）。",
                    chip.chapter() == 1 ? "额外途径：开局将【休眠舱启动光盘】放入算力终端破译 E1 也会导出 #01 黑匣子。" : "按 K 打开终端 [星图] 可定位各博物馆坐标。"
            )));
        } else if (target == AetherItems.WORLD_GENE_SEED) {
            itemSources.add(infoCard("终局合成 / 圣殿秘藏", target, List.of(
                    "获取方式：击败【以太吞噬者】夺取【失控相位核心】后合成，或开启星港圣殿终局秘藏箱获得。"
            )));
        } else if (target instanceof SpawnEggItem) {
            itemSources.add(infoCard("创造模式生物召唤蛋", target, List.of(
                    "获取方式：仅在创造模式物品栏获取，用于测试与召唤对应自定义生物或 Boss。"
            )));
        } else if (target instanceof BlockItem bi && bi.getBlock() instanceof SanctumCoreBlock core) {
            itemSources.add(infoCard("唯一超级分研院中庭核心", target, List.of(
                    "分布位置：自然预装于对应【" + core.element().nameZh() + "相 UEG 超级分研院】中央核心圣厅。",
                    "特性：在其半径 12 格内放置【EP 环境多相捕集塔】可锁定 85% 本元素特富集丰度！"
            )));
        } else if (path.equals("infinite_energy") || path.equals("infinite_aether") || path.equals("infinite_coolant")) {
            itemSources.add(infoCard("创造 / 调试专用无限源", target, List.of(
                    "获取方式：创造模式测试方块，向六面提供无限能源 / 液态以太 / 冷却液，无生存合成表。"
            )));
        } else if (target instanceof BucketItem) {
            String src = switch (path) {
                case "coolant_bucket" -> "在【冷却液加工器】用萤石粉 + 纯水合成，或用铁桶从世界液池汲取。";
                case "liquid_aether_bucket" -> "在【以太相位反应塔】虹吸相位残片产出液态以太，用铁桶从充排槽 [F] 接取。";
                case "sulfuric_acid_bucket" -> "在【湿法制酸釜】用硫粉 + 高压氧气 + 纯水制浓硫酸后用铁桶接取。";
                case "hydrofluoric_acid_bucket" -> "在【湿法制酸釜】用萤石粉 + 浓硫酸制氢氟酸后用铁桶接取。";
                case "p507_extractant_bucket" -> "在【湿法制酸釜】用煤粉 + 烧碱 + 浓硫酸制 P507 后用铁桶接取。";
                default -> "用空铁桶从对应流体储罐或世界液体中汲取。";
            };
            itemSources.add(infoCard("流体桶获取途径", target, List.of(src)));
        } else if (itemSources.isEmpty()) {
            String tipKey = "tooltip.annihilation." + path;
            String tip = I18n.hasTranslation(tipKey) ? I18n.translate(tipKey) : "详见工作台、机器工艺单或探索巨构遗迹获取。";
            itemSources.add(infoCard("以太纪元 · 物品获取指引", target, List.of(
                    "条目说明：" + tip,
                    "提示：按 H 打开全景科技树查看该物品在 E0~E6 时代链中的准确前置节点。"
            )));
        }
    }

    private void appendNonCraftingUsages(Item target) {
        Identifier id = Registries.ITEM.getId(target);
        String ns = id.getNamespace();
        String path = id.getPath();

        if (target instanceof UegLoreLogItem chip) {
            itemUsages.add(infoCard("右键解码阅读黑匣子", target, List.of(
                    "手持右键：在聊天栏直接解码播报第 #0" + chip.chapter() + " 卷 · " + chip.titleZh() + "。",
                    "随时回顾：按 K 打开随身终端 → 切到 [档案] 页可永久翻阅全部 8 份宇宙史料。"
            )));
            return;
        }
        if (target instanceof CraftingToolItem) {
            itemUsages.add(infoCard("工作台耐久手工具（不消失）", target, List.of(
                    "机制：共 1,000 耐久，放入工作台参与无序合成后不会消失，仅扣除 1 点耐久。",
                    "用途：用于 E0→E1 起步阶段手锻工业板、手锉金属齿轮与手绕铜/铁线圈。"
            )));
        }
        if (target instanceof EnergyRecoveryCoreItem core) {
            List<String> lines = new ArrayList<>();
            lines.add("随身供能：放背包即可自动给全部神兵回充，电容上限 " + String.format(Locale.ROOT, "%,d E", core.capacity()) + "。");
            lines.add("如何充能：站上【UEG 通用能量充能底座】无线快充，或右键放入底座挂机充。");
            if (core.refundsOnReaction()) {
                lines.add("协议特效：触发 55 双元素反应时双倍回收溢散以太能。");
            }
            if (core.supportsWirelessLink()) {
                lines.add("跨维无线：潜行右键任意供能端口或充能底座绑定锚点，全维度自动远程引能！");
            }
            itemUsages.add(infoCard("随身以太供能核心", target, lines));
        } else if (target instanceof ElementalBladeItem blade) {
            itemUsages.add(infoCard("元素战刃 · 近战与反应破盾", target, List.of(
                    "主攻特性：近战斩击附带【" + blade.element().nameZh() + "】元素头顶印记，与异相神兵连招触发 55 双元素反应并击破 Boss 相位护盾。",
                    "充能方式：站上【UEG 通用能量充能底座】秒充、右键放底座挂机充，或背包带能量恢复核心自动补能。"
            )));
        } else if (target instanceof ElementalRailbowItem bow) {
            itemUsages.add(infoCard("电磁导轨弩 · 44m 远程瞬发狙击", target, List.of(
                    "右键发射：瞬间射出 44m 直线【" + bow.element().nameZh() + "】高能射线，精准挂印记并触发 55 双元素反应。",
                    "充能方式：站上【UEG 通用能量充能底座】无线快充，或背包带能量恢复核心自动补能。"
            )));
        } else if (target instanceof ElementalArtifactItem art) {
            itemUsages.add(infoCard("元素法器 · 范围领域引爆", target, List.of(
                    "右键展开：释放【" + art.element().nameZh() + "】范围元素领域，对周围所有敌怪挂附印记并群发双元素反应。",
                    "充能方式：站上【UEG 通用能量充能底座】无线快充，或背包带能量恢复核心自动补能。"
            )));
        } else if (target instanceof AnnihilationSwordItem) {
            itemUsages.add(infoCard("终局神兵 · 湮灭之剑", target, List.of(
                    "近战裁决：无视常规无敌帧，单次削减目标 25% 最大生命值并直接引爆空/凋湮灭反应。",
                    "右键抹除：消耗内置电容释放范围奇点抹除冲击；可站上【UEG 通用能量充能底座】高速回充。"
            )));
        } else if (target instanceof AnnihilationArmorItem) {
            itemUsages.add(infoCard("终局湮灭神装 · 永不磨损", target, List.of(
                    "免充能特性：穿戴永不掉耐久且无需能源，四件齐穿赋予永久创造飞行与负面效果全免疫。"
            )));
        } else if (target instanceof UegWireSpoolItem) {
            itemUsages.add(infoCard("19 种线圈架空物理拉线工具", target, List.of(
                    "全线圈支持：覆盖铅/锡/铁/铜/镍/铝/金/银/钢/钴/铬/雷纹/钨/暮影/恒星/以太/零阻超导/虚界/湮灭全部 19 种线圈（18~64m 跨距、8k~500M E/t）；副手拿线圈可直接指定，潜行右键空气仅在背包现有线圈间切换，拆除原样退还同种线圈。",
                    "物理与显化：自带 Verlet 绳索物理（按金属密度区分垂度，不穿地不穿墙、受风摆动、实体碰线偏转），手持自动显化中继塔 8m 与无线供能桩 12m 全息覆盖场。"
            )));
        } else if (target instanceof UegOmniWrenchItem) {
            itemUsages.add(infoCard("三模式工业全能调试拆解器", target, List.of(
                    "潜行右键空气切模式：① [快拆/旋转] 潜行右键秒拆回收全系机器管道并退线圈、普通右键旋朝向/切管道面；",
                    "② [深度遥测] 右键读能量/流体/进度/裂变成形诊断；③ [维护清罐] 排废液/强制重扫裂变/一键断线退线圈。"
            )));
        } else if (target instanceof BlockItem bi) {
            Block blk = bi.getBlock();
            if (blk instanceof UegChargingDockBlock) {
                itemUsages.add(infoCard("双模式通用充能底座用法", target, List.of(
                        "接能方式：六面可接能量管、架空拉线、贴产能机放置，或置于输能中继塔 8m 无线覆盖场内（缓存 100M E）。",
                        "充能方式：① 站上底座无线快充全背包武器；② 手持右键放入或直接按 Q 扔到底座上悬浮旋转充能，再右键取回。"
                )));
            } else if (blk instanceof UegPowerPylonBlock) {
                itemUsages.add(infoCard("架空输能中继与 8m 无线供能场", target, List.of(
                        "架空拉线：手持【UEG 超导拉线卷轴】右键连接塔与塔/产能设备/机器，单跨 32m，单塔最多挂接 8 条导线。",
                        "就近供能：通能后自动向周围半径 8 格内用能设备无线供能；大车间建议配合【UEG 无线供能桩】扩展至 12m。"
                )));
            } else if (blk instanceof UegWirelessPowerHubBlock) {
                itemUsages.add(infoCard("12m 大范围工业无线供能桩", target, List.of(
                        "无线供能场：接入架空导线（最多 4 条 32m）或能源管道后，向半径 12 格 × 垂直 ±6 格内所有用能机器与充能底座高速无线供能。",
                        "高功率稳压：内置 40M E 储能核与 20M E/t 吞吐；空手右键切换 12m 全息无线供能场边界显化。"
                )));
            } else if (blk instanceof UegRelayPostBlock) {
                itemUsages.add(infoCard("六向墙面/机器绝缘接线柱", target, List.of(
                        "能源桥接：可贴附在产能设备、机器、墙体或天花板任意面，自动桥接所依附方块的能源接口。",
                        "导线转接：支持最多 4 条 32m 超导架空导线，便于厂房跨区高空布线与穿墙转向。"
                )));
            } else if (blk instanceof DimensionalGateBlock) {
                boolean isAether = path.contains("aether_realm");
                itemUsages.add(infoCard("跨维度传送折跃门", target, List.of(
                        isAether
                                ? "右键传送：往返【主世界 ⇄ 能量界·以太彼岸 (E4)】；直达星港圣殿南侧接驳台 (0, 96, 118)。"
                                : "右键传送：往返【主世界 ⇄ 核废土旧世 (E2)】；3× 铀/钨/钴/萤石富矿，坐落 地/凋 超级分研院。",
                        "安全机制：传送自动铺设 UEG 防坠着陆平台，再次右键可随时返回主世界。"
                )));
            } else if (blk instanceof MonumentRestorationBeaconBlock) {
                itemUsages.add(infoCard("灾后防坏档 · 巨构重构信标", target, List.of(
                        "使用条件：放置在受损唯一巨构原址半径 180 格内（可在 [星图] 查坐标），背包装齐跨维补足物料后右键激活。",
                        "重构规则：流式无损重建整座超级巨构与 Boss 锚点，恢复模式严格跳过宝箱防刷宝。"
                )));
            } else if (blk instanceof PipeBlock pipe) {
                String media = pipe.type().isConductive() ? "导能复合（同传能源 + 对应介质）"
                        : (pipe.type().transfersEnergy() ? "能源传输"
                        : (pipe.type().transfersFluids() ? "流体/气体传输" : "物品物流传输"));
                itemUsages.add(infoCard("3D 工业管网连接与模式切换", target, List.of(
                        "管道类型：T" + pipe.tier() + " " + media + "，自动吸附相邻机器与兼容管道。",
                        "操作方式：空手普通右键查看实时能量与流率；空手潜行右键循环切换接口模式 [自动 / 抽取 / 断开]。"
                )));
            } else if (blk instanceof AetherMachineBlock amb) {
                int rCount = MachineRecipeCatalog.recipesFor(amb.kind().id()).size();
                String eraTag = amb.kind().uegCode().split(" ")[0];
                itemUsages.add(infoCard(eraTag + " 重工业设备放置运行", target, List.of(
                        "部署方式：放置后接入对应时代能网" + (amb.kind().isGenerator() ? "对外输出能源" : "并通入所需流体/原料") + "，右键打开 210×184 UEG 终端界面。",
                        "内置蓝图：右侧 [蓝图] 抽屉已登记 " + rCount + " 套分槽工艺单，也可切到本终端 [机器] 页随时查阅。"
                )));
            } else if (blk instanceof SanctumCoreBlock core) {
                itemUsages.add(infoCard("85% 元素特富集谐振锚点", target, List.of(
                        "核心功能：在半径 12 格内架设【EP 环境多相捕集塔】，即可将该塔的【" + core.element().nameZh() + "】元素抽中概率锁定提升至 85%！"
                )));
            } else if (blk == AetherBlocks.MAGNETIC_CONFINEMENT_RING) {
                itemUsages.add(infoCard("多方块防爆约束 & 终局祭坛构件", target, List.of(
                        "防爆功能：放置于【正反物质湮灭反应腔】周围 5×4×5 区域，每座 -25% 爆炸率，4 座即达 0% 爆炸。",
                        "祭坛召唤：在星港圣殿 5×5 祭坛摆齐 4 磁环 + 4 稳定器 + 湮灭奇点可召唤【以太吞噬者】。"
                )));
            } else if (blk == AetherBlocks.SINGULARITY_STABILIZER) {
                itemUsages.add(infoCard("多方块增产提速 & 终局祭坛构件", target, List.of(
                        "增益功能：放置于【正反物质湮灭反应腔】周围每座增产 +2 湮灭粒；放置于【视界奇点压制机】周围显著提速。",
                        "祭坛召唤：与 4 座磁约束环配合激活星港圣殿 5×5 奇点祭坛。"
                )));
            } else if (blk == AetherBlocks.AETHER_ALTAR_CORE) {
                itemUsages.add(infoCard("终局 Boss 奇点召唤祭坛核心", target, List.of(
                        "触发方式：在周围布置 4 座磁约束环 + 4 座奇点稳定器，手持【湮灭奇点】右键即可召唤 4200 HP 三阶段 Boss【以太吞噬者】。"
                )));
            } else if (path.contains("fission_reactor") || path.startsWith("reactor_") || path.equals("coolant_port")) {
                itemUsages.add(infoCard("E2 核裂变反应堆多方块组件", target, List.of(
                        "搭建方式：用反应堆外壳围合堆芯，装配控制器、燃料输入口、废料输出口、冷却液口与能量输出口。",
                        "超频机制：常规通冷却液稳定产能；通入【液态以太】直接触发 2× 超级散热与 2× 产能倍率！"
                )));
            } else if (UegDecorBlocks.BY_ID.containsKey(path)) {
                List<String> lines = new ArrayList<>();
                lines.add("建筑用途：UEG 科幻建筑与 3D 定制内饰方块，支持切石机低成本量产、铁镐无损回收。");
                String tipKey = "tooltip.annihilation." + path;
                if (I18n.hasTranslation(tipKey)) {
                    lines.add("特性说明：" + I18n.translate(tipKey));
                }
                itemUsages.add(infoCard("UEG 科幻建筑与 3D 内饰", target, lines));
            } else if (itemUsages.isEmpty() && Annihilation.MOD_ID.equals(ns)) {
                // 其他机器方块（如 Mk.I~V 加工机、离心机、冷却液加工器、燃料组装机、火力发电机）
                for (MachineRecipeCatalog.MachineSummary ms : machines) {
                    String prefix = ms.id().replace("_mk1", "");
                    if (path.equals(ms.id()) || path.startsWith(prefix + "_mk")) {
                        int cnt = MachineRecipeCatalog.recipesFor(ms.id()).size();
                        itemUsages.add(infoCard("E" + ms.era() + " 工业设备放置运行", target, List.of(
                                "使用方式：放置并接入能源管网，右键打开 UEG 界面即可批量加工（含 " + cnt + " 类工艺单）。",
                                "配套技巧：切到本终端 [机器] 页或打开机器右侧 [蓝图] 抽屉可查看全部槽位动态轮播示例。"
                        )));
                        break;
                    }
                }
            }
        } else if (target instanceof BucketItem && Annihilation.MOD_ID.equals(ns)) {
            String useDesc = switch (path) {
                case "liquid_aether_bucket" -> "向 EP 塔灌注触发 4× 极速捕集；向裂变堆与托卡马克灌注触发 2× 超频产能！";
                case "coolant_bucket" -> "核裂变反应堆防过热冷媒、深冷精馏塔冷源、EP 塔 2× 捕集液与以太反应塔防失超冷却液。";
                case "sulfuric_acid_bucket" -> "供湿法制酸釜 / 酸浸反应釜进行工业酸浸与制氢氟酸。";
                case "hydrofluoric_acid_bucket" -> "供湿法制酸釜气化六氟化铀（UF6）及固相元素酸浸。";
                case "p507_extractant_bucket" -> "供逆流萃取箱进行火/雷/地 3N 母液与 PUREX 贫铀闭路萃取。";
                default -> "右键倒出流体，或直接投入机器流体充排槽 [F] 灌注储罐。";
            };
            itemUsages.add(infoCard("工业流体灌注与倒出", target, List.of(
                    useDesc,
                    "操作：可直接放入机器 [F] 充排槽，或倒出后由液体/通用流体管道抽入。"
            )));
        } else if (target instanceof SpawnEggItem) {
            itemUsages.add(infoCard("右键召唤对应实体", target, List.of(
                    "手持对任意方块表面右键，立即在目标位置生成对应生物或 Boss。"
            )));
        }

        // 若以上均未命中且列表仍空，读取真实中文 tooltip + lore（杜绝笼统占位文）
        if (itemUsages.isEmpty()) {
            String tipKey = "tooltip." + ns + "." + path;
            String loreKey = tipKey + ".lore";
            List<String> lines = new ArrayList<>();
            if (I18n.hasTranslation(tipKey)) {
                lines.add("功能定位：" + I18n.translate(tipKey));
            }
            if (I18n.hasTranslation(loreKey)) {
                lines.add("工程档案：" + I18n.translate(loreKey));
            }
            if (lines.isEmpty()) {
                lines.add("该物品当前没有下游合成配方，可作为独立道具、建筑材料或收藏品使用。");
            }
            itemUsages.add(infoCard("物品功能说明", target, lines));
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
                if (path.startsWith("crusher")) yield "粉碎机";
                if (path.startsWith("plate_press")) yield "板材压制机";
                if (path.startsWith("gear_cutter")) yield "齿轮加工机";
                if (path.startsWith("coil_former")) yield "线圈成型器";
                if (path.startsWith("electric_furnace")) yield "电炉";
                if (path.equals("centrifuge")) yield "工业离心机";
                if (path.equals("fuel_assembler")) yield "核燃料棒组装机";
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
        // 禁止 MC 1.21.1 Screen.render() 二次绘制原版/网格背景盖住前景终端
    }

    private void recomputeResponsiveLayout() {
        float availW = Math.max(120.0f, this.width - 8.0f);
        float availH = Math.max(100.0f, this.height - 8.0f);
        this.uiScale = Math.min(1.0f, Math.min(availW / PANEL_W, availH / PANEL_H));
        float virtW = this.width / this.uiScale;
        float virtH = this.height / this.uiScale;
        this.panelLeft = Math.round((virtW - PANEL_W) / 2.0f);
        this.panelTop = Math.round((virtH - PANEL_H) / 2.0f);
        if (this.searchField != null) {
            this.searchField.setX(this.panelLeft + 10);
            this.searchField.setY(this.panelTop + 34);
        }
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        this.hoveredStack = ItemStack.EMPTY;
        this.hoveredClickableItem = null;
        recomputeResponsiveLayout();
        context.fill(0, 0, this.width, this.height, 0xB8050A12);

        int smx = Math.round(mouseX / this.uiScale);
        int smy = Math.round(mouseY / this.uiScale);
        boolean scaled = this.uiScale < 0.999f;
        int left = this.panelLeft;
        int top = this.panelTop;

        if (scaled) {
            context.getMatrices().push();
            context.getMatrices().scale(this.uiScale, this.uiScale, 1.0f);
        }
        try {
        // 外框与深空主面板
        context.fill(left, top, left + PANEL_W, top + PANEL_H, THEME.borderDim());
        context.fill(left + 1, top + 1, left + PANEL_W - 1, top + PANEL_H - 1, THEME.bgOuter());
        context.fill(left + 2, top, left + PANEL_W - 2, top + 2, THEME.accentPrimary());
        UegPrimitives.drawCornerBrackets(context, left - 2, top - 2, PANEL_W + 4, PANEL_H + 4, 8, THEME.accentSecondary());

        // 顶栏标题 + 6 页签
        context.fill(left + 2, top + 2, left + PANEL_W - 2, top + 26, THEME.bgPanel());
        context.drawText(this.textRenderer, Text.literal("UEG 随身终端"), left + 10, top + 10, THEME.accentPrimary(), true);

        int tabX = left + 92;
        int tabW = 36;
        for (int i = 0; i < TABS.length; i++) {
            int bx = tabX + i * (tabW + 3);
            boolean sel = (i == activeTab);
            boolean hov = UegPrimitives.isInside(smx, smy, bx, top + 5, tabW, 18);
            context.fill(bx, top + 5, bx + tabW, top + 23, sel ? THEME.accentPrimary() : (hov ? THEME.borderMid() : THEME.borderDim()));
            context.fill(bx + 1, top + 6, bx + tabW - 1, top + 22, sel ? 0xFF14344B : THEME.bgSubpanel());
            int tw = this.textRenderer.getWidth(TABS[i]);
            context.drawText(this.textRenderer, Text.literal(TABS[i]), bx + (tabW - tw) / 2, top + 10,
                    sel ? 0xFFFFFFFF : THEME.textSecondary(), sel);
        }
        // [科技树] 独立交互全屏页快捷按钮
        int treeX = left + PANEL_W - 66;
        int treeW = 42;
        boolean treeHov = UegPrimitives.isInside(smx, smy, treeX, top + 5, treeW, 18);
        context.fill(treeX, top + 5, treeX + treeW, top + 23, treeHov ? 0xFFFFE27A : 0xFFF5B841);
        context.fill(treeX + 1, top + 6, treeX + treeW - 1, top + 22, treeHov ? 0xFF2B2410 : 0xFF1B190E);
        int treeTw = this.textRenderer.getWidth("科技树");
        context.drawText(this.textRenderer, Text.literal("科技树"), treeX + (treeW - treeTw) / 2, top + 10,
                0xFFFFE58A, true);
        // 右上关闭 [×]
        int closeX = left + PANEL_W - 20;
        boolean closeHov = UegPrimitives.isInside(smx, smy, closeX, top + 5, 15, 16);
        context.fill(closeX, top + 5, closeX + 15, top + 21, closeHov ? 0xFF8C2D2D : THEME.borderDim());
        context.drawText(this.textRenderer, Text.literal("×"), closeX + 5, top + 9, 0xFFFFB0B0, false);

        switch (activeTab) {
            case 0 -> renderProgressTab(context, left, top);
            case 1 -> renderMachinesTab(context, left, top, smx, smy);
            case 2 -> renderItemLookupTab(context, left, top, smx, smy);
            case 3 -> renderElementsTab(context, left, top, smx, smy);
            case 4 -> renderStarMapTab(context, left, top, smx, smy);
            case 5 -> renderLoreTab(context, left, top, smx, smy);
        }

        // 低透明扫描线
        long elapsed = Util.getMeasuringTimeMs() - openMs;
        int scanY = top + 28 + (int) ((elapsed / 42L) % (PANEL_H - 34));
        context.fill(left + 4, scanY, left + PANEL_W - 4, scanY + 1, 0x162ED4FF);

        super.render(context, smx, smy, delta);
        } finally {
            if (scaled) {
                context.getMatrices().pop();
            }
        }

        if (!this.hoveredStack.isEmpty()) {
            context.drawItemTooltip(this.textRenderer, this.hoveredStack, mouseX, mouseY);
        }
    }

    /* ---------- Tab 0: 进度总览、充能与核心操作速查 ---------- */
    private void renderProgressTab(DrawContext ctx, int left, int top) {
        int x = left + 12;
        int y = top + 34;
        int boxW = PANEL_W - 24;
        int era = ClientResearchCache.getMaxUnlockedEra();
        int elCnt = ClientResearchCache.unlockedElementCount();
        boolean creative = ClientResearchCache.isCreativeBypass();

        ctx.fill(x, y, x + boxW, y + 62, THEME.bgSubpanel());
        ctx.drawText(this.textRenderer,
                Text.literal("当前破译：E" + era + " / E6" + (creative ? " (创造全解)" : "") + "   |   11 元素破译：" + elCnt + " / 11"),
                x + 8, y + 7, THEME.accentSecondary(), true);

        // 自动换行渲染下一阶段目标，彻底杜绝右边穿模
        String goalStr = "下一目标：" + nextEraGoal(era);
        var wrappedGoal = this.textRenderer.wrapLines(Text.literal(goalStr), boxW - 16);
        int gyText = y + 20;
        for (int i = 0; i < Math.min(2, wrappedGoal.size()); i++) {
            ctx.drawText(this.textRenderer, wrappedGoal.get(i), x + 8, gyText + i * 10, THEME.textPrimary(), false);
        }

        // 7 时代进度条
        for (int e = 0; e <= 6; e++) {
            int bx = x + 8 + e * 51;
            boolean ok = creative || e <= era;
            ctx.fill(bx, y + 46, bx + 47, y + 55, ok ? THEME.accentPrimary() : THEME.borderDim());
            ctx.drawText(this.textRenderer, Text.literal("E" + e), bx + 17, y + 47, ok ? 0xFF06131E : THEME.textSecondary(), false);
        }

        // 核心操作 + 神兵充能指南
        int gy = y + 70;
        ctx.fill(x, gy, x + boxW, top + PANEL_H - 12, THEME.bgSubpanel());
        ctx.drawText(this.textRenderer, Text.literal("核心操作与神兵充能指南"), x + 8, gy + 7, THEME.accentPrimary(), true);
        String[] tips = {
                "⚡ 武器/神兵充能：① 放置【UEG 通用能量充能底座】接能后，站上去无线秒充全背包，或手持武器右键放入挂机充；",
                "   ② 背包带 [能量恢复接口/协议/传输] 自动回充神兵；也可潜行右键供能端口直充",
                "• 快捷查物与科技树：按 H 开独立全景科技树；悬停物品按 U 直查用途 / R 直查来源与 3×3 配方",
                "• 管道操作：空手普通右键查看能量与流率；空手潜行右键切换 [自动 / 抽取 / 断开]",
                "• 唯一遗迹与维度：点上方 [星图] 查看全部 11+1 座精装巨构博物馆坐标与双维度折跃门",
                "• 避坑提示：木/生/凋严禁进电炉（需走超临界真空冻干机）；以太反应塔断冷却会刷噬元生物"
        };
        int ty = gy + 21;
        for (String tip : tips) {
            var lines = this.textRenderer.wrapLines(Text.literal(tip), boxW - 16);
            for (var line : lines) {
                if (ty > top + PANEL_H - 20) break;
                ctx.drawText(this.textRenderer, line, x + 8, ty, tip.startsWith("⚡") ? 0xFFFFE066 : THEME.textPrimary(), false);
                ty += 11;
            }
            ty += 3;
        }
    }

    private static String nextEraGoal(int era) {
        return switch (era) {
            case 0 -> "将休眠舱启动光盘放入算力终端（0 耗能）破译 E1";
            case 1 -> "冶炼钢外壳与雷纹合金，装算力配件 Mk.I 破译 E2 核电与核废土折跃门";
            case 2 -> "建核裂变与制酸/酸浸产线，装 Mk.II 破译 E3 聚变与元素化工";
            case 3 -> "建托卡马克聚变堆与 EP 塔，装 Mk.III 破译 E4 以太彼岸维度";
            case 4 -> "高空捕集反物质并前往以太彼岸，装 Mk.IV 破译 E5-E6 终局";
            default -> "压制湮灭奇点，前往以太彼岸双界沙漏圣殿击败以太吞噬者！";
        };
    }

    /* ---------- Tab 1: 机器分槽量化配方查询（仅显示已探索破译设备与蓝图） ---------- */
    private void renderMachinesTab(DrawContext ctx, int left, int top, int mouseX, int mouseY) {
        int listX = left + 10;
        int listY = top + 34;
        int listW = 142;
        int rowH = 16;
        int visible = 12;

        List<MachineRecipeCatalog.MachineSummary> visMachines = visibleMachines();
        ctx.fill(listX, listY, listX + listW, top + PANEL_H - 12, THEME.bgSubpanel());
        if (visMachines.isEmpty()) {
            ctx.drawText(this.textRenderer, Text.literal("暂无已破译设备"), listX + 8, listY + 12, THEME.textSecondary(), false);
            return;
        }
        selectedMachineIdx = Math.max(0, Math.min(visMachines.size() - 1, selectedMachineIdx));
        machineScroll = Math.max(0, Math.min(Math.max(0, visMachines.size() - visible), machineScroll));
        for (int i = 0; i < visible; i++) {
            int idx = machineScroll + i;
            if (idx >= visMachines.size()) break;
            MachineRecipeCatalog.MachineSummary ms = visMachines.get(idx);
            int ry = listY + 3 + i * rowH;
            boolean sel = (idx == selectedMachineIdx);
            boolean hov = UegPrimitives.isInside(mouseX, mouseY, listX + 2, ry, listW - 4, rowH - 1);
            if (sel || hov) {
                ctx.fill(listX + 2, ry, listX + listW - 2, ry + rowH - 1, sel ? 0xFF17405C : 0xFF122638);
            }
            String txt = "E" + ms.era() + " " + ms.nameZh();
            ctx.drawText(this.textRenderer, Text.literal(this.textRenderer.trimToWidth(txt, listW - 8)),
                    listX + 5, ry + 4, sel ? 0xFFFFFFFF : THEME.textPrimary(), false);
        }
        int hiddenM = machines.size() - visMachines.size();
        if (hiddenM > 0) {
            ctx.drawText(this.textRenderer, Text.literal("未探索设备已隐藏: " + hiddenM + "台"),
                    listX + 5, top + PANEL_H - 22, 0xFF6B85A4, false);
        }

        int rx = listX + listW + 8;
        int rw = PANEL_W - (rx - left) - 10;
        int rh = PANEL_H - 46;
        ctx.fill(rx, listY, rx + rw, listY + rh, THEME.bgSubpanel());

        MachineRecipeCatalog.MachineSummary cur = visMachines.get(selectedMachineIdx);
        List<MachineRecipeCatalog.RecipeCard> allCards = MachineRecipeCatalog.recipesFor(cur.id());
        List<MachineRecipeCatalog.RecipeCard> cards = new ArrayList<>();
        for (MachineRecipeCatalog.RecipeCard rc : allCards) {
            if (ClientResearchCache.isUnlocked(rc.requiredEra(), rc.requiredElement())) {
                cards.add(rc);
            }
        }
        ctx.fill(rx, listY, rx + rw, listY + 16, THEME.bgPanel());
        ctx.drawText(this.textRenderer, Text.literal(cur.nameZh() + "（点图标查来源/用途）"), rx + 6, listY + 4, THEME.accentPrimary(), true);

        if (allCards.isEmpty()) {
            ctx.drawText(this.textRenderer, Text.literal("该设备为多方块/自动运行终端，无需固定输入配方"), rx + 8, listY + 26, THEME.textSecondary(), false);
            return;
        }
        if (cards.isEmpty()) {
            ctx.drawText(this.textRenderer, Text.literal("[未探索] 需在算力终端破译对应纪元/元素蓝图"),
                    rx + 10, listY + 32, 0xFFFF7878, true);
            return;
        }
        machineRecipePage = Math.max(0, Math.min(cards.size() - 1, machineRecipePage));
        MachineRecipeCatalog.RecipeCard c = cards.get(machineRecipePage);
        boolean unlocked = true;

        if (!unlocked) {
            ctx.drawText(this.textRenderer, Text.literal("[加密] 需在算力终端破译 E" + c.requiredEra()),
                    rx + 10, listY + 32, 0xFFFF7878, true);
        } else {
            int y = listY + 22;
            ctx.drawText(this.textRenderer, Text.literal("E" + c.requiredEra() + " · " + c.title()), rx + 8, y, THEME.textPrimary(), true);
            y += 13;
            ctx.drawText(this.textRenderer, Text.literal("▼ 输入"), rx + 8, y, THEME.accentPrimary(), false);
            y += 10;
            for (MachineRecipeCatalog.SlotEntry se : c.inputs()) {
                if (y > listY + rh - 66) break;
                drawEntryRow(ctx, se, rx + 8, y, rw - 16, mouseX, mouseY, true);
                y += 17;
            }
            if (!c.fluidIn().isEmpty()) {
                ctx.drawText(this.textRenderer, Text.literal("💧 " + c.fluidIn()), rx + 10, y, 0xFF66D9FF, false);
                y += 10;
            }
            ctx.fill(rx + 6, y, rx + rw - 6, y + 12, 0x88101C28);
            ctx.drawText(this.textRenderer, Text.literal(c.powerAndTime()), rx + 9, y + 2, 0xFFFFD866, false);
            y += 14;
            ctx.drawText(this.textRenderer, Text.literal("▲ 产出"), rx + 8, y, 0xFF68F0A8, false);
            y += 10;
            for (MachineRecipeCatalog.SlotEntry se : c.outputs()) {
                drawEntryRow(ctx, se, rx + 8, y, rw - 16, mouseX, mouseY, false);
                y += 17;
            }
            if (!c.fluidOut().isEmpty()) {
                ctx.drawText(this.textRenderer, Text.literal("💧 " + c.fluidOut()), rx + 10, y, 0xFF7CFFE2, false);
            }
            ctx.drawText(this.textRenderer, Text.literal(this.textRenderer.trimToWidth(c.note(), rw - 16)),
                    rx + 8, listY + rh - 26, THEME.textSecondary(), false);
        }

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

    /* ---------- Tab 2: 物品来源 & 用途反查（真 3×3 九宫格 + 充能说明） ---------- */
    private void renderItemLookupTab(DrawContext ctx, int left, int top, int mouseX, int mouseY) {
        int listX = left + 10;
        int listY = top + 54;
        int listW = 126;
        int rowH = 18;
        int visible = 9;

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

        // 来源 / 用途 切换子页签
        int subY = ry0 + 25;
        int halfW = (rw - 16) / 2;
        boolean srcSel = !lookupShowUsages;
        ctx.fill(rx + 6, subY, rx + 6 + halfW, subY + 15, srcSel ? THEME.accentPrimary() : THEME.borderDim());
        ctx.fill(rx + 7, subY + 1, rx + 5 + halfW, subY + 14, srcSel ? 0xFF153850 : 0xFF0D1824);
        String srcLabel = "▼ 来源 (" + itemSources.size() + ")";
        ctx.drawText(this.textRenderer, Text.literal(srcLabel),
                rx + 6 + (halfW - this.textRenderer.getWidth(srcLabel)) / 2, subY + 4,
                srcSel ? 0xFFFFFFFF : THEME.textSecondary(), srcSel);

        int ux = rx + 10 + halfW;
        ctx.fill(ux, subY, ux + halfW, subY + 15, !srcSel ? 0xFF56F0A8 : THEME.borderDim());
        ctx.fill(ux + 1, subY + 1, ux + halfW - 1, subY + 14, !srcSel ? 0xFF153C2C : 0xFF0D1824);
        String useLabel = "▲ 用途 (" + itemUsages.size() + ")";
        ctx.drawText(this.textRenderer, Text.literal(useLabel),
                ux + (halfW - this.textRenderer.getWidth(useLabel)) / 2, subY + 4,
                !srcSel ? 0xFFFFFFFF : THEME.textSecondary(), !srcSel);

        List<LookupRecipe> activeList = lookupShowUsages ? itemUsages : itemSources;
        int cardY = subY + 19;

        if (activeList.isEmpty()) {
            ctx.drawText(this.textRenderer,
                    Text.literal(lookupShowUsages ? "当前物品没有登记下游合成配方" : "当前物品没有登记合成配方"),
                    rx + 10, cardY + 18, THEME.textSecondary(), false);
        } else {
            lookupPage = Math.max(0, Math.min(activeList.size() - 1, lookupPage));
            LookupRecipe lr = activeList.get(lookupPage);
            ctx.drawText(this.textRenderer, Text.literal(this.textRenderer.trimToWidth(lr.title(), rw - 16)),
                    rx + 8, cardY, THEME.accentPrimary(), true);

            if (lr.isInfoCard()) {
                int iy = cardY + 15;
                int maxY = ry0 + rh - (selectedItem instanceof PoweredCombatItem ? 50 : 24);
                ctx.fill(rx + 6, iy - 3, rx + rw - 6, Math.max(iy + 24, maxY - 2), 0x880C1826);
                ctx.fill(rx + 6, iy - 3, rx + 8, Math.max(iy + 24, maxY - 2), lookupShowUsages ? 0xFF56F0A8 : THEME.accentPrimary());
                for (String para : lr.infoLines()) {
                    var wrapped = this.textRenderer.wrapLines(Text.literal("• " + para), rw - 22);
                    for (var line : wrapped) {
                        if (iy > maxY - 10) break;
                        ctx.drawText(this.textRenderer, line, rx + 12, iy, THEME.textPrimary(), false);
                        iy += 11;
                    }
                    iy += 4;
                }
            } else if (lr.isCraftingGrid() && lr.grid3x3Variants() != null) {
                // 真实 3×3 工作台九宫格矩阵（支持原版 Tag 多变体序列帧轮播）
                int gx0 = rx + 18;
                int gy0 = cardY + 15;
                int cell = 20;
                long frameStep = Util.getMeasuringTimeMs() / 1100L;
                ctx.fill(gx0 - 4, gy0 - 4, gx0 + cell * 3 + 4, gy0 + cell * 3 + 4, 0xAA0A131E);
                ctx.drawBorder(gx0 - 4, gy0 - 4, cell * 3 + 8, cell * 3 + 8, THEME.borderMid());
                for (int row = 0; row < 3; row++) {
                    for (int col = 0; col < 3; col++) {
                        int sx = gx0 + col * cell;
                        int sy = gy0 + row * cell;
                        ctx.fill(sx, sy, sx + 18, sy + 18, 0xFF101C2A);
                        ctx.drawBorder(sx, sy, 18, 18, 0xFF284864);
                        ItemStack[] variants = lr.grid3x3Variants()[row * 3 + col];
                        if (variants != null && variants.length > 0) {
                            ItemStack st = variants[(int) Math.floorMod(frameStep, variants.length)];
                            if (st != null && !st.isEmpty()) {
                                drawInteractiveItem(ctx, st, sx + 1, sy + 1, mouseX, mouseY);
                            }
                        }
                    }
                }
                // 中间科技箭头 + 右侧成品大槽位
                int arrowX = gx0 + cell * 3 + 18;
                int arrowY = gy0 + 24;
                ctx.drawText(this.textRenderer, Text.literal("━━▶"), arrowX, arrowY, THEME.accentSecondary(), true);

                int outX = arrowX + 32;
                int outY = gy0 + 18;
                ctx.fill(outX - 3, outY - 3, outX + 21, outY + 21, 0xFF163248);
                ctx.drawBorder(outX - 3, outY - 3, 24, 24, THEME.accentPrimary());
                drawInteractiveItem(ctx, lr.primaryResult(), outX + 1, outY + 1, mouseX, mouseY);
                ctx.drawText(this.textRenderer,
                        Text.literal("×" + lr.primaryResult().getCount()),
                        outX + 25, outY + 6, 0xFFFFFFFF, true);

                if (!lr.extraLine().isEmpty()) {
                    ctx.drawText(this.textRenderer, Text.literal(lr.extraLine()), gx0 - 2, gy0 + cell * 3 + 8, THEME.textSecondary(), false);
                }
            } else {
                // 机器 / 熔炉分槽工艺单（同步多变体序列帧轮播）
                int my = cardY + 13;
                for (int k = 0; k < Math.min(4, lr.machineInputs().size()); k++) {
                    drawEntryRow(ctx, lr.machineInputs().get(k), rx + 8, my, rw - 16, mouseX, mouseY, true);
                    my += 17;
                }
                if (!lr.extraLine().isEmpty()) {
                    ctx.fill(rx + 6, my, rx + rw - 6, my + 12, 0x88101C28);
                    ctx.drawText(this.textRenderer, Text.literal(this.textRenderer.trimToWidth(lr.extraLine(), rw - 18)),
                            rx + 9, my + 2, 0xFFFFD866, false);
                    my += 14;
                }
                for (int k = 0; k < Math.min(2, lr.machineOutputs().size()); k++) {
                    drawEntryRow(ctx, lr.machineOutputs().get(k), rx + 8, my, rw - 16, mouseX, mouseY, false);
                    my += 17;
                }
            }

            // 底部分页栏
            int fy = ry0 + rh - 15;
            ctx.fill(rx + 6, fy, rx + 28, fy + 12, THEME.bgPanel());
            ctx.drawText(this.textRenderer, Text.literal("◀"), rx + 14, fy + 2, lookupPage > 0 ? THEME.accentPrimary() : THEME.borderDim(), false);
            String ps = "条目 " + (lookupPage + 1) + " / " + activeList.size();
            ctx.drawText(this.textRenderer, Text.literal(ps), rx + (rw - this.textRenderer.getWidth(ps)) / 2, fy + 2, THEME.textPrimary(), false);
            ctx.fill(rx + rw - 28, fy, rx + rw - 6, fy + 12, THEME.bgPanel());
            ctx.drawText(this.textRenderer, Text.literal("▶"), rx + rw - 20, fy + 2, lookupPage + 1 < activeList.size() ? THEME.accentPrimary() : THEME.borderDim(), false);
        }

        // 若当前查询的是充能武器 / 能量恢复核心 / 湮灭护甲，显示醒目充能指南条！
        if (selectedItem instanceof PoweredCombatItem pci) {
            int cy = ry0 + rh - 44;
            ctx.fill(rx + 6, cy, rx + rw - 6, cy + 25, 0xCC0D2336);
            ctx.drawBorder(rx + 6, cy, rw - 12, 25, 0xFF2ED4FF);
            String capStr = String.format(Locale.ROOT, "⚡ 电容上限 %,d E", pci.maxEnergyCapacity());
            String howStr = (selectedItem instanceof EnergyRecoveryCoreItem)
                    ? "充能：站上【UEG 通用充能底座】无线快充；传输版潜行右键绑定锚点"
                    : "充能：站上【UEG 通用充能底座】秒充、右键放底座挂机充或带能量核心";
            ctx.drawText(this.textRenderer, Text.literal(capStr), rx + 10, cy + 3, 0xFFFFE066, true);
            ctx.drawText(this.textRenderer, Text.literal(this.textRenderer.trimToWidth(howStr, rw - 20)),
                    rx + 10, cy + 14, 0xFF9CEEFF, false);
        } else if (selectedItem instanceof AnnihilationArmorItem) {
            int cy = ry0 + rh - 38;
            ctx.fill(rx + 6, cy, rx + rw - 6, cy + 19, 0xCC0D2336);
            ctx.drawBorder(rx + 6, cy, rw - 12, 19, 0xFFD070FF);
            ctx.drawText(this.textRenderer, Text.literal("⚡ 终局湮灭战甲：永不磨损，免充能，全套提供飞行与免疫效果"),
                    rx + 10, cy + 5, 0xFFE6B8FF, false);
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
            boolean unl = isElementUnlocked(el);
            int bx = gx + (i % 6) * 62;
            int by = gy + (i / 6) * 24;
            boolean isA = unl && (el == elPrimary);
            boolean isB = unl && (el == elSecondary);
            ctx.fill(bx, by, bx + 58, by + 20, (isA || isB) ? el.primaryColor() : THEME.borderDim());
            ctx.fill(bx + 1, by + 1, bx + 57, by + 19, unl ? THEME.bgSubpanel() : 0xFF0A111D);
            ctx.fill(bx + 2, by + 4, bx + 5, by + 16, unl ? el.primaryColor() : 0xFF394C63);
            String tag = unl ? (el.nameZh() + (isA ? "[A]" : (isB ? "[B]" : ""))) : "???";
            ctx.drawText(this.textRenderer, Text.literal(tag), bx + 8, by + 6, unl ? 0xFFFFFFFF : 0xFF607690, isA || isB);
        }

        int cy = gy + 54;
        ctx.fill(gx, cy, left + PANEL_W - 12, cy + 48, THEME.bgSubpanel());
        if (!isElementUnlocked(elPrimary)) {
            ctx.drawText(this.textRenderer, Text.literal("🔒 尚未破译任何本征元素圣所芯片"), gx + 10, cy + 12, 0xFFFF8888, true);
            ctx.drawText(this.textRenderer, Text.literal("请在 E3+ 探索超级分研院获取统御定标芯片并在算力终端破译"), gx + 10, cy + 28, THEME.textSecondary(), false);
        } else {
            ctx.drawText(this.textRenderer, Text.literal("元素 A：" + elPrimary.nameZh() + " (" + elPrimary.nameEn() + ")  |  精炼：" + elPrimary.route().labelZh()),
                    gx + 8, cy + 7, elPrimary.primaryColor(), true);
            drawInteractiveItem(ctx, new ItemStack(AetherItems.crude(elPrimary)), gx + 10, cy + 24, mouseX, mouseY);
            ctx.drawText(this.textRenderer, Text.literal("→"), gx + 32, cy + 28, THEME.accentPrimary(), false);
            drawInteractiveItem(ctx, new ItemStack(AetherItems.refined(elPrimary)), gx + 44, cy + 24, mouseX, mouseY);
            ctx.drawText(this.textRenderer, Text.literal("→"), gx + 66, cy + 28, THEME.accentPrimary(), false);
            drawInteractiveItem(ctx, new ItemStack(AetherItems.compact(elPrimary)), gx + 78, cy + 24, mouseX, mouseY);
            ctx.drawText(this.textRenderer, Text.literal("神兵："), gx + 114, cy + 28, THEME.textSecondary(), false);
            drawInteractiveItem(ctx, new ItemStack(AetherItems.ELEMENT_BLADES.get(elPrimary)), gx + 148, cy + 24, mouseX, mouseY);
            drawInteractiveItem(ctx, new ItemStack(AetherItems.ELEMENT_RAILBOWS.get(elPrimary)), gx + 170, cy + 24, mouseX, mouseY);
            drawInteractiveItem(ctx, new ItemStack(AetherItems.ELEMENT_ARTIFACTS.get(elPrimary)), gx + 192, cy + 24, mouseX, mouseY);
        }

        int ry = cy + 56;
        ctx.fill(gx, ry, left + PANEL_W - 12, top + PANEL_H - 12, THEME.bgSubpanel());
        ElementReaction rxn = (isElementUnlocked(elPrimary) && isElementUnlocked(elSecondary))
                ? ElementReaction.lookup(elPrimary, elSecondary)
                : null;
        if (rxn == null) {
            ctx.drawText(this.textRenderer, Text.literal("需同时破译两个不同元素，再左/右键选中即可查阅双元素反应"), gx + 10, ry + 18, THEME.textSecondary(), false);
        } else {
            ctx.drawText(this.textRenderer,
                    Text.literal(elPrimary.nameZh() + " + " + elSecondary.nameZh() + "  →  " + rxn.nameZh() + " (" + rxn.nameEn() + ")"),
                    gx + 10, ry + 10, THEME.accentSecondary(), true);
            ctx.drawText(this.textRenderer,
                    Text.literal("机制：" + rxn.archetype().labelZh()
                            + "  |  倍率：" + String.format(Locale.ROOT, "%.2f×", rxn.damageMultiplier())
                            + "  |  范围：" + String.format(Locale.ROOT, "%.1fm", rxn.radius())),
                    gx + 10, ry + 26, THEME.textPrimary(), false);
            var lines = this.textRenderer.wrapLines(
                    Text.literal("实战用法：先用武器挂上 [" + elPrimary.nameZh() + "] 头顶印记，再用 [" + elSecondary.nameZh() + "] 命中即爆发 3D 反应并破除 Boss 相位护盾。"),
                    PANEL_W - 44);
            for (int i = 0; i < Math.min(2, lines.size()); i++) {
                ctx.drawText(this.textRenderer, lines.get(i), gx + 10, ry + 42 + i * 11, THEME.textSecondary(), false);
            }
        }
    }

    /* ---------- Tab 4: 11+1 唯一巨构博物馆遗迹星图与新维度导航 ---------- */
    private void renderStarMapTab(DrawContext ctx, int left, int top, int mouseX, int mouseY) {
        int x = left + 12;
        int y = top + 34;
        int w = PANEL_W - 24;

        ctx.fill(x, y, x + w, y + 32, THEME.bgSubpanel());
        ctx.drawText(this.textRenderer, Text.literal("全存档唯一 11+1 座巨构博物馆星图（每档严格仅各 1 座）"), x + 8, y + 6, THEME.accentPrimary(), true);
        ctx.drawText(this.textRenderer, Text.literal("维度折跃：E2 建[旧世焦土折跃门]赴核废土；E4 建[以太彼岸相位门]赴能量界"), x + 8, y + 19, 0xFFFFE066, false);

        int ly = y + 38;
        int lh = PANEL_H - 84;
        ctx.fill(x, ly, x + w, ly + lh, THEME.bgSubpanel());

        List<MonumentSyncPayload.Entry> rawList = ClientMonumentCache.entries();
        List<MonumentSyncPayload.Entry> list = new ArrayList<>();
        int curEra = ClientResearchCache.getMaxUnlockedEra();
        for (MonumentSyncPayload.Entry e : rawList) {
            if (ClientResearchCache.isCreativeBypass()) {
                list.add(e);
            } else {
                String dim = e.dimensionId() == null ? "" : e.dimensionId();
                int reqEra = dim.contains("aether") ? 4 : (dim.contains("wasteland") ? 2 : 3);
                if (curEra >= reqEra) {
                    list.add(e);
                }
            }
        }
        if (list.isEmpty()) {
            ctx.drawText(this.textRenderer, Text.literal(rawList.isEmpty()
                    ? "正在与服务器同步当前存档唯一遗迹星图..."
                    : "🔒 当前纪元（E" + curEra + "）尚未破译跨维星图坐标（E2 起逐步解锁）"),
                    x + 10, ly + 18, THEME.textSecondary(), false);
            return;
        }
        int visible = 8;
        monumentScroll = Math.max(0, Math.min(Math.max(0, list.size() - visible), monumentScroll));
        int rowH = 19;
        for (int i = 0; i < visible; i++) {
            int idx = monumentScroll + i;
            if (idx >= list.size()) break;
            MonumentSyncPayload.Entry e = list.get(idx);
            int ry = ly + 4 + i * rowH;
            ctx.fill(x + 4, ry, x + w - 4, ry + rowH - 2, 0x770E1C2B);
            int barCol = e.elementOrd() >= 0 && e.elementOrd() < ElementType.VALUES.length
                    ? ElementType.VALUES[e.elementOrd()].primaryColor()
                    : 0xFFD066FF;
            ctx.fill(x + 5, ry + 2, x + 8, ry + rowH - 4, barCol);
            ctx.drawText(this.textRenderer, Text.literal(e.nameZh()), x + 14, ry + 4, 0xFFFFFFFF, e.elementOrd() < 0);

            String dimZh = switch (e.dimensionId()) {
                case "minecraft:overworld" -> "主世界";
                case "annihilation:wasteland_remnant" -> "核废土旧世";
                case "annihilation:aether_realm" -> "以太彼岸";
                default -> e.dimensionId();
            };
            String coord = dimZh + "  (" + e.x() + ", " + e.z() + ")";
            ctx.drawText(this.textRenderer, Text.literal(coord), x + 170, ry + 4, 0xFF8CE6FF, false);

            String status = e.built() ? "已生成" : "未抵达";
            int stCol = e.built() ? 0xFF68F0A8 : 0xFFAAB8C8;
            ctx.drawText(this.textRenderer, Text.literal(status), x + w - this.textRenderer.getWidth(status) - 10, ry + 4, stCol, false);
        }
    }

    /* ---------- Tab 5: 宇宙背景与黑匣子档案 ---------- */
    private void renderLoreTab(DrawContext ctx, int left, int top, int mouseX, int mouseY) {
        int listX = left + 10;
        int listY = top + 34;
        int listW = 118;
        String[] chapters = {
                "01 镜像双宇宙", "02 双界沙漏引擎", "03 沙漏翻面灾变", "04 休眠舱与火种",
                "05 合金阶梯铁律", "06 十一平等圣所", "07 聚变与湮灭核", "08 封堵双界彼岸",
                "生态 维度与 Boss"
        };
        ctx.fill(listX, listY, listX + listW, top + PANEL_H - 12, THEME.bgSubpanel());
        for (int i = 0; i < chapters.length; i++) {
            int ry = listY + 4 + i * 20;
            boolean sel = (i == selectedLoreIdx);
            boolean hov = UegPrimitives.isInside(mouseX, mouseY, listX + 2, ry, listW - 4, 18);
            if (sel || hov) {
                ctx.fill(listX + 2, ry, listX + listW - 2, ry + 18, sel ? 0xFF17405C : 0xFF122638);
            }
            ctx.drawText(this.textRenderer, Text.literal(chapters[i]), listX + 6, ry + 5, sel ? 0xFFFFFFFF : THEME.textPrimary(), false);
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
            title = "双新维度 · 终局 Boss 与精英生态";
            paragraphs = List.of(
                    "以太吞噬者 (终局超巨构 Boss)：栖身以太彼岸唯一 249×245 双界沙漏总控星港圣殿（含黄金纪元总博物馆、生态休眠穹顶与三层轨道司令舰桥），需 4 磁环+4 稳定器+湮灭奇点激活，三阶段 4200 HP 团本决战。",
                    "11 元素圣所守卫者 (真 Boss)：镇守 11 座唯一 169×159 UEG 本征元素分研院超级综合体（含公共科学博物馆、四层分主题科研楼、穿梭机停机坪与地下金库），950 HP 双阶段 + 11 种专属元素大招。",
                    "核废土旧世 (E2-E3)：沙漏翻面灾变残骸，3× 铀/钨/钴/萤石富矿带，坐落 地/凋 两座 169×159 超级分研院，游荡衰变辐射畸变体与熔核锻造傀儡。",
                    "能量界·以太彼岸 (E4-E6)：镜像能量宇宙浮岛星海，坐落 光/空 两座 169×159 超级分研院与中心唯一 249×245 双界沙漏总控星港圣殿。"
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
        recomputeResponsiveLayout();
        double smx = mouseX / this.uiScale;
        double smy = mouseY / this.uiScale;
        int mx = (int) Math.round(smx);
        int my = (int) Math.round(smy);
        int left = this.panelLeft;
        int top = this.panelTop;

        // 点任何物品图标直接跳转到「查物」反查 3×3 配方与用途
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

        // [科技树] 独立全景页面跳转
        if (button == 0 && UegPrimitives.isInside(mx, my, left + PANEL_W - 66, top + 5, 42, 18)) {
            playSound(AetherSounds.UI_CLICK_BLIP, 0.5f, 1.16f);
            if (this.client != null) {
                this.client.setScreen(new UegTechTreeScreen(this));
            }
            return true;
        }

        // 顶部 6 页签切换
        int tabX = left + 92;
        int tabW = 36;
        for (int i = 0; i < TABS.length; i++) {
            if (button == 0 && UegPrimitives.isInside(mx, my, tabX + i * (tabW + 3), top + 5, tabW, 18)) {
                this.activeTab = i;
                updateWidgetVisibility();
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.1f);
                return true;
            }
        }

        if (activeTab == 1) {
            List<MachineRecipeCatalog.MachineSummary> visMachines = visibleMachines();
            int listX = left + 10, listY = top + 34, listW = 142;
            for (int i = 0; i < 12; i++) {
                int idx = machineScroll + i;
                if (idx >= visMachines.size()) break;
                if (button == 0 && UegPrimitives.isInside(mx, my, listX + 2, listY + 3 + i * 16, listW - 4, 15)) {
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
            int listX = left + 10, listY = top + 54, listW = 126;
            for (int i = 0; i < 9; i++) {
                int idx = itemScroll + i;
                if (idx >= filteredItems.size()) break;
                if (button == 0 && UegPrimitives.isInside(mx, my, listX + 2, listY + 3 + i * 18, listW - 4, 17)) {
                    this.selectedItem = filteredItems.get(idx);
                    rebuildItemLookup(this.selectedItem);
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.08f);
                    return true;
                }
            }
            // 右侧来源/用途切换 & 配方翻页
            int rx = listX + listW + 8, ry0 = top + 34, rw = PANEL_W - (rx - left) - 10, rh = PANEL_H - 46;
            int subY = ry0 + 25, halfW = (rw - 16) / 2;
            if (button == 0 && UegPrimitives.isInside(mx, my, rx + 6, subY, halfW, 15)) {
                lookupShowUsages = false;
                lookupPage = 0;
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.05f);
                return true;
            }
            if (button == 0 && UegPrimitives.isInside(mx, my, rx + 10 + halfW, subY, halfW, 15)) {
                lookupShowUsages = true;
                lookupPage = 0;
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.12f);
                return true;
            }
            int fy = ry0 + rh - 15;
            List<LookupRecipe> activeList = lookupShowUsages ? itemUsages : itemSources;
            if (button == 0 && UegPrimitives.isInside(mx, my, rx + 6, fy, 22, 12) && lookupPage > 0) {
                lookupPage--;
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.0f);
                return true;
            }
            if (button == 0 && UegPrimitives.isInside(mx, my, rx + rw - 28, fy, 22, 12) && lookupPage + 1 < activeList.size()) {
                lookupPage++;
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.12f);
                return true;
            }
        } else if (activeTab == 3) {
            int gx = left + 12, gy = top + 48;
            for (int i = 0; i < ElementType.VALUES.length; i++) {
                if (!isElementUnlocked(ElementType.VALUES[i])) continue;
                int bx = gx + (i % 6) * 62;
                int by = gy + (i / 6) * 24;
                if (UegPrimitives.isInside(mx, my, bx, by, 58, 20)) {
                    if (button == 1) elSecondary = ElementType.VALUES[i];
                    else elPrimary = ElementType.VALUES[i];
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.15f);
                    return true;
                }
            }
        } else if (activeTab == 5) {
            int listX = left + 10, listY = top + 34, listW = 118;
            for (int i = 0; i < 9; i++) {
                if (button == 0 && UegPrimitives.isInside(mx, my, listX + 2, listY + 4 + i * 20, listW - 4, 18)) {
                    selectedLoreIdx = i;
                    playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, 1.05f);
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
        return super.mouseDragged(mouseX / this.uiScale, mouseY / this.uiScale, button,
                deltaX / this.uiScale, deltaY / this.uiScale);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double horizontalAmount, double verticalAmount) {
        recomputeResponsiveLayout();
        double smx = mouseX / this.uiScale;
        double smy = mouseY / this.uiScale;
        int dir = verticalAmount > 0 ? -1 : 1;
        int left = this.panelLeft;
        if (activeTab == 1) {
            machineScroll = Math.max(0, Math.min(Math.max(0, machines.size() - 12), machineScroll + dir));
            return true;
        }
        if (activeTab == 2) {
            if (smx < left + 144) {
                itemScroll = Math.max(0, Math.min(Math.max(0, filteredItems.size() - 9), itemScroll + dir));
            } else {
                List<LookupRecipe> activeList = lookupShowUsages ? itemUsages : itemSources;
                lookupPage = Math.max(0, Math.min(Math.max(0, activeList.size() - 1), lookupPage + dir));
            }
            return true;
        }
        if (activeTab == 4) {
            monumentScroll = Math.max(0, Math.min(Math.max(0, ClientMonumentCache.entries().size() - 8), monumentScroll + dir));
            return true;
        }
        return super.mouseScrolled(smx, smy, horizontalAmount, verticalAmount);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        boolean typing = (this.searchField != null && this.searchField.isFocused());
        if (!typing && (keyCode == GLFW.GLFW_KEY_U || keyCode == GLFW.GLFW_KEY_R)) {
            boolean wantUsages = (keyCode == GLFW.GLFW_KEY_U);
            Item target = this.hoveredClickableItem != null ? this.hoveredClickableItem : this.selectedItem;
            if (target != null) {
                this.selectedItem = target;
                this.activeTab = 2;
                rebuildItemLookup(target, wantUsages);
                updateWidgetVisibility();
                playSound(AetherSounds.UI_CLICK_BLIP, 0.45f, wantUsages ? 1.16f : 1.05f);
                return true;
            }
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    private static void playSound(net.minecraft.sound.SoundEvent snd, float vol, float pitch) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc != null && mc.getSoundManager() != null) {
            mc.getSoundManager().play(PositionedSoundInstance.master(snd, pitch, vol));
        }
    }
}
