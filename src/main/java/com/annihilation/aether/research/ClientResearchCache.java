package com.annihilation.aether.research;

import com.annihilation.aether.core.ElementType;
import net.minecraft.client.MinecraftClient;

/**
 * 客户端同步缓存：供全模组 58+ 台机器右侧【可解锁科技配方书抽屉】实时查询解锁状态。
 * 创造模式玩家默认全蓝图可见，方便测试与建筑排线。
 */
public final class ClientResearchCache {

    private static volatile int maxUnlockedEra = 0;
    private static volatile int elementMask = 0;

    public static void update(int era, int mask) {
        maxUnlockedEra = Math.max(0, Math.min(6, era));
        elementMask = mask;
    }

    public static void reset() {
        maxUnlockedEra = 0;
        elementMask = 0;
    }

    public static int getMaxUnlockedEra() {
        return maxUnlockedEra;
    }

    public static int getElementMask() {
        return elementMask;
    }

    public static int unlockedElementCount() {
        return Integer.bitCount(elementMask & 0x7FF);
    }

    public static boolean isCreativeBypass() {
        MinecraftClient mc = MinecraftClient.getInstance();
        return mc != null && mc.player != null && mc.player.isCreative();
    }

    public static boolean isUnlocked(int requiredEra, ElementType requiredElement) {
        if (isCreativeBypass()) {
            return true;
        }
        if (requiredEra > maxUnlockedEra) {
            return false;
        }
        if (requiredElement != null) {
            return (elementMask & (1 << requiredElement.ordinal())) != 0;
        }
        return true;
    }

    private ClientResearchCache() {
    }
}
