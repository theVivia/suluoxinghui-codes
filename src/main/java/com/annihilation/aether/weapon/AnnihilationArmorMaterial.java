package com.annihilation.aether.weapon;

import com.annihilation.Annihilation;
import com.annihilation.registry.ModItems;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.ArmorMaterial;
import net.minecraft.recipe.Ingredient;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.entry.RegistryEntry;
import net.minecraft.sound.SoundEvents;

import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * E5 超模终局材料 —— 《湮灭合金护甲材质》：
 * 单件高额防御、8.0 韧性、50% 抗击退；全套 4 件激活创造飞行与亚空间法则免伤屏障。
 */
public final class AnnihilationArmorMaterial {

    public static final RegistryEntry<ArmorMaterial> MATERIAL = register();

    private static RegistryEntry<ArmorMaterial> register() {
        Map<ArmorItem.Type, Integer> defense = new EnumMap<>(ArmorItem.Type.class);
        defense.put(ArmorItem.Type.BOOTS, 8);
        defense.put(ArmorItem.Type.LEGGINGS, 12);
        defense.put(ArmorItem.Type.CHESTPLATE, 16);
        defense.put(ArmorItem.Type.HELMET, 8);
        defense.put(ArmorItem.Type.BODY, 16);

        ArmorMaterial mat = new ArmorMaterial(
                defense,
                35,
                SoundEvents.ITEM_ARMOR_EQUIP_NETHERITE,
                () -> Ingredient.ofItems(ModItems.ANNIHILATION_ALLOY),
                List.of(new ArmorMaterial.Layer(Annihilation.id("annihilation"))),
                8.0f,
                0.5f
        );
        return Registry.registerReference(Registries.ARMOR_MATERIAL, Annihilation.id("annihilation"), mat);
    }

    public static void init() {
        // 触发静态初始化
    }

    private AnnihilationArmorMaterial() {
    }
}
