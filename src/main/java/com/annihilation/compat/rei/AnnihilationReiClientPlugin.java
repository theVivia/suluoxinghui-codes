package com.annihilation.compat.rei;

import com.annihilation.Annihilation;
import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.compat.ModRecipeBridge;
import me.shedaniel.math.Point;
import me.shedaniel.math.Rectangle;
import me.shedaniel.rei.api.client.gui.Renderer;
import me.shedaniel.rei.api.client.gui.widgets.Widget;
import me.shedaniel.rei.api.client.gui.widgets.Widgets;
import me.shedaniel.rei.api.client.plugins.REIClientPlugin;
import me.shedaniel.rei.api.client.registry.category.CategoryRegistry;
import me.shedaniel.rei.api.client.registry.display.DisplayCategory;
import me.shedaniel.rei.api.client.registry.display.DisplayRegistry;
import me.shedaniel.rei.api.client.registry.screen.ExclusionZones;
import me.shedaniel.rei.api.common.category.CategoryIdentifier;
import me.shedaniel.rei.api.common.display.Display;
import me.shedaniel.rei.api.common.entry.EntryIngredient;
import me.shedaniel.rei.api.common.util.EntryIngredients;
import me.shedaniel.rei.api.common.util.EntryStacks;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.item.ItemStack;
import net.minecraft.recipe.RecipeManager;
import net.minecraft.text.Text;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * REI (Roughly Enough Items) 1.21.1 Fabric 原生客户端适配插件：
 * - 注册全模组 31 套自定义机器 DisplayCategory 与完整 Display（含 JSON 机台 + 全部现代化工/核电/聚变/奇点/终局机台）
 * - 注册全部工作站催化剂（含 Mk.I~Mk.V）
 * - 注册 UegMachineScreen 避让区域（REI 侧边物品栏自动避开顶部铭牌与展开后的右侧 [蓝图] 抽屉）
 */
public final class AnnihilationReiClientPlugin implements REIClientPlugin {

    private final Map<String, CategoryIdentifier<UegReiDisplay>> categoryIds = new LinkedHashMap<>();

    private CategoryIdentifier<UegReiDisplay> idFor(ModRecipeBridge.CategorySpec cat) {
        return categoryIds.computeIfAbsent(cat.id(), id -> CategoryIdentifier.of(Annihilation.MOD_ID, id));
    }

    @Override
    public void registerCategories(CategoryRegistry registry) {
        for (ModRecipeBridge.CategorySpec cat : ModRecipeBridge.categories()) {
            CategoryIdentifier<UegReiDisplay> cid = idFor(cat);
            registry.add(new UegReiCategory(cat, cid));
            for (ItemStack catalyst : cat.catalysts()) {
                if (!catalyst.isEmpty()) {
                    registry.addWorkstations(cid, EntryStacks.of(catalyst));
                }
            }
        }
    }

    @Override
    public void registerDisplays(DisplayRegistry registry) {
        MinecraftClient mc = MinecraftClient.getInstance();
        RecipeManager manager = (mc != null && mc.world != null) ? mc.world.getRecipeManager() : null;
        for (ModRecipeBridge.CategorySpec cat : ModRecipeBridge.categories()) {
            CategoryIdentifier<UegReiDisplay> cid = idFor(cat);
            for (ModRecipeBridge.CompatRecipe r : ModRecipeBridge.recipesFor(cat, manager)) {
                registry.add(new UegReiDisplay(cid, r));
            }
        }
    }

    @Override
    @SuppressWarnings({"unchecked", "rawtypes"})
    public void registerExclusionZones(ExclusionZones zones) {
        zones.register((Class) UegMachineScreen.class, screen -> {
            UegMachineScreen<?> ueg = (UegMachineScreen<?>) screen;
            List<Rectangle> rects = new ArrayList<>(2);
            int[] plaque = ueg.getTopPlaqueScreenRect();
            if (plaque != null && plaque[2] > 0 && plaque[3] > 0) {
                rects.add(new Rectangle(plaque[0], plaque[1], plaque[2], plaque[3]));
            }
            int[] drawer = ueg.getBlueprintDrawerScreenRect();
            if (drawer != null && drawer[2] > 0 && drawer[3] > 0) {
                rects.add(new Rectangle(drawer[0], drawer[1], drawer[2], drawer[3]));
            }
            return rects;
        });
    }

    public static final class UegReiDisplay implements Display {
        private final CategoryIdentifier<UegReiDisplay> categoryId;
        private final ModRecipeBridge.CompatRecipe recipe;
        private final List<EntryIngredient> inputs;
        private final List<EntryIngredient> outputs;

