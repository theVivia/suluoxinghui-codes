package com.annihilation.aether.core;

import net.minecraft.block.Block;
import net.minecraft.registry.entry.RegistryEntry;
import net.minecraft.registry.tag.BiomeTags;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.World;
import net.minecraft.world.biome.Biome;

/**
 * 全生物群系、维度、高度、天气与上古分研遗迹连续丰度谱计算引擎：
 * - 任何位置均同时存在全部 11 种本征元素（最低保底 >= 0.4%），但主次元素占比随真实环境物理特征剧烈分化；
 * - 若周围 10 格内存在上古分研遗迹核心锚点（SanctumCoreBlock），则该遗迹对应主元素局部场直接锁死至 ~85% 特富集态！
 */
public final class BiomeAbundanceEngine {

    /** 函数式钩子：由方块注册层注入，用于识别上古分研遗迹共振锚点 */
    public interface SanctumAnchorResolver {
        ElementType resolveNearbyAnchor(ServerWorld world, BlockPos center);
    }

    private static SanctumAnchorResolver anchorResolver = (w, p) -> null;

    public static void setAnchorResolver(SanctumAnchorResolver resolver) {
        if (resolver != null) {
            anchorResolver = resolver;
        }
    }

    /**
     * 计算指定坐标处归一化的 11 元素摩尔丰度向量（长度 11，总和严格等于 1.0f）。
     */
    public static float[] computeSpectrum(ServerWorld world, BlockPos pos) {
        float[] w = new float[ElementType.VALUES.length];
        // 背景宇宙本底丰度
        for (int i = 0; i < w.length; i++) {
            ElementType el = ElementType.VALUES[i];
            w[i] = switch (el.eraTier()) {
                case 3 -> 2.5f;
                case 4 -> 1.4f;
                default -> 0.55f;
            };
        }

        // 1. 检测是否处于上古 11 元素分研遗迹高纯共振场内
        ElementType sanctumElement = anchorResolver.resolveNearbyAnchor(world, pos);
        if (sanctumElement != null) {
            float sumOther = 0.0f;
            for (int i = 0; i < w.length; i++) {
                if (i != sanctumElement.ordinal()) {
                    sumOther += w[i];
                }
            }
            // 将主元素锁定为总和的 ~85%
            float targetWeight = (sumOther > 0.0f) ? (sumOther * (0.85f / 0.15f)) : 85.0f;
            w[sanctumElement.ordinal()] = targetWeight;
            return normalize(w);
        }

        // 2. 维度本底物理场
        if (world.getRegistryKey() == World.NETHER) {
            add(w, ElementType.PYRO, 56.0f);
            add(w, ElementType.GEO, 22.0f);
            add(w, ElementType.DEATHO, 14.0f);
            scale(w, ElementType.CRYO, 0.15f);
            scale(w, ElementType.HYDRO, 0.12f);
            return normalize(w);
        }
        if (world.getRegistryKey() == World.END) {
            add(w, ElementType.VOIDO, 62.0f);
            add(w, ElementType.OPTICO, 14.0f);
            add(w, ElementType.DEATHO, 11.0f);
            return normalize(w);
        }

        // 3. 主世界群系、温湿度、海拔与实时天象连续调制
        RegistryEntry<Biome> biomeEntry = world.getBiome(pos);
        Biome biome = biomeEntry.value();
        float temp = biome.getTemperature();
        int y = pos.getY();
        boolean skyVisible = world.isSkyVisible(pos.up());

        // 海洋/河流深水区 -> 水相富集
        if (biomeEntry.isIn(BiomeTags.IS_OCEAN) || biomeEntry.isIn(BiomeTags.IS_RIVER)) {
            add(w, ElementType.HYDRO, y < 52 ? 58.0f : 42.0f);
            add(w, ElementType.BIRTHO, 14.0f);
            if (temp < 0.2f) {
                add(w, ElementType.CRYO, 26.0f);
            }
        }

        // 极寒冰川/雪山 -> 冰相富集
        if (temp <= 0.15f) {
            add(w, ElementType.CRYO, 52.0f);
            add(w, ElementType.HYDRO, 16.0f);
            add(w, ElementType.ANEMO, 12.0f);
        } else if (temp >= 1.5f) {
            // 沙漠/恶地/热带高温 -> 火相与地相富集
            add(w, ElementType.PYRO, 38.0f);
            add(w, ElementType.GEO, 26.0f);
            if (skyVisible && world.isDay()) {
                add(w, ElementType.OPTICO, 20.0f);
            }
        }

        // 丛林/森林/繁茂植被 -> 木相与生相富集
        if (biomeEntry.isIn(BiomeTags.IS_JUNGLE)) {
            add(w, ElementType.DENDRO, 48.0f);
            add(w, ElementType.BIRTHO, 26.0f);
            add(w, ElementType.HYDRO, 12.0f);
        } else if (biomeEntry.isIn(BiomeTags.IS_FOREST)) {
            add(w, ElementType.DENDRO, 34.0f);
            add(w, ElementType.BIRTHO, 18.0f);
        }

        if (biomeEntry.isIn(BiomeTags.IS_BADLANDS) || biomeEntry.isIn(BiomeTags.IS_MOUNTAIN)) {
            add(w, ElementType.GEO, 32.0f);
        }

        // 特殊地下群系检测（深暗之域 Deep Dark / 繁茂洞穴 Lush Caves）
        String biomeId = biomeEntry.getKey().map(k -> k.getValue().getPath()).orElse("");
        if (biomeId.contains("deep_dark")) {
            add(w, ElementType.DEATHO, 54.0f);
            add(w, ElementType.VOIDO, 22.0f);
            add(w, ElementType.GEO, 14.0f);
        } else if (biomeId.contains("lush_caves") || biomeId.contains("mangrove")) {
            add(w, ElementType.DENDRO, 40.0f);
            add(w, ElementType.BIRTHO, 32.0f);
            add(w, ElementType.HYDRO, 16.0f);
        } else if (biomeId.contains("dripstone")) {
            add(w, ElementType.GEO, 46.0f);
            add(w, ElementType.HYDRO, 18.0f);
        }

        // 海拔梯度效应：高空风/光/雷 vs 深渊基岩带地/空
        if (y >= 150 && skyVisible) {
            float altBonus = Math.min(48.0f, (y - 130) * 0.45f);
            add(w, ElementType.ANEMO, 28.0f + altBonus);
            add(w, ElementType.ELECTRO, 14.0f);
        } else if (y <= -32) {
            add(w, ElementType.GEO, 38.0f);
            add(w, ElementType.PYRO, 14.0f);
            if (y <= -54) {
                add(w, ElementType.VOIDO, 36.0f);
            }
        }

        // 动态天象调制（晴昼强日照 -> 光暴涨；雷雨对流 -> 雷暴涨）
        if (skyVisible) {
            if (world.isThundering()) {
                add(w, ElementType.ELECTRO, 68.0f);
                add(w, ElementType.ANEMO, 18.0f);
            } else if (world.isRaining()) {
                add(w, ElementType.HYDRO, 28.0f);
                add(w, ElementType.ELECTRO, 12.0f);
            } else if (world.isDay()) {
                add(w, ElementType.OPTICO, 42.0f);
            }
        }

        return normalize(w);
    }

