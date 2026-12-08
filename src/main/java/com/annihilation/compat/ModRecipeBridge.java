package com.annihilation.compat;

import com.annihilation.Annihilation;
import com.annihilation.Block.Machines.MachineKind;
import com.annihilation.aether.research.MachineRecipeCatalog;
import com.annihilation.recipe.MachineRecipeInput;
import com.annihilation.recipe.MachineRecipeView;
import com.annihilation.recipe.ModRecipeType;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.recipe.Ingredient;
import net.minecraft.recipe.Recipe;
import net.minecraft.recipe.RecipeEntry;
import net.minecraft.recipe.RecipeManager;
import net.minecraft.recipe.RecipeType;
import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 纯原版/模组侧配方聚合桥（零 JEI/REI 依赖）：
 * 统一向 JEI 与 REI 导出全模组 32 套自定义机器分类与完整配方（含全部 JSON 机器配方 + 现代化工/核电/聚变/奇点/终局工艺单），
 * 确保客户端未安装 JEI 或 REI 时零额外类加载与零崩溃。
 */
public final class ModRecipeBridge {

    public record SlotStacks(String slotTag, List<ItemStack> stacks, boolean consumed) {
    }

    public record CompatRecipe(
            String categoryId,
            String title,
            String tierBadge,
            List<SlotStacks> inputs,
            List<SlotStacks> outputs,
            String fluidLine,
            String powerLine,
            String note
    ) {
    }

    public record CategorySpec(
            String id,
            String title,
            ItemStack icon,
            List<ItemStack> catalysts,
            List<MachineKind> jsonKinds,
            @Nullable String catalogMachineId,
            boolean keepAllTierVariants
    ) {
    }

    private static final Set<String> JSON_CATALOG_IDS = Set.of(
            "crusher_mk1", "plate_press_mk1", "gear_cutter_mk1",
            "coil_former_mk1", "electric_furnace_mk1", "alloy_smelter_mk1",
            "centrifuge", "fuel_assembler"
    );

    private static List<CategorySpec> cachedCategories = null;

    public static List<CategorySpec> categories() {
        if (cachedCategories != null) {
            return cachedCategories;
        }
        List<CategorySpec> list = new ArrayList<>();

        // 1) 8 大 JSON RecipeManager 驱动工业机家族（含 Mk.I~Mk.V 全部 32 台实机催化剂）
        list.add(jsonFamily("crusher", "粉碎机 (Mk.I~V)",
                List.of(MachineKind.CRUSHER_MK1, MachineKind.CRUSHER_MK2, MachineKind.CRUSHER_MK3,
                        MachineKind.CRUSHER_MK4, MachineKind.CRUSHER_MK5), true));
        list.add(jsonFamily("plate_press", "板材压制机 (Mk.I~V)",
                List.of(MachineKind.PLATE_PRESS_MK1, MachineKind.PLATE_PRESS_MK2, MachineKind.PLATE_PRESS_MK3,
                        MachineKind.PLATE_PRESS_MK4, MachineKind.PLATE_PRESS_MK5), false));
        list.add(jsonFamily("gear_cutter", "齿轮加工机 (Mk.I~V)",
                List.of(MachineKind.GEAR_CUTTER_MK1, MachineKind.GEAR_CUTTER_MK2, MachineKind.GEAR_CUTTER_MK3,
                        MachineKind.GEAR_CUTTER_MK4, MachineKind.GEAR_CUTTER_MK5), false));
        list.add(jsonFamily("coil_former", "线圈成型器 (Mk.I~V)",
                List.of(MachineKind.COIL_FORMER_MK1, MachineKind.COIL_FORMER_MK2, MachineKind.COIL_FORMER_MK3,
                        MachineKind.COIL_FORMER_MK4, MachineKind.COIL_FORMER_MK5), false));
        list.add(jsonFamily("electric_furnace", "电炉 (Mk.I~V)",
                List.of(MachineKind.ELECTRIC_FURNACE_MK1, MachineKind.ELECTRIC_FURNACE_MK2, MachineKind.ELECTRIC_FURNACE_MK3,
                        MachineKind.ELECTRIC_FURNACE_MK4, MachineKind.ELECTRIC_FURNACE_MK5), false));
        list.add(jsonFamily("alloy_smelter", "合金冶炼炉 (Mk.I~V)",
                List.of(MachineKind.ALLOY_SMELTER_MK1, MachineKind.ALLOY_SMELTER_MK2, MachineKind.ALLOY_SMELTER_MK3,
                        MachineKind.ALLOY_SMELTER_MK4, MachineKind.ALLOY_SMELTER_MK5), false));
        list.add(jsonFamily("centrifuge", "工业离心机",
                List.of(MachineKind.CENTRIFUGE), false));
        list.add(jsonFamily("fuel_assembler", "核燃料棒组装机",
                List.of(MachineKind.FUEL_ASSEMBLER), false));

        // 2) 全部其余 UEG / 现代化工 / 裂变 / 聚变 / 反物质 / 奇点 / 终局设备（来自 MachineRecipeCatalog）
        for (MachineRecipeCatalog.MachineSummary ms : MachineRecipeCatalog.allMachines()) {
            if (JSON_CATALOG_IDS.contains(ms.id())) {
                continue;
            }
            ItemStack icon = resolveMachineItem(ms.id());
            if (icon.isEmpty()) {
                continue;
            }
            String catId = "thermal_generator".equals(ms.id()) ? "furnace_generator" : ms.id();
            list.add(new CategorySpec(
                    catId,
                    ms.nameZh(),
                    icon,
                    List.of(icon),
                    List.of(),
                    ms.id(),
                    false
            ));
        }

        cachedCategories = List.copyOf(list);
        return cachedCategories;
    }

