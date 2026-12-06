package com.annihilation.aether.weapon;

import com.annihilation.registry.ModItems;
import net.minecraft.block.Block;
import net.minecraft.item.Items;
import net.minecraft.item.ToolMaterial;
import net.minecraft.recipe.Ingredient;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.registry.tag.TagKey;

import java.util.function.Supplier;

public enum ElementalToolMaterials implements ToolMaterial {
    ERA3_STARHEART(2600, 10.0f, 5.0f, 18, () -> Ingredient.ofItems(ModItems.STARHEART_ALLOY_INGOT)),
    ERA4_VOIDREACH(4200, 13.0f, 8.0f, 22, () -> Ingredient.ofItems(ModItems.VOIDREACH_ALLOY_INGOT)),
    ERA5_AETHER(6800, 16.0f, 11.0f, 26, () -> Ingredient.ofItems(ModItems.ANNIHILATION_INGOT)),
    ANNIHILATION_GOD(99999, 32.0f, 80.0f, 35, () -> Ingredient.ofItems(ModItems.ANNIHILATION_ALLOY));

    private final int durability;
    private final float miningSpeed;
    private final float attackDamage;
    private final int enchantability;
    private final Supplier<Ingredient> repairSupplier;

    ElementalToolMaterials(int durability, float miningSpeed, float attackDamage,
                           int enchantability, Supplier<Ingredient> repairSupplier) {
        this.durability = durability;
        this.miningSpeed = miningSpeed;
        this.attackDamage = attackDamage;
        this.enchantability = enchantability;
        this.repairSupplier = repairSupplier;
    }

    public static ElementalToolMaterials forEra(int era) {
        return switch (era) {
            case 3 -> ERA3_STARHEART;
            case 4 -> ERA4_VOIDREACH;
            default -> ERA5_AETHER;
        };
    }

    @Override
    public int getDurability() {
        return durability;
    }

    @Override
    public float getMiningSpeedMultiplier() {
        return miningSpeed;
    }

    @Override
    public float getAttackDamage() {
        return attackDamage;
    }

    @Override
    public TagKey<Block> getInverseTag() {
        return BlockTags.INCORRECT_FOR_NETHERITE_TOOL;
    }

    @Override
    public int getEnchantability() {
        return enchantability;
    }

    @Override
    public Ingredient getRepairIngredient() {
        Ingredient ing = repairSupplier.get();
        return ing != null ? ing : Ingredient.ofItems(Items.NETHERITE_INGOT);
    }
}
