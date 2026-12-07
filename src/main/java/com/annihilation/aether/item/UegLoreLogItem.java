package com.annihilation.aether.item;

import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.TypedActionResult;
import net.minecraft.world.World;

import java.util.List;

/**
 * 上古地球联邦（UEG）科研终端加密日志芯片：右键解码阅读黄金纪元 -> 混乱纪元 -> 亚空间入侵 -> 火种协议完整剧情。
 */
public class UegLoreLogItem extends Item {

    private final int chapter;
    private final String titleZh;
    private final List<String> paragraphs;

    public UegLoreLogItem(int chapter, String titleZh, List<String> paragraphs, Settings settings) {
        super(settings.maxCount(1));
        this.chapter = chapter;
        this.titleZh = titleZh;
        this.paragraphs = paragraphs;
    }

    public int chapter() {
        return chapter;
    }

    public String titleZh() {
        return titleZh;
    }

    public List<String> paragraphs() {
        return paragraphs;
    }

    @Override
    public TypedActionResult<ItemStack> use(World world, PlayerEntity user, Hand hand) {
        ItemStack stack = user.getStackInHand(hand);
        if (!world.isClient()) {
            world.playSound(null, user.getX(), user.getY(), user.getZ(),
                    SoundEvents.BLOCK_BEACON_ACTIVATE, SoundCategory.PLAYERS, 0.7f, 1.6f);
            user.sendMessage(Text.literal("═══ UEG 联邦加密黑匣子 #0" + chapter + " // " + titleZh + " ═══")
                    .formatted(Formatting.AQUA, Formatting.BOLD), false);
            for (String line : paragraphs) {
                user.sendMessage(Text.literal("  " + line).formatted(Formatting.GRAY), false);
            }
        }
        user.getItemCooldownManager().set(this, 30);
        return TypedActionResult.success(stack, world.isClient());
    }

    @Override
    public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
        tooltip.add(Text.literal("UEG DATA BLACKBOX #0" + chapter + " · " + titleZh).formatted(Formatting.AQUA));
        tooltip.add(Text.literal("右键接入个人终端解码上古联邦科研记录").formatted(Formatting.DARK_GRAY));
    }
}
