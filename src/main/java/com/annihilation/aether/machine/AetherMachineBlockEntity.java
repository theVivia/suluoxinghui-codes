package com.annihilation.aether.machine;

import com.annihilation.aether.core.BiomeAbundanceEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.core.PurityGrade;
import com.annihilation.aether.entity.VoidspawnEntity;
import com.annihilation.aether.item.ElementMaterialItem;
import com.annihilation.aether.item.SanctumMasteryChipItem;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherEntities;
import com.annihilation.aether.registry.AetherFluids;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.research.ResearchProgressState;
import com.annihilation.registry.ModFluids;
import com.annihilation.registry.ModItems;
import net.fabricmc.fabric.api.screenhandler.v1.ExtendedScreenHandlerFactory;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.storage.base.SingleVariantStorage;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.block.ShulkerBoxBlock;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.component.DataComponentTypes;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.fluid.Fluid;
import net.minecraft.fluid.Fluids;
import net.minecraft.inventory.Inventories;
import net.minecraft.inventory.SidedInventory;
import net.minecraft.item.BundleItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.screen.PropertyDelegate;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.server.network.ServerPlayerEntity;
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
import team.reborn.energy.api.EnergyStorageUtil;

import java.util.List;

/**
 * 统一承载 15 台现代化工塔器、正反物质奇点设备与 E6 毕业巨构的方块实体：
 * 槽位布局（共 6 槽）：
 * - 0, 1, 2 : 原料 / 模具芯片 / 助熔剂输入槽
 * - 3, 4    : 主产物与副产物输出槽
 * - 5       : 流体桶 / 化工瓶自动充排槽
 */
