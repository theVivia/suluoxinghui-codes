package com.annihilation.aether.entity;

import com.annihilation.aether.core.ElementReaction;
import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * 高空亚空间拟态生物 —— 《相位织网水母 (Phase Jelly)》：
 * - 栖息于高海拔山巅与反物质捕集高度带（Y >= 110），伞帽折射星钢靛蓝相位辉光；
 * - 发现目标后悬浮逼近，周期性释放【光/风相电离触须脉冲】，击杀掉落以太相位晶粉、引擎残片与高空风/光粗捕集物。
 */
public class PhaseJellyEntity extends HostileEntity implements ElementReactionEngine.PhaseShieldReactive {

    public PhaseJellyEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world);
        this.experiencePoints = 18;
        this.setNoGravity(true);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 60.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.28)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 8.0)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 36.0);
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(2, new MeleeAttackGoal(this, 1.05, false));
        this.goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 16.0f));
        this.goalSelector.add(7, new LookAroundGoal(this));
        this.targetSelector.add(1, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public void tick() {
        super.tick();
        if (blinkCooldown > 0) blinkCooldown--;
        if (this.getWorld() instanceof ServerWorld sw) {
            LivingEntity target = this.getTarget();
            if (target != null && target.isAlive()) {
                double wantY = target.getY() + 2.0 + Math.sin(this.age * 0.1) * 0.7;
                Vec3d dir = new Vec3d(target.getX() - this.getX(), wantY - this.getY(), target.getZ() - this.getZ());
                if (dir.length() > 2.5) {
                    this.setVelocity(this.getVelocity().multiply(0.8).add(dir.normalize().multiply(0.11)));
                }
                if (this.age % 65 == 0 && this.squaredDistanceTo(target) < 196.0) {
                    sw.playSound(null, this.getBlockPos(), AetherSounds.WEAPON_RAILBOW_FIRE, SoundCategory.HOSTILE, 0.75f, 1.65f);
                    Vec3d from = new Vec3d(this.getX(), this.getBodyY(0.5), this.getZ());
                    Vec3d to = new Vec3d(target.getX(), target.getBodyY(0.5), target.getZ());
                    for (int i = 0; i <= 10; i++) {
                        Vec3d p = from.lerp(to, i / 10.0);
                        sw.spawnParticles(ParticleTypes.ELECTRIC_SPARK, p.x, p.y, p.z, 1, 0.05, 0.05, 0.05, 0.01);
                    }
                    target.damage(sw.getDamageSources().indirectMagic(this, this), 7.5f);
                    ElementReactionEngine.applyElementHit(sw, this, target,
                            this.random.nextBoolean() ? ElementType.OPTICO : ElementType.ANEMO, 7.5f);
                }
            } else {
                this.setVelocity(this.getVelocity().multiply(0.92).add(0, Math.sin(this.age * 0.07) * 0.018, 0));
            }
            if (this.age % 10 == 0) {
                sw.spawnParticles(ParticleTypes.END_ROD, this.getX(), this.getBodyY(0.4), this.getZ(), 2, 0.35, 0.35, 0.35, 0.01);
            }
        }
    }

    private int blinkCooldown = 0;

    @Override
    public boolean damage(DamageSource source, float amount) {
        boolean ok = super.damage(source, amount);
        if (ok && !this.getWorld().isClient() && blinkCooldown <= 0 && this.random.nextFloat() < 0.30f && this.getWorld() instanceof ServerWorld sw) {
            // 受击相位瞬移规避并留下炫光残影
            blinkCooldown = 50;
            double nx = this.getX() + (this.random.nextDouble() - 0.5) * 8.0;
            double ny = this.getY() + 1.2 + this.random.nextDouble() * 2.5;
            double nz = this.getZ() + (this.random.nextDouble() - 0.5) * 8.0;
            sw.spawnParticles(ParticleTypes.END_ROD, this.getX(), this.getBodyY(0.5), this.getZ(), 16, 0.5, 0.5, 0.5, 0.08);
            this.requestTeleport(nx, ny, nz);
            sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_ENDERMAN_TELEPORT, SoundCategory.HOSTILE, 0.8f, 1.6f);
        }
        return ok;
    }

    @Override
    public float onElementalEvent(ElementType incoming, ElementReaction reaction, LivingEntity attacker, float baseDamage) {
        if (blinkCooldown > 0) blinkCooldown--;
        return (incoming == ElementType.GEO || reaction != null) ? 1.5f : 1.0f;
    }

    @Override
    protected void dropLoot(DamageSource damageSource, boolean causedByPlayer) {
        super.dropLoot(damageSource, causedByPlayer);
        if (!this.getWorld().isClient()) {
            this.dropStack(new ItemStack(AetherItems.AETHER_DUST, 1 + this.random.nextInt(2)));
            this.dropStack(new ItemStack(
                    this.random.nextBoolean() ? AetherItems.crude(ElementType.OPTICO) : AetherItems.crude(ElementType.ANEMO),
                    2));
            if (this.random.nextFloat() < 0.35f) {
                this.dropStack(new ItemStack(AetherItems.PHASE_ENGINE_SCRAP, 1));
            }
        }
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.ENTITY_GLOW_SQUID_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return AetherSounds.ENTITY_VOIDSPAWN_SCREECH;
    }
}