    public static ElementType dominantElement(float[] spectrum) {
        int best = 0;
        for (int i = 1; i < spectrum.length; i++) {
            if (spectrum[i] > spectrum[best]) {
                best = i;
            }
        }
        return ElementType.VALUES[best];
    }

    /**
     * 按丰度谱与溶剂可捕集最大时代阶位（maxEra: 水=3, 冷却液=4, 液态以太=5）抽取本次捕集元素。
     */
    public static ElementType sampleElement(float[] spectrum, int maxEra, Random random) {
        float eligibleSum = 0.0f;
        for (int i = 0; i < spectrum.length; i++) {
            if (ElementType.VALUES[i].eraTier() <= maxEra) {
                eligibleSum += spectrum[i];
            }
        }
        if (eligibleSum <= 0.0001f) {
            return ElementType.HYDRO;
        }
        float roll = random.nextFloat() * eligibleSum;
        float acc = 0.0f;
        for (int i = 0; i < spectrum.length; i++) {
            ElementType el = ElementType.VALUES[i];
            if (el.eraTier() > maxEra) {
                continue;
            }
            acc += spectrum[i];
            if (roll <= acc) {
                return el;
            }
        }
        return ElementType.PYRO;
    }

    private static void add(float[] w, ElementType type, float delta) {
        w[type.ordinal()] += delta;
    }

    private static void scale(float[] w, ElementType type, float factor) {
        w[type.ordinal()] *= factor;
    }

    private static float[] normalize(float[] w) {
        float sum = 0.0f;
        for (float v : w) {
            sum += Math.max(0.01f, v);
        }
        float[] out = new float[w.length];
        for (int i = 0; i < w.length; i++) {
            out[i] = Math.max(0.01f, w[i]) / sum;
        }
        return out;
    }

    private BiomeAbundanceEngine() {
    }
}
