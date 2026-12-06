package com.annihilation.aether.registry;

import com.annihilation.Annihilation;
import com.annihilation.aether.fluid.IndustrialChemicalFluid;
import net.minecraft.fluid.FlowableFluid;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;

/**
 * 现代重工业化工母液与高维以太能量流体注册表：
 * 1. liquid_aether      — 液态以太（高维能量本源，非元素，用于激发 11 元素与三级超临界萃取）
 * 2. sulfuric_acid      — 浓硫酸 H2SO4（接触法制酸，酸浸裂解矿浆与萤石酸解）
 * 3. hydrofluoric_acid  — 无水氢氟酸 AHF（萤石+浓硫酸制取，用于 UF6 铀浓缩增效与稀土浸出）
 * 4. p507_extractant    — P507 有机萃取剂（混合澄清槽逆流串级分离油相）
 */
public final class AetherFluids {

    public static FlowableFluid LIQUID_AETHER;
    public static FlowableFluid FLOWING_LIQUID_AETHER;

    public static FlowableFluid SULFURIC_ACID;
    public static FlowableFluid FLOWING_SULFURIC_ACID;

    public static FlowableFluid HYDROFLUORIC_ACID;
    public static FlowableFluid FLOWING_HYDROFLUORIC_ACID;

    public static FlowableFluid P507_EXTRACTANT;
    public static FlowableFluid FLOWING_P507_EXTRACTANT;

    static {
        LIQUID_AETHER = new IndustrialChemicalFluid.Still(
                () -> LIQUID_AETHER, () -> FLOWING_LIQUID_AETHER,
                () -> AetherItems.LIQUID_AETHER_BUCKET, () -> AetherBlocks.LIQUID_AETHER_BLOCK, 8);
        FLOWING_LIQUID_AETHER = new IndustrialChemicalFluid.Flowing(
                () -> LIQUID_AETHER, () -> FLOWING_LIQUID_AETHER,
                () -> AetherItems.LIQUID_AETHER_BUCKET, () -> AetherBlocks.LIQUID_AETHER_BLOCK, 8);

        SULFURIC_ACID = new IndustrialChemicalFluid.Still(
                () -> SULFURIC_ACID, () -> FLOWING_SULFURIC_ACID,
                () -> AetherItems.SULFURIC_ACID_BUCKET, () -> AetherBlocks.SULFURIC_ACID_BLOCK, 12);
        FLOWING_SULFURIC_ACID = new IndustrialChemicalFluid.Flowing(
                () -> SULFURIC_ACID, () -> FLOWING_SULFURIC_ACID,
                () -> AetherItems.SULFURIC_ACID_BUCKET, () -> AetherBlocks.SULFURIC_ACID_BLOCK, 12);

        HYDROFLUORIC_ACID = new IndustrialChemicalFluid.Still(
                () -> HYDROFLUORIC_ACID, () -> FLOWING_HYDROFLUORIC_ACID,
                () -> AetherItems.HYDROFLUORIC_ACID_BUCKET, () -> AetherBlocks.HYDROFLUORIC_ACID_BLOCK, 10);
        FLOWING_HYDROFLUORIC_ACID = new IndustrialChemicalFluid.Flowing(
                () -> HYDROFLUORIC_ACID, () -> FLOWING_HYDROFLUORIC_ACID,
                () -> AetherItems.HYDROFLUORIC_ACID_BUCKET, () -> AetherBlocks.HYDROFLUORIC_ACID_BLOCK, 10);

        P507_EXTRACTANT = new IndustrialChemicalFluid.Still(
                () -> P507_EXTRACTANT, () -> FLOWING_P507_EXTRACTANT,
                () -> AetherItems.P507_EXTRACTANT_BUCKET, () -> AetherBlocks.P507_EXTRACTANT_BLOCK, 14);
        FLOWING_P507_EXTRACTANT = new IndustrialChemicalFluid.Flowing(
                () -> P507_EXTRACTANT, () -> FLOWING_P507_EXTRACTANT,
                () -> AetherItems.P507_EXTRACTANT_BUCKET, () -> AetherBlocks.P507_EXTRACTANT_BLOCK, 14);
    }

    public static void register() {
        Registry.register(Registries.FLUID, Annihilation.id("liquid_aether"), LIQUID_AETHER);
        Registry.register(Registries.FLUID, Annihilation.id("flowing_liquid_aether"), FLOWING_LIQUID_AETHER);

        Registry.register(Registries.FLUID, Annihilation.id("sulfuric_acid"), SULFURIC_ACID);
        Registry.register(Registries.FLUID, Annihilation.id("flowing_sulfuric_acid"), FLOWING_SULFURIC_ACID);

        Registry.register(Registries.FLUID, Annihilation.id("hydrofluoric_acid"), HYDROFLUORIC_ACID);
        Registry.register(Registries.FLUID, Annihilation.id("flowing_hydrofluoric_acid"), FLOWING_HYDROFLUORIC_ACID);

        Registry.register(Registries.FLUID, Annihilation.id("p507_extractant"), P507_EXTRACTANT);
        Registry.register(Registries.FLUID, Annihilation.id("flowing_p507_extractant"), FLOWING_P507_EXTRACTANT);
    }

    private AetherFluids() {
    }
}
