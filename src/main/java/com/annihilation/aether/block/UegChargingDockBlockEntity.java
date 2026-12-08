package com.annihilation.aether.block;

import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.weapon.AetherChargeHelper;
import com.annihilation.aether.weapon.EnergyRecoveryCoreItem;
import com.annihilation.aether.weapon.PoweredCombatItem;
import net.fabricmc.fabric.api.transfer.v1.context.ContainerItemContext;
import net.fabricmc.fabric.api.transfer.v1.item.InventoryStorage;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.entity.ItemEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.inventory.Inventories;
import net.minecraft.inventory.SimpleInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.network.listener.ClientPlayPacketListener;
import net.minecraft.network.packet.Packet;
import net.minecraft.network.packet.s2c.play.BlockEntityUpdateS2CPacket;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.collection.DefaultedList;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;
import team.reborn.energy.api.EnergyStorage;
import team.reborn.energy.api.base.SimpleEnergyStorage;

import java.util.List;
import java.util.Locale;

/**
 * UEG 通用能量充能底座 BlockEntity：
 * 1) 标准事务安全 SimpleEnergyStorage（100,000,000 E 缓存，最高 5,000,000 E/t 吞吐）；
 * 2) 六面接收外部推电，同时每 tick 主动从相邻任意供电方块/管道/裂变能量口/托卡马克/无尽能源拉电；
 * 3) 双模式零摩擦充能：
 *    - 站立无线快充：玩家站在底座上方 1.6 格内，每 2 tick 自动给主/副手及全背包所有可充能武器与核心极速充能；
 *    - 右键放物挂机充：底座独立 1 槽位支持右键放入/取回任意可充能装备持续高速充能。
 */
public class UegChargingDockBlockEntity extends BlockEntity {

    public static final long CAPACITY_E = 100_000_000L;
    public static final long MAX_IO_E = 5_000_000L;
    private static final long STAND_RATE_PER_2T = 500_000L;
    private static final long DOCK_SLOT_RATE_PER_T = 1_000_000L;

    public final SimpleEnergyStorage energy = new SimpleEnergyStorage(CAPACITY_E, MAX_IO_E, MAX_IO_E) {
        @Override
        protected void onFinalCommit() {
            markDirty();
        }
    };

    private ItemStack dockedStack = ItemStack.EMPTY;
    private int soundCooldown = 0;

    public UegChargingDockBlockEntity(BlockPos pos, BlockState state) {
        super(AetherBlocks.UEG_CHARGING_DOCK_BLOCK_ENTITY, pos, state);
    }

    public ItemStack getDockedStack() {
        return dockedStack;
    }

    public void setDockedStack(ItemStack stack) {
        this.dockedStack = stack == null ? ItemStack.EMPTY : stack;
        markDirty();
        syncToClients();
    }

    public ItemStack removeDockedStack() {
        ItemStack out = this.dockedStack;
        this.dockedStack = ItemStack.EMPTY;
        markDirty();
        syncToClients();
        return out;
    }

    public void syncToClients() {
        if (world != null && !world.isClient()) {
            BlockState st = getCachedState();
            world.updateListeners(pos, st, st, Block.NOTIFY_ALL);
        }
    }

    @Override
    public @Nullable Packet<ClientPlayPacketListener> toUpdatePacket() {
        return BlockEntityUpdateS2CPacket.create(this);
    }

    @Override
    public NbtCompound toInitialChunkDataNbt(RegistryWrapper.WrapperLookup registryLookup) {
        return createNbt(registryLookup);
    }

    public static boolean isChargeable(ItemStack stack) {
        if (stack == null || stack.isEmpty()) {
            return false;
        }
        if (stack.getItem() instanceof PoweredCombatItem) {
            return true;
        }
        SimpleInventory tmp = new SimpleInventory(stack.copy());
        EnergyStorage itemStorage = ContainerItemContext.ofSingleSlot(InventoryStorage.of(tmp, null).getSlot(0))
                .find(EnergyStorage.ITEM);
        return itemStorage != null && itemStorage.supportsInsertion();
    }

