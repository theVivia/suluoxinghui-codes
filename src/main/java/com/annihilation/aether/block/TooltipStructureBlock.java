package com.annihilation.aether.block;

import net.minecraft.block.Block;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

import java.util.List;

/**
 * 正反物质对撞与奇点坍缩外围功能场方块（《磁约束环》与《奇点稳定器》）。
 */
public class TooltipStructureBlock extends Block {

    private final String line1;
    private final String line2;

    public TooltipStructureBlock(String line1, String line2, Settings settings) {
        super(settings);
        this.line1 = line1;
        this.line2 = line2;
    }

    @Override
    public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
        tooltip.add(Text.literal(line1).formatted(Formatting.AQUA));
        tooltip.add(Text.literal(line2).formatted(Formatting.GRAY));
    }
}
