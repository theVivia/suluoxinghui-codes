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
        register(MachineKind.ALLOY_SMELTER_MK1, AlloySmelterMk1Recipe.Type.INSTANCE, AlloySmelterMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.ALLOY_SMELTER_MK2, AlloySmelterMk2Recipe.Type.INSTANCE, AlloySmelterMk2Recipe.Serializer.INSTANCE);
        register(MachineKind.ALLOY_SMELTER_MK3, AlloySmelterMk3Recipe.Type.INSTANCE, AlloySmelterMk3Recipe.Serializer.INSTANCE);
        register(MachineKind.ALLOY_SMELTER_MK4, AlloySmelterMk4Recipe.Type.INSTANCE, AlloySmelterMk4Recipe.Serializer.INSTANCE);
        register(MachineKind.ALLOY_SMELTER_MK5, AlloySmelterMk5Recipe.Type.INSTANCE, AlloySmelterMk5Recipe.Serializer.INSTANCE);
        register(MachineKind.COIL_FORMER_MK1, CoilFormerMk1Recipe.Type.INSTANCE, CoilFormerMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.COIL_FORMER_MK2, CoilFormerMk2Recipe.Type.INSTANCE, CoilFormerMk2Recipe.Serializer.INSTANCE);
        register(MachineKind.COIL_FORMER_MK3, CoilFormerMk3Recipe.Type.INSTANCE, CoilFormerMk3Recipe.Serializer.INSTANCE);
        register(MachineKind.COIL_FORMER_MK4, CoilFormerMk4Recipe.Type.INSTANCE, CoilFormerMk4Recipe.Serializer.INSTANCE);
        register(MachineKind.COIL_FORMER_MK5, CoilFormerMk5Recipe.Type.INSTANCE, CoilFormerMk5Recipe.Serializer.INSTANCE);
        register(MachineKind.CRUSHER_MK1, CrusherMk1Recipe.Type.INSTANCE, CrusherMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.CENTRIFUGE, CentrifugeRecipe.Type.INSTANCE, CentrifugeRecipe.Serializer.INSTANCE);
        register(MachineKind.FUEL_ASSEMBLER, FuelAssemblerRecipe.Type.INSTANCE, FuelAssemblerRecipe.Serializer.INSTANCE);
        register(MachineKind.CRUSHER_MK2, CrusherMk2Recipe.Type.INSTANCE, CrusherMk2Recipe.Serializer.INSTANCE);
        register(MachineKind.CRUSHER_MK3, CrusherMk3Recipe.Type.INSTANCE, CrusherMk3Recipe.Serializer.INSTANCE);
        register(MachineKind.CRUSHER_MK4, CrusherMk4Recipe.Type.INSTANCE, CrusherMk4Recipe.Serializer.INSTANCE);
        register(MachineKind.CRUSHER_MK5, CrusherMk5Recipe.Type.INSTANCE, CrusherMk5Recipe.Serializer.INSTANCE);
        register(MachineKind.ELECTRIC_FURNACE_MK1, ElectricFurnaceMk1Recipe.Type.INSTANCE, ElectricFurnaceMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.ELECTRIC_FURNACE_MK2, ElectricFurnaceMk2Recipe.Type.INSTANCE, ElectricFurnaceMk2Recipe.Serializer.INSTANCE);
        register(MachineKind.ELECTRIC_FURNACE_MK3, ElectricFurnaceMk3Recipe.Type.INSTANCE, ElectricFurnaceMk3Recipe.Serializer.INSTANCE);
        register(MachineKind.ELECTRIC_FURNACE_MK4, ElectricFurnaceMk4Recipe.Type.INSTANCE, ElectricFurnaceMk4Recipe.Serializer.INSTANCE);
        register(MachineKind.ELECTRIC_FURNACE_MK5, ElectricFurnaceMk5Recipe.Type.INSTANCE, ElectricFurnaceMk5Recipe.Serializer.INSTANCE);
        register(MachineKind.GEAR_CUTTER_MK1, GearCutterMk1Recipe.Type.INSTANCE, GearCutterMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.GEAR_CUTTER_MK2, GearCutterMk2Recipe.Type.INSTANCE, GearCutterMk2Recipe.Serializer.INSTANCE);
        register(MachineKind.GEAR_CUTTER_MK3, GearCutterMk3Recipe.Type.INSTANCE, GearCutterMk3Recipe.Serializer.INSTANCE);
        register(MachineKind.GEAR_CUTTER_MK4, GearCutterMk4Recipe.Type.INSTANCE, GearCutterMk4Recipe.Serializer.INSTANCE);
        register(MachineKind.GEAR_CUTTER_MK5, GearCutterMk5Recipe.Type.INSTANCE, GearCutterMk5Recipe.Serializer.INSTANCE);
        register(MachineKind.PLATE_PRESS_MK1, PlatePressMk1Recipe.Type.INSTANCE, PlatePressMk1Recipe.Serializer.INSTANCE);
        register(MachineKind.PLATE_PRESS_MK2, PlatePressMk2Recipe.Type.INSTANCE, PlatePressMk2Recipe.Serializer.INSTANCE);
        register(MachineKind.PLATE_PRESS_MK3, PlatePressMk3Recipe.Type.INSTANCE, PlatePressMk3Recipe.Serializer.INSTANCE);
        register(MachineKind.PLATE_PRESS_MK4, PlatePressMk4Recipe.Type.INSTANCE, PlatePressMk4Recipe.Serializer.INSTANCE);
        register(MachineKind.PLATE_PRESS_MK5, PlatePressMk5Recipe.Type.INSTANCE, PlatePressMk5Recipe.Serializer.INSTANCE);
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
