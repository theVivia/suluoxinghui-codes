package com.annihilation.aether.weapon;

import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.UnbreakableComponent;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.Rarity;
import net.minecraft.world.World;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/**
 * E5 超模终局防具 —— 《湮灭神装》（头盔 / 胸甲 / 护腿 / 战靴）：
 * - 永不损坏、防火防爆；
 * - 集齐全套 4 件时：
 *   1. 解锁反重力创造飞行（脱下时安全回收飞行权限，不影响创造/旁观模式）；
 *   2. 自动净化凋零、剧毒、辐射中毒（POISON 10 级核爆毒云免疫！）、失明与缓慢；
 *   3. 常驻抗性提升 IV（80% 全伤害减免）+ 火焰免疫 + 夜视 + 生命恢复 II！
 */
public class AnnihilationArmorItem extends ArmorItem {

    private static final Set<UUID> FLIGHT_GRANTED_PLAYERS = new HashSet<>();

    public AnnihilationArmorItem(Type type, Settings settings) {
        super(AnnihilationArmorMaterial.MATERIAL, type,
                settings.maxCount(1)
                        .fireproof()
                        .rarity(Rarity.EPIC)
                        .component(DataComponentTypes.UNBREAKABLE, new UnbreakableComponent(true)));
    }

    public static boolean isWearingFullSet(PlayerEntity player) {
        return player.getEquippedStack(EquipmentSlot.HEAD).getItem() instanceof AnnihilationArmorItem
                && player.getEquippedStack(EquipmentSlot.CHEST).getItem() instanceof AnnihilationArmorItem
                && player.getEquippedStack(EquipmentSlot.LEGS).getItem() instanceof AnnihilationArmorItem
                && player.getEquippedStack(EquipmentSlot.FEET).getItem() instanceof AnnihilationArmorItem;
    }

    public static void tickServerPlayers(MinecraftServer server) {
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            boolean full = isWearingFullSet(player);
            if (full) {
                if (!player.getAbilities().allowFlying) {
                    player.getAbilities().allowFlying = true;
                    player.sendAbilitiesUpdate();
                }
                FLIGHT_GRANTED_PLAYERS.add(player.getUuid());
                player.fallDistance = 0.0f;

                if (server.getTicks() % 20 == 0) {
                    player.removeStatusEffect(StatusEffects.POISON);
                    player.removeStatusEffect(StatusEffects.WITHER);
                    player.removeStatusEffect(StatusEffects.SLOWNESS);
                    player.removeStatusEffect(StatusEffects.BLINDNESS);
                    player.removeStatusEffect(StatusEffects.MINING_FATIGUE);
                    player.addStatusEffect(new StatusEffectInstance(StatusEffects.RESISTANCE, 80, 3, true, false));
                    player.addStatusEffect(new StatusEffectInstance(StatusEffects.FIRE_RESISTANCE, 80, 0, true, false));
                    player.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 80, 1, true, false));
                    player.addStatusEffect(new StatusEffectInstance(StatusEffects.NIGHT_VISION, 260, 0, true, false));
                }
            } else if (FLIGHT_GRANTED_PLAYERS.remove(player.getUuid())) {
                if (!player.isCreative() && !player.isSpectator()) {
                    player.getAbilities().allowFlying = false;
                    player.getAbilities().flying = false;
                    player.sendAbilitiesUpdate();
                }
            }
        }
    }

    @Override
    public void inventoryTick(ItemStack stack, World world, Entity entity, int slot, boolean selected) {
        super.inventoryTick(stack, world, entity, slot, selected);
    }

    @Override
    public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
        tooltip.add(Text.literal("◈ 奇点坍缩铸造 · 湮灭法则防具 (永不磨损)").formatted(Formatting.LIGHT_PURPLE, Formatting.BOLD));
        tooltip.add(Text.literal("• 四件套共鸣【不存在之躯】：").formatted(Formatting.GOLD));
        tooltip.add(Text.literal("  1. 赋予无消耗反重力创造飞行与摔落免疫").formatted(Formatting.AQUA));
        tooltip.add(Text.literal("  2. 80% 全系减伤（抗性 IV）+ 免疫核爆剧毒/凋零/烈焰").formatted(Formatting.GREEN));
    }
}
