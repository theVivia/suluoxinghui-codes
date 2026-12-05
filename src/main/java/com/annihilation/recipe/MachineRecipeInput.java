package com.annihilation.recipe;

import net.minecraft.item.ItemStack;
import net.minecraft.recipe.input.RecipeInput;

import java.util.List;

public record MachineRecipeInput(List<ItemStack> stacks) implements RecipeInput {

    @Override
    public ItemStack getStackInSlot(int slot) {
        return slot >= 0 && slot < stacks.size() ? stacks.get(slot) : ItemStack.EMPTY;
    }

    @Override
    public int getSize() {
        return stacks.size();
    }
}
