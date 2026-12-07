package com.annihilation.aether.world;

import com.annihilation.Annihilation;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.world.gen.feature.DefaultFeatureConfig;
import net.minecraft.world.gen.feature.Feature;
import net.minecraft.world.gen.feature.PlacedFeature;

/**
 * 世界遗迹注册：
 * v5.5 废弃旧版满地图随机刷出的 9×9 小型遗迹，
 * 全面切换为 UniqueMonumentsState + GrandMuseumBuilder 驱动的「每档严格唯一 11+1 座巨构博物馆遗迹」。
 * 保留 Feature 注册键值以确保旧存档反序列化 100% 向下兼容。
 */
public final class AetherWorldgen {

    public static final Feature<DefaultFeatureConfig> AETHER_SANCTUM_FEATURE = Registry.register(
            Registries.FEATURE,
            Annihilation.id("aether_sanctum"),
            new AetherSanctumFeature(DefaultFeatureConfig.CODEC));

    public static final RegistryKey<PlacedFeature> AETHER_SANCTUM_PLACED_KEY =
            RegistryKey.of(RegistryKeys.PLACED_FEATURE, Annihilation.id("aether_sanctum"));

    public static void register() {
        // 不再向主世界群系注册随机重复生成；全部 11+1 座巨构博物馆由 UniqueMonumentsState 唯一落成
        // 启用灾变破碎主世界地表/裂谷生成钩子（可由终局世界环境库 + 世界基因库双环逐环复原）
        ShatteredOverworldHandler.register();
    }

    private AetherWorldgen() {
    }
}