        public UegReiDisplay(CategoryIdentifier<UegReiDisplay> categoryId, ModRecipeBridge.CompatRecipe recipe) {
            this.categoryId = categoryId;
            this.recipe = recipe;
            List<EntryIngredient> ins = new ArrayList<>();
            for (ModRecipeBridge.SlotStacks ss : recipe.inputs()) {
                ins.add(EntryIngredients.ofItemStacks(ss.stacks()));
            }
            List<EntryIngredient> outs = new ArrayList<>();
            for (ModRecipeBridge.SlotStacks ss : recipe.outputs()) {
                outs.add(EntryIngredients.ofItemStacks(ss.stacks()));
            }
            this.inputs = List.copyOf(ins);
            this.outputs = List.copyOf(outs);
        }

        public ModRecipeBridge.CompatRecipe recipe() {
            return recipe;
        }

        @Override
        public List<EntryIngredient> getInputEntries() {
            return inputs;
        }

        @Override
        public List<EntryIngredient> getOutputEntries() {
            return outputs;
        }

        @Override
        public CategoryIdentifier<?> getCategoryIdentifier() {
            return categoryId;
        }
    }

    private static final class UegReiCategory implements DisplayCategory<UegReiDisplay> {
        private static final int W = 172;
        private static final int H = 82;

        private final ModRecipeBridge.CategorySpec spec;
        private final CategoryIdentifier<UegReiDisplay> cid;

        private UegReiCategory(ModRecipeBridge.CategorySpec spec, CategoryIdentifier<UegReiDisplay> cid) {
            this.spec = spec;
            this.cid = cid;
        }

        @Override
        public CategoryIdentifier<? extends UegReiDisplay> getCategoryIdentifier() {
            return cid;
        }

        @Override
        public Text getTitle() {
            return Text.literal(spec.title());
        }

        @Override
        public Renderer getIcon() {
            return EntryStacks.of(spec.icon());
        }

        @Override
        public int getDisplayWidth(UegReiDisplay display) {
            return W;
        }

        @Override
        public int getDisplayHeight() {
            return H;
        }

        @Override
        public List<Widget> setupDisplay(UegReiDisplay display, Rectangle bounds) {
            List<Widget> widgets = new ArrayList<>();
            ModRecipeBridge.CompatRecipe r = display.recipe();
            int bx = bounds.x;
            int by = bounds.y;
            int bw = bounds.width;
            int bh = bounds.height;

            // UEG 深空工业底板与遥测文字
            widgets.add(Widgets.createDrawableWidget((ctx, mouseX, mouseY, delta) -> {
                ctx.fill(bx, by, bx + bw, by + bh, 0xFF1B3347);
                ctx.fill(bx + 1, by + 1, bx + bw - 1, by + bh - 1, 0xFF0A131E);
                ctx.fill(bx + 2, by, bx + bw - 2, by + 1, 0xFF38D4F8);
                ctx.fill(bx + 2, by + 2, bx + bw - 2, by + 14, 0xFF112030);

                TextRenderer tr = MinecraftClient.getInstance().textRenderer;
                if (tr != null) {
                    String header = (r.tierBadge() != null && !r.tierBadge().isEmpty())
                            ? ("[" + r.tierBadge() + "] " + r.title())
                            : r.title();
                    ctx.drawText(tr, tr.trimToWidth(header, bw - 10), bx + 5, by + 4, 0xFF9EE8FF, false);

                    String line1 = !r.fluidLine().isEmpty() ? r.fluidLine() : r.powerLine();
                    String line2 = !r.fluidLine().isEmpty() ? r.powerLine() : r.note();
                    if (line1 != null && !line1.isEmpty()) {
                        ctx.drawText(tr, tr.trimToWidth(line1, bw - 10), bx + 5, by + bh - 22, 0xFF66D9FF, false);
                    }
                    if (line2 != null && !line2.isEmpty()) {
                        ctx.drawText(tr, tr.trimToWidth(line2, bw - 10), bx + 5, by + bh - 11, 0xFFFFD866, false);
                    }
                }
            }));

            List<EntryIngredient> ins = display.getInputEntries();
            boolean twoRows = ins.size() > 4;
            for (int i = 0; i < Math.min(7, ins.size()); i++) {
                int col = twoRows ? (i % 4) : i;
                int row = twoRows ? (i / 4) : 0;
                int sx = bx + 7 + col * 20;
                int sy = by + (twoRows ? (17 + row * 20) : 25);
                widgets.add(Widgets.createSlot(new Point(sx, sy)).entries(ins.get(i)).markInput());
            }

            widgets.add(Widgets.createArrow(new Point(bx + 94, by + 25)));

            List<EntryIngredient> outs = display.getOutputEntries();
            for (int i = 0; i < Math.min(2, outs.size()); i++) {
                int sx = bx + (outs.size() == 1 ? 138 : (124 + i * 22));
                int sy = by + 25;
                widgets.add(Widgets.createSlot(new Point(sx, sy)).entries(outs.get(i)).markOutput());
            }

            return widgets;
        }
    }
}
