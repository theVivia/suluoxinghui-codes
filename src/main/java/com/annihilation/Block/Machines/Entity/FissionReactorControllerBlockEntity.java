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
import net.minecraft.world.World;

public class FissionReactorControllerBlockEntity extends BlockEntity
        implements ExtendedScreenHandlerFactory<FissionReactorData> {

    public static final int FUEL_TICKS = 30_000;
    public static final int ENERGY_PER_TICK = 2_000;
    public static final int HEAT_PER_TICK = 4;
    public static final int MAX_HEAT = 10_000;
    public static final int COOLANT_INTERVAL = 375;
    public static final int COOLANT_HEAT = 1_500;
    public static final int SCAN_INTERVAL = 100;

    private boolean formed;
    private String error = "未扫描";
    private int scanCooldown;
    private int heat;
    private int burnTicks;
    private boolean pendingWaste;
    private boolean emergencyStopped;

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
        markDirty();
    }

    public int getHeat() {
        return heat;
    }

    public int getBurnTicks() {
        return burnTicks;
    }

    public boolean isEmergencyStopped() {
        return emergencyStopped;
    }

    public boolean isFormed() {
        return formed;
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

        if (coolingCooldown-- <= 0) {
            coolingCooldown = COOLANT_INTERVAL;
            tryCoolant();
        }

        if (emergencyStopped) {
            return;
        }

        if (pendingWaste) {
            if (wastePort == null || !wastePort.insertWaste(new ItemStack(ModItems.SPENT_FUEL_ROD))) {
                return;
            }
            pendingWaste = false;
        }

        if (burnTicks <= 0) {
            if (fuelPort == null) {
                return;
            }
            ItemStack fuel = fuelPort.extractFuelRod();
            if (fuel.isEmpty()) {
                return;
            }
            burnTicks = FUEL_TICKS;
        }

        if (heat >= MAX_HEAT) {
            heat = MAX_HEAT;
            markDirty();
            return;
        }

        burnTicks--;
        heat += HEAT_PER_TICK;
        if (energyPort != null) {
            energyPort.addEnergy(ENERGY_PER_TICK);
        }

        if (burnTicks == 0) {
            if (wastePort != null && wastePort.insertWaste(new ItemStack(ModItems.SPENT_FUEL_ROD))) {
                pendingWaste = false;
            } else {
                pendingWaste = true;
            }
        }

        markDirty();
    }

    private void tryCoolant() {
        if (heat <= 0 || coolantPort == null) {
            return;
        }
        long pulse = FluidConstants.BUCKET / 10;
        if (coolantPort.storage.amount < pulse) {
            return;
        }
        try (Transaction transaction = Transaction.openOuter()) {
            long moved = coolantPort.storage.extract(FluidVariant.of(net.minecraft.fluid.Fluids.WATER), pulse, transaction);
            if (moved == pulse) {
                transaction.commit();
                heat = Math.max(0, heat - COOLANT_HEAT);
                markDirty();
            }
        }
    }

    private void validate(World world) {
        BlockPos origin = pos.add(-8, -8, -15);
        ReactorItemPortBlockEntity foundFuel = null;
        ReactorItemPortBlockEntity foundWaste = null;
        ReactorEnergyPortBlockEntity foundEnergy = null;
        CoolantPortBlockEntity foundCoolant = null;
        String problem = null;

        for (int x = 0; x <= 15 && problem == null; x++) {
            for (int y = 0; y <= 19 && problem == null; y++) {
                for (int z = 0; z <= 15; z++) {
                    boolean cutCorner = (x <= 1 || x >= 14) && (z <= 1 || z >= 14);
                    if (cutCorner) {
                        continue;
                    }
                    boolean shell = x == 0 || x == 15 || y == 0 || y == 19 || z == 0 || z == 15;
                    if (!shell) {
                        continue;
                    }
                    BlockPos p = origin.add(x, y, z);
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
        return (emergencyStopped ? "紧急停堆 | " : "") + error + " | 热量 " + heat + "/" + MAX_HEAT + " | 燃料 " + burnTicks;
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        nbt.putBoolean("Formed", formed);
        nbt.putString("Error", error);
        nbt.putInt("Heat", heat);
        nbt.putInt("BurnTicks", burnTicks);
        nbt.putBoolean("PendingWaste", pendingWaste);
        nbt.putBoolean("EmergencyStopped", emergencyStopped);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        formed = nbt.getBoolean("Formed");
        error = nbt.getString("Error");
        heat = nbt.getInt("Heat");
        burnTicks = nbt.getInt("BurnTicks");
        pendingWaste = nbt.getBoolean("PendingWaste");
        emergencyStopped = nbt.getBoolean("EmergencyStopped");
    }
}
