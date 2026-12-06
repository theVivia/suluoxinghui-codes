package com.annihilation.aether.entity;

import com.annihilation.aether.core.ElementReaction;
import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherItems;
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
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.boss.ServerBossBar;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.data.DataTracker;
import net.minecraft.entity.data.TrackedData;
import net.minecraft.entity.data.TrackedDataHandlerRegistry;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.world.World;

/**
 * 11 座上古元素分研遗迹硬门禁小 Boss —— 《上古分研防卫构装体 (Sanctum Guardian)》：
 * - 由各遗迹中心的 `sanctum_core_<el>` 谐振锚点唤醒，绑定对应 `ElementType`；
 * - 对同属性元素免疫并吸收回血，需使用异种元素触发 55 表双元素反应高效破甲；
 * - 击败必掉对应元素的硬门禁核心：《上古元素统御定标芯片》(`EC` 热等静压机烧结稳态压块必需模具) + 纪元日志芯片 + 相位引擎残片！
 */
public class SanctumGuardianEntity extends HostileEntity implements ElementReactionEngine.PhaseShieldReactive {

    private static final TrackedData<Integer> ELEMENT_ORD =
            DataTracker.registerData(SanctumGuardianEntity.class, TrackedDataHandlerRegistry.INTEGER);

    private final ServerBossBar bossBar = new ServerBossBar(
            Text.literal("上古分研防卫构装体"),
            BossBar.Color.BLUE,
            BossBar.Style.NOTCHED_10);

    public SanctumGuardianEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world);
        this.experiencePoints = 120;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 280.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.29)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 15.0)
                .add(EntityAttributes.GENERIC_ARMOR, 14.0)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 0.75)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 40.0);
    }

    @Override
    protected void initDataTracker(DataTracker.Builder builder) {
        super.initDataTracker(builder);
        builder.add(ELEMENT_ORD, 0);
    }

    public ElementType getElement() {
        return ElementType.byOrdinalSafe(this.dataTracker.get(ELEMENT_ORD));
    }

    public void setElement(ElementType element) {
        this.dataTracker.set(ELEMENT_ORD, element.ordinal());
        updateBossBarTitle();
    }

    private void updateBossBarTitle() {
        ElementType el = getElement();
        this.bossBar.setName(Text.literal("◈ 上古联邦 [" + el.nameZh() + "相] 分研防卫单元 (E" + el.eraTier() + ")"));
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new MeleeAttackGoal(this, 1.12, false));
        this.goalSelector.add(5, new WanderAroundFarGoal(this, 0.8));
        this.goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 16.0f));
        this.goalSelector.add(7, new LookAroundGoal(this));
        this.targetSelector.add(1, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public void tick() {
        super.tick();
        if (this.getWorld() instanceof ServerWorld sw) {
            this.bossBar.setPercent(this.getHealth() / this.getMaxHealth());
            if (this.age % 10 == 0) {
                sw.spawnParticles(ParticleTypes.END_ROD,
                        this.getX(), this.getBodyY(0.6), this.getZ(), 3, 0.45, 0.55, 0.45, 0.02);
            }
            // 每 80 tick 释放一次本征防卫脉冲，给周围玩家挂元素附着
            if (this.age % 80 == 0 && this.getTarget() != null) {
                sw.playSound(null, this.getBlockPos(), SoundEvents.BLOCK_BEACON_AMBIENT, SoundCategory.HOSTILE, 1.0f, 1.4f);
                ElementType el = getElement();
                for (PlayerEntity p : sw.getEntitiesByClass(PlayerEntity.class, this.getBoundingBox().expand(6.5), LivingEntity::isAlive)) {
                    p.damage(sw.getDamageSources().mobAttack(this), 6.0f + el.eraTier() * 2.0f);
                    ElementReactionEngine.applyElementHit(sw, this, p, el, 8.0f);
                }
            }
        }
    }

    @Override
    public float onElementalEvent(ElementType incoming, ElementReaction reaction, LivingEntity attacker, float baseDamage) {
        if (incoming == getElement() && reaction == null) {
            this.heal(6.0f);
            return 0.0f;
        }
        if (reaction != null) {
            return reaction.archetype() == ElementReaction.Archetype.BREACH ? 2.1f : 1.55f;
        }
        return 1.0f;
    }

    @Override
    protected void dropLoot(DamageSource damageSource, boolean causedByPlayer) {
        super.dropLoot(damageSource, causedByPlayer);
        if (!this.getWorld().isClient()) {
            ElementType el = getElement();
            this.dropStack(new ItemStack(AetherItems.masteryChip(el), 1));
            this.dropStack(new ItemStack(AetherItems.PHASE_ENGINE_SCRAP, 2 + this.random.nextInt(2)));
            this.dropStack(new ItemStack(AetherItems.loreChip((el.ordinal() % 4) + 1), 1));
        }
    }

    @Override
    public void onStartedTrackingBy(ServerPlayerEntity player) {
        super.onStartedTrackingBy(player);
        updateBossBarTitle();
        this.bossBar.addPlayer(player);
    }

    @Override
    public void onStoppedTrackingBy(ServerPlayerEntity player) {
        super.onStoppedTrackingBy(player);
        this.bossBar.removePlayer(player);
    }

    @Override
    public void writeCustomDataToNbt(NbtCompound nbt) {
        super.writeCustomDataToNbt(nbt);
        nbt.putString("GuardianElement", getElement().id());
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        super.readCustomDataFromNbt(nbt);
        ElementType parsed = ElementType.byId(nbt.getString("GuardianElement"));
        if (parsed != null) {
            setElement(parsed);
        }
    }

    @Override
    public boolean cannotDespawn() {
        return true;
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
