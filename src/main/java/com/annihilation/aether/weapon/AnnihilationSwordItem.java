package com.annihilation.aether.weapon;

import com.annihilation.aether.core.ElementReaction;
import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherSounds;
import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.UnbreakableComponent;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.ItemUsageContext;
import net.minecraft.item.SwordItem;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.Rarity;
import net.minecraft.util.TypedActionResult;
import net.minecraft.util.math.Box;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;

import java.util.List;

/**
 * 模组冠名超模神兵 —— 《湮灭之剑 (Annihilation Sword)》：
 * 由正反物质对撞凝成的「湮灭奇点」与「湮灭合金锭」铸就：
 * 1. 基础面板高达 88 点攻击力，永不磨损；
 * 2. 每次挥砍额外抹除目标【25% 最大生命值】的无视护甲/无视无敌帧真实虚空伤害，并强制击穿相位护盾；
 * 3. 右键消耗 10,000 E 触发【视界坍缩】，对半径 12m 内全部敌对生物降下奇点引力抹除！
 */
public class AnnihilationSwordItem extends SwordItem implements PoweredCombatItem {

    public static final long CAPACITY_E = 50_000_000L;
    public static final long COLLAPSE_COST_E = 10_000L;

    public AnnihilationSwordItem(Settings settings) {
        super(ElementalToolMaterials.ANNIHILATION_GOD,
                settings.maxCount(1)
                        .fireproof()
                        .rarity(Rarity.EPIC)
                        .component(DataComponentTypes.UNBREAKABLE, new UnbreakableComponent(true))
                        .attributeModifiers(SwordItem.createAttributeModifiers(
                                ElementalToolMaterials.ANNIHILATION_GOD,
                                7,
                                -1.8f)));
    }

    @Override
    public long maxEnergyCapacity() {
        return CAPACITY_E;
    }

    @Override
    public ActionResult useOnBlock(ItemUsageContext context) {
        PlayerEntity player = context.getPlayer();
        if (player != null && player.isSneaking() && !context.getWorld().isClient()) {
            EnergyStorage storage = EnergyRecoveryCoreItem.findEnergyAt(
                    context.getWorld(), context.getBlockPos(), context.getSide());
            if (storage != null) {
                ItemStack stack = context.getStack();
                long got = EnergyRecoveryCoreItem.pullFromStorage(
                        storage, CAPACITY_E - AetherChargeHelper.getEnergy(stack));
                if (got > 0) {
                    AetherChargeHelper.addEnergy(stack, got, CAPACITY_E);
                    context.getWorld().playSound(null, context.getBlockPos(), SoundEvents.BLOCK_BEACON_POWER_SELECT,
                            SoundCategory.PLAYERS, 0.8f, 1.55f);
                    player.sendMessage(Text.literal("⚡ 湮灭之剑已充能 +" + got + " E (" + AetherChargeHelper.getEnergy(stack) + " / " + CAPACITY_E + " E)")
                            .formatted(Formatting.LIGHT_PURPLE), true);
                    return ActionResult.SUCCESS;
                }
            }
        }
        return ActionResult.PASS;
    }

    @Override
    public boolean postHit(ItemStack stack, LivingEntity target, LivingEntity attacker) {
        if (attacker.getWorld() instanceof ServerWorld sw && target.isAlive()) {
            target.timeUntilRegen = 0;
            float maxHpCut = Math.max(30.0f, target.getMaxHealth() * 0.25f);
            if (target instanceof ElementReactionEngine.PhaseShieldReactive boss) {
                boss.onElementalEvent(ElementType.VOIDO, ElementReaction.ANNIHILATE_LIFE, attacker, maxHpCut);
            }
            target.damage(sw.getDamageSources().outOfWorld(), maxHpCut);
            sw.spawnParticles(ParticleTypes.SONIC_BOOM,
                    target.getX(), target.getBodyY(0.5), target.getZ(), 1, 0.0, 0.0, 0.0, 0.0);
            sw.spawnParticles(ParticleTypes.PORTAL,
                    target.getX(), target.getBodyY(0.5), target.getZ(), 32, 0.6, 0.8, 0.6, 0.35);
            sw.playSound(null, target.getX(), target.getY(), target.getZ(),
                    AetherSounds.WEAPON_ANNIHILATION_ERASE, SoundCategory.PLAYERS, 0.85f, 1.15f);
        }
        return super.postHit(stack, target, attacker);
    }

