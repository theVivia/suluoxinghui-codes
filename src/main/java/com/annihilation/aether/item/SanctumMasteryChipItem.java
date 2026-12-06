package com.annihilation.aether.item;

import com.annihilation.aether.core.ElementType;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

import java.util.List;

/**
 * 上古地球联邦分研究中心掉落的硬门禁催化剂芯片（机器加工不消耗，未持有则无法完成对应元素高纯致密化）。
 */
public class SanctumMasteryChipItem extends Item {

    private final ElementType element;

    public SanctumMasteryChipItem(ElementType element, Settings settings) {
        super(settings.maxCount(1));
        this.element = element;
    }

    public ElementType element() {
        return element;
    }

    @Override
    public boolean hasGlint(ItemStack stack) {
        return true;
    }

    @Override
    public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
        tooltip.add(Text.literal("UEG ARCHIVE // 元素完全统御定标芯片 [" + element.nameZh() + "]")
                .styled(s -> s.withColor(element.primaryColor())));
        tooltip.add(Text.literal("• 置入 EP 捕集塔：定向锁定并大幅提升 [" + element.nameZh() + "] 谐振选择性")
                .formatted(Formatting.AQUA));
        tooltip.add(Text.literal("• 置入 EC 热等静压机 / 单晶炉：解锁 E" + element.eraTier() + " 高纯稳态压块制备（不消耗）")
                .formatted(Formatting.YELLOW));
        tooltip.add(Text.literal("• 唯一获取：攻克上古 [" + element.nameZh() + "] 元素分研遗迹防卫构装体")
                .formatted(Formatting.DARK_GRAY));
    }
}
