package com.annihilation.Block.Machines.Entity;

import com.annihilation.Block.Machines.MachineKind;
import com.annihilation.Block.ScreenHandler.SimpleMachineScreenHandler;
import com.annihilation.Block.data.SimpleMachineData;
import com.annihilation.inventory.ImplementedInventory;
import com.annihilation.recipe.MachineRecipeInput;
import com.annihilation.recipe.MachineRecipeView;
import com.annihilation.recipe.ModRecipeType;
import com.annihilation.recipe.RecipeSlotMatcher;
import net.fabricmc.fabric.api.screenhandler.v1.ExtendedScreenHandlerFactory;
import net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.fabricmc.fabric.api.transfer.v1.transaction.base.SnapshotParticipant;
import net.minecraft.recipe.Recipe;
import net.minecraft.util.math.Direction;
import org.jetbrains.annotations.Nullable;
import team.reborn.energy.api.EnergyStorage;
import team.reborn.energy.api.EnergyStorageUtil;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.inventory.Inventories;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.recipe.RecipeEntry;
import net.minecraft.recipe.RecipeType;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.collection.DefaultedList;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

public class SimpleMachineBlockEntity extends BlockEntity
        implements ImplementedInventory, ExtendedScreenHandlerFactory<SimpleMachineData>, EnergyStorage {

    private final MachineKind kind;
    private final DefaultedList<ItemStack> items;
    private final int[] progresses;
    private long energy;

    public SimpleMachineBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state, MachineKind kind) {
        super(type, pos, state);
        this.kind = kind;
        this.items = DefaultedList.ofSize(kind.slotCount(), ItemStack.EMPTY);
        this.progresses = new int[kind.inputGroups().size()];
    }

    public MachineKind kind() {
        return kind;
    }

    public long getEnergy() {
        return energy;
    }

    public int getProgress() {
        return getProgress(0);
    }

    public int getProgress(int lane) {
        return lane >= 0 && lane < progresses.length ? progresses[lane] : 0;
    }

    public int getMaxProgress() {
        return switch (kind) {
            case CENTRIFUGE -> 200;
            case FUEL_ASSEMBLER -> 100;
            case CRUSHER_MK1, CRUSHER_MK2, CRUSHER_MK3, CRUSHER_MK4, CRUSHER_MK5 -> 80;
            case ALLOY_SMELTER_MK1, ALLOY_SMELTER_MK2, ALLOY_SMELTER_MK3, ALLOY_SMELTER_MK4, ALLOY_SMELTER_MK5 -> 200;
            case PLATE_PRESS_MK1, PLATE_PRESS_MK2, PLATE_PRESS_MK3, PLATE_PRESS_MK4, PLATE_PRESS_MK5 -> 40;
            case COIL_FORMER_MK1, COIL_FORMER_MK2, COIL_FORMER_MK3, COIL_FORMER_MK4, COIL_FORMER_MK5 -> 60;
            case ELECTRIC_FURNACE_MK1 -> 100;
            case ELECTRIC_FURNACE_MK2 -> 50;
            case ELECTRIC_FURNACE_MK3 -> 25;
            case ELECTRIC_FURNACE_MK4 -> 10;
            case ELECTRIC_FURNACE_MK5 -> 1;
            case GEAR_CUTTER_MK1, GEAR_CUTTER_MK2, GEAR_CUTTER_MK3, GEAR_CUTTER_MK4, GEAR_CUTTER_MK5 -> 80;
        };
    }

    @Override
    public long getAmount() {
        return energy;
    }

    @Override
    public long getCapacity() {
        return kind.capacity();
    }

    private final SnapshotParticipant<Long> energySnapshot = new SnapshotParticipant<>() {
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
    public long insert(long maxAmount, TransactionContext transaction) {
        if (maxAmount <= 0) {
            return 0;
        }
        long inserted = Math.min(maxAmount, getCapacity() - energy);
        if (inserted <= 0) {
            return 0;
        }
        energySnapshot.updateSnapshots(transaction);
        energy += inserted;
        return inserted;
    }

    private boolean isOutputSlot(int slot) {
        return kind.outputSlots().contains(slot);
    }

    @Override
    public boolean canInsert(int slot, ItemStack stack, @Nullable Direction side) {
        return !isOutputSlot(slot);
    }

    @Override
    public boolean canExtract(int slot, ItemStack stack, Direction side) {
        return isOutputSlot(slot);
    }

    @Override
    public boolean supportsExtraction() {
        return false;
    }

    @Override
    public long extract(long maxAmount, TransactionContext transaction) {
        return 0;
    }

    @Override
    public DefaultedList<ItemStack> getItems() {
        return items;
    }

    @Override
    public Text getDisplayName() {
        return Text.translatable("block.annihilation." + kind.id());
    }

    @Override
    public ScreenHandler createMenu(int syncId, PlayerInventory playerInventory, PlayerEntity player) {
        return new SimpleMachineScreenHandler(syncId, playerInventory, this);
    }

    @Override
    public SimpleMachineData getScreenOpeningData(ServerPlayerEntity player) {
        return new SimpleMachineData(kind.id(), pos);
    }

    public void tick(World world, BlockPos pos, BlockState state) {
        if (world.isClient()) {
            return;
        }
        pullEnergy(world, pos);
        int cost = kind.energyPerTick();
        boolean dirty = false;

        boolean active = false;
        for (int lane = 0; lane < kind.inputGroups().size(); lane++) {
            List<Integer> group = kind.inputGroups().get(lane);
            int outputSlot = kind.outputSlots().get(lane);
            Job job = recipeJob(world, group, outputSlot);
            if (job == null) {
                if (progresses[lane] != 0) {
                    progresses[lane] = 0;
                    dirty = true;
                }
                continue;
            }
            if (energy < cost) {
                continue;
            }
            energy -= cost;
            progresses[lane]++;
            active = true;
            if (progresses[lane] >= getMaxProgress()) {
                process(job);
                progresses[lane] = 0;
            }
            dirty = true;
        }

        if (active && world.getTime() % 50 == 0) {
            net.minecraft.sound.SoundEvent snd = switch (kind) {
                case PLATE_PRESS_MK1, PLATE_PRESS_MK2, PLATE_PRESS_MK3, PLATE_PRESS_MK4, PLATE_PRESS_MK5,
                     CRUSHER_MK1, CRUSHER_MK2, CRUSHER_MK3, CRUSHER_MK4, CRUSHER_MK5,
                     GEAR_CUTTER_MK1, GEAR_CUTTER_MK2, GEAR_CUTTER_MK3, GEAR_CUTTER_MK4, GEAR_CUTTER_MK5 ->
                        com.annihilation.aether.registry.AetherSounds.MACHINE_PRESS_THUMP;
                default -> com.annihilation.aether.registry.AetherSounds.MACHINE_ELECTROLYZER_HUM;
            };
            world.playSound(null, pos, snd, net.minecraft.sound.SoundCategory.BLOCKS, 0.18f, 0.95f + world.random.nextFloat() * 0.1f);
        }

        if (dirty) {
            markDirty();
        }
    }

    private record Job(int outputSlot, ItemStack result, List<Integer> inputSlots, List<Integer> counts) {
    }

    private void pullEnergy(World world, BlockPos pos) {
        long need = getCapacity() - energy;
        if (need <= 0) {
            return;
        }
        for (Direction direction : Direction.values()) {
            EnergyStorage source = EnergyStorage.SIDED.find(world, pos.offset(direction), direction.getOpposite());
            if (source == null || source == this || !source.supportsExtraction()) {
                continue;
            }
            try (Transaction transaction = Transaction.openOuter()) {
                long moved = EnergyStorageUtil.move(source, this, need, transaction);
                if (moved > 0) {
                    transaction.commit();
                    need -= moved;
                }
            }
            if (need <= 0) {
                return;
            }
        }
    }

    private Job recipeJob(World world, List<Integer> inputSlots, int outputSlot) {
        RecipeType<?> type = ModRecipeType.typeFor(kind);
        if (type == null) {
            return null;
        }
        List<ItemStack> stacks = new ArrayList<>(inputSlots.size());
        for (int slot : inputSlots) {
            stacks.add(getStack(slot));
        }
        Optional<RecipeEntry<?>> found = ((net.minecraft.recipe.RecipeManager) world.getRecipeManager())
                .getFirstMatch((RecipeType) type, new MachineRecipeInput(stacks), world);
        if (found.isEmpty()) {
            if (isElectricFurnace() && !inputSlots.isEmpty()) {
                ItemStack input = getStack(inputSlots.get(0));
                if (!input.isEmpty()) {
                    // 热敏生物/熵变相（木 / 生 / 凋）误入高温电炉：100% 热变性碳化为废灰！
                    if (input.getItem() instanceof com.annihilation.aether.item.ElementMaterialItem em
                            && em.element().isThermallyLabile()
                            && em.grade() != com.annihilation.aether.core.PurityGrade.EIGEN) {
                        ItemStack ash = new ItemStack(com.annihilation.aether.registry.AetherItems.CARBON_ASH_SLAG, 1);
                        ItemStack output = getStack(outputSlot);
                        if (output.isEmpty()
                                || (output.isOf(ash.getItem())
                                && output.getCount() + ash.getCount() <= output.getMaxCount())) {
                            return new Job(outputSlot, ash, List.of(inputSlots.get(0)), List.of(1));
                        }
                    }
                    net.minecraft.recipe.input.SingleStackRecipeInput smeltInput =
                            new net.minecraft.recipe.input.SingleStackRecipeInput(input);
                    Optional<net.minecraft.recipe.RecipeEntry<net.minecraft.recipe.SmeltingRecipe>> smelt =
                            ((net.minecraft.recipe.RecipeManager) world.getRecipeManager())
                                    .getFirstMatch(net.minecraft.recipe.RecipeType.SMELTING, smeltInput, world);
                    if (smelt.isPresent()) {
                        ItemStack result = smelt.get().value().craft(smeltInput, world.getRegistryManager());
                        if (!result.isEmpty()) {
                            ItemStack output = getStack(outputSlot);
                            if (output.isEmpty()
                                    || (output.isOf(result.getItem())
                                    && output.getCount() + result.getCount() <= output.getMaxCount())) {
                                return new Job(outputSlot, result, List.of(inputSlots.get(0)), List.of(1));
                            }
                        }
                    }
                }
            }
            return null;
        }
        MachineRecipeView recipe = (MachineRecipeView) found.get().value();
        ItemStack result = recipe.output().copy();
        if (result.isEmpty()) {
            return null;
        }
        ItemStack output = getStack(outputSlot);
        if (!output.isEmpty()
                && (!output.isOf(result.getItem()) || output.getCount() + result.getCount() > output.getMaxCount())) {
            return null;
        }
        // 离心机副产槽 [O2] 空间预检，确保贫铀与空钢瓶稳定落槽不丢失
        if (kind == MachineKind.CENTRIFUGE && !inputSlots.isEmpty()) {
            ItemStack byp = centrifugeByproductFor(getStack(inputSlots.get(0)));
            if (!byp.isEmpty()) {
                ItemStack slot2 = getStack(2);
                if (!slot2.isEmpty()
                        && (!slot2.isOf(byp.getItem()) || slot2.getCount() + byp.getCount() > slot2.getMaxCount())) {
                    return null;
                }
            }
        }
        List<Integer> matchedCounts;
        if (found.get().value() instanceof Recipe<?> rawRecipe && inputSlots.size() > 1) {
            int[] deductions = RecipeSlotMatcher.matchSlotDeductions(
                    rawRecipe.getIngredients(), recipe.counts(), new MachineRecipeInput(stacks));
            if (deductions == null) {
                return null;
            }
            matchedCounts = new ArrayList<>(deductions.length);
            for (int d : deductions) {
                matchedCounts.add(d);
            }
        } else {
            matchedCounts = recipe.counts();
        }
        return new Job(outputSlot, result, inputSlots, matchedCounts);
    }

    private static ItemStack centrifugeByproductFor(ItemStack input) {
        if (input.isEmpty()) return ItemStack.EMPTY;
        if (input.isOf(com.annihilation.registry.ModItems.URANIUM_DUST)) {
            return new ItemStack(com.annihilation.registry.ModItems.DEPLETED_URANIUM, 1);
        }
        if (input.isOf(com.annihilation.aether.registry.AetherItems.UF6_GAS_CELL)) {
            return new ItemStack(com.annihilation.aether.registry.AetherItems.EMPTY_GAS_CELL, 1);
        }
        return ItemStack.EMPTY;
    }

    private boolean isElectricFurnace() {
        return switch (kind) {
            case ELECTRIC_FURNACE_MK1, ELECTRIC_FURNACE_MK2, ELECTRIC_FURNACE_MK3,
                    ELECTRIC_FURNACE_MK4, ELECTRIC_FURNACE_MK5 -> true;
            default -> false;
        };
    }

    private void process(Job job) {
        ItemStack primaryInputSnapshot = job.inputSlots().isEmpty()
                ? ItemStack.EMPTY
                : getStack(job.inputSlots().get(0)).copy();

        for (int i = 0; i < job.inputSlots().size(); i++) {
            int slot = job.inputSlots().get(i);
            int count = i < job.counts().size() ? job.counts().get(i) : 0;
            if (count <= 0) {
                continue;
            }
            ItemStack stack = getStack(slot);
            stack.decrement(count);
            if (stack.isEmpty()) {
                setStack(slot, ItemStack.EMPTY);
            }
        }
        ItemStack output = getStack(job.outputSlot());
        if (output.isEmpty()) {
            setStack(job.outputSlot(), job.result().copy());
        } else {
            output.increment(job.result().getCount());
        }
        if (kind == MachineKind.CENTRIFUGE) {
            ItemStack byproduct = centrifugeByproductFor(primaryInputSnapshot);
            if (!byproduct.isEmpty()) {
                ItemStack slot2 = getStack(2);
                if (slot2.isEmpty()) {
                    setStack(2, byproduct);
                } else if (slot2.isOf(byproduct.getItem())
                        && slot2.getCount() + byproduct.getCount() <= slot2.getMaxCount()) {
                    slot2.increment(byproduct.getCount());
                }
            }
        }
        markDirty();
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        Inventories.writeNbt(nbt, items, registries);
        nbt.putLong("Energy", energy);
        nbt.putIntArray("Progress", progresses);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        items.clear();
        Inventories.readNbt(nbt, items, registries);
        energy = nbt.getLong("Energy");
        int[] saved = nbt.getIntArray("Progress");
        for (int i = 0; i < Math.min(saved.length, progresses.length); i++) {
            progresses[i] = saved[i];
        }
    }

    @Override
    public void markDirty() {
        super.markDirty();
    }

    @Override
    public boolean canPlayerUse(PlayerEntity player) {
        return player.getWorld().getBlockEntity(pos) == this
                && player.squaredDistanceTo(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5) <= 64.0;
    }
}
