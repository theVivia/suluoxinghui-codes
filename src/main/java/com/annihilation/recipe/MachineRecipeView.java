package com.annihilation.recipe;

import net.minecraft.item.ItemStack;

import java.util.List;

public interface MachineRecipeView {
    ItemStack output();

    List<Integer> counts();
}
