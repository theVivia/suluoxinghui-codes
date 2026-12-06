package com.annihilation.aether.world;

import com.annihilation.Annihilation;
import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.world.gen.GenerationStep;
import net.minecraft.world.gen.feature.DefaultFeatureConfig;
import net.minecraft.world.gen.feature.Feature;
import net.minecraft.world.gen.feature.PlacedFeature;

public final class AetherWorldgen {

    public static final Feature<DefaultFeatureConfig> AETHER_SANCTUM_FEATURE = Registry.register(
            Registries.FEATURE,
            Annihilation.id("aether_sanctum"),
            new AetherSanctumFeature(DefaultFeatureConfig.CODEC));

    public static final RegistryKey<PlacedFeature> AETHER_SANCTUM_PLACED_KEY =
            RegistryKey.of(RegistryKeys.PLACED_FEATURE, Annihilation.id("aether_sanctum"));

    public static void register() {
        BiomeModifications.addFeature(
                BiomeSelectors.foundInOverworld(),
                GenerationStep.Feature.SURFACE_STRUCTURES,
                AETHER_SANCTUM_PLACED_KEY);
    }

    private AetherWorldgen() {
    }
}
