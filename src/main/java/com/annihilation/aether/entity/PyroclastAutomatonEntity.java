package com.annihilation.aether.entity;

import com.annihilation.aether.core.ElementReaction;
import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.registry.ModItems;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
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
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.world.World;

/**
 * 失落冶金重工防卫机甲 —— 《熔核锻造傀儡 (Pyroclast Automaton)》：
 * - 游荡于下界玄武岩/沙漠/恶地等炽热矿区，胸腔装载失控熔渣电炉与双液压重锤臂；
 * - 近战与周期性震地火环挂附【火】印记，对【水/冰】蒸发熔化反应承受 1.8× 暴击；
 * - 击杀掉落硫磺粉、火相粗捕集物、钢板与钨粉！
 */
public class PyroclastAutomatonEntity extends HostileEntity implements ElementReactionEngine.PhaseShieldReactive {

    public PyroclastAutomatonEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world);
        this.experiencePoints = 32;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 135.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.24)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 14.0)
                .add(EntityAttributes.GENERIC_ARMOR, 14.0)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 0.85)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 28.0);
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new MeleeAttackGoal(this, 1.05, false));
        this.goalSelector.add(5, new WanderAroundFarGoal(this, 0.75));
        this.goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 12.0f));
        this.goalSelector.add(7, new LookAroundGoal(this));
        this.targetSelector.add(1, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public void tick() {
        super.tick();
        if (this.getWorld() instanceof ServerWorld sw) {
            if (this.age % 8 == 0) {
                sw.spawnParticles(ParticleTypes.FLAME, this.getX(), this.getBodyY(0.55), this.getZ(), 3, 0.35, 0.3, 0.35, 0.02);
            }
            if (this.age % 90 == 0 && this.getTarget() != null && this.squaredDistanceTo(this.getTarget()) < 30.0) {
                sw.playSound(null, this.getBlockPos(), AetherSounds.MACHINE_PRESS_THUMP, SoundCategory.HOSTILE, 1.3f, 0.75f);
                sw.spawnParticles(ParticleTypes.LAVA, this.getX(), this.getY() + 0.4, this.getZ(), 18, 2.2, 0.2, 2.2, 0.08);
                for (PlayerEntity p : sw.getEntitiesByClass(PlayerEntity.class, this.getBoundingBox().expand(5.2), LivingEntity::isAlive)) {
                    p.damage(sw.getDamageSources().mobAttack(this), 11.0f);
                    p.setOnFireFor(4);
                    net.minecraft.util.math.Vec3d push = p.getPos().subtract(this.getPos()).normalize().multiply(0.85);
                    p.addVelocity(push.x, 0.38, push.z);
                    p.velocityModified = true;
                    ElementReactionEngine.applyElementHit(sw, this, p, ElementType.PYRO, 11.0f);
                }
            }
        }
    }

    @Override
    public float onElementalEvent(ElementType incoming, ElementReaction reaction, LivingEntity attacker, float baseDamage) {
        if (incoming == ElementType.PYRO && reaction == null) return 0.25f;
        if (incoming == ElementType.HYDRO || incoming == ElementType.CRYO || reaction != null) return 1.8f;
        return 1.0f;
    }

    @Override
    protected void dropLoot(DamageSource damageSource, boolean causedByPlayer) {
        super.dropLoot(damageSource, causedByPlayer);
        if (!this.getWorld().isClient()) {
            this.dropStack(new ItemStack(AetherItems.SULFUR_DUST, 2 + this.random.nextInt(3)));
            this.dropStack(new ItemStack(AetherItems.crude(ElementType.PYRO), 2));
            this.dropStack(new ItemStack(ModItems.STEEL_PLATE, 1 + this.random.nextInt(2)));
            if (this.random.nextFloat() < 0.35f) {
                this.dropStack(new ItemStack(ModItems.TUNGSTEN_DUST, 1));
            }
        }
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.ENTITY_IRON_GOLEM_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.ENTITY_IRON_GOLEM_DEATH;
    }
}
