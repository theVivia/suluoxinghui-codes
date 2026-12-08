package com.annihilation.compat.jei;

import com.annihilation.Annihilation;
import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.compat.ModRecipeBridge;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.gui.builder.IRecipeLayoutBuilder;
import mezz.jei.api.gui.builder.IRecipeSlotBuilder;
import mezz.jei.api.gui.drawable.IDrawable;
import mezz.jei.api.gui.handlers.IGuiContainerHandler;
import mezz.jei.api.gui.ingredient.IRecipeSlotsView;
import mezz.jei.api.helpers.IGuiHelper;
import mezz.jei.api.recipe.IFocusGroup;
import mezz.jei.api.recipe.RecipeIngredientRole;
import mezz.jei.api.recipe.RecipeType;
import mezz.jei.api.recipe.category.IRecipeCategory;
import mezz.jei.api.registration.IGuiHandlerRegistration;
import mezz.jei.api.registration.IRecipeCatalystRegistration;
import mezz.jei.api.registration.IRecipeCategoryRegistration;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.util.math.Rect2i;
import net.minecraft.item.ItemStack;
import net.minecraft.recipe.RecipeManager;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * JEI 1.21.1 Fabric 原生适配插件：
 * - 注册全模组 31 套自定义机器配方分类与完整配方（含全部 JSON 机台 + 现代化工/核电/聚变/奇点/终局机台）
 * - 注册全部催化剂工作站（含 Mk.I~Mk.V）
 * - 注册 UegMachineScreen 避让区域（JEI 物品列表自动避开顶部铭牌与展开后的右侧 [蓝图] 抽屉）
 */
@JeiPlugin
public final class AnnihilationJeiPlugin implements IModPlugin {

    private static final Identifier PLUGIN_UID = Annihilation.id("jei_plugin");
    private final Map<String, RecipeType<ModRecipeBridge.CompatRecipe>> recipeTypes = new LinkedHashMap<>();

    @Override
    public Identifier getPluginUid() {
        return PLUGIN_UID;
    }

    private RecipeType<ModRecipeBridge.CompatRecipe> typeFor(ModRecipeBridge.CategorySpec cat) {
        return recipeTypes.computeIfAbsent(cat.id(),
                id -> RecipeType.create(Annihilation.MOD_ID, id, ModRecipeBridge.CompatRecipe.class));
    }

    @Override
    public void registerCategories(IRecipeCategoryRegistration registration) {
        IGuiHelper guiHelper = registration.getJeiHelpers().getGuiHelper();
        for (ModRecipeBridge.CategorySpec cat : ModRecipeBridge.categories()) {
            registration.addRecipeCategories(new UegJeiCategory(cat, typeFor(cat), guiHelper));
        }
    }

    @Override
    public void registerRecipes(IRecipeRegistration registration) {
        MinecraftClient mc = MinecraftClient.getInstance();
        RecipeManager manager = (mc != null && mc.world != null) ? mc.world.getRecipeManager() : null;
        for (ModRecipeBridge.CategorySpec cat : ModRecipeBridge.categories()) {
            List<ModRecipeBridge.CompatRecipe> list = ModRecipeBridge.recipesFor(cat, manager);
            if (!list.isEmpty()) {
                registration.addRecipes(typeFor(cat), list);
            }
        }
    }

    @Override
    public void registerRecipeCatalysts(IRecipeCatalystRegistration registration) {
        for (ModRecipeBridge.CategorySpec cat : ModRecipeBridge.categories()) {
            RecipeType<ModRecipeBridge.CompatRecipe> type = typeFor(cat);
            for (ItemStack catalyst : cat.catalysts()) {
                if (!catalyst.isEmpty()) {
                    registration.addRecipeCatalyst(catalyst, type);
                }
            }
        }
    }

    @Override
    @SuppressWarnings({"unchecked", "rawtypes"})
    public void registerGuiHandlers(IGuiHandlerRegistration registration) {
        registration.addGenericGuiContainerHandler((Class) UegMachineScreen.class,
                new IGuiContainerHandler<UegMachineScreen<?>>() {
                    @Override
                    public List<Rect2i> getGuiExtraAreas(UegMachineScreen<?> screen) {
                        List<Rect2i> areas = new ArrayList<>(2);
                        int[] plaque = screen.getTopPlaqueScreenRect();
                        if (plaque != null && plaque[2] > 0 && plaque[3] > 0) {
                            areas.add(new Rect2i(plaque[0], plaque[1], plaque[2], plaque[3]));
                        }
                        int[] drawer = screen.getBlueprintDrawerScreenRect();
                        if (drawer != null && drawer[2] > 0 && drawer[3] > 0) {
                            areas.add(new Rect2i(drawer[0], drawer[1], drawer[2], drawer[3]));
                        }
                        return areas;
                    }
                });
    }

    private static final class UegJeiCategory implements IRecipeCategory<ModRecipeBridge.CompatRecipe> {
        private static final int W = 166;
        private static final int H = 76;

        private final ModRecipeBridge.CategorySpec spec;
        private final RecipeType<ModRecipeBridge.CompatRecipe> type;
        private final IDrawable icon;