public class AetherMachineBlockEntity extends BlockEntity
        implements SidedInventory, EnergyStorage, ExtendedScreenHandlerFactory<AetherMachineData> {

    public static final int SLOT_IN_0 = 0;
    public static final int SLOT_IN_1 = 1;
    public static final int SLOT_IN_2 = 2;
    public static final int SLOT_OUT_0 = 3;
    public static final int SLOT_OUT_1 = 4;
    public static final int SLOT_FLUID_IO = 5;
    public static final int INVENTORY_SIZE = 6;

    public static final long TANK_CAPACITY_DROPLETS = 16 * FluidConstants.BUCKET;
    private static final long DROPLETS_PER_MB = FluidConstants.BUCKET / 1000L; // 81

    public static final int PROP_COUNT = 28;

    private static final int[] TOP_SLOTS = {SLOT_IN_0, SLOT_IN_1, SLOT_IN_2};
    private static final int[] SIDE_SLOTS = {SLOT_IN_0, SLOT_IN_1, SLOT_IN_2, SLOT_FLUID_IO};
    private static final int[] BOTTOM_SLOTS = {SLOT_OUT_0, SLOT_OUT_1};

    private AetherMachineKind kind;
    private final DefaultedList<ItemStack> items = DefaultedList.ofSize(INVENTORY_SIZE, ItemStack.EMPTY);
    private long energy;
    private int progress;
    private int currentTargetTicks;
    private int statusCode; // 0=IDLE, 1=ACTIVE, 2=WARN/QUENCH, 3=SKY_BLOCKED, 4=STABILIZED
    private int burnRemaining;
    private int burnTotal;
    private long activeGenRate;
    private int terraRadius = 6;
    private int terraCycleCount = 0;
    private boolean dualRingAnnounced = false;
    private final int[] spectrumPermille = new int[ElementType.VALUES.length];

    public final SingleVariantStorage<FluidVariant> inputTank = new SingleVariantStorage<>() {
        @Override
        protected FluidVariant getBlankVariant() {
            return FluidVariant.blank();
        }

        @Override
        protected long getCapacity(FluidVariant variant) {
            return TANK_CAPACITY_DROPLETS;
        }
    };

    public final SingleVariantStorage<FluidVariant> outputTank = new SingleVariantStorage<>() {
        @Override
        protected FluidVariant getBlankVariant() {
            return FluidVariant.blank();
        }

        @Override
        protected long getCapacity(FluidVariant variant) {
            return TANK_CAPACITY_DROPLETS;
        }
    };

    private final PropertyDelegate propertyDelegate = new PropertyDelegate() {
        @Override
        public int get(int index) {
            long cap = kind.energyCapacity();
            return switch (index) {
                case 0 -> (int) (energy & 0xFFFFL);
                case 1 -> (int) ((energy >>> 16) & 0xFFFFL);
                case 2 -> (int) ((energy >>> 32) & 0xFFFFL);
                case 3 -> (int) ((energy >>> 48) & 0xFFFFL);
                case 4 -> (int) (cap & 0xFFFFL);
                case 5 -> (int) ((cap >>> 16) & 0xFFFFL);
                case 6 -> (int) ((cap >>> 32) & 0xFFFFL);
                case 7 -> (int) ((cap >>> 48) & 0xFFFFL);
                case 8 -> progress;
                case 9 -> currentTargetTicks > 0 ? currentTargetTicks : kind.processTicks();
                case 10 -> (int) (inputTank.amount / DROPLETS_PER_MB);
                case 11 -> (int) (outputTank.amount / DROPLETS_PER_MB);
                case 12 -> encodeFluid(inputTank.variant.getFluid());
                case 13 -> encodeFluid(outputTank.variant.getFluid());
                case 14 -> statusCode;
                case 15 -> pos.getY();
                case 16 -> kind.ordinal();
                default -> {
                    int specIdx = index - 17;
                    yield (specIdx >= 0 && specIdx < spectrumPermille.length) ? spectrumPermille[specIdx] : 0;
                }
            };
        }

        @Override
        public void set(int index, int value) {
            // 客户端通过 ScreenHandler 读取，无需反向覆盖服务端
        }

        @Override
        public int size() {
            return PROP_COUNT;
        }
    };

    public AetherMachineBlockEntity(BlockPos pos, BlockState state) {
        this(pos, state, state.getBlock() instanceof AetherMachineBlock mb
                ? mb.kind() : AetherMachineKind.INDUSTRIAL_ELECTROLYZER);
    }

    public AetherMachineBlockEntity(BlockPos pos, BlockState state, AetherMachineKind kind) {
        super(AetherBlocks.AETHER_MACHINE_BLOCK_ENTITY, pos, state);
        this.kind = kind;
    }

    public AetherMachineKind kind() {
        return kind;
    }

    public PropertyDelegate propertyDelegate() {
        return propertyDelegate;
    }

    public static int encodeFluid(Fluid f) {
        if (f == Fluids.WATER) return 1;
        if (f == ModFluids.COOLANT) return 2;
        if (f == AetherFluids.LIQUID_AETHER) return 3;
        if (f == AetherFluids.SULFURIC_ACID) return 4;
        if (f == AetherFluids.HYDROFLUORIC_ACID) return 5;
        if (f == AetherFluids.P507_EXTRACTANT) return 6;
        return 0;
    }

    public static String fluidLabel(int code) {
        return switch (code) {
            case 1 -> "WATER // 纯水";
            case 2 -> "COOLANT // 氟化冷却液";
            case 3 -> "AETHER // 液态以太";
            case 4 -> "H2SO4 // 浓硫酸";
            case 5 -> "AHF // 无水氢氟酸";
            case 6 -> "P507 // 有机萃取相";
            default -> "EMPTY // 空储罐";
        };
    }

    public void tick(World world, BlockPos pos, BlockState state) {
        if (world.isClient() || !(world instanceof ServerWorld sw)) {
            return;
        }
        if (state.getBlock() instanceof AetherMachineBlock mb && this.kind != mb.kind()) {
            this.kind = mb.kind();
        }

        if (kind.isGenerator()) {
            pushEnergyToNeighbors(sw, pos);
        } else {
            pullEnergyFromNeighbors(sw, pos);
        }
        processFluidContainerSlot();

        if (kind == AetherMachineKind.ELEMENT_PURIFIER && (sw.getTime() % 40 == 0 || spectrumPermille[0] == 0 && spectrumPermille[2] == 0)) {
            float[] spec = BiomeAbundanceEngine.computeSpectrum(sw, pos);
            for (int i = 0; i < spec.length; i++) {
                spectrumPermille[i] = Math.round(spec[i] * 1000.0f);
            }
        }

        boolean activeNow = kind.isGenerator()
                ? stepGeneratorProcess(sw, pos)
                : stepMachineProcess(sw, pos);
        if (activeNow && sw.getTime() % 45 == 0) {
            playWorkingAmbience(sw, pos);
        }
        if (state.contains(AetherMachineBlock.LIT) && state.get(AetherMachineBlock.LIT) != activeNow) {
            sw.setBlockState(pos, state.with(AetherMachineBlock.LIT, activeNow), Block.NOTIFY_LISTENERS);
        }
    }

    private void playWorkingAmbience(ServerWorld world, BlockPos pos) {
        net.minecraft.sound.SoundEvent sound = switch (kind) {
            case INDUSTRIAL_ELECTROLYZER, DATA_RESEARCH_TERMINAL -> AetherSounds.MACHINE_ELECTROLYZER_HUM;
            case WET_ACID_SYNTHESIZER, CHEMICAL_LEACHING_REACTOR, MIXER_SETTLER_BANK, ELEMENT_PURIFIER -> AetherSounds.MACHINE_CHEMICAL_BUBBLE;
            case CRYOGENIC_DISTILLATION_COLUMN, SUPERCRITICAL_LYOPHILIZER -> AetherSounds.MACHINE_CRYO_HISS;
            case HIP_ELEMENT_COMPRESSOR, MATTER_COMPRESSOR, SINGULARITY_PRESS -> AetherSounds.MACHINE_PRESS_THUMP;
            case CZOCHRALSKI_PULLER, AETHER_PHASE_REACTOR, ANTIMATTER_COLLECTOR, ANNIHILATION_CHAMBER,
                 TOKAMAK_FUSION_REACTOR, ANNIHILATION_POWER_CORE -> AetherSounds.MACHINE_COLLIDER_CHARGE;
            case VOID_CREATION_FURNACE, WORLD_GENE_BANK, WORLD_ENVIRONMENT_BANK -> AetherSounds.MACHINE_VOID_GENESIS;
        };
        world.playSound(null, pos, sound, SoundCategory.BLOCKS, 0.22f, 0.95f + world.random.nextFloat() * 0.1f);
    }

    private void pushEnergyToNeighbors(World world, BlockPos pos) {
        if (energy <= 0) {
            return;
        }
        for (Direction dir : Direction.values()) {
            EnergyStorage dst = EnergyStorage.SIDED.find(world, pos.offset(dir), dir.getOpposite());
            if (dst == null || dst == this || !dst.supportsInsertion()) {
                continue;
            }
            try (Transaction tx = Transaction.openOuter()) {
                long moved = EnergyStorageUtil.move(this, dst, energy, tx);
                if (moved > 0) {
                    tx.commit();
                    markDirty();
                }
            }
            if (energy <= 0) {
                return;
            }
        }
    }

    private boolean stepGeneratorProcess(ServerWorld world, BlockPos pos) {
        if (burnRemaining <= 0) {
            if (!tryConsumeGeneratorFuel(world, pos)) {
                progress = 0;
                statusCode = 0;
                activeGenRate = 0L;
                return false;
            }
        }

        if (energy >= kind.energyCapacity()) {
            // 满仓待机（保留当前燃烧余量，不浪费高端燃料）
            statusCode = 4;
            progress = Math.max(1, burnTotal - burnRemaining);
            return false;
        }

        long gen = activeGenRate > 0 ? activeGenRate : kind.energyPerTick();
        energy = Math.min(kind.energyCapacity(), energy + gen);
        burnRemaining--;
        progress = Math.max(0, burnTotal - burnRemaining);
        statusCode = (kind == AetherMachineKind.ANNIHILATION_POWER_CORE || activeGenRate > kind.energyPerTick()) ? 4 : 1;

        if (world.getTime() % 10 == 0) {
            var particle = kind == AetherMachineKind.TOKAMAK_FUSION_REACTOR
                    ? ParticleTypes.SOUL_FIRE_FLAME : ParticleTypes.REVERSE_PORTAL;
            world.spawnParticles(particle,
                    pos.getX() + 0.5, pos.getY() + 1.15, pos.getZ() + 0.5, 4, 0.25, 0.15, 0.25, 0.02);
        }
        markDirty();
        return true;
    }

    private boolean tryConsumeGeneratorFuel(ServerWorld world, BlockPos pos) {
        ItemStack s0 = items.get(SLOT_IN_0);
        ItemStack s1 = items.get(SLOT_IN_1);

        if (kind == AetherMachineKind.TOKAMAK_FUSION_REACTOR) {
            boolean hasDT = (s0.isOf(AetherItems.DEUTERIUM_CELL) && s1.isOf(AetherItems.TRITIUM_CELL))
                    || (s0.isOf(AetherItems.TRITIUM_CELL) && s1.isOf(AetherItems.DEUTERIUM_CELL));
            if (hasDT && canOutput(SLOT_OUT_0, new ItemStack(AetherItems.EMPTY_GAS_CELL, 2))) {
                s0.decrement(1);
                s1.decrement(1);
                pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.EMPTY_GAS_CELL, 2));
                boolean aetherBoost = hasTankMb(inputTank, AetherFluids.LIQUID_AETHER, 250);
                if (aetherBoost) {
                    drainTankMb(inputTank, 250);
                }
                burnTotal = kind.processTicks();
                burnRemaining = burnTotal;
                activeGenRate = aetherBoost ? 1_000_000L : 500_000L;
                world.playSound(null, pos, AetherSounds.MACHINE_COLLIDER_CHARGE, SoundCategory.BLOCKS, 0.6f, 1.25f);
                markDirty();
                return true;
            }
            return false;
        }

        if (kind == AetherMachineKind.ANNIHILATION_POWER_CORE) {
            // 档位 3：湮灭奇点（250,000,000 E/t，单颗总计 100G E，轻松满载驱动空元造物炉！）
            if (s0.isOf(ModItems.ANNIHILATION_SINGULARITY)) {
                s0.decrement(1);
                burnTotal = kind.processTicks();
                burnRemaining = burnTotal;
                activeGenRate = 250_000_000L;
                world.playSound(null, pos, AetherSounds.AETHER_PULSE, SoundCategory.BLOCKS, 0.9f, 1.1f);
                markDirty();
                return true;
            }
            // 档位 2：湮灭锭 + 以太锭（50,000,000 E/t，总计 20G E）
            boolean hasIngotPair = (s0.isOf(ModItems.ANNIHILATION_INGOT) && s1.isOf(AetherItems.AETHER_INGOT))
                    || (s0.isOf(AetherItems.AETHER_INGOT) && s1.isOf(ModItems.ANNIHILATION_INGOT));
            if (hasIngotPair) {
                s0.decrement(1);
                s1.decrement(1);
                burnTotal = kind.processTicks();
                burnRemaining = burnTotal;
                activeGenRate = 50_000_000L;
                world.playSound(null, pos, AetherSounds.MACHINE_COLLIDER_CHARGE, SoundCategory.BLOCKS, 0.75f, 1.35f);
                markDirty();
                return true;
            }
            // 档位 1：物质团 + 反物质团正反物质对撞发电（10,000,000 E/t，总计 4G E）
            boolean hasAntimatterPair = (s0.isOf(ModItems.MASS_CLUMP) && s1.isOf(ModItems.ANTIMATTER_CLUMP))
                    || (s0.isOf(ModItems.ANTIMATTER_CLUMP) && s1.isOf(ModItems.MASS_CLUMP));
            if (hasAntimatterPair) {
                s0.decrement(1);
                s1.decrement(1);
                burnTotal = kind.processTicks();
                burnRemaining = burnTotal;
                activeGenRate = 10_000_000L;
                world.playSound(null, pos, AetherSounds.MACHINE_COLLIDER_CHARGE, SoundCategory.BLOCKS, 0.65f, 1.15f);
                markDirty();
                return true;
            }
        }
        return false;
    }

    private void pullEnergyFromNeighbors(World world, BlockPos pos) {
        long cap = kind.energyCapacity();
        long need = cap - energy;
        if (need <= 0) {
            return;
        }
        for (Direction dir : Direction.values()) {
            EnergyStorage src = EnergyStorage.SIDED.find(world, pos.offset(dir), dir.getOpposite());
            if (src == null || src == this || !src.supportsExtraction()) {
                continue;
            }
            try (Transaction tx = Transaction.openOuter()) {
                long moved = EnergyStorageUtil.move(src, this, need, tx);
                if (moved > 0) {
                    tx.commit();
                    need -= moved;
                    markDirty();
                }
            }
            if (need <= 0) {
                return;
            }
        }
    }

    private void processFluidContainerSlot() {
        ItemStack c = items.get(SLOT_FLUID_IO);
        if (c.isEmpty()) {
            return;
        }
        // 1. 满桶/满瓶 -> 灌入 inputTank
        Fluid fillFluid = null;
        Item remainder = Items.BUCKET;
        if (c.isOf(Items.WATER_BUCKET)) {
            fillFluid = Fluids.WATER;
        } else if (c.isOf(ModItems.COOLANT_BUCKET)) {
            fillFluid = ModFluids.COOLANT;
        } else if (c.isOf(AetherItems.LIQUID_AETHER_BUCKET)) {
            fillFluid = AetherItems.LIQUID_AETHER_BUCKET != null ? AetherFluids.LIQUID_AETHER : null;
        } else if (c.isOf(AetherItems.SULFURIC_ACID_BUCKET)) {
            fillFluid = AetherFluids.SULFURIC_ACID;
        } else if (c.isOf(AetherItems.HYDROFLUORIC_ACID_BUCKET)) {
            fillFluid = AetherFluids.HYDROFLUORIC_ACID;
        } else if (c.isOf(AetherItems.P507_EXTRACTANT_BUCKET)) {
            fillFluid = AetherFluids.P507_EXTRACTANT;
        } else if (c.isOf(AetherItems.SULFURIC_ACID_CELL)) {
            fillFluid = AetherFluids.SULFURIC_ACID;
            remainder = AetherItems.EMPTY_GAS_CELL;
        } else if (c.isOf(AetherItems.AHF_ACID_CELL)) {
            fillFluid = AetherFluids.HYDROFLUORIC_ACID;
            remainder = AetherItems.EMPTY_GAS_CELL;
        } else if (c.isOf(AetherItems.P507_EXTRACTANT_CELL)) {
            fillFluid = AetherFluids.P507_EXTRACTANT;
            remainder = AetherItems.EMPTY_GAS_CELL;
        }

        if (fillFluid != null && canInsertTank(inputTank, fillFluid, 1000)) {
            insertTankMb(inputTank, fillFluid, 1000);
            if (c.getCount() == 1) {
                items.set(SLOT_FLUID_IO, new ItemStack(remainder));
            } else if (canOutput(SLOT_OUT_1, new ItemStack(remainder))) {
                c.decrement(1);
                pushOutput(SLOT_OUT_1, new ItemStack(remainder));
            }
            markDirty();
            return;
        }

        // 2. 空桶 -> 从 outputTank 接液
        if (c.isOf(Items.BUCKET) && c.getCount() == 1 && outputTank.amount >= FluidConstants.BUCKET) {
            Fluid outF = outputTank.variant.getFluid();
            Item outBucket = null;
            if (outF == AetherFluids.LIQUID_AETHER) outBucket = AetherItems.LIQUID_AETHER_BUCKET;
            else if (outF == AetherFluids.SULFURIC_ACID) outBucket = AetherItems.SULFURIC_ACID_BUCKET;
            else if (outF == AetherFluids.HYDROFLUORIC_ACID) outBucket = AetherItems.HYDROFLUORIC_ACID_BUCKET;
            else if (outF == AetherFluids.P507_EXTRACTANT) outBucket = AetherItems.P507_EXTRACTANT_BUCKET;
            else if (outF == ModFluids.COOLANT) outBucket = ModItems.COOLANT_BUCKET;
            if (outBucket != null) {
                drainTankMb(outputTank, 1000);
                items.set(SLOT_FLUID_IO, new ItemStack(outBucket));
                markDirty();
            }
        }
    }

    private boolean stepMachineProcess(ServerWorld world, BlockPos pos) {
        if (kind == AetherMachineKind.WORLD_GENE_BANK) {
            return tickWorldGeneBank(world, pos);
        }
        if (kind == AetherMachineKind.WORLD_ENVIRONMENT_BANK) {
            return tickWorldEnvironmentBank(world, pos);
        }
        if (kind == AetherMachineKind.ANTIMATTER_COLLECTOR) {
            if (pos.getY() < 128 || !world.isSkyVisible(pos.up())) {
                statusCode = 3;
                progress = 0;
                return false;
            }
        }

        if (!canRunCurrentRecipe(world, pos)) {
            if (progress != 0) {
                progress = 0;
                markDirty();
            }
            if (statusCode != 2 && statusCode != 3) {
                statusCode = 0;
            }
            return false;
        }

        long cost = computeEffectiveEnergyCost();
        if (energy < cost) {
            statusCode = 0;
            return false;
        }

        energy -= cost;
        progress++;
        if (statusCode != 2 && statusCode != 4) {
            statusCode = 1;
        }

        int targetTicks = computeEffectiveTicks(world, pos);
        currentTargetTicks = targetTicks;
        if (progress >= targetTicks) {
            executeRecipeFinish(world, pos);
            progress = 0;
        }
        markDirty();
        return true;
    }

    private long computeEffectiveEnergyCost() {
        if (kind == AetherMachineKind.DATA_RESEARCH_TERMINAL
                && items.get(SLOT_IN_0).isOf(AetherItems.POD_BOOT_DISC)) {
            return 0L; // 休眠舱启动光盘 0 耗电破译，保证开局第一天零发电也能启动 E1 蓝图
        }
        return kind.energyPerTick();
    }

    private int computeEffectiveTicks(ServerWorld world, BlockPos pos) {
        if (kind == AetherMachineKind.SINGULARITY_PRESS) {
            int stabilizers = countNearbyBlocks(world, pos, AetherBlocks.SINGULARITY_STABILIZER);
            return Math.max(40, kind.processTicks() - stabilizers * 25);
        }
        if (kind == AetherMachineKind.DATA_RESEARCH_TERMINAL) {
            ItemStack s0 = items.get(SLOT_IN_0);
            int base = s0.isOf(AetherItems.POD_BOOT_DISC) ? 120
                    : (s0.getItem() instanceof SanctumMasteryChipItem ? 60 : kind.processTicks());
            double speed = computeModuleSpeedMultiplier(items.get(SLOT_IN_2));
            return Math.max(20, (int) Math.round(base / speed));
        }
        return kind.processTicks();
    }

    private static int computeModuleMaxEra(ItemStack cat) {
        if (cat.isOf(AetherItems.COMPUTE_MODULE_T4)) return 6;
        if (cat.isOf(AetherItems.COMPUTE_MODULE_T3)) return 4;
        if (cat.isOf(AetherItems.COMPUTE_MODULE_T2)) return 3;
        if (cat.isOf(AetherItems.COMPUTE_MODULE_T1)) return 2;
        return 1;
    }

    private static double computeModuleSpeedMultiplier(ItemStack cat) {
        if (cat.isOf(AetherItems.COMPUTE_MODULE_T4)) return 8.0;
        if (cat.isOf(AetherItems.COMPUTE_MODULE_T3)) return 4.0;
        if (cat.isOf(AetherItems.COMPUTE_MODULE_T2)) return 2.5;
        if (cat.isOf(AetherItems.COMPUTE_MODULE_T1)) return 1.5;
        return 1.0;
    }

    private static int researchSampleTargetEra(ItemStack sample) {
        if (sample.isEmpty()) return 0;
        if (sample.isOf(AetherItems.POD_BOOT_DISC)) return 1;
        if (sample.isOf(ModItems.STEEL_CASING) || sample.isOf(ModItems.STEEL_INGOT)
                || sample.isOf(ModItems.THUNDERVEIN_ALLOY_CASING) || sample.isOf(ModItems.THUNDERVEIN_ALLOY_INGOT)
                || sample.isOf(AetherItems.UEG_LORE_CHIP_2)) return 2;
        if (sample.isOf(ModItems.DUSKSHADE_ALLOY_CASING) || sample.isOf(ModItems.DUSKSHADE_ALLOY_INGOT)
                || sample.isOf(ModItems.ENRICHED_URANIUM) || sample.isOf(AetherItems.UEG_LORE_CHIP_3)) return 3;
        if (sample.isOf(AetherItems.STARHEART_ALLOY_CASING) || sample.isOf(ModItems.STARHEART_ALLOY_INGOT)
                || sample.isOf(AetherItems.AETHER_INGOT) || sample.isOf(AetherItems.UEG_LORE_CHIP_4)) return 4;
        if (sample.isOf(AetherItems.VOIDREACH_ALLOY_CASING) || sample.isOf(ModItems.VOIDREACH_ALLOY_INGOT)
                || sample.isOf(AetherItems.ANNIHILATION_ALLOY_CASING) || sample.isOf(ModItems.ANNIHILATION_INGOT)
                || sample.isOf(ModItems.ANNIHILATION_SINGULARITY) || sample.isOf(AetherItems.ROGUE_PHASE_CORE)) return 6;
        return 0;
    }

    public int getTerraRadius() {
        return terraRadius;
    }

    /**
     * 重启世界第一环 —— 世界环境库还原终端：
     * 针对灾变破碎主世界，从自身向外逐环（6m -> 96m）封堵直穿基岩的虚空裂隙、填平地壳裂沟、
     * 净化荒芜粗泥/砂砾/凝灰岩表层为肥沃土层与清泉水体；放入物质团或土石可 4× 加速复原。
     */
    private boolean tickWorldEnvironmentBank(ServerWorld world, BlockPos pos) {
        if (energy < kind.energyPerTick()) {
            statusCode = 0;
            return false;
        }
        energy -= kind.energyPerTick();
        ItemStack s0 = items.get(SLOT_IN_0);
        boolean boosted = s0.isOf(ModItems.MASS_CLUMP) || s0.isOf(Items.DIRT) || s0.isOf(Items.COBBLESTONE) || s0.isOf(Items.STONE);
        int stepInc = boosted ? 4 : 1;
        statusCode = boosted ? 4 : 1;
        progress += stepInc;
        if (progress >= kind.processTicks()) {
            progress = 0;
            if (boosted && world.random.nextFloat() < 0.25f) {
                s0.decrement(1);
            }
            if (hasTankMb(inputTank, Fluids.WATER, 100)) {
                drainTankMb(inputTank, 100);
            }
            terraCycleCount++;
            if (terraCycleCount % 3 == 0 && terraRadius < 96) {
                terraRadius++;
            }
            world.spawnParticles(ParticleTypes.END_ROD,
                    pos.getX() + 0.5, pos.getY() + 1.45, pos.getZ() + 0.5, 16, 1.4, 0.8, 1.4, 0.04);
            // 驱散破碎废世的狂风暴雨，恢复朗晴大气
            if (world.isRaining() && world.random.nextFloat() < 0.20f) {
                world.setWeather(12000, 0, false, false);
            }
            // 在当前扩张环带内重塑地貌：封堵虚空裂隙 + 填平地壳裂沟 + 净化荒土 + 凝结清泉
            int r = Math.max(6, terraRadius);
            int innerR = Math.max(2, r - 8);
            int baseY = pos.getY() - 1;
            int columns = boosted ? 14 : 7;
            for (int c = 0; c < columns; c++) {
                double ang = world.random.nextDouble() * Math.PI * 2.0;
                double rad = innerR + world.random.nextDouble() * (r - innerR);
                int tx = pos.getX() + (int) Math.round(Math.cos(ang) * rad);
                int tz = pos.getZ() + (int) Math.round(Math.sin(ang) * rad);
                if (tx == pos.getX() && tz == pos.getZ()) continue;
                if (!world.isChunkLoaded(tx >> 4, tz >> 4)) continue;
                int terrainY = baseY + (int) Math.round(
                        Math.sin(tx * 0.09) * 2.0 + Math.cos(tz * 0.09) * 2.0 + Math.sin((tx + tz) * 0.05) * 1.2);
                terrainY = Math.max(world.getBottomY() + 8, Math.min(world.getTopY() - 16, terrainY));
                reconstructColumn(world, tx, tz, terrainY, baseY);
            }
        }
        markDirty();
        return true;
    }

    private static void reconstructColumn(ServerWorld world, int x, int z, int targetY, int baseY) {
        BlockPos topPos = new BlockPos(x, targetY, z);
        BlockState topState = world.getBlockState(topPos);
        // 绝不覆盖玩家已搭建的机器或人工方块
        if (world.getBlockEntity(topPos) != null) return;

        // 0. 若该列存在直穿基岩的破碎虚空裂隙：先重封基岩底床，彻底堵死虚空！
        BlockPos bedrockPos = new BlockPos(x, world.getBottomY(), z);
        if (world.getBlockState(bedrockPos).isAir()) {
            world.setBlockState(bedrockPos, Blocks.BEDROCK.getDefaultState(), Block.NOTIFY_LISTENERS);
            world.setBlockState(bedrockPos.up(), Blocks.DEEPSLATE.getDefaultState(), Block.NOTIFY_LISTENERS);
        }

        // 1. 若此处属于破碎虚空/地壳裂沟空洞：逐层重建深板岩 -> 石头 -> 泥土（低洼处凝结清泉）
        if (topState.isAir() && world.getBlockState(topPos.down()).isAir()) {
            boolean pond = targetY <= baseY - 2;
            if (pond) {
                world.setBlockState(topPos, Blocks.WATER.getDefaultState(), Block.NOTIFY_LISTENERS);
                world.setBlockState(topPos.down(), Blocks.SAND.getDefaultState(), Block.NOTIFY_LISTENERS);
                world.setBlockState(topPos.down(2), Blocks.STONE.getDefaultState(), Block.NOTIFY_LISTENERS);
                world.setBlockState(topPos.down(3), Blocks.DEEPSLATE.getDefaultState(), Block.NOTIFY_LISTENERS);
            } else {
                world.setBlockState(topPos, Blocks.DIRT.getDefaultState(), Block.NOTIFY_LISTENERS);
                world.setBlockState(topPos.down(), Blocks.DIRT.getDefaultState(), Block.NOTIFY_LISTENERS);
                world.setBlockState(topPos.down(2), Blocks.STONE.getDefaultState(), Block.NOTIFY_LISTENERS);
                world.setBlockState(topPos.down(3), Blocks.STONE.getDefaultState(), Block.NOTIFY_LISTENERS);
                world.setBlockState(topPos.down(4), Blocks.DEEPSLATE.getDefaultState(), Block.NOTIFY_LISTENERS);
            }
            world.spawnParticles(ParticleTypes.GLOW, x + 0.5, targetY + 1.1, z + 0.5, 2, 0.25, 0.2, 0.25, 0.01);
            return;
        }

        // 2. 若此处是破碎荒土表面（粗泥/砂砾/凝灰岩/碎石/枯萎灌木等）：表层净化还原为肥沃泥土
        int surfY = world.getTopY(net.minecraft.world.Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
        if (Math.abs(surfY - baseY) <= 14) {
            BlockPos surf = new BlockPos(x, surfY, z);
            if (world.getBlockState(surf.up()).isOf(Blocks.DEAD_BUSH)) {
                world.setBlockState(surf.up(), Blocks.AIR.getDefaultState(), Block.NOTIFY_LISTENERS);
            }
            BlockState ss = world.getBlockState(surf);
            if (ss.isOf(Blocks.GRAVEL) || ss.isOf(Blocks.COARSE_DIRT) || ss.isOf(Blocks.TUFF)
                    || ss.isOf(Blocks.COBBLED_DEEPSLATE) || ss.isOf(Blocks.BASALT) || ss.isOf(Blocks.BLACKSTONE)
                    || ss.isOf(Blocks.SOUL_SAND) || ss.isOf(Blocks.SOUL_SOIL)
                    || ss.isOf(Blocks.NETHERRACK) || ss.isOf(Blocks.PODZOL) || ss.isOf(Blocks.MYCELIUM)) {
                world.setBlockState(surf, Blocks.DIRT.getDefaultState(), Block.NOTIFY_LISTENERS);
                world.spawnParticles(ParticleTypes.FALLING_WATER, x + 0.5, surfY + 1.1, z + 0.5, 2, 0.2, 0.1, 0.2, 0.01);
            }
        }
    }

    /**
     * 重启世界第二环 —— 世界基因库复苏终端：
     * - 独立运行：半径 16m 内覆绿草地、播撒花草并赋予玩家再生庇护；
     * - 与 32m 内【世界环境库还原终端】触发双环共振：同步扩展至最高 96m，大面积覆绿、成片自然林木生长并复苏原版和平生灵！
     */
    private boolean tickWorldGeneBank(ServerWorld world, BlockPos pos) {
        if (energy < kind.energyPerTick()) {
            statusCode = 0;
            return false;
        }
        energy -= kind.energyPerTick();
        AetherMachineBlockEntity envPartner = findNearbyEnvironmentBank(world, pos);
        boolean dualRing = envPartner != null && envPartner.getAmount() >= envPartner.kind().energyPerTick();
        statusCode = dualRing ? 4 : 1;
        progress = (progress + (dualRing ? 2 : 1)) % kind.processTicks();

        if (progress == 0) {
            if (dualRing && !dualRingAnnounced) {
                dualRingAnnounced = true;
                for (ServerPlayerEntity sp : world.getServer().getPlayerManager().getPlayerList()) {
                    sp.sendMessage(Text.literal("★ [世界重启双环共振] 世界环境库还原终端 × 世界基因库复苏终端 已同步激活！破碎主世界正在向外逐环复原为绿意盎然的新生大地！")
                            .formatted(Formatting.GREEN, Formatting.BOLD), false);
                }
            }
            world.spawnParticles(ParticleTypes.HAPPY_VILLAGER,
                    pos.getX() + 0.5, pos.getY() + 1.4, pos.getZ() + 0.5, dualRing ? 24 : 14, 1.8, 0.8, 1.8, 0.05);
            Box dome = new Box(pos).expand(96.0, 48.0, 96.0);
            List<ServerPlayerEntity> players = world.getEntitiesByClass(ServerPlayerEntity.class, dome, PlayerEntity::isAlive);
            for (ServerPlayerEntity sp : players) {
                sp.removeStatusEffect(StatusEffects.POISON);
                sp.removeStatusEffect(StatusEffects.WITHER);
                sp.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 240, 1, true, false));
                sp.addStatusEffect(new StatusEffectInstance(StatusEffects.HERO_OF_THE_VILLAGE, 240, 0, true, false));
            }

            int ecoRadius = dualRing ? Math.max(16, envPartner.getTerraRadius()) : 16;
            int samples = dualRing ? 16 : 5;
            for (int i = 0; i < samples; i++) {
                int rx = pos.getX() + world.random.nextBetween(-ecoRadius, ecoRadius);
                int rz = pos.getZ() + world.random.nextBetween(-ecoRadius, ecoRadius);
                if (!world.isChunkLoaded(rx >> 4, rz >> 4)) continue;
                int topY = world.getTopY(net.minecraft.world.Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, rx, rz) - 1;
                if (Math.abs(topY - pos.getY()) > 16) continue;
                BlockPos rp = new BlockPos(rx, topY, rz);
                BlockState st = world.getBlockState(rp);
                BlockPos above = rp.up();
                if (!world.getBlockState(above).isAir()) continue;

                // 1) 沃土覆绿为草方块
                if (st.isOf(Blocks.DIRT)) {
                    world.setBlockState(rp, Blocks.GRASS_BLOCK.getDefaultState(), Block.NOTIFY_LISTENERS);
                    continue;
                }
                // 2) 草地繁花、青草、水边甘蔗与自然乔木生长
                if (st.isOf(Blocks.GRASS_BLOCK)) {
                    float roll = world.random.nextFloat();
                    if (dualRing && roll < 0.045f && canSafelyGrowTree(world, above)) {
                        growNaturalTree(world, above);
                    } else if (roll < 0.28f) {
                        Block[] flora = {
                                Blocks.SHORT_GRASS, Blocks.SHORT_GRASS, Blocks.FERN,
                                Blocks.DANDELION, Blocks.POPPY, Blocks.BLUE_ORCHID,
                                Blocks.OXEYE_DAISY, Blocks.LILY_OF_THE_VALLEY
                        };
                        world.setBlockState(above, flora[world.random.nextInt(flora.length)].getDefaultState(), Block.NOTIFY_LISTENERS);
                    } else if (dualRing && roll < 0.305f) {
                        tryReviveNativeWildlife(world, pos, above);
                    }
                } else if (st.isOf(Blocks.SAND) && hasAdjacentWater(world, rp) && world.random.nextFloat() < 0.12f) {
                    world.setBlockState(above, Blocks.SUGAR_CANE.getDefaultState(), Block.NOTIFY_LISTENERS);
                }
            }
        }
        markDirty();
        return true;
    }

    private @Nullable AetherMachineBlockEntity findNearbyEnvironmentBank(ServerWorld world, BlockPos center) {
        int cChunkX = center.getX() >> 4;
        int cChunkZ = center.getZ() >> 4;
        for (int cx = cChunkX - 2; cx <= cChunkX + 2; cx++) {
            for (int cz = cChunkZ - 2; cz <= cChunkZ + 2; cz++) {
                var chunk = world.getChunkManager().getWorldChunk(cx, cz);
                if (chunk == null) continue;
                for (BlockEntity be : chunk.getBlockEntities().values()) {
                    if (be instanceof AetherMachineBlockEntity amb
                            && amb.kind() == AetherMachineKind.WORLD_ENVIRONMENT_BANK
                            && amb.getPos().isWithinDistance(center, 32.0)) {
                        return amb;
                    }
                }
            }
        }
        return null;
    }

    private static boolean hasAdjacentWater(ServerWorld world, BlockPos pos) {
        for (Direction d : Direction.Type.HORIZONTAL) {
            if (world.getFluidState(pos.offset(d)).isOf(Fluids.WATER)) return true;
        }
        return false;
    }

    private static boolean canSafelyGrowTree(ServerWorld world, BlockPos saplingPos) {
        for (BlockPos bp : BlockPos.iterate(saplingPos.add(-3, 0, -3), saplingPos.add(3, 6, 3))) {
            if (world.getBlockEntity(bp) != null) return false;
            BlockState s = world.getBlockState(bp);
            if (!s.isAir() && !s.isOf(Blocks.SHORT_GRASS) && !s.isOf(Blocks.FERN)) {
                return false;
            }
        }
        return true;
    }

    private static void growNaturalTree(ServerWorld world, BlockPos base) {
        int h = 4 + world.random.nextInt(2);
        boolean birch = world.random.nextBoolean();
        BlockState log = (birch ? Blocks.BIRCH_LOG : Blocks.OAK_LOG).getDefaultState();
        BlockState leaves = (birch ? Blocks.BIRCH_LEAVES : Blocks.OAK_LEAVES).getDefaultState();
        for (int y = 0; y < h; y++) {
            world.setBlockState(base.up(y), log, Block.NOTIFY_LISTENERS);
        }
        for (int dy = h - 2; dy <= h + 1; dy++) {
            int rad = dy == h + 1 ? 1 : 2;
            for (int dx = -rad; dx <= rad; dx++) {
                for (int dz = -rad; dz <= rad; dz++) {
                    if (Math.abs(dx) == rad && Math.abs(dz) == rad && world.random.nextBoolean()) continue;
                    BlockPos lp = base.add(dx, dy, dz);
                    if (world.getBlockState(lp).isAir()) {
                        world.setBlockState(lp, leaves, Block.NOTIFY_LISTENERS);
                    }
                }
            }
        }
        world.spawnParticles(ParticleTypes.HAPPY_VILLAGER, base.getX() + 0.5, base.getY() + 2.0, base.getZ() + 0.5, 10, 0.8, 1.0, 0.8, 0.02);
    }

    private static void tryReviveNativeWildlife(ServerWorld world, BlockPos center, BlockPos spawnPos) {
        int animals = world.getEntitiesByClass(net.minecraft.entity.passive.AnimalEntity.class,
                new Box(center).expand(48.0, 24.0, 48.0), e -> e.isAlive()).size();
        if (animals >= 12) return;
        net.minecraft.entity.EntityType<?>[] types = {
                net.minecraft.entity.EntityType.SHEEP,
                net.minecraft.entity.EntityType.COW,
                net.minecraft.entity.EntityType.PIG,
                net.minecraft.entity.EntityType.CHICKEN,
                net.minecraft.entity.EntityType.BEE
        };
        var ent = types[world.random.nextInt(types.length)].create(world);
        if (ent != null) {
            ent.refreshPositionAndAngles(spawnPos.getX() + 0.5, spawnPos.getY() + 0.1, spawnPos.getZ() + 0.5,
                    world.random.nextFloat() * 360.0f, 0.0f);
            world.spawnEntity(ent);
            world.spawnParticles(ParticleTypes.HEART, spawnPos.getX() + 0.5, spawnPos.getY() + 0.8, spawnPos.getZ() + 0.5, 5, 0.3, 0.3, 0.3, 0.02);
        }
    }

    private boolean canRunCurrentRecipe(ServerWorld world, BlockPos pos) {
        ItemStack s0 = items.get(SLOT_IN_0);
        ItemStack s1 = items.get(SLOT_IN_1);
        ItemStack s2 = items.get(SLOT_IN_2);

        return switch (kind) {
            case INDUSTRIAL_ELECTROLYZER -> {
                // 1) 氯碱电解: brine_salt + 2 empty_gas_cell + 1000mB Water -> hcl_acid_cell + pressurized_h2_cell (或 caustic_soda)
                if (s0.isOf(AetherItems.BRINE_SALT) && s1.isOf(AetherItems.EMPTY_GAS_CELL) && s1.getCount() >= 2
                        && hasTankMb(inputTank, Fluids.WATER, 500)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.HCL_ACID_CELL))
                            && canOutput(SLOT_OUT_1, new ItemStack(AetherItems.CAUSTIC_SODA));
                }
                // 2) 纯水电解: 2 empty_gas_cell + 500mB Water -> H2 + O2
                if (s0.isOf(AetherItems.EMPTY_GAS_CELL) && s0.getCount() >= 2 && hasTankMb(inputTank, Fluids.WATER, 500)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.PRESSURIZED_H2_CELL))
                            && canOutput(SLOT_OUT_1, new ItemStack(AetherItems.PRESSURIZED_O2_CELL));
                }
                // 3) 霍尔-埃鲁熔盐炼铝: 2 aluminium_dust + 1 fluorite_dust + 1 coal_dust -> 2 aluminium_ingot
                if (s0.isOf(ModItems.ALUMINIUM_DUST) && s0.getCount() >= 2
                        && s1.isOf(ModItems.FLUORITE_DUST)
                        && (s2.isOf(ModItems.COAL_DUST) || s2.isOf(Items.CHARCOAL) || s2.isOf(Items.COAL))) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(ModItems.ALUMINIUM_INGOT, 2));
                }
                yield false;
            }
            case WET_ACID_SYNTHESIZER -> {
                // 1) 接触法浓硫酸: sulfur_dust + pressurized_o2_cell + 500mB Water -> sulfuric_acid_cell + 500mB H2SO4
                if (s0.isOf(AetherItems.SULFUR_DUST) && s1.isOf(AetherItems.PRESSURIZED_O2_CELL)
                        && hasTankMb(inputTank, Fluids.WATER, 500)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.SULFURIC_ACID_CELL));
                }
                // 2) 萤石酸解制无水氢氟酸 AHF: 2 fluorite_dust + sulfuric_acid_cell -> ahf_acid_cell + gypsum_slag
                if (s0.isOf(ModItems.FLUORITE_DUST) && s0.getCount() >= 2 && s1.isOf(AetherItems.SULFURIC_ACID_CELL)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.AHF_ACID_CELL))
                            && canOutput(SLOT_OUT_1, new ItemStack(AetherItems.GYPSUM_SLAG));
                }
                // 3) 六氟化铀气化: 2 uranium_dust + ahf_acid_cell + empty_gas_cell -> 2 uf6_gas_cell
                if (s0.isOf(ModItems.URANIUM_DUST) && s0.getCount() >= 2 && s1.isOf(AetherItems.AHF_ACID_CELL)
                        && s2.isOf(AetherItems.EMPTY_GAS_CELL)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.UF6_GAS_CELL, 2));
                }
                // 4) 三氯氢硅气相合成: 2 quartz_dust + hcl_acid_cell -> trichlorosilane_cell
                if (s0.isOf(ModItems.QUARTZ_DUST) && s0.getCount() >= 2 && s1.isOf(AetherItems.HCL_ACID_CELL)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.TRICHLOROSILANE_CELL));
                }
                // 5) 4A 沸石分子筛水热合成: 2 quartz_dust + aluminium_dust + caustic_soda -> 4 zeolite_sieve_empty
                if (s0.isOf(ModItems.QUARTZ_DUST) && s0.getCount() >= 2
                        && s1.isOf(ModItems.ALUMINIUM_DUST) && s2.isOf(AetherItems.CAUSTIC_SODA)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.ZEOLITE_SIEVE_EMPTY, 4));
                }
                // 6) P507 有机萃取剂合成: coal_dust + caustic_soda + sulfuric_acid_cell -> p507_extractant_cell
                if (s0.isOf(ModItems.COAL_DUST) && s1.isOf(AetherItems.CAUSTIC_SODA) && s2.isOf(AetherItems.SULFURIC_ACID_CELL)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.P507_EXTRACTANT_CELL));
                }
                yield false;
            }
            case CHEMICAL_LEACHING_REACTOR -> {
                // 1) 固相元素高温酸浸得 PLS 母液 (火/雷/地)
                if (s0.getItem() instanceof ElementMaterialItem em && em.grade() == PurityGrade.CRUDE
                        && em.element().route() == ElementType.ProcessRoute.HYDROMETALLURGY_SX && s0.getCount() >= 2
                        && (s1.isOf(AetherItems.SULFURIC_ACID_CELL) || s1.isOf(AetherItems.AHF_ACID_CELL))) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.leachLiquor(em.element()), 2))
                            && canOutput(SLOT_OUT_1, new ItemStack(AetherItems.EMPTY_GAS_CELL));
                }
                // 2) 富集尾渣酸解回收伴生硫与锂（兼容浓硫酸与无水氢氟酸瓶）
                if (s0.isOf(AetherItems.POLYMORPHIC_TAILINGS) && s0.getCount() >= 4
                        && (s1.isOf(AetherItems.SULFURIC_ACID_CELL) || s1.isOf(AetherItems.AHF_ACID_CELL))) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.SULFUR_DUST, 2))
                            && canOutput(SLOT_OUT_1, new ItemStack(ModItems.LITHIUM_DUST, 1));
                }
                // 3) PUREX 核乏燃料棒湿法酸解：乏燃料棒 + 浓硫酸/AHF -> 2×贫铀 + 回收空燃料棒外壳！
                if (s0.isOf(ModItems.SPENT_FUEL_ROD)
                        && (s1.isOf(AetherItems.SULFURIC_ACID_CELL) || s1.isOf(AetherItems.AHF_ACID_CELL))) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(ModItems.DEPLETED_URANIUM, 2))
                            && canOutput(SLOT_OUT_1, new ItemStack(ModItems.EMPTY_FUEL_ROD, 1));
                }
                yield false;
            }
            case DATA_RESEARCH_TERMINAL -> {
                ResearchProgressState state = ResearchProgressState.get(world);
                if (s0.isOf(AetherItems.POD_BOOT_DISC)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.UEG_LORE_CHIP_1));
                }
                if (s0.getItem() instanceof SanctumMasteryChipItem chip) {
                    yield !state.isElementUnlocked(chip.element()) || state.getMaxUnlockedEra() < 3;
                }
                if (s0.isOf(AetherItems.PHASE_ENGINE_SCRAP)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.AETHER_DUST, 1));
                }
                int targetEra = researchSampleTargetEra(s0);
                if (targetEra >= 2) {
                    int capEra = computeModuleMaxEra(s2);
                    yield targetEra <= capEra && !state.isEraUnlocked(targetEra);
                }
                yield false;
            }
            case ELEMENT_PURIFIER -> {
                if (!s0.isOf(AetherItems.ZEOLITE_SIEVE_EMPTY)) {
                    yield false;
                }
                int maxTier = solventTier();
                if (maxTier == 0) {
                    yield false;
                }
                // 检查输出槽空间：若有定标芯片则校验该芯片对应产物能否入槽
                int expectedCount = maxTier == 1 ? 1 : (maxTier == 2 ? 2 : 4);
                ItemStack out0 = items.get(SLOT_OUT_0);
                boolean out0Ok;
                if (s1.getItem() instanceof SanctumMasteryChipItem chip) {
                    out0Ok = canOutput(SLOT_OUT_0, new ItemStack(AetherItems.crude(chip.element()), expectedCount));
                } else {
                    out0Ok = out0.isEmpty() || out0.getCount() + expectedCount <= out0.getMaxCount();
                }
                yield out0Ok && canOutput(SLOT_OUT_1, new ItemStack(AetherItems.POLYMORPHIC_TAILINGS));
            }
            case MIXER_SETTLER_BANK -> {
                if (s0.getItem() instanceof ElementMaterialItem em && em.grade() == PurityGrade.GRADE_3N
                        && em.element().route() == ElementType.ProcessRoute.HYDROMETALLURGY_SX && s0.getCount() >= 2) {
                    boolean hasP507 = s1.isOf(AetherItems.P507_EXTRACTANT_CELL)
                            || hasTankMb(inputTank, AetherFluids.P507_EXTRACTANT, 100);
                    yield hasP507 && canOutput(SLOT_OUT_0, new ItemStack(AetherItems.refined(em.element()), 2));
                }
                // PUREX 后段 P507 萃取：2×贫铀 + P507 -> 再生浓缩铀 + 核衰变产物『凋』相精炼晶粉！
                if (s0.isOf(ModItems.DEPLETED_URANIUM) && s0.getCount() >= 2) {
                    boolean hasP507 = s1.isOf(AetherItems.P507_EXTRACTANT_CELL)
                            || hasTankMb(inputTank, AetherFluids.P507_EXTRACTANT, 100);
                    yield hasP507
                            && canOutput(SLOT_OUT_0, new ItemStack(ModItems.ENRICHED_URANIUM, 1))
                            && canOutput(SLOT_OUT_1, new ItemStack(AetherItems.refined(ElementType.DEATHO), 1));
                }
                yield false;
            }
            case CRYOGENIC_DISTILLATION_COLUMN -> {
                if (s0.getItem() instanceof ElementMaterialItem em && em.grade() == PurityGrade.CRUDE
                        && em.element().route() == ElementType.ProcessRoute.CRYOGENIC_ASU
                        && hasTankMb(inputTank, ModFluids.COOLANT, 200)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.refined(em.element()), 2));
                }
                yield false;
            }
            case CZOCHRALSKI_PULLER -> {
                // 1) 多晶硅 CVD 沉积拉锭
                if (s0.isOf(AetherItems.TRICHLOROSILANE_CELL) && s1.isOf(AetherItems.PRESSURIZED_H2_CELL)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.RAW_SILICON_BOULE, 2))
                            && canOutput(SLOT_OUT_1, new ItemStack(AetherItems.EMPTY_GAS_CELL, 2));
                }
                // 2) 9N 曜光单晶提拉
                if (s0.isOf(AetherItems.crude(ElementType.OPTICO)) && s0.getCount() >= 2 && s1.isOf(AetherItems.SILICON_WAFER)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.refined(ElementType.OPTICO), 2));
                }
                // 3) 高维相位光刻晶圆
                if (s0.isOf(AetherItems.SILICON_WAFER) && s1.isOf(AetherItems.refined(ElementType.OPTICO))
                        && s2.isOf(AetherItems.AQUA_REGIA_ETCHANT)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.ETCHED_PHASE_WAFER, 2));
                }
                yield false;
            }
            case SUPERCRITICAL_LYOPHILIZER -> {
                if (s0.getItem() instanceof ElementMaterialItem em && em.grade() == PurityGrade.CRUDE
                        && em.element().route() == ElementType.ProcessRoute.SUPERCRITICAL_BIO) {
                    // 元素平等原则：冷却液与液态以太均可精炼木/生/凋全生物相
                    boolean solventOk = hasTankMb(inputTank, ModFluids.COOLANT, 200)
                            || hasTankMb(inputTank, AetherFluids.LIQUID_AETHER, 150);
                    yield solventOk && canOutput(SLOT_OUT_0, new ItemStack(AetherItems.refined(em.element()), 2));
                }
                yield false;
            }
            case HIP_ELEMENT_COMPRESSOR -> {
                if (!(s0.getItem() instanceof ElementMaterialItem em) || em.grade() == PurityGrade.CRUDE
                        || em.grade() == PurityGrade.EIGEN || s0.getCount() < 4) {
                    yield false;
                }
                // 硬门禁校验：第 2 槽必须放入对应元素的《上古统御定标芯片》（作为等静压烧结定标模具，不消耗！）
                if (!(s2.getItem() instanceof SanctumMasteryChipItem chip) || chip.element() != em.element()) {
                    yield false;
                }
                if (!isValidCladdingForEra(s1, em.element().eraTier())) {
                    yield false;
                }
                yield hasTankMb(inputTank, ModFluids.COOLANT, 250)
                        && canOutput(SLOT_OUT_0, new ItemStack(AetherItems.compact(em.element()), 1));
            }
            case AETHER_PHASE_REACTOR -> {
                // 1) 以太相位自催化虹吸增殖: phase_engine_scrap / aether_dust -> 1000mB Liquid Aether + 2 aether_dust
                if (s0.isOf(AetherItems.PHASE_ENGINE_SCRAP) || (s0.isOf(AetherItems.AETHER_DUST) && s1.isOf(ModItems.FLUORITE_DUST))) {
                    yield canInsertTank(outputTank, AetherFluids.LIQUID_AETHER, 1000)
                            && canOutput(SLOT_OUT_0, new ItemStack(AetherItems.AETHER_DUST, 2));
                }
                // 2) 潘宁超导磁阱囚禁『空』相
                if (s0.isOf(AetherItems.crude(ElementType.VOIDO)) && s0.getCount() >= 2
                        && s1.isOf(AetherItems.SUPERCONDUCTING_COIL)
                        && (hasTankMb(inputTank, AetherFluids.LIQUID_AETHER, 200) || hasTankMb(outputTank, AetherFluids.LIQUID_AETHER, 200))) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.refined(ElementType.VOIDO), 2));
                }
                // 3) 锂中子增殖制氚
                if (s0.isOf(ModItems.LITHIUM_DUST) && s0.getCount() >= 2 && s1.isOf(AetherItems.EMPTY_GAS_CELL)) {
                    yield canOutput(SLOT_OUT_0, new ItemStack(AetherItems.TRITIUM_CELL, 1));
                }
                // 4) 6 大双元素工业反应合成母材
                ItemStack dualOut = matchDualElementSynthesis(s0, s1);
                if (!dualOut.isEmpty()) {
                    yield canOutput(SLOT_OUT_0, dualOut);
                }
                yield false;
            }
            case MATTER_COMPRESSOR -> !s0.isEmpty() && s0.getCount() >= 64
                    && canOutput(SLOT_OUT_0, new ItemStack(ModItems.MASS_CLUMP, 1));
            case ANTIMATTER_COLLECTOR -> s0.isOf(AetherItems.PRESSURIZED_H2_CELL)
                    && (s1.isOf(AetherItems.BARYON_CONFINEMENT_LINING) || s1.isOf(ModItems.STARHEART_ALLOY_COIL))
                    && canOutput(SLOT_OUT_0, new ItemStack(ModItems.ANTIMATTER_CLUMP, 1))
                    && canOutput(SLOT_OUT_1, new ItemStack(AetherItems.EMPTY_GAS_CELL, 1));
            case ANNIHILATION_CHAMBER -> s0.isOf(ModItems.MASS_CLUMP) && s1.isOf(ModItems.ANTIMATTER_CLUMP)
                    && (hasTankMb(inputTank, ModFluids.COOLANT, 250) || hasTankMb(inputTank, Fluids.WATER, 500))
                    && canOutput(SLOT_OUT_0, new ItemStack(ModItems.ANNIHILATION_NUGGET, 12));
            case SINGULARITY_PRESS -> s0.isOf(ModItems.ANNIHILATION_INGOT) && s0.getCount() >= 8
                    && (s1.isOf(AetherItems.DUALITY_CATALYST) || s1.isOf(Items.END_CRYSTAL))
                    && canOutput(SLOT_OUT_0, new ItemStack(ModItems.ANNIHILATION_SINGULARITY, 1));
            case VOID_CREATION_FURNACE -> {
                if (s0.isEmpty() || isForbiddenForVoidDuplication(s0)) {
                    yield false;
                }
                ItemStack out0 = items.get(SLOT_OUT_0);
                yield out0.isEmpty();
            }
            case WORLD_GENE_BANK, WORLD_ENVIRONMENT_BANK, TOKAMAK_FUSION_REACTOR, ANNIHILATION_POWER_CORE -> true;
        };
    }

    private void executeRecipeFinish(ServerWorld world, BlockPos pos) {
        ItemStack s0 = items.get(SLOT_IN_0);
        ItemStack s1 = items.get(SLOT_IN_1);
        ItemStack s2 = items.get(SLOT_IN_2);

        switch (kind) {
            case INDUSTRIAL_ELECTROLYZER -> {
                if (s0.isOf(AetherItems.BRINE_SALT)) {
                    s0.decrement(1);
                    s1.decrement(2);
                    drainTankMb(inputTank, 500);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.HCL_ACID_CELL, 1));
                    pushOutput(SLOT_OUT_1, new ItemStack(AetherItems.CAUSTIC_SODA, 1));
                } else if (s0.isOf(AetherItems.EMPTY_GAS_CELL)) {
                    s0.decrement(2);
                    drainTankMb(inputTank, 500);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.PRESSURIZED_H2_CELL, 1));
                    pushOutput(SLOT_OUT_1, new ItemStack(AetherItems.PRESSURIZED_O2_CELL, 1));
                } else {
                    s0.decrement(2);
                    s1.decrement(1);
                    s2.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(ModItems.ALUMINIUM_INGOT, 2));
                }
            }
            case WET_ACID_SYNTHESIZER -> {
                if (s0.isOf(AetherItems.SULFUR_DUST)) {
                    s0.decrement(1);
                    s1.decrement(1);
                    drainTankMb(inputTank, 500);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.SULFURIC_ACID_CELL, 1));
                    insertTankMb(outputTank, AetherFluids.SULFURIC_ACID, 500);
                } else if (s0.isOf(ModItems.FLUORITE_DUST)) {
                    s0.decrement(2);
                    s1.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.AHF_ACID_CELL, 1));
                    pushOutput(SLOT_OUT_1, new ItemStack(AetherItems.GYPSUM_SLAG, 1));
                    insertTankMb(outputTank, AetherFluids.HYDROFLUORIC_ACID, 500);
                } else if (s0.isOf(ModItems.URANIUM_DUST)) {
                    s0.decrement(2);
                    s1.decrement(1);
                    s2.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.UF6_GAS_CELL, 2));
                } else if (s0.isOf(ModItems.QUARTZ_DUST) && s1.isOf(AetherItems.HCL_ACID_CELL)) {
                    s0.decrement(2);
                    s1.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.TRICHLOROSILANE_CELL, 1));
                } else if (s0.isOf(ModItems.QUARTZ_DUST) && s1.isOf(ModItems.ALUMINIUM_DUST)) {
                    s0.decrement(2);
                    s1.decrement(1);
                    s2.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.ZEOLITE_SIEVE_EMPTY, 4));
                } else if (s0.isOf(ModItems.COAL_DUST)) {
                    s0.decrement(1);
                    s1.decrement(1);
                    s2.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.P507_EXTRACTANT_CELL, 1));
                    insertTankMb(outputTank, AetherFluids.P507_EXTRACTANT, 500);
                }
            }
            case CHEMICAL_LEACHING_REACTOR -> {
                if (s0.getItem() instanceof ElementMaterialItem em) {
                    s0.decrement(2);
                    s1.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.leachLiquor(em.element()), 2));
                    pushOutput(SLOT_OUT_1, new ItemStack(AetherItems.EMPTY_GAS_CELL, 1));
                } else if (s0.isOf(AetherItems.POLYMORPHIC_TAILINGS)) {
                    s0.decrement(4);
                    s1.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.SULFUR_DUST, 2));
                    pushOutput(SLOT_OUT_1, new ItemStack(ModItems.LITHIUM_DUST, 1));
                } else if (s0.isOf(ModItems.SPENT_FUEL_ROD)) {
                    s0.decrement(1);
                    s1.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(ModItems.DEPLETED_URANIUM, 2));
                    pushOutput(SLOT_OUT_1, new ItemStack(ModItems.EMPTY_FUEL_ROD, 1));
                }
            }
            case DATA_RESEARCH_TERMINAL -> {
                ResearchProgressState state = ResearchProgressState.get(world);
                String unlockBanner = null;
                if (s0.isOf(AetherItems.POD_BOOT_DISC)) {
                    s0.decrement(1);
                    state.unlockEra(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.UEG_LORE_CHIP_1, 1));
                    unlockBanner = "E1 工业启蒙蓝图包（并导出 01 号黑匣子）";
                } else if (s0.getItem() instanceof SanctumMasteryChipItem chip) {
                    // 统御芯片为定标模具，破译不消耗！
                    state.unlockEra(Math.max(state.getMaxUnlockedEra(), 3));
                    state.unlockElement(chip.element());
                    unlockBanner = "本征元素【" + chip.element().nameZh() + "】精炼、压块与神兵蓝图";
                } else if (s0.isOf(AetherItems.PHASE_ENGINE_SCRAP)) {
                    s0.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.AETHER_DUST, 1));
                    ElementType unlockedEl = null;
                    for (ElementType el : ElementType.VALUES) {
                        if (!state.isElementUnlocked(el)) {
                            state.unlockElement(el);
                            unlockedEl = el;
                            break;
                        }
                    }
                    if (unlockedEl != null) {
                        unlockBanner = "残片还原：本征元素【" + unlockedEl.nameZh() + "】应用蓝图";
                    } else {
                        state.unlockEra(Math.min(6, state.getMaxUnlockedEra() + 1));
                        unlockBanner = "残片推演：当前最高纪元提升至 E" + state.getMaxUnlockedEra();
                    }
                } else {
                    int targetEra = researchSampleTargetEra(s0);
                    if (targetEra >= 2) {
                        s0.decrement(1);
                        state.unlockEra(targetEra);
                        unlockBanner = "E" + targetEra + " 纪元全套工艺蓝图";
                    }
                }
                if (unlockBanner != null) {
                    statusCode = 4;
                    state.broadcast(world.getServer());
                    world.playSound(null, pos, AetherSounds.UI_RESEARCH_UNLOCK, SoundCategory.BLOCKS, 0.9f, 1.0f);
                    world.spawnParticles(ParticleTypes.END_ROD,
                            pos.getX() + 0.5, pos.getY() + 1.15, pos.getZ() + 0.5, 16, 0.35, 0.25, 0.35, 0.04);
                    for (ServerPlayerEntity sp : world.getServer().getPlayerManager().getPlayerList()) {
                        sp.sendMessage(Text.literal("✦ [UEG 数据衍化算力终端] 蓝图破译完成：" + unlockBanner)
                                .formatted(Formatting.AQUA, Formatting.BOLD), false);
                    }
                }
            }
            case ELEMENT_PURIFIER -> {
                int tier = solventTier();
                s0.decrement(1);
                drainTankMb(inputTank, 250);
                float[] spec = BiomeAbundanceEngine.computeSpectrum(world, pos);
                // 元素平等原则：不按溶剂封锁元素等阶，全 11 种本征元素均按当地真实地貌光谱平等抽吸；
                // 溶剂仅决定单次捕集效率倍率（水=1×, 冷却液=2×, 液态以太=4×）。
                int maxEra = 5;
                ElementType chosen;
                if (s1.getItem() instanceof SanctumMasteryChipItem chip
                        && spec[chip.element().ordinal()] >= 0.015f) {
                    chosen = chip.element();
                } else {
                    chosen = BiomeAbundanceEngine.sampleElement(spec, maxEra, world.random);
                }
                int count = tier == 1 ? 1 : (tier == 2 ? 2 : 4);
                ItemStack out0 = items.get(SLOT_OUT_0);
                // 若主输出槽已有本地地貌可采集的同种元素且未插其他芯片，优先续采同类以便堆叠；若不兼容则不吞物直接上方弹出
                if (!(s1.getItem() instanceof SanctumMasteryChipItem)
                        && !out0.isEmpty()
                        && out0.getItem() instanceof ElementMaterialItem existingEm
                        && existingEm.grade() == PurityGrade.CRUDE
                        && spec[existingEm.element().ordinal()] >= 0.015f
                        && out0.getCount() + count <= out0.getMaxCount()) {
                    chosen = existingEm.element();
                }
                ItemStack prod = new ItemStack(AetherItems.crude(chosen), count);
                if (canOutput(SLOT_OUT_0, prod)) {
                    pushOutput(SLOT_OUT_0, prod);
                } else {
                    net.minecraft.util.ItemScatterer.spawn(world, pos.getX() + 0.5, pos.getY() + 1.05, pos.getZ() + 0.5, prod);
                }
                pushOutput(SLOT_OUT_1, new ItemStack(AetherItems.POLYMORPHIC_TAILINGS, 1));
            }
            case MIXER_SETTLER_BANK -> {
                if (s0.isOf(ModItems.DEPLETED_URANIUM)) {
                    s0.decrement(2);
                    if (hasTankMb(inputTank, AetherFluids.P507_EXTRACTANT, 100)) {
                        drainTankMb(inputTank, 50);
                    } else if (s1.isOf(AetherItems.P507_EXTRACTANT_CELL) && world.random.nextFloat() < 0.15f) {
                        s1.decrement(1);
                    }
                    pushOutput(SLOT_OUT_0, new ItemStack(ModItems.ENRICHED_URANIUM, 1));
                    pushOutput(SLOT_OUT_1, new ItemStack(AetherItems.refined(ElementType.DEATHO), 1));
                } else {
                    ElementMaterialItem em = (ElementMaterialItem) s0.getItem();
                    s0.decrement(2);
                    if (hasTankMb(inputTank, AetherFluids.P507_EXTRACTANT, 100)) {
                        // 95% 有机萃取相闭路循环，每批仅补充损耗 50 mB！
                        drainTankMb(inputTank, 50);
                    } else if (s1.isOf(AetherItems.P507_EXTRACTANT_CELL) && world.random.nextFloat() < 0.15f) {
                        s1.decrement(1);
                        pushOutput(SLOT_OUT_1, new ItemStack(AetherItems.EMPTY_GAS_CELL, 1));
                    }
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.refined(em.element()), 2));
                }
            }
            case CRYOGENIC_DISTILLATION_COLUMN -> {
                ElementMaterialItem em = (ElementMaterialItem) s0.getItem();
                s0.decrement(1);
                drainTankMb(inputTank, 200);
                pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.refined(em.element()), 2));
                // 中段精馏『水』相且第 1 槽提供空耐压钢瓶时，副产聚变重氢『氘气瓶』！
                if (em.element() == ElementType.HYDRO && s1.isOf(AetherItems.EMPTY_GAS_CELL)
                        && canOutput(SLOT_OUT_1, new ItemStack(AetherItems.DEUTERIUM_CELL, 1))) {
                    s1.decrement(1);
                    pushOutput(SLOT_OUT_1, new ItemStack(AetherItems.DEUTERIUM_CELL, 1));
                }
            }
            case CZOCHRALSKI_PULLER -> {
                if (s0.isOf(AetherItems.TRICHLOROSILANE_CELL)) {
                    s0.decrement(1);
                    s1.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.RAW_SILICON_BOULE, 2));
                    pushOutput(SLOT_OUT_1, new ItemStack(AetherItems.EMPTY_GAS_CELL, 2));
                } else if (s0.isOf(AetherItems.crude(ElementType.OPTICO))) {
                    s0.decrement(2);
                    s1.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.refined(ElementType.OPTICO), 2));
                } else {
                    s0.decrement(1);
                    s1.decrement(1);
                    s2.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.ETCHED_PHASE_WAFER, 2));
                }
            }
            case SUPERCRITICAL_LYOPHILIZER -> {
                ElementMaterialItem em = (ElementMaterialItem) s0.getItem();
                s0.decrement(1);
                long drainMb = inputTank.variant.isOf(AetherFluids.LIQUID_AETHER) ? 150L : 200L;
                drainTankMb(inputTank, drainMb);
                pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.refined(em.element()), 2));
            }
            case HIP_ELEMENT_COMPRESSOR -> {
                ElementMaterialItem em = (ElementMaterialItem) s0.getItem();
                s0.decrement(4);
                s1.decrement(1); // 包壳板材消耗，第 2 槽统御芯片不消耗！
                drainTankMb(inputTank, 250);
                pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.compact(em.element()), 1));
            }
            case AETHER_PHASE_REACTOR -> {
                if (s0.isOf(AetherItems.PHASE_ENGINE_SCRAP) || (s0.isOf(AetherItems.AETHER_DUST) && s1.isOf(ModItems.FLUORITE_DUST))) {
                    s0.decrement(1);
                    if (s1.isOf(ModItems.FLUORITE_DUST)) s1.decrement(1);
                    insertTankMb(outputTank, AetherFluids.LIQUID_AETHER, 1000);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.AETHER_DUST, 2));
                    // 关键高危联动：若虹吸液态以太时未通入冷却液，触发【亚空间失超渗透】，直接刷出噬元生物围攻化工厂！
                    if (hasTankMb(inputTank, ModFluids.COOLANT, 250)) {
                        drainTankMb(inputTank, 250);
                        statusCode = 1;
                    } else {
                        statusCode = 2;
                        triggerSubspaceIncursion(world, pos);
                    }
                } else if (s0.isOf(AetherItems.crude(ElementType.VOIDO))) {
                    s0.decrement(2);
                    if (hasTankMb(inputTank, AetherFluids.LIQUID_AETHER, 200)) {
                        drainTankMb(inputTank, 200);
                    } else {
                        drainTankMb(outputTank, 200);
                    }
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.refined(ElementType.VOIDO), 2));
                } else if (s0.isOf(ModItems.LITHIUM_DUST)) {
                    s0.decrement(2);
                    s1.decrement(1);
                    pushOutput(SLOT_OUT_0, new ItemStack(AetherItems.TRITIUM_CELL, 1));
                } else {
                    ItemStack dualOut = matchDualElementSynthesis(s0, s1);
                    if (!dualOut.isEmpty()) {
                        s0.decrement(1);
                        s1.decrement(1);
                        pushOutput(SLOT_OUT_0, dualOut);
                    }
                }
            }
            case MATTER_COMPRESSOR -> {
                s0.decrement(64);
                pushOutput(SLOT_OUT_0, new ItemStack(ModItems.MASS_CLUMP, 1));
            }
            case ANTIMATTER_COLLECTOR -> {
                s0.decrement(1);
                // s1 重子约束衬套为可复用捕集阱芯，不消耗！
                pushOutput(SLOT_OUT_0, new ItemStack(ModItems.ANTIMATTER_CLUMP, 1));
                pushOutput(SLOT_OUT_1, new ItemStack(AetherItems.EMPTY_GAS_CELL, 1));
            }
            case ANNIHILATION_CHAMBER -> {
                s0.decrement(1);
                s1.decrement(1);
                long drainMb = inputTank.variant.isOf(Fluids.WATER) ? 500L : 250L;
                drainTankMb(inputTank, drainMb);
                int rings = countNearbyBlocks(world, pos, AetherBlocks.MAGNETIC_CONFINEMENT_RING);
                int stabilizers = countNearbyBlocks(world, pos, AetherBlocks.SINGULARITY_STABILIZER);
                float failChance = Math.max(0.0f, 1.0f - rings * 0.25f);
                if (failChance > 0.0f && world.random.nextFloat() < failChance) {
                    statusCode = 2;
                    world.createExplosion(null, pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5,
                            3.0f, World.ExplosionSourceType.NONE);
                } else {
                    statusCode = 4;
                    int nuggets = Math.min(12, 4 + stabilizers * 2);
                    pushOutput(SLOT_OUT_0, new ItemStack(ModItems.ANNIHILATION_NUGGET, nuggets));
                    world.playSound(null, pos, SoundEvents.BLOCK_RESPAWN_ANCHOR_CHARGE, SoundCategory.BLOCKS, 0.9f, 1.4f);
                }
            }
            case SINGULARITY_PRESS -> {
                s0.decrement(8);
                s1.decrement(1);
                statusCode = 4;
                pushOutput(SLOT_OUT_0, new ItemStack(ModItems.ANNIHILATION_SINGULARITY, 1));
                world.playSound(null, pos, SoundEvents.BLOCK_END_PORTAL_FRAME_FILL, SoundCategory.BLOCKS, 1.2f, 0.65f);
                world.spawnParticles(ParticleTypes.SONIC_BOOM, pos.getX() + 0.5, pos.getY() + 1.1, pos.getZ() + 0.5,
                        1, 0, 0, 0, 0);
            }
            case VOID_CREATION_FURNACE -> {
                // E6 毕业机器：保留全部物品组件复制！可堆叠物 1 -> 64；单件神装/武器保留原件并额外复制 1 件到输出槽！
                if (s0.getMaxCount() > 1) {
                    ItemStack cloned = s0.copyWithCount(Math.min(64, s0.getMaxCount()));
                    s0.decrement(1);
                    items.set(SLOT_OUT_0, cloned);
                } else {
                    items.set(SLOT_OUT_0, s0.copyWithCount(1));
                }
                world.playSound(null, pos, AetherSounds.MACHINE_VOID_GENESIS, SoundCategory.BLOCKS, 0.85f, 1.25f);
            }
            case WORLD_GENE_BANK, WORLD_ENVIRONMENT_BANK, TOKAMAK_FUSION_REACTOR, ANNIHILATION_POWER_CORE -> {
            }
        }
    }

    private void triggerSubspaceIncursion(ServerWorld world, BlockPos pos) {
        world.playSound(null, pos, SoundEvents.ENTITY_WARDEN_ROAR, SoundCategory.HOSTILE, 1.2f, 1.5f);
        world.spawnParticles(ParticleTypes.REVERSE_PORTAL,
                pos.getX() + 0.5, pos.getY() + 1.2, pos.getZ() + 0.5, 45, 1.2, 1.0, 1.2, 0.2);
        int existing = world.getEntitiesByClass(VoidspawnEntity.class, new Box(pos).expand(16.0), e -> true).size();
        if (existing < 6) {
            VoidspawnEntity spawn = AetherEntities.VOIDSPAWN.create(world);
            if (spawn != null) {
                double ox = pos.getX() + 0.5 + (world.random.nextDouble() - 0.5) * 4.0;
                double oz = pos.getZ() + 0.5 + (world.random.nextDouble() - 0.5) * 4.0;
                spawn.refreshPositionAndAngles(ox, pos.getY() + 1.0, oz, world.random.nextFloat() * 360.0f, 0.0f);
                world.spawnEntity(spawn);
            }
        }
        for (ServerPlayerEntity sp : world.getEntitiesByClass(ServerPlayerEntity.class, new Box(pos).expand(24.0), p -> true)) {
            sp.sendMessage(Text.literal("⚠ 警报：以太虹吸塔冷却液断流失超！触发【亚空间渗透】，噬元生物正在啃食厂区能网！")
                    .formatted(Formatting.RED, Formatting.BOLD), true);
        }
    }

    private int countNearbyBlocks(ServerWorld world, BlockPos center, Block target) {
        int count = 0;
        for (BlockPos bp : BlockPos.iterate(center.add(-2, -1, -2), center.add(2, 2, 2))) {
            if (world.getBlockState(bp).isOf(target)) {
                count++;
            }
        }
        return count;
    }

    public static boolean isForbiddenForVoidDuplication(ItemStack stack) {
        if (stack.isEmpty()) return true;
        Item item = stack.getItem();
        if (item instanceof BundleItem) return true;
        if (Block.getBlockFromItem(item) instanceof ShulkerBoxBlock) return true;
        return stack.contains(DataComponentTypes.CONTAINER) || stack.contains(DataComponentTypes.BUNDLE_CONTENTS);
    }

    private static boolean isValidCladdingForEra(ItemStack stack, int era) {
        if (stack.isEmpty()) return false;
        // 元素平等原则：任意现代工业级金属/合金包壳板均可完成热等静压致密烧结
        return stack.isOf(ModItems.STEEL_PLATE)
                || stack.isOf(ModItems.ALUMINIUM_PLATE)
                || stack.isOf(ModItems.TUNGSTEN_PLATE)
                || stack.isOf(ModItems.THUNDERVEIN_ALLOY_PLATE)
                || stack.isOf(ModItems.DUSKSHADE_ALLOY_PLATE)
                || stack.isOf(ModItems.STARHEART_ALLOY_PLATE)
                || stack.isOf(ModItems.VOIDREACH_ALLOY_PLATE)
                || stack.isOf(ModItems.ANNIHILATION_ALLOY_PLATE)
                || stack.isOf(AetherItems.AETHER_PLATE);
    }

    private static ItemStack matchDualElementSynthesis(ItemStack a, ItemStack b) {
        if (!(a.getItem() instanceof ElementMaterialItem ea) || !(b.getItem() instanceof ElementMaterialItem eb)) {
            return ItemStack.EMPTY;
        }
        if (ea.grade() != PurityGrade.EIGEN || eb.grade() != PurityGrade.EIGEN) {
            return ItemStack.EMPTY;
        }
        ElementType x = ea.element();
        ElementType y = eb.element();
        if (pair(x, y, ElementType.CRYO, ElementType.ELECTRO)) {
            return new ItemStack(AetherItems.SUPERCONDUCTING_COIL, 4);
        }
        if (pair(x, y, ElementType.PYRO, ElementType.HYDRO)) {
            return new ItemStack(AetherItems.AQUA_REGIA_ETCHANT, 4);
        }
        if (pair(x, y, ElementType.GEO, ElementType.PYRO)) {
            return new ItemStack(AetherItems.STELLAR_FIRST_WALL, 4);
        }
        if (pair(x, y, ElementType.CRYO, ElementType.GEO)) {
            return new ItemStack(AetherItems.BARYON_CONFINEMENT_LINING, 4);
        }
        if (pair(x, y, ElementType.VOIDO, ElementType.OPTICO)) {
            return new ItemStack(AetherItems.WARP_PRISM, 2);
        }
        if (pair(x, y, ElementType.BIRTHO, ElementType.DEATHO)) {
            return new ItemStack(AetherItems.DUALITY_CATALYST, 2);
        }
        return ItemStack.EMPTY;
    }

    private static boolean pair(ElementType x, ElementType y, ElementType u, ElementType v) {
        return (x == u && y == v) || (x == v && y == u);
    }

    private int solventTier() {
        if (hasTankMb(inputTank, AetherFluids.LIQUID_AETHER, 250)) return 3;
        if (hasTankMb(inputTank, ModFluids.COOLANT, 250)) return 2;
        if (hasTankMb(inputTank, Fluids.WATER, 250)) return 1;
        return 0;
    }

    private static boolean hasTankMb(SingleVariantStorage<FluidVariant> tank, Fluid fluid, long mb) {
        return tank.variant.isOf(fluid) && tank.amount >= mb * DROPLETS_PER_MB;
    }

    private static boolean canInsertTank(SingleVariantStorage<FluidVariant> tank, Fluid fluid, long mb) {
        long add = mb * DROPLETS_PER_MB;
        return (tank.isResourceBlank() || tank.variant.isOf(fluid)) && tank.amount + add <= TANK_CAPACITY_DROPLETS;
    }

    private static void insertTankMb(SingleVariantStorage<FluidVariant> tank, Fluid fluid, long mb) {
        long add = mb * DROPLETS_PER_MB;
        try (Transaction tx = Transaction.openOuter()) {
            if (tank.insert(FluidVariant.of(fluid), add, tx) > 0) {
                tx.commit();
            }
        }
    }

    private static void drainTankMb(SingleVariantStorage<FluidVariant> tank, long mb) {
        if (tank.isResourceBlank()) return;
        long sub = Math.min(tank.amount, mb * DROPLETS_PER_MB);
        try (Transaction tx = Transaction.openOuter()) {
            if (tank.extract(tank.variant, sub, tx) > 0) {
                tx.commit();
            }
        }
    }

    private boolean canOutput(int slot, ItemStack stack) {
        ItemStack cur = items.get(slot);
        return cur.isEmpty() || (ItemStack.areItemsAndComponentsEqual(cur, stack)
                && cur.getCount() + stack.getCount() <= cur.getMaxCount());
    }

    private void pushOutput(int slot, ItemStack stack) {
        ItemStack cur = items.get(slot);
        if (cur.isEmpty()) {
            items.set(slot, stack.copy());
        } else if (ItemStack.areItemsAndComponentsEqual(cur, stack)) {
            cur.increment(stack.getCount());
        }
    }

    /* ===== EnergyStorage（标准 SnapshotParticipant 事务安全回滚，防止模拟事务误扣电） ===== */
    private final net.fabricmc.fabric.api.transfer.v1.transaction.base.SnapshotParticipant<Long> energySnapshot =
            new net.fabricmc.fabric.api.transfer.v1.transaction.base.SnapshotParticipant<>() {
                @Override
                protected Long createSnapshot() {
                    return energy;
                }

                @Override
                protected void readSnapshot(Long snapshot) {
                    energy = snapshot;
                }

                @Override
                protected void onFinalCommit() {
                    markDirty();
                }
            };

    @Override
    public boolean supportsInsertion() {
        return !kind.isGenerator();
    }

    @Override
    public long insert(long maxAmount, TransactionContext transaction) {
        if (kind.isGenerator() || maxAmount <= 0) {
            return 0;
        }
        long room = kind.energyCapacity() - energy;
        long inserted = Math.min(maxAmount, room);
        if (inserted <= 0) {
            return 0;
        }
        energySnapshot.updateSnapshots(transaction);
        energy += inserted;
        return inserted;
    }

    @Override
    public long extract(long maxAmount, TransactionContext transaction) {
        if (!kind.isGenerator() || maxAmount <= 0) {
            return 0;
        }
        long extracted = Math.min(maxAmount, energy);
        if (extracted <= 0) {
            return 0;
        }
        energySnapshot.updateSnapshots(transaction);
        energy -= extracted;
        return extracted;
    }

    @Override
    public boolean supportsExtraction() {
        return kind.isGenerator();
    }

    @Override
    public long getAmount() {
        return energy;
    }

    @Override
    public long getCapacity() {
        return kind.energyCapacity();
    }

    /* ===== ScreenHandlerFactory ===== */
    @Override
    public Text getDisplayName() {
        return Text.translatable("block.annihilation." + kind.id());
    }

    @Override
    public AetherMachineData getScreenOpeningData(ServerPlayerEntity player) {
        return new AetherMachineData(pos, kind.ordinal());
    }

    @Nullable
    @Override
    public ScreenHandler createMenu(int syncId, PlayerInventory playerInventory, PlayerEntity player) {
        return new AetherMachineScreenHandler(syncId, playerInventory, this, propertyDelegate, kind);
    }

    /* ===== SidedInventory ===== */
    @Override
    public int[] getAvailableSlots(Direction side) {
        if (side == Direction.DOWN) return BOTTOM_SLOTS;
        if (side == Direction.UP) return TOP_SLOTS;
        return SIDE_SLOTS;
    }

    @Override
    public boolean canInsert(int slot, ItemStack stack, @Nullable Direction dir) {
        return slot == SLOT_IN_0 || slot == SLOT_IN_1 || slot == SLOT_IN_2 || slot == SLOT_FLUID_IO;
    }

    @Override
    public boolean canExtract(int slot, ItemStack stack, Direction dir) {
        return slot == SLOT_OUT_0 || slot == SLOT_OUT_1;
    }

    @Override
    public int size() {
        return items.size();
    }

    @Override
    public boolean isEmpty() {
        for (ItemStack s : items) {
            if (!s.isEmpty()) return false;
        }
        return true;
    }

    @Override
    public ItemStack getStack(int slot) {
        return items.get(slot);
    }

    @Override
    public ItemStack removeStack(int slot, int amount) {
        ItemStack res = Inventories.splitStack(items, slot, amount);
        if (!res.isEmpty()) markDirty();
        return res;
    }

    @Override
    public ItemStack removeStack(int slot) {
        ItemStack res = Inventories.removeStack(items, slot);
        if (!res.isEmpty()) markDirty();
        return res;
    }

    @Override
    public void setStack(int slot, ItemStack stack) {
        items.set(slot, stack);
        if (stack.getCount() > getMaxCountPerStack()) {
            stack.setCount(getMaxCountPerStack());
        }
        markDirty();
    }

    @Override
    public boolean canPlayerUse(PlayerEntity player) {
        return InventoryHelperCanUse(this, player);
    }

    private static boolean InventoryHelperCanUse(BlockEntity be, PlayerEntity player) {
        if (be.getWorld() == null || be.getWorld().getBlockEntity(be.getPos()) != be) {
            return false;
        }
        return player.squaredDistanceTo(
                be.getPos().getX() + 0.5, be.getPos().getY() + 0.5, be.getPos().getZ() + 0.5) <= 64.0;
    }

    @Override
    public void clear() {
        items.clear();
    }

    /* ===== NBT ===== */
    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        nbt.putString("MachineKind", kind.name());
        Inventories.writeNbt(nbt, items, registries);
        nbt.putLong("Energy", energy);
        nbt.putInt("Progress", progress);
        nbt.putInt("StatusCode", statusCode);
        nbt.putInt("BurnRemaining", burnRemaining);
        nbt.putInt("BurnTotal", burnTotal);
        nbt.putLong("ActiveGenRate", activeGenRate);
        nbt.putInt("TerraRadius", terraRadius);
        nbt.putInt("TerraCycleCount", terraCycleCount);
        nbt.putBoolean("DualRingAnnounced", dualRingAnnounced);
        nbt.putIntArray("SpectrumPermille", spectrumPermille);

        NbtCompound inTag = new NbtCompound();
        SingleVariantStorage.writeNbt(inputTank, FluidVariant.CODEC, inTag, registries);
        nbt.put("InputTank", inTag);

        NbtCompound outTag = new NbtCompound();
        SingleVariantStorage.writeNbt(outputTank, FluidVariant.CODEC, outTag, registries);
        nbt.put("OutputTank", outTag);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        if (nbt.contains("MachineKind")) {
            try {
                this.kind = AetherMachineKind.valueOf(nbt.getString("MachineKind"));
            } catch (IllegalArgumentException ignored) {
            }
        }
        items.clear();
        Inventories.readNbt(nbt, items, registries);
        energy = nbt.getLong("Energy");
        progress = nbt.getInt("Progress");
        statusCode = nbt.getInt("StatusCode");
        burnRemaining = nbt.getInt("BurnRemaining");
        burnTotal = nbt.getInt("BurnTotal");
        activeGenRate = nbt.getLong("ActiveGenRate");
        if (nbt.contains("TerraRadius")) terraRadius = Math.max(6, Math.min(64, nbt.getInt("TerraRadius")));
        terraCycleCount = nbt.getInt("TerraCycleCount");
        dualRingAnnounced = nbt.getBoolean("DualRingAnnounced");
        int[] savedSpec = nbt.getIntArray("SpectrumPermille");
        if (savedSpec.length == spectrumPermille.length) {
            System.arraycopy(savedSpec, 0, spectrumPermille, 0, spectrumPermille.length);
        }
        SingleVariantStorage.readNbt(inputTank, FluidVariant.CODEC, FluidVariant::blank,
                nbt.getCompound("InputTank"), registries);
        SingleVariantStorage.readNbt(outputTank, FluidVariant.CODEC, FluidVariant::blank,
                nbt.getCompound("OutputTank"), registries);
    }
}
