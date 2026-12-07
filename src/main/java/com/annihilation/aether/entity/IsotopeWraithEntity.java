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
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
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
 * 核衰变切伦科夫畸变体 —— 《衰变辐射畸变体 (Isotope Wraith)》：
 * - 游荡于深暗地下洞穴与裂变熔毁废土，悬浮肋骨笼环绕旋转的切伦科夫绿青同位素光环；
 * - 攻击施加【凋】元素印记与辐射衰变（凋零/虚弱），对【光 / 生】元素承受 1.9× 净化特攻；
 * - 击杀掉落贫铀、凋相粗捕集物，小概率掉落聚变氚气瓶！
 */
public class IsotopeWraithEntity extends HostileEntity implements ElementReactionEngine.PhaseShieldReactive {

    public IsotopeWraithEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world);
        this.experiencePoints = 26;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 95.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.30)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 11.0)
                .add(EntityAttributes.GENERIC_ARMOR, 6.0)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 32.0);
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new MeleeAttackGoal(this, 1.15, false));
        this.goalSelector.add(5, new WanderAroundFarGoal(this, 0.85));
        this.goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 14.0f));
        this.goalSelector.add(7, new LookAroundGoal(this));
        this.targetSelector.add(1, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public void tick() {
        super.tick();
        if (this.getWorld() instanceof ServerWorld sw) {
            if (this.age % 7 == 0) {
                sw.spawnParticles(ParticleTypes.SCULK_SOUL, this.getX(), this.getBodyY(0.55), this.getZ(), 2, 0.35, 0.4, 0.35, 0.02);
            }
            LivingEntity target = this.getTarget();
            if (this.age % 75 == 0 && target != null && target.isAlive() && this.squaredDistanceTo(target) < 256.0) {
                sw.playSound(null, this.getBlockPos(), AetherSounds.ENTITY_VOIDSPAWN_SCREECH, SoundCategory.HOSTILE, 0.85f, 1.35f);
                // 发射 16m 远程切伦科夫同位素衰变射线
                net.minecraft.util.math.Vec3d from = this.getPos().add(0, 1.3, 0);
                net.minecraft.util.math.Vec3d to = new net.minecraft.util.math.Vec3d(target.getX(), target.getBodyY(0.5), target.getZ());
                for (int i = 0; i <= 14; i++) {
                    net.minecraft.util.math.Vec3d p = from.lerp(to, i / 14.0);
                    sw.spawnParticles(ParticleTypes.SCULK_SOUL, p.x, p.y, p.z, 1, 0.06, 0.06, 0.06, 0.01);
                }
                target.damage(sw.getDamageSources().wither(), 8.5f);
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 80, 1));
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.WEAKNESS, 80, 0));
                ElementReactionEngine.applyElementHit(sw, this, target, ElementType.DEATHO, 8.5f);
            }
        }
    }

    @Override
    public float onElementalEvent(ElementType incoming, ElementReaction reaction, LivingEntity attacker, float baseDamage) {
        if (incoming == ElementType.OPTICO || incoming == ElementType.BIRTHO) return 1.9f;
        return reaction != null ? 1.5f : 1.0f;
    }

    @Override
    protected void dropLoot(DamageSource damageSource, boolean causedByPlayer) {
        super.dropLoot(damageSource, causedByPlayer);
        if (!this.getWorld().isClient()) {
            this.dropStack(new ItemStack(ModItems.DEPLETED_URANIUM, 1 + this.random.nextInt(2)));
            this.dropStack(new ItemStack(AetherItems.crude(ElementType.DEATHO), 2));
            if (this.random.nextFloat() < 0.25f) {
                this.dropStack(new ItemStack(AetherItems.TRITIUM_CELL, 1));
            }
        }
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.ENTITY_WITHER_SKELETON_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.ENTITY_WITHER_SKELETON_DEATH;
    }
}
