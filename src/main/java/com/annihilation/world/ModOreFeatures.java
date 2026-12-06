package com.annihilation.world;

import com.annihilation.Annihilation;
import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.world.gen.GenerationStep;
import net.minecraft.world.gen.feature.PlacedFeature;

/**
 * 矿物世界生成。
 *
 * 1.16.5 用代码拼 ConfiguredFeature + Decorator；
 * 1.21.1 改成数据驱动（datapack JSON）：
 * - data/annihilation/worldgen/configured_feature/<ore>.json  矿脉形状、大小、替换哪种岩石；
 * - data/annihilation/worldgen/placed_feature/<ore>.json      数量、Y 范围、生物群系过滤。
 *
 * 本类只负责把已注册的 placed_feature 注入主世界生物群系。
 * Y 范围已按 1.21.1 世界高度（-64~320）重排，具体数值见 placed_feature JSON。
 */
public final class ModOreFeatures {

    /** 与 data/annihilation/worldgen/placed_feature/ 下的文件名一一对应。 */
    private static final String[] ORES = {
            "tin_ore",       // T1 石镐
            "aluminium_ore", // T1 石镐，偏上层
            "silver_ore",    // T2 铁镐
            "lead_ore",      // T2 铁镐
            "lithium_ore",   // T2 铁镐
            "nickel_ore",    // T2 铁镐
            "cobalt_ore",    // T2 铁镐
            "chromium_ore",  // T2 铁镐
            "uranium_ore",   // T2 铁镐
            "fluorite_ore",  // T2 铁镐
            "tungsten_ore"   // T3 钻石镐，稀有且贴底层
    };

    public static void register() {
        for (String ore : ORES) {
            BiomeModifications.addFeature(
                    BiomeSelectors.foundInOverworld(),
                    GenerationStep.Feature.UNDERGROUND_ORES,
                    RegistryKey.of(RegistryKeys.PLACED_FEATURE, Annihilation.id(ore)));
        }
    }

    private ModOreFeatures() {
    }
}
