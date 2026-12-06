package com.annihilation.aether.item;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.core.PurityGrade;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

import java.util.List;

/**
 * 绑定 11 本征元素与现代工业纯度标号（Crude -> 3N -> 5N/9N/Eigen）的化工物料。
 */
public class ElementMaterialItem extends Item {

    private final ElementType element;
    private final PurityGrade grade;

    public ElementMaterialItem(ElementType element, PurityGrade grade, Settings settings) {
        super(settings);
        this.element = element;
        this.grade = grade;
    }

    public ElementType element() {
        return element;
    }

    public PurityGrade grade() {
        return grade;
    }

    @Override
    public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
        tooltip.add(Text.literal("◈ 本征相态: " + element.nameZh() + " [" + element.nameEn().toUpperCase() + "] · E" + element.eraTier())
                .styled(s -> s.withColor(element.primaryColor())));
        tooltip.add(Text.literal("◈ 工业纯度: " + grade.labelZh())
                .styled(s -> s.withColor(grade.badgeColor())));
        tooltip.add(Text.literal("◈ 对口工段: " + element.route().labelZh())
                .formatted(Formatting.GRAY));
        if (element.isThermallyLabile() && grade.ordinal() <= PurityGrade.GRADE_3N.ordinal()) {
            tooltip.add(Text.literal("⚠ 热敏活性态：严禁送入高温熔炉/电炉，否则将碳化报废！")
                    .formatted(Formatting.RED));
        }
    }
}