        private UegJeiCategory(ModRecipeBridge.CategorySpec spec,
                               RecipeType<ModRecipeBridge.CompatRecipe> type,
                               IGuiHelper helper) {
            this.spec = spec;
            this.type = type;
            this.icon = helper.createDrawableItemStack(spec.icon());
        }

        @Override
        public RecipeType<ModRecipeBridge.CompatRecipe> getRecipeType() {
            return type;
        }

        @Override
        public Text getTitle() {
            return Text.literal(spec.title());
        }

        @Override
        public IDrawable getIcon() {
            return icon;
        }

        @Override
        public int getWidth() {
            return W;
        }

        @Override
        public int getHeight() {
            return H;
        }

        @Override
        public void setRecipe(IRecipeLayoutBuilder builder, ModRecipeBridge.CompatRecipe recipe, IFocusGroup focuses) {
            List<ModRecipeBridge.SlotStacks> ins = recipe.inputs();
            int nIn = ins.size();
            boolean twoRows = nIn > 4;
            for (int i = 0; i < Math.min(7, nIn); i++) {
                ModRecipeBridge.SlotStacks slot = ins.get(i);
                int col = twoRows ? (i % 4) : i;
                int row = twoRows ? (i / 4) : 0;
                int sx = 6 + col * 20;
                int sy = twoRows ? (15 + row * 20) : 23;
                RecipeIngredientRole role = slot.consumed() ? RecipeIngredientRole.INPUT : RecipeIngredientRole.CATALYST;
                IRecipeSlotBuilder sb = builder.addSlot(role, sx, sy).addItemStacks(slot.stacks());
                if (!slot.consumed()) {
                    sb.addRichTooltipCallback((view, tooltip) ->
                            tooltip.add(Text.literal("§a[不消耗催化剂/模具]")));
                }
            }

            List<ModRecipeBridge.SlotStacks> outs = recipe.outputs();
            for (int i = 0; i < Math.min(2, outs.size()); i++) {
                int sx = (outs.size() == 1) ? 136 : (120 + i * 22);
                int sy = 23;
                builder.addSlot(RecipeIngredientRole.OUTPUT, sx, sy).addItemStacks(outs.get(i).stacks());
            }
        }

        @Override
        public void draw(ModRecipeBridge.CompatRecipe recipe, IRecipeSlotsView slotsView,
                         DrawContext ctx, double mouseX, double mouseY) {
            // UEG 深空工业底板
            ctx.fill(0, 0, W, H, 0xFF1B3347);
            ctx.fill(1, 1, W - 1, H - 1, 0xFF0A131E);
            ctx.fill(2, 0, W - 2, 1, 0xFF38D4F8);

            TextRenderer tr = MinecraftClient.getInstance().textRenderer;
            if (tr == null) return;

            // 顶栏标题 + 时代/档位角标
            ctx.fill(2, 2, W - 2, 13, 0xFF112030);
            String header = (recipe.tierBadge() != null && !recipe.tierBadge().isEmpty())
                    ? ("[" + recipe.tierBadge() + "] " + recipe.title())
                    : recipe.title();
            ctx.drawText(tr, tr.trimToWidth(header, W - 10), 5, 4, 0xFF9EE8FF, false);

            // 输入槽底框
            int nIn = Math.min(7, recipe.inputs().size());
            boolean twoRows = nIn > 4;
            for (int i = 0; i < nIn; i++) {
                int col = twoRows ? (i % 4) : i;
                int row = twoRows ? (i / 4) : 0;
                int sx = 5 + col * 20;
                int sy = (twoRows ? (14 + row * 20) : 22);
                boolean cat = !recipe.inputs().get(i).consumed();
                ctx.fill(sx, sy, sx + 18, sy + 18, cat ? 0xFF28744A : 0xFF23425B);
                ctx.fill(sx + 1, sy + 1, sx + 17, sy + 17, 0xFF0E1B28);
            }

            // 中央箭头
            int arrowX = twoRows ? 92 : 94;
            ctx.fill(arrowX, 30, arrowX + 16, 32, 0xFF38D4F8);
            ctx.drawText(tr, Text.literal("▶"), arrowX + 14, 27, 0xFF66E8FF, false);

            // 输出槽底框
            int nOut = Math.min(2, recipe.outputs().size());
            for (int i = 0; i < nOut; i++) {
                int sx = (nOut == 1) ? 135 : (119 + i * 22);
                int sy = 22;
                ctx.fill(sx, sy, sx + 18, sy + 18, 0xFF2A6B52);
                ctx.fill(sx + 1, sy + 1, sx + 17, sy + 17, 0xFF0D1D1A);
            }

            // 底部能耗/流体/工艺说明条
            String line1 = !recipe.fluidLine().isEmpty() ? recipe.fluidLine() : recipe.powerLine();
            String line2 = !recipe.fluidLine().isEmpty() ? recipe.powerLine() : recipe.note();
            if (line1 != null && !line1.isEmpty()) {
                ctx.drawText(tr, tr.trimToWidth(line1, W - 10), 5, 56, 0xFF66D9FF, false);
            }
            if (line2 != null && !line2.isEmpty()) {
                ctx.drawText(tr, tr.trimToWidth(line2, W - 10), 5, 66, 0xFFFFD866, false);
            }
        }
    }
}
