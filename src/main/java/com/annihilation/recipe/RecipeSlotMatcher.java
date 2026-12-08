package com.annihilation.recipe;

import net.minecraft.item.ItemStack;
import net.minecraft.recipe.Ingredient;

import java.util.List;

/**
 * 多输入槽位无序配方匹配器（支持合金炉 Mk1~Mk5 与核燃料组装机）：
 * - 玩家可按任意槽位顺序摆放原料；
 * - 彻底修复多槽位机器跑少原料配方时按槽位下标访问 counts 引发 IndexOutOfBoundsException 的崩溃。
 */
public final class RecipeSlotMatcher {

    public static boolean matches(List<Ingredient> requirements, List<Integer> counts, MachineRecipeInput input) {
        return matchSlotDeductions(requirements, counts, input) != null;
    }

    /**
     * 返回与 input.getSize() 等长的扣除数量数组（未参与配方的空槽/多余槽为 0）；若不匹配返回 null。
     */
    public static int[] matchSlotDeductions(List<Ingredient> requirements, List<Integer> counts, MachineRecipeInput input) {
        int reqCount = requirements.size();
        int slotCount = input.getSize();
        if (reqCount == 0 || reqCount > slotCount) {
            return null;
        }
        int[] deductions = new int[slotCount];
        boolean[] usedSlots = new boolean[slotCount];
        if (backtrack(0, requirements, counts, input, usedSlots, deductions)) {
            return deductions;
        }
        return null;
    }

    private static boolean backtrack(int reqIdx, List<Ingredient> requirements, List<Integer> counts,
                                     MachineRecipeInput input, boolean[] usedSlots, int[] deductions) {
        if (reqIdx >= requirements.size()) {
            return true;
        }
        Ingredient ing = requirements.get(reqIdx);
        int need = reqIdx < counts.size() ? Math.max(1, counts.get(reqIdx)) : 1;
        for (int slot = 0; slot < usedSlots.length; slot++) {
            if (usedSlots[slot]) {
                continue;
            }
            ItemStack st = input.getStackInSlot(slot);
            if (!st.isEmpty() && st.getCount() >= need && ing.test(st)) {
                usedSlots[slot] = true;
                deductions[slot] = need;
                if (backtrack(reqIdx + 1, requirements, counts, input, usedSlots, deductions)) {
                    return true;
                }
                usedSlots[slot] = false;
                deductions[slot] = 0;
            }
        }
        return false;
    }

    private RecipeSlotMatcher() {
    }
}
