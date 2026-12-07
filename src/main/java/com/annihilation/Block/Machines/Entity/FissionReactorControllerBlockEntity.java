package com.annihilation.Block.Machines.Entity;

import com.annihilation.registry.ModBlocks;
import com.annihilation.registry.ModBlockEntities;
import com.annihilation.registry.ModItems;
import com.annihilation.Block.ScreenHandler.FissionReactorControllerScreenHandler;
import com.annihilation.Block.data.FissionReactorData;
import net.fabricmc.fabric.api.screenhandler.v1.ExtendedScreenHandlerFactory;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;

public class FissionReactorControllerBlockEntity extends BlockEntity
        implements ExtendedScreenHandlerFactory<FissionReactorData> {

    public static final int FUEL_TICKS = 30_000;
    public static final int ENERGY_PER_TICK = 12_000;
    public static final int HEAT_PER_TICK = 4;
    public static final int MAX_HEAT = 10_000;
    public static final int COOLANT_INTERVAL = 1;
    public static final int COOLANT_HEAT = 1_500;
    private static final long COOLANT_DROPLETS_PER_TICK = FluidConstants.BUCKET / 1000;
    private static final int COOLANT_HEAT_PER_TICK = 32;
    public static final int SCAN_INTERVAL = 100;

    private boolean formed;
    private String error = "未扫描";
    private int scanCooldown;
    private int heat;
    private int burnTicks;
    private int burnTotalTicks = FUEL_TICKS;
    private int wastePerFuel = 1;
    private int energyPerTick = ENERGY_PER_TICK;
    private int heatPerTick = HEAT_PER_TICK;
    private boolean pendingWaste;
    private int pendingWasteCount = 1;
    private boolean emergencyStopped;
    private boolean aetherSupercooled;

    private ReactorItemPortBlockEntity fuelPort;
    private ReactorItemPortBlockEntity wastePort;
    private ReactorEnergyPortBlockEntity energyPort;
    private CoolantPortBlockEntity coolantPort;
    private int coolingCooldown;

    public FissionReactorControllerBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.FISSION_REACTOR_CONTROLLER_BLOCK_ENTITY, pos, state);
    }

    public void requestScan() {
        scanCooldown = 0;
    }

    public void toggleEmergencyStop() {
        emergencyStopped = !emergencyStopped;
        if (emergencyStopped) {
            burnTicks = 0;
            burnTotalTicks = FUEL_TICKS;
            energyPerTick = ENERGY_PER_TICK;
            heatPerTick = HEAT_PER_TICK;
            wastePerFuel = 1;
        }
        markDirty();
    }

    public int getHeat() {
        return heat;
    }

    public int getBurnTicks() {
        return burnTicks;
    }

    public int getBurnTotalTicks() {
        return burnTotalTicks;
    }

    public int getEnergyPerTick() {
        return energyPerTick;
    }

    public boolean isEmergencyStopped() {
        return emergencyStopped;
    }

    public boolean isFormed() {
        return formed;
    }

    public String getError() {
        return error == null ? "正常" : error;
    }

    public boolean isAetherSupercooled() {
        return aetherSupercooled;
    }

    @Override
    public Text getDisplayName() {
        return Text.translatable("block.annihilation.fission_reactor_controller");
    }

    @Override
    public ScreenHandler createMenu(int syncId, PlayerInventory inventory, PlayerEntity player) {
        return new FissionReactorControllerScreenHandler(syncId, inventory, this);
    }

    @Override
    public FissionReactorData getScreenOpeningData(ServerPlayerEntity player) {
        return new FissionReactorData(pos);
    }

    public void tick(World world, BlockPos pos, BlockState state) {
        if (world.isClient()) {
            return;
        }

        if (scanCooldown-- <= 0) {
            scanCooldown = SCAN_INTERVAL;
            validate(world);
        }

        if (!formed) {
            return;
        }

        tryCoolant();

        if (emergencyStopped) {
            return;
        }

        if (pendingWaste) {
            if (wastePort == null || !wastePort.insertWaste(
                    new ItemStack(ModItems.SPENT_FUEL_ROD, pendingWasteCount))) {
                return;
            }
            pendingWaste = false;
            pendingWasteCount = 1;
        }

        if (burnTicks <= 0) {
            if (fuelPort == null) {
                return;
            }
            ItemStack fuel = fuelPort.extractFuelRod();
            if (fuel.isEmpty()) {
                return;
            }
            if (fuel.isOf(ModItems.SIX_FUEL_ROD)) {
                burnTicks = FUEL_TICKS * 2;
                burnTotalTicks = burnTicks;
                wastePerFuel = 6;
                energyPerTick = ENERGY_PER_TICK * 6;
                heatPerTick = HEAT_PER_TICK * 8;
            } else {
                burnTicks = FUEL_TICKS;
                burnTotalTicks = FUEL_TICKS;
                wastePerFuel = 1;
                energyPerTick = ENERGY_PER_TICK;
                heatPerTick = HEAT_PER_TICK;
            }
        }

        if (heat >= MAX_HEAT) {
            float fuelPercent = Math.max(0.0f, Math.min(1.0f, (float) burnTicks / burnTotalTicks)) * 100.0f;
            int explosionRadius = 500;
            float poisonRadius = fuelPercent * 10.0f;
            BlockPos center = pos.toImmutable();

            // 先销毁自身控制器，杜绝后续 tick 重复触发熔毁
            this.formed = false;
            this.heat = 0;
            this.burnTicks = 0;
            world.setBlockState(center, net.minecraft.block.Blocks.AIR.getDefaultState(), 2);

            if (world instanceof net.minecraft.server.world.ServerWorld serverWorld) {
                com.annihilation.Block.Machines.ReactorSphereClearScheduler.detonateAndSchedule(
                        serverWorld, center, explosionRadius, 100.0f);
                com.annihilation.Block.Machines.ReactorPoisonScheduler.schedule(
                        serverWorld, center, poisonRadius);
            }
            return;
        }

        burnTicks--;
        heat += heatPerTick;
        if (energyPort != null) {
            double factor = 0.5 + Math.min(1.0, (double) heat / MAX_HEAT);
            double aetherBoost = aetherSupercooled ? 2.0 : 1.0;
            energyPort.addEnergy(Math.round(energyPerTick * factor * aetherBoost));
        }

        if (burnTicks == 0) {
            pendingWasteCount = wastePerFuel;
            if (wastePort != null && wastePort.insertWaste(
                    new ItemStack(ModItems.SPENT_FUEL_ROD, wastePerFuel))) {
                pendingWaste = false;
                pendingWasteCount = 1;
            } else {
                pendingWaste = true;
            }
        }

        markDirty();
    }

    private void tryCoolant() {
        aetherSupercooled = false;
        if (coolantPort == null) {
            return;
        }
        long pulse = COOLANT_DROPLETS_PER_TICK;
        if (coolantPort.storage.amount < pulse) {
            return;
        }
        FluidVariant coolant = coolantPort.storage.getResource();
        if (coolant.isBlank()) {
            return;
        }
        boolean isAether = coolant.isOf(com.annihilation.aether.registry.AetherFluids.LIQUID_AETHER);
        if (heat <= 0 && (!isAether || burnTicks <= 0)) {
            return;
        }
        try (Transaction transaction = Transaction.openOuter()) {
            long moved = coolantPort.storage.extract(coolant, pulse, transaction);
            if (moved == pulse) {
                transaction.commit();
                if (isAether) {
                    // 深度联动：通入液态以太实现 2× 超级散热（64/t）与 2× 裂变发电超频！
                    aetherSupercooled = true;
                    heat = Math.max(0, heat - COOLANT_HEAT_PER_TICK * 2);
                } else {
                    boolean processed = coolant.isOf(com.annihilation.registry.ModFluids.COOLANT);
                    heat = Math.max(0, heat - (processed ? COOLANT_HEAT_PER_TICK : 4));
                }
                markDirty();
            }
        }
    }

    private void validate(World world) {
        Direction facing = world.getBlockState(pos).get(com.annihilation.Block.Machines.FissionReactorControllerBlock.FACING);
        ReactorItemPortBlockEntity foundFuel = null;
        ReactorItemPortBlockEntity foundWaste = null;
        ReactorEnergyPortBlockEntity foundEnergy = null;
        CoolantPortBlockEntity foundCoolant = null;
        String problem = null;

        for (int y = 0; y <= 2 && problem == null; y++) {
            for (int x = 0; x <= 2 && problem == null; x++) {
                for (int z = 0; z <= 2; z++) {
                    boolean shell = x == 0 || x == 2 || y == 0 || y == 2 || z == 0 || z == 2;
                    if (!shell) {
                        continue;
                    }
                    BlockPos p = com.annihilation.Block.Machines.FissionReactorBuilder.toWorld(pos, facing, x, y, z);
                    if (p.equals(pos)) {
                        continue;
                    }
                    BlockState state = world.getBlockState(p);
                    if (state.isOf(ModBlocks.REACTOR_FUEL_PORT)) {
                        if (world.getBlockEntity(p) instanceof ReactorItemPortBlockEntity port) {
                            foundFuel = port;
                        }
                    } else if (state.isOf(ModBlocks.REACTOR_WASTE_PORT)) {
                        if (world.getBlockEntity(p) instanceof ReactorItemPortBlockEntity port) {
                            foundWaste = port;
                        }
                    } else if (state.isOf(ModBlocks.REACTOR_ENERGY_PORT)) {
                        if (world.getBlockEntity(p) instanceof ReactorEnergyPortBlockEntity port) {
                            foundEnergy = port;
                        }
                    } else if (state.isOf(ModBlocks.COOLANT_PORT)) {
                        if (world.getBlockEntity(p) instanceof CoolantPortBlockEntity port) {
                            foundCoolant = port;
                        }
                    } else if (!state.isOf(ModBlocks.REACTOR_CASING)) {
                        problem = "外壳缺失/错误 @" + p.toShortString();
                        break;
                    }
                }
            }
        }

        if (problem == null && foundFuel == null) {
            problem = "缺少燃料输入口";
        }
        if (problem == null && foundWaste == null) {
            problem = "缺少乏燃料输出口";
        }
        if (problem == null && foundEnergy == null) {
            problem = "缺少能量输出口";
        }

        formed = problem == null;
        error = problem == null ? "已成形" : problem;
        fuelPort = foundFuel;
        wastePort = foundWaste;
        energyPort = foundEnergy;
        coolantPort = foundCoolant;
        markDirty();
    }

    public String statusText() {
        return (emergencyStopped ? "紧急停堆 | " : "")
                + (aetherSupercooled ? "以太超频 2× | " : "")
                + error + " | 热量 " + heat + "/" + MAX_HEAT + " | 燃料 " + burnTicks;
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        nbt.putBoolean("Formed", formed);
        nbt.putString("Error", error);
        nbt.putInt("Heat", heat);
        nbt.putInt("BurnTicks", burnTicks);
        nbt.putInt("BurnTotalTicks", burnTotalTicks);
        nbt.putInt("WastePerFuel", wastePerFuel);
        nbt.putInt("EnergyPerTick", energyPerTick);
        nbt.putInt("HeatPerTick", heatPerTick);
        nbt.putBoolean("PendingWaste", pendingWaste);
        nbt.putInt("PendingWasteCount", pendingWasteCount);
        nbt.putBoolean("EmergencyStopped", emergencyStopped);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        formed = nbt.getBoolean("Formed");
        error = nbt.getString("Error");
        heat = nbt.getInt("Heat");
        burnTicks = nbt.getInt("BurnTicks");
        burnTotalTicks = nbt.contains("BurnTotalTicks") ? nbt.getInt("BurnTotalTicks") : FUEL_TICKS;
        wastePerFuel = nbt.contains("WastePerFuel") ? nbt.getInt("WastePerFuel") : 1;
        energyPerTick = nbt.contains("EnergyPerTick") ? nbt.getInt("EnergyPerTick") : ENERGY_PER_TICK;
        heatPerTick = nbt.contains("HeatPerTick") ? nbt.getInt("HeatPerTick") : HEAT_PER_TICK;
        pendingWaste = nbt.getBoolean("PendingWaste");
        pendingWasteCount = nbt.contains("PendingWasteCount") ? nbt.getInt("PendingWasteCount") : 1;
        emergencyStopped = nbt.getBoolean("EmergencyStopped");
    }
}
