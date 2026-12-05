package com.annihilation.recipe;

import com.annihilation.Annihilation;
import com.annihilation.Block.Machines.MachineKind;
import net.minecraft.recipe.RecipeSerializer;
import net.minecraft.recipe.RecipeType;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;

import java.util.EnumMap;
import java.util.Map;

public class ModRecipeType {

    private static final Map<MachineKind, RecipeType<?>> TYPES =
            new EnumMap<>(MachineKind.class);

    public static void registerRecipeTypes() {
        Registry.register(Registries.RECIPE_SERIALIZER,
                Annihilation.id(CrusherMk1Recipe.Serializer.ID),
                CrusherMk1Recipe.Serializer.INSTANCE);
        Registry.register(Registries.RECIPE_TYPE,
                Annihilation.id(CrusherMk1Recipe.Type.ID),
                CrusherMk1Recipe.Type.INSTANCE);

        register(MachineKind.CRUSHER_MK1, CrusherMk1Recipe.Type.INSTANCE, CrusherMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.PLATE_PRESS_MK1, PlatePressMk1Recipe.Type.INSTANCE, PlatePressMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.GEAR_CUTTER_MK1, GearCutterMk1Recipe.Type.INSTANCE, GearCutterMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.COIL_FORMER_MK1, CoilFormerMk1Recipe.Type.INSTANCE, CoilFormerMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.ELECTRIC_FURNACE_MK1, ElectricFurnaceMk1Recipe.Type.INSTANCE, ElectricFurnaceMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.CRUSHER_MK2, CrusherMk2Recipe.Type.INSTANCE, CrusherMk2Recipe.Serializer.INSTANCE);
        register(MachineKind.PLATE_PRESS_MK2, PlatePressMk2Recipe.Type.INSTANCE, PlatePressMk2Recipe.Serializer.INSTANCE);
        register(MachineKind.ALLOY_SMELTER_MK1, AlloySmelterMk1Recipe.Type.INSTANCE, AlloySmelterMk1Recipe.Serializer.INSTANCE);
    }

    private static <T extends net.minecraft.recipe.Recipe<MachineRecipeInput>> void register(
            MachineKind kind,
            RecipeType<T> type,
            RecipeSerializer<T> serializer) {
        Registry.register(Registries.RECIPE_TYPE, Annihilation.id(kind.id()), type);
        Registry.register(Registries.RECIPE_SERIALIZER, Annihilation.id(kind.id()), serializer);
        TYPES.put(kind, type);
    }

    public static RecipeType<?> typeFor(MachineKind kind) {
        return TYPES.get(kind);
    }

    private ModRecipeType() {
    }
}