    public static void serverTick(World world, BlockPos pos, BlockState state, UegChargingDockBlockEntity be) {
        if (world.isClient() || !(world instanceof ServerWorld sw)) {
            return;
        }
        if (be.soundCooldown > 0) {
            be.soundCooldown--;
        }

        // 1. 主动从六面相邻任意供电方块/管道拉电补满缓存
        long room = CAPACITY_E - be.energy.amount;
        if (room > 0) {
            for (Direction dir : Direction.values()) {
                if (room <= 0) break;
                BlockPos np = pos.offset(dir);
                if (world.getBlockEntity(np) instanceof UegChargingDockBlockEntity) {
                    continue; // 避免相邻底座互相来回倒电
                }
                EnergyStorage src = EnergyStorage.SIDED.find(world, np, dir.getOpposite());
                if (src != null && src.supportsExtraction() && src.getAmount() > 0) {
                    long want = Math.min(room, MAX_IO_E);
                    try (Transaction tx = Transaction.openOuter()) {
                        long pulled = src.extract(want, tx);
                        if (pulled > 0) {
                            long inserted = be.energy.insert(pulled, tx);
                            if (inserted == pulled) {
                                tx.commit();
                                room -= inserted;
                            }
                        }
                    }
                }
            }
        }

        boolean activeCharging = false;

        // 1.5 扔入底座自动拾取：底座空闲时，每 4 tick 吸附落在底座上的 1 件可充能掉落物悬浮旋转充能
        if (be.dockedStack.isEmpty() && (sw.getTime() & 3L) == 0L) {
            Box dropZone = new Box(
                    pos.getX() + 0.05, pos.getY() + 0.15, pos.getZ() + 0.05,
                    pos.getX() + 0.95, pos.getY() + 1.15, pos.getZ() + 0.95
            );
            List<ItemEntity> drops = sw.getEntitiesByClass(ItemEntity.class, dropZone,
                    e -> e.isAlive() && !e.cannotPickup() && !e.getStack().isEmpty() && isChargeable(e.getStack()));
            if (!drops.isEmpty()) {
                ItemEntity target = drops.get(0);
                ItemStack stack = target.getStack();
                ItemStack one = stack.split(1);
                if (stack.isEmpty()) {
                    target.discard();
                } else {
                    target.setStack(stack);
                }
                be.setDockedStack(one);
                sw.playSound(null, pos, SoundEvents.BLOCK_BEACON_ACTIVATE, SoundCategory.BLOCKS, 0.65f, 1.65f);
                sw.spawnParticles(ParticleTypes.ELECTRIC_SPARK,
                        pos.getX() + 0.5, pos.getY() + 0.65, pos.getZ() + 0.5,
                        10, 0.2, 0.15, 0.2, 0.03);
            }
        }

        // 2. 模式 A：给放入底座槽位的武器/核心高速充能
        if (!be.dockedStack.isEmpty() && be.energy.amount > 0) {
            long moved = be.chargeOneStack(be.dockedStack, DOCK_SLOT_RATE_PER_T);
            if (moved > 0) {
                activeCharging = true;
                if (sw.getTime() % 10 == 0) {
                    be.syncToClients();
                }
                if (sw.getTime() % 5 == 0) {
                    sw.spawnParticles(ParticleTypes.ELECTRIC_SPARK,
                            pos.getX() + 0.5, pos.getY() + 0.72, pos.getZ() + 0.5,
                            4, 0.22, 0.14, 0.22, 0.02);
                }
            }
        }

        // 3. 模式 B：站立无线快充 —— 检测站在底座上方 1.6 格内的所有玩家，每 2 tick 给全背包可充能物品充电
        if ((sw.getTime() & 1L) == 0L && be.energy.amount > 0) {
            Box padZone = new Box(
                    pos.getX() - 0.35, pos.getY() + 0.1, pos.getZ() - 0.35,
                    pos.getX() + 1.35, pos.getY() + 2.1, pos.getZ() + 1.35
            );
            List<PlayerEntity> players = sw.getEntitiesByClass(PlayerEntity.class, padZone, p -> p.isAlive() && !p.isSpectator());
            for (PlayerEntity player : players) {
                long totalMoved = 0L;
                ItemStack lastCharged = ItemStack.EMPTY;
                var inv = player.getInventory();
                for (int i = 0; i < inv.size() && be.energy.amount > 0; i++) {
                    ItemStack st = inv.getStack(i);
                    if (st.isEmpty()) continue;
                    long moved = be.chargeOneStack(st, STAND_RATE_PER_2T);
                    if (moved > 0) {
                        totalMoved += moved;
                        lastCharged = st;
                    }
                }
                if (totalMoved > 0) {
                    activeCharging = true;
                    // 青色光环脉冲粒子
                    double ang = (sw.getTime() * 0.45) % (Math.PI * 2.0);
                    sw.spawnParticles(ParticleTypes.ELECTRIC_SPARK,
                            pos.getX() + 0.5 + Math.cos(ang) * 0.42,
                            pos.getY() + 0.45,
                            pos.getZ() + 0.5 + Math.sin(ang) * 0.42,
                            3, 0.05, 0.15, 0.05, 0.01);
                    if (be.soundCooldown == 0) {
                        sw.playSound(null, pos, SoundEvents.BLOCK_BEACON_AMBIENT, SoundCategory.BLOCKS, 0.35f, 1.8f);
                        be.soundCooldown = 20;
                    }
                    String pct = formatChargeStatus(lastCharged);
                    player.sendMessage(Text.literal("⚡ UEG 充能底座快充中：" + lastCharged.getName().getString()
                            + " " + pct + "（底座余能 " + formatEnergy(be.energy.amount) + "）")
                            .formatted(Formatting.AQUA), true);
                }
            }
        }

        boolean shouldLit = activeCharging || !be.dockedStack.isEmpty();
        if (state.contains(UegChargingDockBlock.CHARGING) && state.get(UegChargingDockBlock.CHARGING) != shouldLit) {
            world.setBlockState(pos, state.with(UegChargingDockBlock.CHARGING, shouldLit), 3);
        }
    }

