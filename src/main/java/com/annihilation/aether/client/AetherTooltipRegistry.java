package com.annihilation.aether.client;

import com.annihilation.Annihilation;
import net.fabricmc.fabric.api.client.item.v1.ItemTooltipCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.resource.language.I18n;
import net.minecraft.registry.Registries;
import net.minecraft.text.Style;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.Identifier;

import java.util.ArrayList;
import java.util.List;

/**
 * 全模组物品与方块中文说明统一挂载器：
 * - 自动读取 tooltip.annihilation.<id>（工艺定位/用法）与 tooltip.annihilation.<id>.lore（档案）；
 * - 强制按 184px 像素宽度自动折行（含自定义 appendTooltip 行），彻底杜绝超长单行横跨屏幕。
 */
public final class AetherTooltipRegistry {

    private static final int MAX_TOOLTIP_WIDTH_PX = 184;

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
                lines.add(Text.literal(I18n.translate(key)).setStyle(Style.EMPTY.withColor(Formatting.AQUA)));
            }
            String loreKey = key + ".lore";
            if (I18n.hasTranslation(loreKey)) {
                lines.add(Text.literal(I18n.translate(loreKey))
                        .setStyle(Style.EMPTY.withColor(Formatting.DARK_GRAY).withItalic(true)));
            }
            wrapAllExtraLines(lines);
        });
    }

    private static void wrapAllExtraLines(List<Text> lines) {
        if (lines.size() <= 1) {
            return;
        }
        MinecraftClient mc = MinecraftClient.getInstance();
        TextRenderer tr = mc != null ? mc.textRenderer : null;
        if (tr == null) {
            return;
        }
        List<Text> rebuilt = new ArrayList<>(lines.size() + 4);
        rebuilt.add(lines.get(0));
        for (int i = 1; i < lines.size(); i++) {
            Text line = lines.get(i);
            String plain = line.getString();
            if (plain.isEmpty() || tr.getWidth(line) <= MAX_TOOLTIP_WIDTH_PX) {
                rebuilt.add(line);
                continue;
            }
            Style style = line.getStyle();
            tr.getTextHandler().wrapLines(plain, MAX_TOOLTIP_WIDTH_PX, style, false,
                    (st, start, end) -> rebuilt.add(Text.literal(plain.substring(start, end)).setStyle(style)));
        }
        lines.clear();
        lines.addAll(rebuilt);
    }

    private AetherTooltipRegistry() {
    }
}
