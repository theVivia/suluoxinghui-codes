package com.annihilation.aether.entity;

import com.annihilation.aether.core.ElementReaction;
import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.weapon.AetherChargeHelper;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;

/**
 * 亚空间渗透畸变体 —— 《噬元生物 (Voidspawn)》：
 * - 当「以太相位虹吸塔」在断冷却液状态下强行虹吸失超时，直接撕裂厂区空间刷出；
 * - 会主动吸干周围 4 格内机器的电力缓存（啃食电网！）并围攻工程师；
 * - 对 55 表中的双元素反应承受 1.65× 特攻易伤，击杀掉落《上古相位引擎残片》与《以太相位晶粉》。
 */
public class VoidspawnEntity extends HostileEntity implements ElementReactionEngine.PhaseShieldReactive {

    public VoidspawnEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world);
        this.experiencePoints = 20;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 85.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.33)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 11.0)
                .add(EntityAttributes.GENERIC_ARMOR, 8.0)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 32.0);
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new MeleeAttackGoal(this, 1.18, false));
        this.goalSelector.add(5, new WanderAroundFarGoal(this, 0.9));
        this.goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 12.0f));
        this.goalSelector.add(7, new LookAroundGoal(this));
        this.targetSelector.add(1, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public void tick() {
        super.tick();
        if (this.getWorld() instanceof ServerWorld sw) {
            if (this.age % 8 == 0) {
                sw.spawnParticles(ParticleTypes.PORTAL,
                        this.getX(), this.getBodyY(0.5), this.getZ(), 4, 0.35, 0.35, 0.35, 0.15);
            }
            // 每 20 tick 噬吸周围 3 格内工业机器电力（迫使玩家用元素神兵保卫化工厂！）
            if (this.age % 20 == 0) {
                BlockPos center = this.getBlockPos();
                for (BlockPos bp : BlockPos.iterate(center.add(-3, -1, -3), center.add(3, 2, 3))) {
                    EnergyStorage es = EnergyStorage.SIDED.find(sw, bp, net.minecraft.util.math.Direction.UP);
                    if (es != null && es.supportsExtraction()) {
                        try (Transaction tx = Transaction.openOuter()) {
                            long drained = es.extract(15_000L, tx);
                            if (drained > 0) {
                                tx.commit();
                                this.heal(2.0f);
                                sw.spawnParticles(ParticleTypes.ELECTRIC_SPARK,
                                        bp.getX() + 0.5, bp.getY() + 0.8, bp.getZ() + 0.5,
                                        8, 0.25, 0.25, 0.25, 0.08);
                                break;
                            }
                        }
                    }
                }
            }
            // 近身 6~12 格周期虚空闪现突袭
            LivingEntity tgt = this.getTarget();
            if (tgt != null && tgt.isAlive() && this.age % 70 == 0) {
                double dSq = this.squaredDistanceTo(tgt);
                if (dSq > 36.0 && dSq < 196.0) {
                    this.requestTeleport(tgt.getX() + (this.random.nextDouble() - 0.5) * 3.0, tgt.getY() + 0.5, tgt.getZ() + (this.random.nextDouble() - 0.5) * 3.0);
                    sw.spawnParticles(ParticleTypes.REVERSE_PORTAL, this.getX(), this.getBodyY(0.5), this.getZ(), 18, 0.5, 0.5, 0.5, 0.15);
                    this.addStatusEffect(new StatusEffectInstance(StatusEffects.SPEED, 40, 1));
                }
            }
        }
    }

    @Override
    public boolean tryAttack(Entity target) {
        boolean hit = super.tryAttack(target);
        if (hit && target instanceof PlayerEntity player && !player.isCreative()) {
            ItemStack main = player.getMainHandStack();
            long cur = AetherChargeHelper.getEnergy(main);
            if (cur > 0) {
                AetherChargeHelper.setEnergy(main, Math.max(0L, cur - 1_500L), Math.max(cur, 100_000L));
                this.heal(4.0f);
            }
        }
        return hit;
    }

    @Override
    public float onElementalEvent(ElementType incoming, ElementReaction reaction, LivingEntity attacker, float baseDamage) {
        return reaction != null ? 1.65f : 1.15f;
    }

    @Override
    protected void dropLoot(DamageSource damageSource, boolean causedByPlayer) {
        super.dropLoot(damageSource, causedByPlayer);
        if (!this.getWorld().isClient()) {
            this.dropStack(new ItemStack(AetherItems.AETHER_DUST, 1 + this.random.nextInt(2)));
            if (this.random.nextFloat() < 0.45f) {
                this.dropStack(new ItemStack(AetherItems.PHASE_ENGINE_SCRAP, 1));
            }
        }
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.ENTITY_ENDERMITE_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.ENTITY_ENDERMAN_TELEPORT;
    }
}