    public static List<CompatRecipe> recipesFor(CategorySpec cat, @Nullable RecipeManager manager) {
        if (!cat.jsonKinds().isEmpty()) {
            return collectJsonRecipes(cat, manager);
        }
        if (cat.catalogMachineId() != null) {
            return collectCatalogRecipes(cat.id(), cat.catalogMachineId());
        }
        return List.of();
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static List<CompatRecipe> collectJsonRecipes(CategorySpec cat, @Nullable RecipeManager manager) {
        List<CompatRecipe> out = new ArrayList<>();
        if (manager == null) {
            return out;
        }
        Map<String, CompatRecipe> dedup = new LinkedHashMap<>();
        int tierIdx = 0;
        for (MachineKind kind : cat.jsonKinds()) {
            tierIdx++;
            RecipeType<?> rawType = ModRecipeType.typeFor(kind);
            if (rawType == null) {
                continue;
            }
            List<RecipeEntry<?>> entries = (List) manager.listAllOfType((RecipeType) rawType);
            String tierTag = cat.jsonKinds().size() > 1 ? romanTier(tierIdx) : "";
            String powerStr = "⚡ " + formatCompact(kind.energyPerTick()) + " E/t";
            for (RecipeEntry<?> entry : entries) {
                Recipe<?> recipe = entry.value();
                if (!(recipe instanceof MachineRecipeView view)) {
                    continue;
                }
                List<Ingredient> ings = recipe.getIngredients();
                List<Integer> counts = view.counts();
                List<SlotStacks> inputs = new ArrayList<>();
                StringBuilder sig = new StringBuilder();
                for (int i = 0; i < ings.size(); i++) {
                    int cnt = (i < counts.size() && counts.get(i) > 0) ? counts.get(i) : 1;
                    ItemStack[] matching = ings.get(i).getMatchingStacks();
                    List<ItemStack> variants = new ArrayList<>();
                    for (ItemStack m : matching) {
                        if (!m.isEmpty()) {
                            ItemStack cp = m.copy();
                            cp.setCount(cnt);
                            variants.add(cp);
                        }
                    }
                    if (!variants.isEmpty()) {
                        inputs.add(new SlotStacks("I" + (i + 1), variants, true));
                        sig.append(Registries.ITEM.getId(variants.get(0).getItem())).append('x').append(cnt).append('+');
                    }
                }
                ItemStack res = view.output() == null ? ItemStack.EMPTY : view.output().copy();
                if (inputs.isEmpty() || res.isEmpty()) {
                    continue;
                }
                List<SlotStacks> outputs = List.of(new SlotStacks("O1", List.of(res), true));
                sig.append("->").append(Registries.ITEM.getId(res.getItem())).append('x').append(res.getCount());

                String key = cat.keepAllTierVariants() ? (tierTag + "|" + sig) : sig.toString();
                if (!dedup.containsKey(key)) {
                    String badge = tierTag.isEmpty() ? "" : (cat.keepAllTierVariants() ? tierTag : (tierIdx < cat.jsonKinds().size() ? tierTag + "+" : tierTag));
                    dedup.put(key, new CompatRecipe(
                            cat.id(),
                            res.getName().getString(),
                            badge,
                            inputs,
                            outputs,
                            "",
                            badge.isEmpty() ? powerStr : (badge + " · " + powerStr),
                            ""
                    ));
                }
            }
        }
        out.addAll(dedup.values());
        return out;
    }

    private static List<CompatRecipe> collectCatalogRecipes(String catId, String catalogMachineId) {
        List<CompatRecipe> out = new ArrayList<>();
        List<MachineRecipeCatalog.RecipeCard> cards = MachineRecipeCatalog.recipesFor(catalogMachineId);
        for (MachineRecipeCatalog.RecipeCard c : cards) {
            String fluidLine = buildFluidLine(c.fluidIn(), c.fluidOut());
            String eraBadge = "E" + c.requiredEra();

            // 若输入与输出存在 1:1 成对多变体（如 11 本征元素精炼），拆分为独立条目，确保在 JEI/REI 中查单一物品直达对应配方
            int pairSize = detectPairedVariantCount(c.inputs(), c.outputs());
            if (pairSize > 1) {
                for (int idx = 0; idx < pairSize; idx++) {
                    List<SlotStacks> ins = sliceSlots(c.inputs(), idx, pairSize);
                    List<SlotStacks> outs = sliceSlots(c.outputs(), idx, pairSize);
                    out.add(new CompatRecipe(catId, c.title(), eraBadge, ins, outs, fluidLine, c.powerAndTime(), c.note()));
                }
            } else {
                List<SlotStacks> ins = convertSlots(c.inputs());
                List<SlotStacks> outs = convertSlots(c.outputs());
                out.add(new CompatRecipe(catId, c.title(), eraBadge, ins, outs, fluidLine, c.powerAndTime(), c.note()));
            }
        }
        return out;
    }

    private static int detectPairedVariantCount(List<MachineRecipeCatalog.SlotEntry> ins,
                                                List<MachineRecipeCatalog.SlotEntry> outs) {
        Set<Integer> multiSizes = new LinkedHashSet<>();
        for (MachineRecipeCatalog.SlotEntry se : ins) {
            int sz = se.variants() == null ? 0 : se.variants().size();
            if (sz > 1) {
                multiSizes.add(sz);
            }
        }
        boolean hasMultiOut = false;
        for (MachineRecipeCatalog.SlotEntry se : outs) {
            int sz = se.variants() == null ? 0 : se.variants().size();
            if (sz > 1) {
                multiSizes.add(sz);
                hasMultiOut = true;
            }
        }
        if (hasMultiOut && multiSizes.size() == 1) {
            return multiSizes.iterator().next();
        }
        return 1;
    }

    private static List<SlotStacks> sliceSlots(List<MachineRecipeCatalog.SlotEntry> list, int idx, int pairSize) {
        List<SlotStacks> out = new ArrayList<>();
        for (MachineRecipeCatalog.SlotEntry se : list) {
            List<ItemStack> vars = se.variants();
            if (vars == null || vars.isEmpty()) continue;
            if (vars.size() == pairSize) {
                ItemStack st = vars.get(idx);
                if (!st.isEmpty()) {
                    out.add(new SlotStacks(se.slotTag(), List.of(st.copy()), se.consumed()));
                }
            } else {
                List<ItemStack> clean = filterNonEmpty(vars);
                if (!clean.isEmpty()) {
                    out.add(new SlotStacks(se.slotTag(), clean, se.consumed()));
                }
            }
        }
        return out;
    }

    private static List<SlotStacks> convertSlots(List<MachineRecipeCatalog.SlotEntry> list) {
        List<SlotStacks> out = new ArrayList<>();
        for (MachineRecipeCatalog.SlotEntry se : list) {
            List<ItemStack> clean = filterNonEmpty(se.variants());
            if (!clean.isEmpty()) {
                out.add(new SlotStacks(se.slotTag(), clean, se.consumed()));
            }
        }
        return out;
    }

    private static List<ItemStack> filterNonEmpty(@Nullable List<ItemStack> raw) {
        List<ItemStack> out = new ArrayList<>();
        if (raw == null) return out;
        for (ItemStack st : raw) {
            if (st != null && !st.isEmpty()) {
                out.add(st.copy());
            }
        }
        return out;
    }

    private static String buildFluidLine(String in, String out) {
        boolean hasIn = in != null && !in.isEmpty();
        boolean hasOut = out != null && !out.isEmpty();
        if (hasIn && hasOut) return "💧 " + in + " → " + out;
        if (hasIn) return "💧 进液: " + in;
        if (hasOut) return "💧 出液: " + out;
        return "";
    }

    private static CategorySpec jsonFamily(String id, String title, List<MachineKind> kinds, boolean keepAllTierVariants) {
        List<ItemStack> catalysts = new ArrayList<>();
        for (MachineKind k : kinds) {
            ItemStack st = resolveMachineItem(k.id());
            if (!st.isEmpty()) {
                catalysts.add(st);
            }
        }
        ItemStack icon = catalysts.isEmpty() ? new ItemStack(Items.FURNACE) : catalysts.get(0);
        return new CategorySpec(id, title, icon, catalysts, kinds, null, keepAllTierVariants);
    }

    private static ItemStack resolveMachineItem(String machineId) {
        String lookup = "thermal_generator".equals(machineId) ? "furnace_generator" : machineId;
        Identifier id = Annihilation.id(lookup);
        if (Registries.ITEM.containsId(id)) {
            Item it = Registries.ITEM.get(id);
            if (it != Items.AIR) {
                return new ItemStack(it);
            }
        }
        return ItemStack.EMPTY;
    }

    private static String romanTier(int tier) {
        return switch (tier) {
            case 1 -> "Mk.I";
            case 2 -> "Mk.II";
            case 3 -> "Mk.III";
            case 4 -> "Mk.IV";
            case 5 -> "Mk.V";
            default -> "Mk." + tier;
        };
    }

    private static String formatCompact(long value) {
        if (value >= 1_000_000L) {
            String s = String.format(java.util.Locale.ROOT, "%.1f", value / 1_000_000.0);
            return (s.endsWith(".0") ? s.substring(0, s.length() - 2) : s) + "M";
        }
        if (value >= 10_000L) {
            String s = String.format(java.util.Locale.ROOT, "%.1f", value / 1_000.0);
            return (s.endsWith(".0") ? s.substring(0, s.length() - 2) : s) + "K";
        }
        return String.valueOf(value);
    }

    private ModRecipeBridge() {
    }
}