    private long chargeOneStack(ItemStack stack, long maxRate) {
        if (stack.isEmpty() || energy.amount <= 0 || maxRate <= 0) {
            return 0L;
        }
        if (stack.getItem() instanceof PoweredCombatItem pci) {
            long cap = pci.maxEnergyCapacity();
            long cur = AetherChargeHelper.getEnergy(stack);
            long need = cap - cur;
            if (need <= 0) {
                return 0L;
            }
            long take = Math.min(Math.min(need, maxRate), energy.amount);
            if (take <= 0) {
                return 0L;
            }
            long added = AetherChargeHelper.addEnergy(stack, take, cap);
            if (added > 0) {
                energy.amount -= added;
                markDirty();
            }
            return added;
        }
        // 兼容外部模组实现 Fabric EnergyStorage.ITEM 的物品
        SimpleInventory box = new SimpleInventory(stack);
        EnergyStorage itemStorage = ContainerItemContext.ofSingleSlot(InventoryStorage.of(box, null).getSlot(0))
                .find(EnergyStorage.ITEM);
        if (itemStorage != null && itemStorage.supportsInsertion()) {
            long budget = Math.min(maxRate, energy.amount);
            try (Transaction tx = Transaction.openOuter()) {
                long moved = itemStorage.insert(budget, tx);
                if (moved > 0) {
                    long extracted = energy.extract(moved, tx);
                    if (extracted == moved) {
                        tx.commit();
                        ItemStack updated = box.getStack(0);
                        if (updated != stack && !updated.isEmpty()) {
                            stack.applyComponentsFrom(updated.getComponents());
                        }
                        return moved;
                    }
                }
            }
        }
        return 0L;
    }

    public static String formatChargeStatus(ItemStack stack) {
        if (stack.getItem() instanceof PoweredCombatItem pci) {
            long cur = AetherChargeHelper.getEnergy(stack);
            long cap = Math.max(1L, pci.maxEnergyCapacity());
            int pct = (int) Math.min(100L, (cur * 100L) / cap);
            return pct + "% (" + formatEnergy(cur) + " / " + formatEnergy(cap) + ")";
        }
        return "充能中";
    }

    public static String formatEnergy(long e) {
        if (e >= 1_000_000_000L) return String.format(Locale.ROOT, "%.2fG E", e / 1_000_000_000.0);
        if (e >= 1_000_000L) return String.format(Locale.ROOT, "%.2fM E", e / 1_000_000.0);
        if (e >= 1_000L) return String.format(Locale.ROOT, "%.1fk E", e / 1_000.0);
        return e + " E";
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registryLookup) {
        super.writeNbt(nbt, registryLookup);
        nbt.putLong("Energy", energy.amount);
        DefaultedList<ItemStack> inv = DefaultedList.ofSize(1, dockedStack);
        Inventories.writeNbt(nbt, inv, registryLookup);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registryLookup) {
        super.readNbt(nbt, registryLookup);
        energy.amount = Math.max(0L, Math.min(CAPACITY_E, nbt.getLong("Energy")));
        DefaultedList<ItemStack> inv = DefaultedList.ofSize(1, ItemStack.EMPTY);
        Inventories.readNbt(nbt, inv, registryLookup);
        dockedStack = inv.get(0);
    }
}
