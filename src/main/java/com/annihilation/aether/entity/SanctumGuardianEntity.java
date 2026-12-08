package com.annihilation.aether.entity;

import com.annihilation.aether.core.ElementReaction;
import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LightningEntity;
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
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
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
import net.minecraft.util.Formatting;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * 11 座唯一巨构元素博物馆终极镇守 Boss —— 【元素统御守卫 (Sanctum Warden Boss)】：
 * - 950 HP / 20 护甲 / 巨型 1.6× 构装体，50% 血量进入【二阶段过载】（冲击波 + 60% 常规物理减伤，需异相反应破甲）；
 * - 11 种本征元素各自拥有截然不同的专属大招（火环/冰牢/涡流/天雷/龙卷/震地/毒藤/激光/吸血/凋零/虚空瞬移背刺）；
 * - 击败必掉对应《统御定标芯片》+ 大量相位残片 + 对应元素压块与黑匣子！
 */
public class SanctumGuardianEntity extends HostileEntity implements ElementReactionEngine.PhaseShieldReactive {

    private static final TrackedData<Integer> ELEMENT_ORD =
            DataTracker.registerData(SanctumGuardianEntity.class, TrackedDataHandlerRegistry.INTEGER);
    private static final TrackedData<Boolean> PHASE_TWO =
            DataTracker.registerData(SanctumGuardianEntity.class, TrackedDataHandlerRegistry.BOOLEAN);

    private final ServerBossBar bossBar = new ServerBossBar(
            Text.literal("上古元素统御守卫"),
            BossBar.Color.BLUE,
            BossBar.Style.NOTCHED_12);

