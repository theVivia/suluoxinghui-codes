package com.annihilation.aether.core;

import com.annihilation.aether.network.ElementVisualPayload;
import com.annihilation.aether.registry.AetherSounds;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;

import java.util.Iterator;
import java.util.List;

/**
 * 55 种双元素反应实时战斗挂载与六大机制结算引擎：
 * - 印记窗口：120 ticks (6 秒)
 * - 同目标反应内置冷却 (ICD)：25 ticks (1.25 秒)
 * - 支持向自定义 Boss（如以太吞噬者《相位防护协议》与噬元生物）回调破盾与特攻事件。
 */
public final class ElementReactionEngine {

    public interface PhaseShieldReactive {
        /**
         * 当实体承受元素命中或双元素反应时回调；返回额外伤害修正系数。
         */
        float onElementalEvent(ElementType incoming, ElementReaction reaction, LivingEntity attacker, float baseDamage);
    }

    public interface WeaponChargeReceiver {
        void restoreWeaponEnergy(PlayerEntity player, long amountE);
    }

    private static WeaponChargeReceiver chargeReceiver = (p, e) -> {};

    public static void setChargeReceiver(WeaponChargeReceiver receiver) {
        if (receiver != null) {
            chargeReceiver = receiver;
        }
    }

    private static final int MARK_DURATION_TICKS = 120;
    private static final int ICD_TICKS = 25;

    private static final class EntityMarkState {
        ElementType activeMark;
        long expireTick;
        long lastReactionTick = -1000L;
        int entropyStacks;
        long antiHealUntilTick;
    }

    private static final Int2ObjectOpenHashMap<EntityMarkState> MARKS = new Int2ObjectOpenHashMap<>();

    public static void tick(MinecraftServer server) {
        if (MARKS.isEmpty() || server.getTicks() % 20 != 0) {
            return;
        }
        long now = server.getTicks();
        Iterator<Int2ObjectOpenHashMap.Entry<EntityMarkState>> it = MARKS.int2ObjectEntrySet().fastIterator();
        while (it.hasNext()) {
            Int2ObjectOpenHashMap.Entry<EntityMarkState> entry = it.next();
            EntityMarkState st = entry.getValue();
            if (now > st.expireTick + 200L && now > st.antiHealUntilTick) {
                it.remove();
            }
        }
    }

    public static ElementType getActiveMark(LivingEntity target, long serverTick) {
        EntityMarkState st = MARKS.get(target.getId());
        if (st == null || serverTick > st.expireTick) {
            return null;
        }
        return st.activeMark;
    }

    public static boolean isAntiHealed(LivingEntity target, long serverTick) {
        EntityMarkState st = MARKS.get(target.getId());
        return st != null && serverTick <= st.antiHealUntilTick;
    }

    /**
     * 对目标施加一次本征元素附着；若目标已携带异种元素印记且不在 ICD 内，立即触发 55 表对应双元素反应！
     */
    public static ElementReaction applyElementHit(
            ServerWorld world,
            LivingEntity attacker,
            LivingEntity target,
            ElementType incoming,
            float baseDamage
    ) {
        if (incoming == null || !target.isAlive()) {
            return null;
        }
        long now = world.getServer().getTicks();
        EntityMarkState state = MARKS.computeIfAbsent(target.getId(), k -> new EntityMarkState());

        // 若目标无有效印记，或同种元素刷新附着
        if (state.activeMark == null || now > state.expireTick || state.activeMark == incoming) {
            state.activeMark = incoming;
            state.expireTick = now + MARK_DURATION_TICKS;
            if (target instanceof PhaseShieldReactive boss) {
                boss.onElementalEvent(incoming, null, attacker, baseDamage);
            }
            spawnElementMarkParticles(world, target, incoming);
            broadcastVisual(world, target, new ElementVisualPayload(
                    target.getId(),
                    incoming.ordinal(),
                    MARK_DURATION_TICKS,
                    incoming.primaryColor(),
                    "",
                    target.getX(), target.getY() + target.getHeight() + 0.6, target.getZ()
            ));
            return null;
        }

        // 异种元素碰撞 -> 查 55 双元素反应对称表
        if (now - state.lastReactionTick < ICD_TICKS) {
            return null;
        }
        ElementReaction reaction = ElementReaction.lookup(state.activeMark, incoming);
        state.activeMark = null;
        state.expireTick = 0L;
        state.lastReactionTick = now;

        if (reaction == null) {
            return null;
        }

        float shieldMod = 1.0f;
        if (target instanceof PhaseShieldReactive boss) {
            shieldMod = boss.onElementalEvent(incoming, reaction, attacker, baseDamage);
        }

        float dealtDamage = executeReaction(world, attacker, target, reaction, baseDamage * shieldMod, state, now);

        String shortEffect = shortArchetypeTag(reaction.archetype());
        String popup = reaction.nameZh() + " -" + String.format(java.util.Locale.ROOT, "%.0f", dealtDamage)
                + (shortEffect.isEmpty() ? "" : (" " + shortEffect));
        int rxnColor = reactionColor(reaction.archetype(), incoming);
        broadcastVisual(world, target, new ElementVisualPayload(
                target.getId(),
                -1,
                0,
                rxnColor,
                popup,
                target.getX() + (world.random.nextDouble() - 0.5) * 0.4,
                target.getY() + target.getHeight() + 0.72,
                target.getZ() + (world.random.nextDouble() - 0.5) * 0.4
        ));
        return reaction;
    }

