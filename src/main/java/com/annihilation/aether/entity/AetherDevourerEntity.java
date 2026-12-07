package com.annihilation.aether.entity;

import com.annihilation.aether.core.ElementReaction;
import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherEntities;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.weapon.AetherChargeHelper;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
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
import net.minecraft.util.Formatting;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * E6 终局四环异速旋转机械巨构 Boss —— 《以太吞噬者 (Aether Devourer)》：
 * 源于黄金纪元失控暴走的「以太相位引擎」主机！
 * 核心机制 —— 《以太相位防护协议》：
 * 1. Boss 实时挂载 11 本征元素轮转相位护盾（同步显示在顶栏双层进度文案）；
 * 2. 护盾存续期间免疫 88% 常规物理伤害，同属性攻击反而为其回充护盾；
 * 3. 玩家需切换 33 把元素神兵触发 55 表异相反应（特别是「相变破甲」与「双相湮灭」），或挥舞《湮灭之剑》奇点真伤，
 *    将护盾击穿后使其四环停摆眩晕 8 秒承受 2.5× 弱点暴击！
 * 4. 击败必掉《失控以太相位引擎核心》（合成 E6 空元造物炉）与《世界基因火种》（合成世界基因库复苏终端）！
 */
public class AetherDevourerEntity extends HostileEntity implements ElementReactionEngine.PhaseShieldReactive {

    private static final TrackedData<Integer> SHIELD_ELEMENT_ORD =
            DataTracker.registerData(AetherDevourerEntity.class, TrackedDataHandlerRegistry.INTEGER);
    private static final TrackedData<Float> PHASE_SHIELD =
            DataTracker.registerData(AetherDevourerEntity.class, TrackedDataHandlerRegistry.FLOAT);
    private static final TrackedData<Integer> STUN_TICKS =
            DataTracker.registerData(AetherDevourerEntity.class, TrackedDataHandlerRegistry.INTEGER);
    private static final TrackedData<Integer> PHASE =
            DataTracker.registerData(AetherDevourerEntity.class, TrackedDataHandlerRegistry.INTEGER);

    public static final float MAX_SHIELD = 360.0f;

    private final ServerBossBar bossBar = new ServerBossBar(
            Text.literal("以太吞噬者"),
            BossBar.Color.PURPLE,
            BossBar.Style.NOTCHED_20);