    public SanctumGuardianEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world);
        this.experiencePoints = 850;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 950.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.31)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 20.0)
                .add(EntityAttributes.GENERIC_ARMOR, 20.0)
                .add(EntityAttributes.GENERIC_ARMOR_TOUGHNESS, 10.0)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 0.92)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 48.0);
    }

    @Override
    protected void initDataTracker(DataTracker.Builder builder) {
        super.initDataTracker(builder);
        builder.add(ELEMENT_ORD, 0);
        builder.add(PHASE_TWO, false);
    }

    public ElementType getElement() {
        return ElementType.byOrdinalSafe(this.dataTracker.get(ELEMENT_ORD));
    }

    public boolean isPhase2() {
        return this.dataTracker.get(PHASE_TWO);
    }

    public void setElement(ElementType element) {
        this.dataTracker.set(ELEMENT_ORD, element.ordinal());
        updateBossBarTitle();
    }

    private void updateBossBarTitle() {
        ElementType el = getElement();
        if (isPhase2()) {
            this.bossBar.setColor(BossBar.Color.RED);
            this.bossBar.setName(Text.literal("⚡ [" + el.nameZh() + "相统御守卫 · 二阶段过载]（需双元素反应破甲）")
                    .formatted(Formatting.RED, Formatting.BOLD));
        } else {
            this.bossBar.setColor(BossBar.Color.BLUE);
            this.bossBar.setName(Text.literal("◈ 上古联邦 [" + el.nameZh() + "相] 统御守卫 Boss")
                    .formatted(Formatting.AQUA, Formatting.BOLD));
        }
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new MeleeAttackGoal(this, 1.18, false));
        this.goalSelector.add(5, new WanderAroundFarGoal(this, 0.85));
        this.goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 24.0f));
        this.goalSelector.add(7, new LookAroundGoal(this));
        this.targetSelector.add(1, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public void tick() {
        super.tick();
        if (this.getWorld() instanceof ServerWorld sw) {
            this.bossBar.setPercent(this.getHealth() / this.getMaxHealth());

            // 50% 血量进入二阶段过载
            if (!isPhase2() && this.getHealth() <= this.getMaxHealth() * 0.50f) {
                this.dataTracker.set(PHASE_TWO, true);
                updateBossBarTitle();
                sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_WARDEN_SONIC_BOOM, SoundCategory.HOSTILE, 2.0f, 0.9f);
                sw.spawnParticles(ParticleTypes.EXPLOSION_EMITTER, this.getX(), this.getBodyY(0.5), this.getZ(), 2, 1.0, 1.0, 1.0, 0.0);
                for (PlayerEntity p : sw.getEntitiesByClass(PlayerEntity.class, this.getBoundingBox().expand(12.0), LivingEntity::isAlive)) {
                    Vec3d push = p.getPos().subtract(this.getPos()).normalize().multiply(1.1);
                    p.addVelocity(push.x, 0.45, push.z);
                    p.velocityModified = true;
                }
            }

            if (this.age % 8 == 0) {
                sw.spawnParticles(isPhase2() ? ParticleTypes.FLAME : ParticleTypes.END_ROD,
                        this.getX(), this.getBodyY(0.6), this.getZ(), 5, 0.65, 0.85, 0.65, 0.03);
            }

            // 11 种本征元素差异化大招循环（P1 每 75t，P2 加速至 50t）
            int cd = isPhase2() ? 50 : 75;
            LivingEntity target = this.getTarget();
            if (target != null && target.isAlive() && this.age % cd == 0 && this.squaredDistanceTo(target) <= 32.0 * 32.0) {
                castElementSignatureSkill(sw, target, getElement(), isPhase2());
            }
        }
    }

    private void castElementSignatureSkill(ServerWorld sw, LivingEntity target, ElementType el, boolean p2) {
        float dmg = p2 ? 16.0f : 11.0f;
        switch (el) {
            case PYRO -> {
                sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_BLAZE_SHOOT, SoundCategory.HOSTILE, 1.6f, 0.7f);
                sw.spawnParticles(ParticleTypes.LAVA, this.getX(), this.getY() + 0.6, this.getZ(), 36, 4.5, 0.5, 4.5, 0.12);
                for (PlayerEntity p : sw.getEntitiesByClass(PlayerEntity.class, this.getBoundingBox().expand(8.5), LivingEntity::isAlive)) {
                    p.damage(sw.getDamageSources().indirectMagic(this, this), dmg);
                    p.setOnFireFor(5);
                    ElementReactionEngine.applyElementHit(sw, this, p, el, dmg);
                }
            }
            case CRYO -> {
                sw.playSound(null, target.getBlockPos(), SoundEvents.BLOCK_GLASS_BREAK, SoundCategory.HOSTILE, 1.5f, 0.7f);
                sw.spawnParticles(ParticleTypes.SNOWFLAKE, target.getX(), target.getY() + 1.0, target.getZ(), 40, 2.2, 1.2, 2.2, 0.05);
                target.damage(sw.getDamageSources().freeze(), dmg);
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 80, 4));
                ElementReactionEngine.applyElementHit(sw, this, target, el, dmg);
            }
            case HYDRO -> {
                sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_PLAYER_SPLASH_HIGH_SPEED, SoundCategory.HOSTILE, 1.5f, 0.8f);
                sw.spawnParticles(ParticleTypes.SPLASH, this.getX(), this.getBodyY(0.5), this.getZ(), 45, 4.0, 1.0, 4.0, 0.2);
                for (PlayerEntity p : sw.getEntitiesByClass(PlayerEntity.class, this.getBoundingBox().expand(10.0), LivingEntity::isAlive)) {
                    Vec3d pull = this.getPos().subtract(p.getPos()).normalize().multiply(0.85);
                    p.addVelocity(pull.x, 0.25, pull.z);
                    p.velocityModified = true;
                    p.damage(sw.getDamageSources().indirectMagic(this, this), dmg);
                    ElementReactionEngine.applyElementHit(sw, this, p, el, dmg);
                }
            }
            case ELECTRO -> {
                int bolts = p2 ? 3 : 2;
                for (int k = 0; k < bolts; k++) {
                    LightningEntity bolt = EntityType.LIGHTNING_BOLT.create(sw);
                    if (bolt != null) {
                        bolt.refreshPositionAfterTeleport(
                                target.getX() + (this.random.nextDouble() - 0.5) * 3.0,
                                target.getY(),
                                target.getZ() + (this.random.nextDouble() - 0.5) * 3.0);
                        bolt.setCosmetic(true);
                        sw.spawnEntity(bolt);
                    }
                }
                target.damage(sw.getDamageSources().lightningBolt(), dmg);
                ElementReactionEngine.applyElementHit(sw, this, target, el, dmg);
            }
            case ANEMO -> {
                sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_BREEZE_WIND_BURST.value(), SoundCategory.HOSTILE, 1.6f, 0.85f);
                sw.spawnParticles(ParticleTypes.CLOUD, target.getX(), target.getY() + 0.5, target.getZ(), 32, 2.0, 1.5, 2.0, 0.18);
                target.addVelocity(0, 1.05, 0);
                target.velocityModified = true;
                target.damage(sw.getDamageSources().indirectMagic(this, this), dmg);
                ElementReactionEngine.applyElementHit(sw, this, target, el, dmg);
            }
            case GEO -> {
                sw.playSound(null, this.getBlockPos(), AetherSounds.MACHINE_PRESS_THUMP, SoundCategory.HOSTILE, 1.8f, 0.65f);
                sw.spawnParticles(ParticleTypes.EXPLOSION, this.getX(), this.getY() + 0.5, this.getZ(), 5, 3.5, 0.4, 3.5, 0.02);
                for (PlayerEntity p : sw.getEntitiesByClass(PlayerEntity.class, this.getBoundingBox().expand(9.0), LivingEntity::isAlive)) {
                    p.damage(sw.getDamageSources().mobAttack(this), dmg * 1.15f);
                    p.addStatusEffect(new StatusEffectInstance(StatusEffects.MINING_FATIGUE, 100, 2));
                    ElementReactionEngine.applyElementHit(sw, this, p, el, dmg);
                }
            }
            case DENDRO -> {
                sw.spawnParticles(ParticleTypes.HAPPY_VILLAGER, target.getX(), target.getY() + 1.0, target.getZ(), 30, 2.0, 1.0, 2.0, 0.08);
                target.damage(sw.getDamageSources().indirectMagic(this, this), dmg);
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.POISON, 100, 2));
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 80, 2));
                ElementReactionEngine.applyElementHit(sw, this, target, el, dmg);
            }
            case OPTICO -> {
                sw.playSound(null, this.getBlockPos(), AetherSounds.WEAPON_RAILBOW_FIRE, SoundCategory.HOSTILE, 1.4f, 1.3f);
                Vec3d from = this.getPos().add(0, 2.4, 0);
                Vec3d to = new Vec3d(target.getX(), target.getBodyY(0.5), target.getZ());
                for (int i = 0; i <= 18; i++) {
                    Vec3d p = from.lerp(to, i / 18.0);
                    sw.spawnParticles(ParticleTypes.END_ROD, p.x, p.y, p.z, 2, 0.06, 0.06, 0.06, 0.01);
                }
                target.damage(sw.getDamageSources().indirectMagic(this, this), dmg * 1.1f);
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.BLINDNESS, 60, 0));
                ElementReactionEngine.applyElementHit(sw, this, target, el, dmg);
            }
            case BIRTHO -> {
                sw.playSound(null, this.getBlockPos(), SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME, SoundCategory.HOSTILE, 1.5f, 1.1f);
                sw.spawnParticles(ParticleTypes.HEART, this.getX(), this.getBodyY(0.8), this.getZ(), 10, 1.2, 0.8, 1.2, 0.05);
                this.heal(p2 ? 28.0f : 18.0f);
                target.damage(sw.getDamageSources().indirectMagic(this, this), dmg);
                ElementReactionEngine.applyElementHit(sw, this, target, el, dmg);
            }
            case DEATHO -> {
                sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_WITHER_SHOOT, SoundCategory.HOSTILE, 1.4f, 0.85f);
                sw.spawnParticles(ParticleTypes.SCULK_SOUL, target.getX(), target.getY() + 1.0, target.getZ(), 32, 2.2, 1.2, 2.2, 0.06);
                target.damage(sw.getDamageSources().wither(), dmg);
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 100, 2));
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.WEAKNESS, 100, 1));
                ElementReactionEngine.applyElementHit(sw, this, target, el, dmg);
            }
            case VOIDO -> {
                // 虚空瞬移至目标身后发动背刺冲击
                Vec3d back = target.getRotationVector().multiply(-2.2);
                this.requestTeleport(target.getX() + back.x, target.getY() + 0.2, target.getZ() + back.z);
                sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_ENDERMAN_TELEPORT, SoundCategory.HOSTILE, 1.5f, 0.8f);
                sw.spawnParticles(ParticleTypes.REVERSE_PORTAL, this.getX(), this.getBodyY(0.5), this.getZ(), 36, 1.0, 1.2, 1.0, 0.2);
                target.damage(sw.getDamageSources().indirectMagic(this, this), dmg * 1.2f);
                ElementReactionEngine.applyElementHit(sw, this, target, el, dmg);
            }
        }
    }

    @Override
    public boolean damage(DamageSource source, float amount) {
        if (!this.getWorld().isClient() && isPhase2()
                && !source.isOf(net.minecraft.entity.damage.DamageTypes.OUT_OF_WORLD)) {
            amount *= 0.40f; // 二阶段物理减伤 60%，鼓励双元素反应破甲
        }
        return super.damage(source, amount);
    }

    @Override
    public float onElementalEvent(ElementType incoming, ElementReaction reaction, LivingEntity attacker, float baseDamage) {
        if (incoming == getElement() && reaction == null) {
            this.heal(12.0f);
            return 0.0f;
        }
        if (reaction != null) {
            return reaction.archetype() == ElementReaction.Archetype.BREACH ? 2.4f : 1.75f;
        }
        return 1.0f;
    }

    @Override
    protected void dropLoot(DamageSource damageSource, boolean causedByPlayer) {
        super.dropLoot(damageSource, causedByPlayer);
        if (!this.getWorld().isClient()) {
            ElementType el = getElement();
            this.dropStack(new ItemStack(AetherItems.masteryChip(el), 1));
            this.dropStack(new ItemStack(AetherItems.compact(el), 2));
            this.dropStack(new ItemStack(AetherItems.PHASE_ENGINE_SCRAP, 4 + this.random.nextInt(3)));
            this.dropStack(new ItemStack(AetherItems.loreChip((el.ordinal() % 8) + 1), 1));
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
        nbt.putBoolean("PhaseTwo", isPhase2());
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        super.readCustomDataFromNbt(nbt);
        ElementType parsed = ElementType.byId(nbt.getString("GuardianElement"));
        if (parsed != null) {
            setElement(parsed);
        }
        if (nbt.contains("PhaseTwo")) {
            this.dataTracker.set(PHASE_TWO, nbt.getBoolean("PhaseTwo"));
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
        return SoundEvents.ENTITY_WITHER_DEATH;
    }
}