    @Override
    public TypedActionResult<ItemStack> use(World world, PlayerEntity user, Hand hand) {
        ItemStack stack = user.getStackInHand(hand);
        if (user.getItemCooldownManager().isCoolingDown(this)) {
            return TypedActionResult.fail(stack);
        }
        if (!AetherChargeHelper.tryConsume(user, stack, CAPACITY_E, COLLAPSE_COST_E)) {
            if (!world.isClient()) {
                user.sendMessage(Text.literal("⚠ 奇点视界激发需 " + COLLAPSE_COST_E + " E（可用能量恢复传输或对能源口充能）")
                        .formatted(Formatting.RED), true);
            }
            return TypedActionResult.fail(stack);
        }

        user.getItemCooldownManager().set(this, 30);
        user.swingHand(hand, true);

        if (world instanceof ServerWorld sw) {
            sw.playSound(null, user.getX(), user.getY(), user.getZ(),
                    AetherSounds.WEAPON_ANNIHILATION_ERASE, SoundCategory.PLAYERS, 1.2f, 0.85f);
            for (int deg = 0; deg < 360; deg += 12) {
                double rad = Math.toRadians(deg);
                sw.spawnParticles(ParticleTypes.REVERSE_PORTAL,
                        user.getX() + Math.cos(rad) * 8.0, user.getY() + 1.0, user.getZ() + Math.sin(rad) * 8.0,
                        4, 0.2, 0.4, 0.2, 0.08);
            }
            Box box = user.getBoundingBox().expand(12.0, 6.0, 12.0);
            List<LivingEntity> victims = sw.getEntitiesByClass(LivingEntity.class, box,
                    e -> e.isAlive() && e != user && !(e instanceof PlayerEntity));
            for (LivingEntity foe : victims) {
                foe.timeUntilRegen = 0;
                float erase = 120.0f + foe.getMaxHealth() * 0.30f;
                if (foe instanceof ElementReactionEngine.PhaseShieldReactive boss) {
                    boss.onElementalEvent(ElementType.VOIDO, ElementReaction.ANNIHILATE_LIFE, user, erase);
                }
                foe.damage(sw.getDamageSources().outOfWorld(), erase);
                sw.spawnParticles(ParticleTypes.SONIC_BOOM, foe.getX(), foe.getBodyY(0.5), foe.getZ(), 1, 0, 0, 0, 0);
            }
        }
        return TypedActionResult.success(stack, world.isClient());
    }

    @Override
    public boolean isItemBarVisible(ItemStack stack) {
        return true;
    }

    @Override
    public int getItemBarStep(ItemStack stack) {
        return Math.round(13.0f * AetherChargeHelper.getEnergy(stack) / (float) CAPACITY_E);
    }

    @Override
    public int getItemBarColor(ItemStack stack) {
        return 0xFF2868;
    }

    @Override
    public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
        tooltip.add(Text.literal("◈ 终焉奇点神兵 · 造就一个「不存在」").formatted(Formatting.LIGHT_PURPLE, Formatting.BOLD));
        tooltip.add(Text.literal("◈ 奇点储能: " + AetherChargeHelper.getEnergy(stack) + " / " + CAPACITY_E + " E").formatted(Formatting.AQUA));
        tooltip.add(Text.literal("• 被动【存在抹除】：挥砍附加 25% 最大生命值无视护甲/无敌帧真实伤害，强制击碎相位盾").formatted(Formatting.GOLD));
        tooltip.add(Text.literal("• 右键（" + COLLAPSE_COST_E + " E）：释放 12m 视界坍缩，抹除全场敌方 30% 最大生命").formatted(Formatting.RED));
    }
}
