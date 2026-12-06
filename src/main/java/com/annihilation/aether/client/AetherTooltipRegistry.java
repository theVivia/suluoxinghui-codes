package com.annihilation.aether.client;

import com.annihilation.Annihilation;
import net.fabricmc.fabric.api.client.item.v1.ItemTooltipCallback;
import net.minecraft.client.resource.language.I18n;
import net.minecraft.registry.Registries;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.Identifier;

/**
 * 全模组物品与方块中文说明统一挂载器：
 * 为 annihilation 命名空间下所有 300+ 物品与方块自动读取
 * tooltip.annihilation.<id>（工艺定位/用法）与 tooltip.annihilation.<id>.lore（世界观/工程档案）。
 */
public final class AetherTooltipRegistry {

    public static void register() {
        ItemTooltipCallback.EVENT.register((stack, context, type, lines) -> {
            if (stack.isEmpty()) {
                return;
            }
            Identifier id = Registries.ITEM.getId(stack.getItem());
            if (!Annihilation.MOD_ID.equals(id.getNamespace())) {
                return;
            }
            String key = "tooltip." + id.getNamespace() + "." + id.getPath();
            if (I18n.hasTranslation(key)) {
                lines.add(Text.translatable(key).formatted(Formatting.AQUA));
            }
            String loreKey = key + ".lore";
            if (I18n.hasTranslation(loreKey)) {
                lines.add(Text.translatable(loreKey).formatted(Formatting.DARK_GRAY, Formatting.ITALIC));
            }
        });
    }

    private AetherTooltipRegistry() {
    }
}
