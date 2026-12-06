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

    public static final float MAX_SHIELD = 180.0f;

    private final ServerBossBar bossBar = new ServerBossBar(
            Text.literal("以太吞噬者"),
            BossBar.Color.PURPLE,
            BossBar.Style.NOTCHED_20);

    public AetherDevourerEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world);
        this.experiencePoints = 2500;
        this.setNoGravity(true);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 1200.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.32)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 24.0)
                .add(EntityAttributes.GENERIC_ARMOR, 20.0)
                .add(EntityAttributes.GENERIC_ARMOR_TOUGHNESS, 12.0)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 1.0)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 64.0);
    }

    @Override
    protected void initDataTracker(DataTracker.Builder builder) {
        super.initDataTracker(builder);
        builder.add(SHIELD_ELEMENT_ORD, ElementType.VOIDO.ordinal());
        builder.add(PHASE_SHIELD, MAX_SHIELD);
        builder.add(STUN_TICKS, 0);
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
            int stun = getStunTicks();
            if (stun > 0) {
                this.dataTracker.set(STUN_TICKS, stun - 1);
                this.setVelocity(0, -0.04, 0);
                if (stun == 1) {
                    // 眩晕结束，切换下一相位的 11 元素防护协议！
                    int nextOrd = (this.dataTracker.get(SHIELD_ELEMENT_ORD) + 1 + this.random.nextInt(10)) % ElementType.VALUES.length;
                    this.dataTracker.set(SHIELD_ELEMENT_ORD, nextOrd);
                    this.dataTracker.set(PHASE_SHIELD, MAX_SHIELD);
                    sw.playSound(null, this.getBlockPos(), AetherSounds.AETHER_PULSE, SoundCategory.HOSTILE, 2.0f, 0.9f);
                }
            } else {
                // 悬浮追击与四环天体射线轰击
                LivingEntity target = this.getTarget();
                if (target != null && target.isAlive()) {
                    double desiredY = target.getY() + 2.6 + Math.sin(this.age * 0.08) * 0.8;
                    Vec3d delta = new Vec3d(
                            target.getX() - this.getX(),
                            desiredY - this.getY(),
                            target.getZ() - this.getZ());
                    double len = delta.length();
                    if (len > 3.5) {
                        Vec3d step = delta.normalize().multiply(0.18);
                        this.setVelocity(this.getVelocity().multiply(0.75).add(step));
                    } else {
                        this.setVelocity(this.getVelocity().multiply(0.7).add(0, (desiredY - this.getY()) * 0.1, 0));
                    }

                    // 每 50 tick 发射一次当前护盾元素的高能天体轨道束
                    if (this.age % 50 == 0) {
                        sw.playSound(null, this.getBlockPos(), AetherSounds.AETHER_PULSE, SoundCategory.HOSTILE, 1.5f, 1.25f);
                        ElementType el = getShieldElement();
                        Vec3d from = this.getPos().add(0, 1.4, 0);
                        Vec3d to = new Vec3d(target.getX(), target.getBodyY(0.5), target.getZ());
                        for (int i = 0; i <= 16; i++) {
                            Vec3d p = from.lerp(to, i / 16.0);
                            sw.spawnParticles(ParticleTypes.END_ROD, p.x, p.y, p.z, 2, 0.08, 0.08, 0.08, 0.01);
                        }
                        target.damage(sw.getDamageSources().indirectMagic(this, this), 16.0f);
                        ElementReactionEngine.applyElementHit(sw, this, target, el, 16.0f);
                    }
                }
            }

            if (this.age % 5 == 0) {
                sw.spawnParticles(ParticleTypes.REVERSE_PORTAL,
                        this.getX(), this.getBodyY(0.5), this.getZ(), 6, 1.1, 1.1, 1.1, 0.06);
                updateBossBar();
            }
        }
    }

    private void updateBossBar() {
        this.bossBar.setPercent(this.getHealth() / this.getMaxHealth());
        if (isShieldBroken()) {
            this.bossBar.setColor(BossBar.Color.RED);
            this.bossBar.setName(Text.literal("⚡ 以太吞噬者 【四环过载停摆 · 弱点暴露 " + (getStunTicks() / 20 + 1) + "s】")
                    .formatted(Formatting.RED, Formatting.BOLD));
        } else {
            this.bossBar.setColor(BossBar.Color.PURPLE);
            ElementType el = getShieldElement();
            int pct = Math.round(getPhaseShield() * 100.0f / MAX_SHIELD);
            this.bossBar.setName(Text.literal("◈ 以太吞噬者 · 相位防护协议 [" + el.nameZh() + "相护盾 " + pct + "%]")
                    .formatted(Formatting.LIGHT_PURPLE, Formatting.BOLD));
        }
    }

    @Override
    public boolean damage(DamageSource source, float amount) {
        if (!this.getWorld().isClient() && !isShieldBroken()) {
            // 唯有 outOfWorld（湮灭之剑奇点真伤）或元素反应可高效削减护盾，普通物理攻击减免 88%
            if (!source.isOf(net.minecraft.entity.damage.DamageTypes.OUT_OF_WORLD)) {
                amount *= 0.12f;
            }
        } else if (!this.getWorld().isClient() && isShieldBroken()) {
            amount *= 2.25f;
        }
        return super.damage(source, amount);
    }

    @Override
    public float onElementalEvent(ElementType incoming, ElementReaction reaction, LivingEntity attacker, float baseDamage) {
        if (isShieldBroken()) {
            return 2.5f;
        }
        ElementType current = getShieldElement();
        if (incoming == current && reaction == null) {
            this.dataTracker.set(PHASE_SHIELD, Math.min(MAX_SHIELD, getPhaseShield() + 18.0f));
            return 0.0f;
        }

        float shred = 12.0f;
        if (reaction != null) {
            shred = switch (reaction.archetype()) {
                case BREACH, COLLAPSE -> 75.0f;
                case BLAST -> 52.0f;
                default -> 40.0f;
            };
        }
        float next = Math.max(0.0f, getPhaseShield() - shred);
        this.dataTracker.set(PHASE_SHIELD, next);
        if (next <= 0.01f) {
            this.dataTracker.set(STUN_TICKS, 160);
            if (this.getWorld() instanceof ServerWorld sw) {
                sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_WARDEN_SONIC_BOOM, SoundCategory.HOSTILE, 2.0f, 0.8f);
                sw.spawnParticles(ParticleTypes.EXPLOSION_EMITTER, this.getX(), this.getBodyY(0.5), this.getZ(), 2, 0.5, 0.5, 0.5, 0.0);
                for (ServerPlayerEntity sp : this.bossBar.getPlayers()) {
                    sp.sendMessage(Text.literal("★ 相位护盾击碎！以太吞噬者四环停摆 8 秒，全力倾泻火力！")
                            .formatted(Formatting.GOLD, Formatting.BOLD), true);
                }
            }
            updateBossBar();
            return 2.5f;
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