    public AetherDevourerEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world);
        this.experiencePoints = 12000;
        this.setNoGravity(true);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 4200.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.36)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 36.0)
                .add(EntityAttributes.GENERIC_ARMOR, 30.0)
                .add(EntityAttributes.GENERIC_ARMOR_TOUGHNESS, 20.0)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 1.0)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 112.0);
    }

    @Override
    protected void initDataTracker(DataTracker.Builder builder) {
        super.initDataTracker(builder);
        builder.add(SHIELD_ELEMENT_ORD, ElementType.VOIDO.ordinal());
        builder.add(PHASE_SHIELD, MAX_SHIELD);
        builder.add(STUN_TICKS, 0);
        builder.add(PHASE, 1);
    }

    public int getPhase() {
        return this.dataTracker.get(PHASE);
    }

    public ElementType getShieldElement() {
        return ElementType.byOrdinalSafe(this.dataTracker.get(SHIELD_ELEMENT_ORD));
    }

    public float getPhaseShield() {
        return this.dataTracker.get(PHASE_SHIELD);
    }

    public int getStunTicks() {
        return this.dataTracker.get(STUN_TICKS);
    }

    public boolean isShieldBroken() {
        return getStunTicks() > 0 || getPhaseShield() <= 0.01f;
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new MeleeAttackGoal(this, 1.15, true));
        this.goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 32.0f));
        this.goalSelector.add(7, new LookAroundGoal(this));
        this.targetSelector.add(1, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public void tick() {
        super.tick();
        if (this.getWorld() instanceof ServerWorld sw) {
            checkPhaseTransitions(sw);
            int phase = getPhase();
            int stun = getStunTicks();
            if (stun > 0) {
                this.dataTracker.set(STUN_TICKS, stun - 1);
                this.setVelocity(0, -0.04, 0);
                if (stun == 1) {
                    // 眩晕结束，切换下一相位的 11 元素防护协议！
                    int nextOrd = (this.dataTracker.get(SHIELD_ELEMENT_ORD) + 1 + this.random.nextInt(10)) % ElementType.VALUES.length;
                    this.dataTracker.set(SHIELD_ELEMENT_ORD, nextOrd);
                    this.dataTracker.set(PHASE_SHIELD, MAX_SHIELD);
                    sw.playSound(null, this.getBlockPos(), AetherSounds.AETHER_PULSE, SoundCategory.HOSTILE, 2.2f, 0.85f);
                }
            } else {
                // 三阶段护盾缓速自愈，迫使玩家持续制造双元素反应破盾
                if (phase >= 3 && this.age % 20 == 0 && getPhaseShield() < MAX_SHIELD) {
                    this.dataTracker.set(PHASE_SHIELD, Math.min(MAX_SHIELD, getPhaseShield() + 4.0f));
                }

                // 超巨构高空悬浮压迫追击
                LivingEntity target = this.getTarget();
                if (target != null && target.isAlive()) {
                    double desiredY = target.getY() + 7.2 + Math.sin(this.age * 0.06) * 1.5;
                    Vec3d delta = new Vec3d(
                            target.getX() - this.getX(),
                            desiredY - this.getY(),
                            target.getZ() - this.getZ());
                    double len = delta.length();
                    double horizSpeed = (phase >= 3) ? 0.25 : (phase == 2 ? 0.21 : 0.18);
                    if (len > 8.0) {
                        Vec3d step = delta.normalize().multiply(horizSpeed);
                        this.setVelocity(this.getVelocity().multiply(0.76).add(step));
                    } else {
                        this.setVelocity(this.getVelocity().multiply(0.72).add(0, (desiredY - this.getY()) * 0.1, 0));
                    }

                    // 1) 高能天体轨道束（按阶段提速：45t -> 35t -> 26t）
                    int beamCd = (phase >= 3) ? 26 : (phase == 2 ? 35 : 45);
                    if (this.age % beamCd == 0) {
                        fireOrbitalBeam(sw, target, phase >= 3 ? 24.0f : (phase == 2 ? 20.0f : 16.0f));
                        if (phase >= 3) {
                            // 三阶段双束追击其他附近玩家
                            for (ServerPlayerEntity other : sw.getPlayers(p -> p.isAlive() && !p.isSpectator()
                                    && p != target && p.squaredDistanceTo(this) <= 36.0 * 36.0)) {
                                fireOrbitalBeam(sw, other, 18.0f);
                                break;
                            }
                        }
                    }

                    // 2) 引力奇点虹吸（每 180 tick 牵引 24m 内玩家并抽取武器 2,000 E 能量）
                    if (this.age % 180 == 60) {
                        sw.playSound(null, this.getBlockPos(), AetherSounds.AETHER_PULSE, SoundCategory.HOSTILE, 2.0f, 0.55f);
                        sw.spawnParticles(ParticleTypes.PORTAL, this.getX(), this.getBodyY(0.5), this.getZ(), 70, 3.0, 2.0, 3.0, 0.6);
                        for (ServerPlayerEntity sp : sw.getPlayers(p -> p.isAlive() && !p.isCreative() && !p.isSpectator()
                                && p.squaredDistanceTo(this) <= 24.0 * 24.0)) {
                            Vec3d pull = this.getPos().add(0, 2.0, 0).subtract(sp.getPos()).normalize().multiply(0.65);
                            sp.addVelocity(pull.x, 0.22, pull.z);
                            sp.velocityModified = true;
                            ItemStack main = sp.getMainHandStack();
                            long curE = AetherChargeHelper.getEnergy(main);
                            if (curE > 0) {
                                AetherChargeHelper.setEnergy(main, Math.max(0L, curE - 2_000L), Math.max(curE, 100_000L));
                            }
                        }
                    }

                    // 3) 召唤噬元生物卫队（每 240 tick，周围少于 4 只时补充 2 只）
                    if (this.age % 240 == 120) {
                        int nearbySpawns = sw.getEntitiesByClass(VoidspawnEntity.class, this.getBoundingBox().expand(28.0), LivingEntity::isAlive).size();
                        if (nearbySpawns < 4) {
                            for (int k = 0; k < 2; k++) {
                                VoidspawnEntity minion = AetherEntities.VOIDSPAWN.create(sw);
                                if (minion != null) {
                                    double ang = this.random.nextDouble() * Math.PI * 2.0;
                                    minion.refreshPositionAndAngles(
                                            this.getX() + Math.cos(ang) * 4.5,
                                            this.getY() + 1.5,
                                            this.getZ() + Math.sin(ang) * 4.5,
                                            0.0f, 0.0f);
                                    minion.setTarget(target);
                                    sw.spawnEntity(minion);
                                }
                            }
                        }
                    }

                    // 4) 二/三阶段高空相位光柱轰炸（每 110 tick 在目标周围落下 3 道相位光柱）
                    if (phase >= 2 && this.age % 110 == 30) {
                        for (int k = 0; k < 3; k++) {
                            double px = target.getX() + (this.random.nextDouble() - 0.5) * 9.0;
                            double pz = target.getZ() + (this.random.nextDouble() - 0.5) * 9.0;
                            double py = target.getY();
                            for (int h = 0; h < 12; h++) {
                                sw.spawnParticles(ParticleTypes.END_ROD, px, py + h * 0.9, pz, 4, 0.25, 0.15, 0.25, 0.02);
                            }
                            sw.spawnParticles(ParticleTypes.EXPLOSION, px, py + 0.5, pz, 2, 0.6, 0.4, 0.6, 0.02);
                            for (LivingEntity victim : sw.getEntitiesByClass(LivingEntity.class,
                                    new net.minecraft.util.math.Box(px - 2.6, py - 1.5, pz - 2.6, px + 2.6, py + 4.5, pz + 2.6),
                                    e -> e.isAlive() && e != this && !(e instanceof VoidspawnEntity))) {
                                victim.damage(sw.getDamageSources().indirectMagic(this, this), 18.0f);
                            }
                        }
                        sw.playSound(null, target.getBlockPos(), SoundEvents.ENTITY_LIGHTNING_BOLT_THUNDER, SoundCategory.HOSTILE, 1.4f, 1.3f);
                    }

                    // 5) 三阶段视界音爆冲击（每 140 tick）
                    if (phase >= 3 && this.age % 140 == 70) {
                        sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_WARDEN_SONIC_BOOM, SoundCategory.HOSTILE, 2.2f, 0.85f);
                        Vec3d from = this.getPos().add(0, 2.6, 0);
                        Vec3d to = new Vec3d(target.getX(), target.getBodyY(0.5), target.getZ());
                        for (int i = 1; i <= 14; i++) {
                            Vec3d p = from.lerp(to, i / 14.0);
                            sw.spawnParticles(ParticleTypes.SONIC_BOOM, p.x, p.y, p.z, 1, 0, 0, 0, 0);
                        }
                        target.damage(sw.getDamageSources().sonicBoom(this), 22.0f);
                    }
                }
            }

            if (this.age % 5 == 0) {
                sw.spawnParticles(ParticleTypes.REVERSE_PORTAL,
                        this.getX(), this.getBodyY(0.5), this.getZ(), 10, 2.0, 2.0, 2.0, 0.08);
                updateBossBar();
            }
        }
    }

    private void checkPhaseTransitions(ServerWorld sw) {
        float hpRatio = this.getHealth() / this.getMaxHealth();
        int cur = getPhase();
        if (cur == 1 && hpRatio <= 0.60f) {
            this.dataTracker.set(PHASE, 2);
            this.dataTracker.set(STUN_TICKS, 0);
            this.dataTracker.set(PHASE_SHIELD, MAX_SHIELD);
            triggerShockwave(sw, 18.0, 22.0f, "★ 以太吞噬者进入【二阶段 · 沙漏翻面过载】，相位护盾已重置！");
        } else if (cur < 3 && hpRatio <= 0.25f) {
            this.dataTracker.set(PHASE, 3);
            this.dataTracker.set(STUN_TICKS, 0);
            this.dataTracker.set(PHASE_SHIELD, MAX_SHIELD);
            triggerShockwave(sw, 22.0, 28.0f, "★ 以太吞噬者进入【终局三阶段 · 视界坍缩狂暴】，双束与护盾自愈启动！");
        }
    }

    private void triggerShockwave(ServerWorld sw, double radius, float dmg, String announcement) {
        sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_WARDEN_SONIC_BOOM, SoundCategory.HOSTILE, 2.8f, 0.65f);
        sw.spawnParticles(ParticleTypes.EXPLOSION_EMITTER, this.getX(), this.getBodyY(0.5), this.getZ(), 4, 2.0, 2.0, 2.0, 0.0);
        for (ServerPlayerEntity sp : this.bossBar.getPlayers()) {
            sp.sendMessage(Text.literal(announcement).formatted(Formatting.LIGHT_PURPLE, Formatting.BOLD), false);
        }
        for (LivingEntity victim : sw.getEntitiesByClass(LivingEntity.class, this.getBoundingBox().expand(radius),
                e -> e.isAlive() && e != this && !(e instanceof VoidspawnEntity))) {
            victim.damage(sw.getDamageSources().indirectMagic(this, this), dmg);
            Vec3d push = victim.getPos().subtract(this.getPos()).normalize().multiply(1.35);
            victim.addVelocity(push.x, 0.55, push.z);
            victim.velocityModified = true;
        }
    }

    private void fireOrbitalBeam(ServerWorld sw, LivingEntity target, float dmg) {
        sw.playSound(null, this.getBlockPos(), AetherSounds.AETHER_PULSE, SoundCategory.HOSTILE, 1.8f, 1.15f);
        ElementType el = getShieldElement();
        Vec3d from = this.getPos().add(0, 5.2, 0);
        Vec3d to = new Vec3d(target.getX(), target.getBodyY(0.5), target.getZ());
        for (int i = 0; i <= 26; i++) {
            Vec3d p = from.lerp(to, i / 26.0);
            sw.spawnParticles(ParticleTypes.END_ROD, p.x, p.y, p.z, 3, 0.14, 0.14, 0.14, 0.01);
        }
        target.damage(sw.getDamageSources().indirectMagic(this, this), dmg);
        ElementReactionEngine.applyElementHit(sw, this, target, el, dmg);
    }

    private void updateBossBar() {
        this.bossBar.setPercent(this.getHealth() / this.getMaxHealth());
        String pTag = "P" + getPhase() + " · ";
        if (isShieldBroken()) {
            this.bossBar.setColor(BossBar.Color.RED);
            this.bossBar.setName(Text.literal("⚡ " + pTag + "以太吞噬者【四环停摆 · 弱点暴露 " + (getStunTicks() / 20 + 1) + "s】")
                    .formatted(Formatting.RED, Formatting.BOLD));
        } else {
            this.bossBar.setColor(getPhase() >= 3 ? BossBar.Color.PINK : BossBar.Color.PURPLE);
            ElementType el = getShieldElement();
            int pct = Math.round(getPhaseShield() * 100.0f / MAX_SHIELD);
            this.bossBar.setName(Text.literal("◈ " + pTag + "以太吞噬者 · " + el.nameZh() + "相护盾 " + pct + "%")
                    .formatted(Formatting.LIGHT_PURPLE, Formatting.BOLD));
        }
    }

    @Override
    public boolean damage(DamageSource source, float amount) {
        if (!this.getWorld().isClient() && !isShieldBroken()) {
            // 护盾期间常规攻击减免 95%，唯有双元素反应或湮灭奇点真伤可高效破盾
            if (!source.isOf(net.minecraft.entity.damage.DamageTypes.OUT_OF_WORLD)) {
                amount *= 0.05f;
            }
        } else if (!this.getWorld().isClient() && isShieldBroken()) {
            amount *= 2.2f;
        }
        return super.damage(source, amount);
    }

    @Override
    public float onElementalEvent(ElementType incoming, ElementReaction reaction, LivingEntity attacker, float baseDamage) {
        if (isShieldBroken()) {
            return 2.2f;
        }
        ElementType current = getShieldElement();
        if (incoming == current && reaction == null) {
            this.dataTracker.set(PHASE_SHIELD, Math.min(MAX_SHIELD, getPhaseShield() + 24.0f));
            return 0.0f;
        }

        float shred = 10.0f;
        if (reaction != null) {
            shred = switch (reaction.archetype()) {
                case BREACH, COLLAPSE -> 72.0f;
                case BLAST -> 50.0f;
                default -> 38.0f;
            };
        }
        float next = Math.max(0.0f, getPhaseShield() - shred);
        this.dataTracker.set(PHASE_SHIELD, next);
        if (next <= 0.01f) {
            this.dataTracker.set(STUN_TICKS, 140);
            if (this.getWorld() instanceof ServerWorld sw) {
                sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_WARDEN_SONIC_BOOM, SoundCategory.HOSTILE, 2.2f, 0.78f);
                sw.spawnParticles(ParticleTypes.EXPLOSION_EMITTER, this.getX(), this.getBodyY(0.5), this.getZ(), 3, 1.0, 1.0, 1.0, 0.0);
                for (ServerPlayerEntity sp : this.bossBar.getPlayers()) {
                    sp.sendMessage(Text.literal("★ 相位护盾击碎！以太吞噬者四环停摆 7 秒，全力输出！")
                            .formatted(Formatting.GOLD, Formatting.BOLD), false);
                }
            }
            updateBossBar();
            return 2.2f;
        }
        updateBossBar();
        return 1.2f;
    }

    @Override
    protected void dropLoot(DamageSource damageSource, boolean causedByPlayer) {
        super.dropLoot(damageSource, causedByPlayer);
        if (!this.getWorld().isClient()) {
            this.dropStack(new ItemStack(AetherItems.ROGUE_PHASE_CORE, 1));
            this.dropStack(new ItemStack(AetherItems.WORLD_GENE_SEED, 1));
            this.dropStack(new ItemStack(AetherItems.AETHER_INGOT, 8));
        }
    }

    @Override
    public void onStartedTrackingBy(ServerPlayerEntity player) {
        super.onStartedTrackingBy(player);
        updateBossBar();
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
        nbt.putInt("ShieldElementOrd", this.dataTracker.get(SHIELD_ELEMENT_ORD));
        nbt.putFloat("PhaseShield", getPhaseShield());
        nbt.putInt("StunTicks", getStunTicks());
        nbt.putInt("BossPhase", getPhase());
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        super.readCustomDataFromNbt(nbt);
        if (nbt.contains("ShieldElementOrd")) {
            this.dataTracker.set(SHIELD_ELEMENT_ORD, nbt.getInt("ShieldElementOrd"));
        }
        if (nbt.contains("PhaseShield")) {
            this.dataTracker.set(PHASE_SHIELD, nbt.getFloat("PhaseShield"));
        }
        if (nbt.contains("StunTicks")) {
            this.dataTracker.set(STUN_TICKS, nbt.getInt("StunTicks"));
        }
        if (nbt.contains("BossPhase")) {
            this.dataTracker.set(PHASE, Math.max(1, Math.min(3, nbt.getInt("BossPhase"))));
        }
    }

    @Override
    public boolean cannotDespawn() {
        return true;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.BLOCK_ANVIL_PLACE;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.ENTITY_WITHER_DEATH;
    }
}