    private static void broadcastVisual(ServerWorld world, Entity target, ElementVisualPayload payload) {
        double maxDistSq = 56.0 * 56.0;
        for (ServerPlayerEntity sp : world.getPlayers()) {
            if (sp.squaredDistanceTo(target) <= maxDistSq) {
                ServerPlayNetworking.send(sp, payload);
            }
        }
    }

    private static String shortArchetypeTag(ElementReaction.Archetype arch) {
        return switch (arch) {
            case BLAST -> "聚爆";
            case BREACH -> "破甲";
            case FIELD -> "控场";
            case ENTROPY -> "侵蚀";
            case RESONANCE -> "充能";
            case COLLAPSE -> "真伤";
        };
    }

    private static int reactionColor(ElementReaction.Archetype arch, ElementType fallback) {
        return switch (arch) {
            case BLAST -> 0xFF7B38;
            case BREACH -> 0xB870FF;
            case FIELD -> 0x62E6FF;
            case ENTROPY -> 0x9DFF5C;
            case RESONANCE -> 0xFFE866;
            case COLLAPSE -> 0xFF4CE0;
        };
    }

    private static float executeReaction(
            ServerWorld world,
            LivingEntity attacker,
            LivingEntity target,
            ElementReaction reaction,
            float baseDamage,
            EntityMarkState state,
            long nowTick
    ) {
        double tx = target.getX();
        double ty = target.getBodyY(0.5);
        double tz = target.getZ();
        world.playSound(null, tx, ty, tz, AetherSounds.REACTION_TRIGGER, SoundCategory.PLAYERS, 0.7f, 1.0f + world.random.nextFloat() * 0.25f);
        float bonusDmg = Math.max(4.0f, baseDamage * (reaction.damageMultiplier() - 1.0f));
        var magicSrc = attacker != null
                ? world.getDamageSources().indirectMagic(attacker, attacker)
                : world.getDamageSources().magic();

        float reportedDamage = bonusDmg;
        switch (reaction.archetype()) {
            case BLAST -> {
                reportedDamage = bonusDmg * 1.25f;
                // A. 聚爆冲击：高倍率范围爆破与冲击击退
                world.playSound(null, tx, ty, tz, SoundEvents.ENTITY_GENERIC_EXPLODE,
                        SoundCategory.PLAYERS, 1.2f, 1.25f);
                world.spawnParticles(ParticleTypes.EXPLOSION, tx, ty, tz, 4, 0.8, 0.5, 0.8, 0.02);
                world.spawnParticles(ParticleTypes.END_ROD, tx, ty, tz, 18, 0.9, 0.7, 0.9, 0.12);
                float r = Math.max(2.5f, reaction.radius());
                List<LivingEntity> victims = world.getEntitiesByClass(
                        LivingEntity.class, target.getBoundingBox().expand(r),
                        e -> e.isAlive() && e != attacker);
                for (LivingEntity v : victims) {
                    v.damage(magicSrc, v == target ? bonusDmg * 1.25f : bonusDmg * 0.75f);
                    if (reaction == ElementReaction.STEAM_BURST || reaction == ElementReaction.SOLAR_FLARE) {
                        v.addStatusEffect(new StatusEffectInstance(StatusEffects.BLINDNESS, 60, 0));
                    }
                    if (reaction == ElementReaction.DEFLAGRATE || reaction == ElementReaction.MAGMA_ERUPT) {
                        v.setOnFireFor(5);
                    }
                    Vec3d push = v.getPos().subtract(tx, ty, tz).normalize().multiply(0.55);
                    v.addVelocity(push.x, 0.25, push.z);
                }
            }
            case BREACH -> {
                // B. 相变破甲：重度易伤/破甲并附带穿透电离冲击
                world.playSound(null, tx, ty, tz, SoundEvents.BLOCK_RESPAWN_ANCHOR_DEPLETE,
                        SoundCategory.PLAYERS, 1.1f, 1.5f);
                world.spawnParticles(ParticleTypes.ELECTRIC_SPARK, tx, ty, tz, 28, 0.8, 0.9, 0.8, 0.15);
                int dur = Math.max(80, reaction.durationTicks());
                float r = Math.max(3.0f, reaction.radius());
                for (LivingEntity v : world.getEntitiesByClass(
                        LivingEntity.class, target.getBoundingBox().expand(r),
                        e -> e.isAlive() && e != attacker)) {
                    v.damage(magicSrc, bonusDmg);
                    v.addStatusEffect(new StatusEffectInstance(StatusEffects.WEAKNESS, dur, 1));
                    v.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, dur / 2, 1));
                    v.addStatusEffect(new StatusEffectInstance(StatusEffects.GLOWING, dur, 0));
                }
            }
            case FIELD -> {
                // C. 场域控制：漩涡内吸牵引 / 绝对零度定身 / 神经麻痹
                world.playSound(null, tx, ty, tz, SoundEvents.BLOCK_GLASS_BREAK,
                        SoundCategory.PLAYERS, 1.1f, 0.75f);
                world.spawnParticles(ParticleTypes.SNOWFLAKE, tx, ty, tz, 24, 1.2, 0.6, 1.2, 0.05);
                int dur = Math.max(60, reaction.durationTicks());
                float r = Math.max(3.5f, reaction.radius());
                for (LivingEntity v : world.getEntitiesByClass(
                        LivingEntity.class, new Box(tx - r, ty - 2, tz - r, tx + r, ty + 3, tz + r),
                        e -> e.isAlive() && e != attacker)) {
                    v.damage(magicSrc, bonusDmg * 0.8f);
                    int amp = (reaction == ElementReaction.FREEZE || reaction == ElementReaction.CRYO_STASIS
                            || reaction == ElementReaction.ROOT_SNARE || reaction == ElementReaction.PARALYSIS) ? 5 : 2;
                    v.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, dur, amp));
                    v.addStatusEffect(new StatusEffectInstance(StatusEffects.MINING_FATIGUE, dur, 2));
                    if (reaction == ElementReaction.SUBMERGE || reaction == ElementReaction.TURBULENCE) {
                        Vec3d pull = new Vec3d(tx - v.getX(), 0.08, tz - v.getZ()).multiply(0.32);
                        v.addVelocity(pull.x, pull.y, pull.z);
                    }
                }
            }
            case ENTROPY -> {
                // D. 熵增侵蚀：高频持续侵蚀、禁疗冻伤与链式跳跃
                world.playSound(null, tx, ty, tz, SoundEvents.ENTITY_WITHER_HURT,
                        SoundCategory.PLAYERS, 0.9f, 1.35f);
                world.spawnParticles(ParticleTypes.SCULK_SOUL, tx, ty, tz, 20, 0.7, 0.8, 0.7, 0.06);
                state.entropyStacks = Math.min(5, state.entropyStacks + 1);
                int dur = Math.max(80, reaction.durationTicks());
                if (reaction == ElementReaction.FROSTBITE) {
                    state.antiHealUntilTick = nowTick + dur;
                }
                reportedDamage = bonusDmg * (1.0f + state.entropyStacks * 0.2f);
                target.damage(magicSrc, reportedDamage);
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, dur, 2));
                if (reaction == ElementReaction.WILDFIRE) {
                    target.setOnFireFor(6);
                }
                if (reaction == ElementReaction.ELECTROLYSIS) {
                    // 链式电解跳跃周围 3 个目标
                    int jumps = 0;
                    for (LivingEntity nearby : world.getEntitiesByClass(
                            LivingEntity.class, target.getBoundingBox().expand(5.0),
                            e -> e.isAlive() && e != attacker && e != target)) {
                        nearby.damage(magicSrc, bonusDmg * 0.7f);
                        world.spawnParticles(ParticleTypes.ELECTRIC_SPARK,
                                nearby.getX(), nearby.getBodyY(0.5), nearby.getZ(), 10, 0.3, 0.4, 0.3, 0.1);
                        if (++jumps >= 3) break;
                    }
                }
            }
            case RESONANCE -> {
                // E. 谐振赋能：护盾、生命汲取、超频加速与武器 E 能量回充
                world.playSound(null, tx, ty, tz, SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME,
                        SoundCategory.PLAYERS, 1.4f, 1.2f);
                world.spawnParticles(ParticleTypes.HAPPY_VILLAGER, tx, ty, tz, 16, 0.8, 0.8, 0.8, 0.08);
                target.damage(magicSrc, bonusDmg * 0.65f);
                if (attacker != null) {
                    int dur = Math.max(100, reaction.durationTicks());
                    attacker.heal(4.0f);
                    attacker.addStatusEffect(new StatusEffectInstance(StatusEffects.ABSORPTION, dur, 1));
                    if (reaction == ElementReaction.BIO_SURGE || reaction == ElementReaction.WARP_SHUTTLE
                            || reaction == ElementReaction.AERO_SIPHON) {
                        attacker.addStatusEffect(new StatusEffectInstance(StatusEffects.SPEED, dur, 1));
                        attacker.addStatusEffect(new StatusEffectInstance(StatusEffects.HASTE, dur, 1));
                    }
                    if (reaction == ElementReaction.RADIANT_PULSE || reaction == ElementReaction.PHOENIX_SURGE) {
                        attacker.addStatusEffect(new StatusEffectInstance(StatusEffects.STRENGTH, dur, 1));
                    }
                    if (attacker instanceof PlayerEntity player) {
                        if (reaction == ElementReaction.WARP_SHUTTLE) {
                            player.getItemCooldownManager().update();
                        }
                        if (reaction == ElementReaction.PHOTOSYNTH) {
                            player.getHungerManager().add(4, 0.6f);
                        }
                        chargeReceiver.restoreWeaponEnergy(player, 8_000L);
                    }
                }
            }
            case COLLAPSE -> {
                // F. 奇点坍缩：生灭归寂 / 虚无抹除 / 风化崩解高阶法则真伤
                world.playSound(null, tx, ty, tz, SoundEvents.ENTITY_WARDEN_SONIC_BOOM,
                        SoundCategory.PLAYERS, 1.1f, 1.15f);
                world.spawnParticles(ParticleTypes.SONIC_BOOM, tx, ty, tz, 1, 0.0, 0.0, 0.0, 0.0);
                world.spawnParticles(ParticleTypes.PORTAL, tx, ty, tz, 36, 0.8, 0.9, 0.8, 0.35);

                boolean isBoss = target.getMaxHealth() >= 150.0f || target instanceof PhaseShieldReactive;
                if (reaction == ElementReaction.ERASURE && !isBoss
                        && target.getHealth() <= target.getMaxHealth() * 0.18f) {
                    reportedDamage = target.getHealth();
                    target.damage(world.getDamageSources().outOfWorld(), target.getHealth() + 100.0f);
                } else {
                    float pctCut = Math.min(60.0f, target.getMaxHealth() * 0.10f);
                    reportedDamage = bonusDmg * 1.35f + pctCut;
                    target.damage(world.getDamageSources().outOfWorld(), reportedDamage);
                }
            }
        }
        return reportedDamage;
    }

    private static void spawnElementMarkParticles(ServerWorld world, Entity target, ElementType type) {
        var particle = switch (type) {
            case PYRO -> ParticleTypes.FLAME;
            case CRYO -> ParticleTypes.SNOWFLAKE;
            case HYDRO -> ParticleTypes.SPLASH;
            case ELECTRO -> ParticleTypes.ELECTRIC_SPARK;
            case ANEMO -> ParticleTypes.CLOUD;
            case GEO -> ParticleTypes.CRIT;
            case DENDRO, BIRTHO -> ParticleTypes.HAPPY_VILLAGER;
            case OPTICO -> ParticleTypes.END_ROD;
            case DEATHO -> ParticleTypes.SMOKE;
            case VOIDO -> ParticleTypes.PORTAL;
        };
        world.spawnParticles(particle, target.getX(), target.getBodyY(0.75), target.getZ(),
                8, 0.35, 0.35, 0.35, 0.04);
    }

    private ElementReactionEngine() {
    }
}
