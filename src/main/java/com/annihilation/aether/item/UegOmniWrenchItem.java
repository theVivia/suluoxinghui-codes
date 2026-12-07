package com.annihilation.aether.item;

import com.annihilation.Annihilation;
import com.annihilation.Block.Machines.Entity.CoolantPortBlockEntity;
import com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity;
import com.annihilation.Block.Machines.Entity.FissionReactorControllerBlockEntity;
import com.annihilation.Block.Machines.Entity.FurnaceGeneratorBlockEntity;
import com.annihilation.Block.Machines.Entity.InfiniteCoolantBlockEntity;
import com.annihilation.Block.Machines.Entity.InfiniteEnergyBlockEntity;
import com.annihilation.Block.Machines.Entity.InfiniteWaterBlockEntity;
import com.annihilation.Block.Machines.Entity.PipeBlockEntity;
import com.annihilation.Block.Machines.Entity.ReactorEnergyPortBlockEntity;
import com.annihilation.Block.Machines.Entity.ReactorItemPortBlockEntity;
import com.annihilation.Block.Machines.Entity.SimpleMachineBlockEntity;
import com.annihilation.Block.Machines.PipeBlock;
import com.annihilation.aether.block.InfiniteAetherBlockEntity;
import com.annihilation.aether.block.SanctumCoreBlock;
import com.annihilation.aether.block.UegChargingDockBlockEntity;
import com.annihilation.aether.machine.AetherMachineBlockEntity;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.wire.UegPowerPylonBlockEntity;
import com.annihilation.aether.wire.UegRelayPostBlockEntity;
import com.annihilation.aether.wire.UegWirelessPowerHubBlockEntity;
import com.annihilation.aether.wire.WireInteractions;
import com.annihilation.aether.wire.WireNetworkState;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.storage.base.SingleVariantStorage;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.NbtComponent;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.ItemUsageContext;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.Registries;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.state.property.DirectionProperty;
import net.minecraft.state.property.Properties;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.Identifier;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.ItemScatterer;
import net.minecraft.util.TypedActionResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;

/**
 * UEG 多功能工程调试拆解器（三模式工业全能扳手）：
 * - 模式 0 [快拆 / 旋转 DISMANTLE]：
 *     · 潜行右键任意 annihilation 模组方块 -> 一键无损秒拆回收进背包（自动掉出内部物品并退还相连架空线圈，保护唯一遗迹锚点）；
 *     · 普通右键带朝向方块 -> 顺时针旋转朝向；
 *     · 普通右键管道 -> 切换点击面模式 [AUTO -> EXTRACT -> DISABLED]。
 * - 模式 1 [深度遥测 INSPECT]：
 *     · 右键任意机器/管道/中继塔/裂变堆/充能底座/无尽源 -> 打印完整底层电量、流体、进度、电网与裂变成形诊断报告。
 * - 模式 2 [维护 / 清罐 / 断线 MAINTAIN]：
 *     · 右键流体机器/冷却液口/流体管 -> 清空残留流体防串液；
 *     · 右键裂变控制器 -> 强制重扫多方块结构；
 *     · 右键充能底座 -> 立即弹出充能物品；
 *     · 右键已连线电力节点 -> 一键拆除该节点全部架空导线并原数退还线圈。
 */
public class UegOmniWrenchItem extends Item implements WireInteractions.UegOmniWrenchMarker {

    public static final int MODE_DISMANTLE = 0;
    public static final int MODE_INSPECT = 1;
    public static final int MODE_MAINTAIN = 2;

    public UegOmniWrenchItem(Settings settings) {
        super(settings.maxCount(1));
    }

    public static void initInteractionHook() {
        WireInteractions.setWrenchHandler(UegOmniWrenchItem::handleInteract);
    }

    public static int getMode(ItemStack stack) {
        NbtComponent comp = stack.get(DataComponentTypes.CUSTOM_DATA);
        if (comp == null) return MODE_DISMANTLE;
        int m = comp.copyNbt().getInt("WrenchMode");
        return (m >= 0 && m <= 2) ? m : MODE_DISMANTLE;
    }

    public static int cycleMode(ItemStack stack) {
        int next = (getMode(stack) + 1) % 3;
        NbtComponent.set(DataComponentTypes.CUSTOM_DATA, stack, tag -> tag.putInt("WrenchMode", next));
        return next;
    }

    public static String modeLabel(int mode) {
        return switch (mode) {
            case MODE_INSPECT -> "深度遥测 (INSPECT)";
            case MODE_MAINTAIN -> "维护清罐/断线 (MAINTAIN)";
            default -> "快拆/旋转 (DISMANTLE)";
        };
    }

    public static Formatting modeColor(int mode) {
        return switch (mode) {
            case MODE_INSPECT -> Formatting.AQUA;
            case MODE_MAINTAIN -> Formatting.GOLD;
            default -> Formatting.GREEN;
        };
    }

    @Override
    public TypedActionResult<ItemStack> use(World world, PlayerEntity user, Hand hand) {
        ItemStack stack = user.getStackInHand(hand);
        if (user.isSneaking()) {
            if (!world.isClient()) {
                int next = cycleMode(stack);
                world.playSound(null, user.getBlockPos(), AetherSounds.UI_CLICK_BLIP, SoundCategory.PLAYERS, 0.75f, 1.15f + next * 0.15f);
                user.sendMessage(Text.literal("🔧 UEG 多功能工程调试拆解器 → 模式切换：" + modeLabel(next))
                        .formatted(modeColor(next), Formatting.BOLD), true);
            }
            return TypedActionResult.success(stack, world.isClient());
        }
        return TypedActionResult.pass(stack);
    }

    @Override
    public ActionResult useOnBlock(ItemUsageContext context) {
        PlayerEntity player = context.getPlayer();
        if (player == null) return ActionResult.PASS;
        return handleInteract(context.getStack(), context.getWorld(), context.getBlockPos(),
                player, context.getHand(), context.getSide()).toActionResult();
    }

    public static ItemActionResult handleInteract(ItemStack stack, World world, BlockPos pos,
                                                  PlayerEntity player, Hand hand, Direction side) {
        if (world.isClient()) {
            return ItemActionResult.SUCCESS;
        }
        if (!(world instanceof ServerWorld sw)) {
            return ItemActionResult.CONSUME;
        }
        BlockState state = sw.getBlockState(pos);
        int mode = getMode(stack);

        if (mode == MODE_INSPECT) {
            inspectBlock(sw, pos, state, player);
            return ItemActionResult.CONSUME;
        }
        if (mode == MODE_MAINTAIN) {
            maintainBlock(sw, pos, state, player);
            return ItemActionResult.CONSUME;
        }

        // MODE_DISMANTLE: 潜行右键一键无损秒拆回收；普通右键旋转朝向或切管道端口模式
        if (player.isSneaking()) {
            dismantleBlock(sw, pos, state, player);
            return ItemActionResult.CONSUME;
        }
        rotateOrConfigure(sw, pos, state, side, player);
        return ItemActionResult.CONSUME;
    }

    private static void dismantleBlock(ServerWorld sw, BlockPos pos, BlockState state, PlayerEntity player) {
        Block block = state.getBlock();
        Identifier id = Registries.BLOCK.getId(block);
        if (!Annihilation.MOD_ID.equals(id.getNamespace())) {
            player.sendMessage(Text.literal("⚠ 快拆模式仅支持拆解本模组机器、管道、能网与建筑方块")
                    .formatted(Formatting.YELLOW), true);
            return;
        }
        if (block instanceof SanctumCoreBlock && !player.isCreative()) {
            player.sendMessage(Text.literal("⚠ 为防误毁唯一遗迹谐振锚点，圣所核心不可用快拆器拆除")
                    .formatted(Formatting.RED), true);
            return;
        }

        ItemStack drop = new ItemStack(block.asItem());
        // 触发标准移除流程（自动触发 onStateReplaced -> 散落内部槽位物品 + 退还相连架空导线线圈）
        sw.setBlockState(pos, Blocks.AIR.getDefaultState(), Block.NOTIFY_ALL);
        WireNetworkState.removeAllFor(sw, pos);

        if (!drop.isEmpty() && !player.isCreative()) {
            if (!player.getInventory().insertStack(drop)) {
                ItemScatterer.spawn(sw, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, drop);
            }
        }
        sw.playSound(null, pos, SoundEvents.BLOCK_ANVIL_PLACE, SoundCategory.BLOCKS, 0.45f, 1.75f);
        sw.spawnParticles(ParticleTypes.ELECTRIC_SPARK,
                pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, 14, 0.3, 0.3, 0.3, 0.04);
        player.sendMessage(Text.literal("🔧 已无损快拆回收：" + block.getName().getString())
                .formatted(Formatting.GREEN), true);
    }

    private static void rotateOrConfigure(ServerWorld sw, BlockPos pos, BlockState state, Direction side, PlayerEntity player) {
        Block block = state.getBlock();
        if (block instanceof PipeBlock pb && sw.getBlockEntity(pos) instanceof PipeBlockEntity be) {
            int nextMode = be.cycleFaceMode(side);
            BlockState updated = pb.computeConnections(state, sw, pos, be);
            sw.setBlockState(pos, updated, Block.NOTIFY_ALL);
            sw.updateNeighbors(pos, block);
            sw.playSound(null, pos, AetherSounds.UI_CLICK_BLIP, SoundCategory.BLOCKS, 0.7f, 1.2f);
            String modeZh = switch (nextMode) {
                case PipeBlockEntity.MODE_EXTRACT -> "主动抽取 (EXTRACT)";
                case PipeBlockEntity.MODE_DISABLED -> "断开连接 (DISABLED)";
                default -> "自动收发 (AUTO)";
            };
            player.sendMessage(Text.literal("🔧 管道端口 [" + side.asString().toUpperCase() + "] → " + modeZh)
                    .formatted(nextMode == PipeBlockEntity.MODE_DISABLED ? Formatting.RED
                            : (nextMode == PipeBlockEntity.MODE_EXTRACT ? Formatting.GOLD : Formatting.AQUA)), true);
            return;
        }

        if (state.contains(Properties.HORIZONTAL_FACING)) {
            BlockState rotated = state.rotate(BlockRotation.CLOCKWISE_90);
            sw.setBlockState(pos, rotated, Block.NOTIFY_ALL);
            sw.playSound(null, pos, AetherSounds.UI_CLICK_BLIP, SoundCategory.BLOCKS, 0.7f, 1.3f);
            player.sendMessage(Text.literal("🔧 已旋转朝向 → " + rotated.get(Properties.HORIZONTAL_FACING).asString().toUpperCase())
                    .formatted(Formatting.AQUA), true);
            return;
        }
        if (state.contains(Properties.FACING)) {
            Direction cur = state.get(Properties.FACING);
            Direction[] vals = Direction.values();
            Direction next = vals[(cur.ordinal() + 1) % vals.length];
            sw.setBlockState(pos, state.with(Properties.FACING, next), Block.NOTIFY_ALL);
            sw.playSound(null, pos, AetherSounds.UI_CLICK_BLIP, SoundCategory.BLOCKS, 0.7f, 1.3f);
            player.sendMessage(Text.literal("🔧 已旋转朝向 → " + next.asString().toUpperCase())
                    .formatted(Formatting.AQUA), true);
            return;
        }
        // 非定向方块在普通右键时给出简洁操作提示
        player.sendMessage(Text.literal("🔧 潜行右键即可无损快拆 [" + block.getName().getString()
                + "]；潜行右键空气可切换 [遥测/维护] 模式").formatted(Formatting.GRAY), true);
    }

    private static void inspectBlock(ServerWorld sw, BlockPos pos, BlockState state, PlayerEntity player) {
        BlockEntity be = sw.getBlockEntity(pos);
        String name = state.getBlock().getName().getString();
        int wires = WireNetworkState.get(sw).countConnections(pos);
        sw.playSound(null, pos, AetherSounds.UI_CLICK_BLIP, SoundCategory.PLAYERS, 0.6f, 1.5f);

        if (be instanceof SimpleMachineBlockEntity sm) {
            String msg = String.format("📡 [%s] 能量 %s/%s | 耗能 %d E/t | 进度 %d/%d | 架空线 %d",
                    name, fmtE(sm.getEnergy()), fmtE(sm.getCapacity()), sm.kind().energyPerTick(),
                    sm.getProgress(), sm.getMaxProgress(), wires);
            player.sendMessage(Text.literal(msg).formatted(Formatting.AQUA), false);
            return;
        }
        if (be instanceof AetherMachineBlockEntity am) {
            long inMb = am.inputTank.amount / (FluidConstants.BUCKET / 1000L);
            long outMb = am.outputTank.amount / (FluidConstants.BUCKET / 1000L);
            String inName = AetherMachineBlockEntity.fluidLabel(AetherMachineBlockEntity.encodeFluid(am.inputTank.variant.getFluid()));
            String outName = AetherMachineBlockEntity.fluidLabel(AetherMachineBlockEntity.encodeFluid(am.outputTank.variant.getFluid()));
            player.sendMessage(Text.literal("📡 [" + name + "] 能量 " + fmtE(am.getAmount()) + "/" + fmtE(am.getCapacity())
                    + " | 额定 " + fmtE(am.kind().energyPerTick()) + "/t | 架空线 " + wires)
                    .formatted(Formatting.AQUA), false);
            player.sendMessage(Text.literal("   入液罐: " + inName + " (" + inMb + " mB) | 出液罐: " + outName + " (" + outMb + " mB)")
                    .formatted(Formatting.GRAY), false);
            return;
        }
        if (be instanceof FissionReactorControllerBlockEntity fr) {
            player.sendMessage(Text.literal("📡 [裂变堆控制器] 成形: " + (fr.isFormed() ? "是" : "否 (" + fr.getError() + ")")
                    + " | 热量 " + fr.getHeat() + "/" + FissionReactorControllerBlockEntity.MAX_HEAT
                    + " | 急停: " + (fr.isEmergencyStopped() ? "已停堆" : "运行")
                    + " | 产能 " + fmtE(fr.getEnergyPerTick()) + "/t"
                    + (fr.isAetherSupercooled() ? " [以太2×超频]" : ""))
                    .formatted(fr.isFormed() ? Formatting.AQUA : Formatting.GOLD), false);
            return;
        }
        if (be instanceof CoolantProcessorBlockEntity cp) {
            long wMb = cp.getWaterAmount() / (FluidConstants.BUCKET / 1000L);
            long cMb = cp.getCoolantAmount() / (FluidConstants.BUCKET / 1000L);
            player.sendMessage(Text.literal("📡 [冷却液处理器] 能量 " + fmtE(cp.getEnergy()) + "/" + fmtE(cp.getCapacity())
                    + " | 水罐 " + wMb + " mB | 冷却液罐 " + cMb + " mB | 进度 " + cp.getProgress() + "/" + CoolantProcessorBlockEntity.PROCESS_TICKS
                    + " | 架空线 " + wires)
                    .formatted(Formatting.AQUA), false);
            return;
        }
        if (be instanceof CoolantPortBlockEntity port) {
            long mb = port.storage.amount / (FluidConstants.BUCKET / 1000L);
            String fName = port.storage.isResourceBlank() ? "空" : Registries.FLUID.getId(port.storage.variant.getFluid()).getPath();
            player.sendMessage(Text.literal("📡 [裂变冷却液端口] 介质 " + fName + " (" + mb + " / 100000 mB)")
                    .formatted(Formatting.AQUA), false);
            return;
        }
        if (be instanceof FurnaceGeneratorBlockEntity fg) {
            player.sendMessage(Text.literal("📡 [燃炉产能机] 储能 " + fmtE(fg.getEnergy()) + "/" + fmtE(fg.getCapacity())
                    + " | 剩余燃烧 " + fg.getBurnTime() + "t | 架空线 " + wires)
                    .formatted(Formatting.AQUA), false);
            return;
        }
        if (be instanceof ReactorEnergyPortBlockEntity rep) {
            player.sendMessage(Text.literal("📡 [裂变能源端口] 储能 " + fmtE(rep.getAmount()) + "/" + fmtE(rep.getCapacity())
                    + " | 架空线 " + wires)
                    .formatted(Formatting.AQUA), false);
            return;
        }
        if (be instanceof UegChargingDockBlockEntity dock) {
            String itemStr = dock.getDockedStack().isEmpty() ? "空"
                    : dock.getDockedStack().getName().getString() + " " + UegChargingDockBlockEntity.formatChargeStatus(dock.getDockedStack());
            player.sendMessage(Text.literal("📡 [UEG 充能底座] 储能 " + fmtE(dock.energy.amount) + "/" + fmtE(UegChargingDockBlockEntity.CAPACITY_E)
                    + " | 挂机物品: " + itemStr + " | 架空线 " + wires)
                    .formatted(Formatting.AQUA), false);
            return;
        }
        if (be instanceof UegPowerPylonBlockEntity pylon) {
            int covered = pylon.getCachedCoveredDevices(sw).size();
            player.sendMessage(Text.literal("📡 [UEG 输能中继塔] 储能 " + fmtE(pylon.energy.amount) + "/" + fmtE(UegPowerPylonBlockEntity.CAPACITY_E)
                    + " | 导线 " + wires + "/" + WireNetworkState.MAX_CONN_PYLON + " | 8m 无线覆盖 " + covered + " 台设备")
                    .formatted(Formatting.AQUA), false);
            return;
        }
        if (be instanceof UegWirelessPowerHubBlockEntity hub) {
            int covered = hub.getCachedCoveredDevices(sw).size();
            player.sendMessage(Text.literal("📡 [UEG 无线供能桩] 储能 " + fmtE(hub.energy.amount) + "/" + fmtE(UegWirelessPowerHubBlockEntity.CAPACITY_E)
                    + " | 导线 " + wires + "/" + WireNetworkState.MAX_CONN_HUB + " | 12m 无线供能 " + covered + " 台设备")
                    .formatted(Formatting.AQUA), false);
            return;
        }
        if (be instanceof UegRelayPostBlockEntity) {
            player.sendMessage(Text.literal("📡 [UEG 绝缘接线柱] 连线 " + wires + "/" + WireNetworkState.MAX_CONN_POST)
                    .formatted(Formatting.AQUA), false);
            return;
        }
        if (be instanceof PipeBlockEntity pipe) {
            pipe.sendTelemetry(player, sw, pos);
            return;
        }
        if (be instanceof InfiniteWaterBlockEntity || be instanceof InfiniteCoolantBlockEntity
                || be instanceof InfiniteAetherBlockEntity || be instanceof InfiniteEnergyBlockEntity) {
            player.sendMessage(Text.literal("📡 [" + name + "] 无限输出源稳定运行中 · 六面自动推送 + 支持管道/拉线直连")
                    .formatted(Formatting.LIGHT_PURPLE), false);
            return;
        }
        if (be instanceof ReactorItemPortBlockEntity rip) {
            ItemStack s = rip.getStack(0);
            player.sendMessage(Text.literal("📡 [" + name + "] 槽位: " + (s.isEmpty() ? "空" : s.getName().getString() + "×" + s.getCount()))
                    .formatted(Formatting.AQUA), false);
            return;
        }
        EnergyStorage anyE = WireNetworkState.findAnyEnergyStorage(sw, pos);
        if (anyE != null) {
            player.sendMessage(Text.literal("📡 [" + name + "] 能量 " + fmtE(anyE.getAmount()) + "/" + fmtE(anyE.getCapacity())
                    + " | 架空线 " + wires).formatted(Formatting.AQUA), false);
            return;
        }
        player.sendMessage(Text.literal("📡 [" + name + "] ID=" + Registries.BLOCK.getId(state.getBlock()) + " @ " + pos.toShortString())
                .formatted(Formatting.GRAY), true);
    }

    private static void maintainBlock(ServerWorld sw, BlockPos pos, BlockState state, PlayerEntity player) {
        BlockEntity be = sw.getBlockEntity(pos);
        // 1. 优先处理已连线节点一键断线退线圈（若玩家潜行则直接清线）
        int wires = WireNetworkState.get(sw).countConnections(pos);
        if (wires > 0 && (player.isSneaking()
                || be instanceof UegPowerPylonBlockEntity
                || be instanceof UegRelayPostBlockEntity
                || be instanceof UegWirelessPowerHubBlockEntity)) {
            WireNetworkState.removeAllFor(sw, pos);
            sw.playSound(null, pos, SoundEvents.BLOCK_CHAIN_BREAK, SoundCategory.BLOCKS, 0.8f, 1.3f);
            player.sendMessage(Text.literal("🛠 已一键拆除该节点全部 " + wires + " 条架空导线并退还线圈")
                    .formatted(Formatting.GOLD), true);
            return;
        }
        if (be instanceof AetherMachineBlockEntity am) {
            long cleared = purgeTank(am.inputTank) + purgeTank(am.outputTank);
            am.markDirty();
            sw.playSound(null, pos, SoundEvents.ITEM_BUCKET_EMPTY, SoundCategory.BLOCKS, 0.65f, 1.3f);
            player.sendMessage(Text.literal("🛠 已排空 [" + state.getBlock().getName().getString() + "] 残留流体 "
                    + (cleared / (FluidConstants.BUCKET / 1000L)) + " mB").formatted(Formatting.GOLD), true);
            return;
        }
        if (be instanceof CoolantProcessorBlockEntity cp) {
            long cleared = purgeTank(cp.waterTank) + purgeTank(cp.coolantTank);
            cp.markDirty();
            sw.playSound(null, pos, SoundEvents.ITEM_BUCKET_EMPTY, SoundCategory.BLOCKS, 0.65f, 1.3f);
            player.sendMessage(Text.literal("🛠 已排空冷却液处理器储罐 " + (cleared / (FluidConstants.BUCKET / 1000L)) + " mB")
                    .formatted(Formatting.GOLD), true);
            return;
        }
        if (be instanceof CoolantPortBlockEntity port) {
            long cleared = purgeTank(port.storage);
            port.markDirty();
            sw.playSound(null, pos, SoundEvents.ITEM_BUCKET_EMPTY, SoundCategory.BLOCKS, 0.65f, 1.3f);
            player.sendMessage(Text.literal("🛠 已排空裂变冷却液端口 " + (cleared / (FluidConstants.BUCKET / 1000L)) + " mB")
                    .formatted(Formatting.GOLD), true);
            return;
        }
        if (be instanceof PipeBlockEntity pipe && pipe.type().transfersFluids()) {
            long cleared = purgeTank(pipe.fluid);
            pipe.markDirty();
            sw.playSound(null, pos, SoundEvents.ITEM_BUCKET_EMPTY, SoundCategory.BLOCKS, 0.6f, 1.35f);
            player.sendMessage(Text.literal("🛠 已排空流体管道缓存 " + (cleared / (FluidConstants.BUCKET / 1000L)) + " mB")
                    .formatted(Formatting.GOLD), true);
            return;
        }
        if (be instanceof FissionReactorControllerBlockEntity fr) {
            fr.requestScan();
            sw.playSound(null, pos, AetherSounds.UI_CLICK_BLIP, SoundCategory.BLOCKS, 0.8f, 1.2f);
            player.sendMessage(Text.literal("🛠 已强制触发核裂变堆多方块结构重扫（当前状态："
                    + (fr.isFormed() ? "已成形" : fr.getError()) + "）").formatted(Formatting.GOLD), true);
            return;
        }
        if (be instanceof UegChargingDockBlockEntity dock && !dock.getDockedStack().isEmpty()) {
            ItemStack out = dock.removeDockedStack();
            if (!player.getInventory().insertStack(out)) {
                player.dropItem(out, false);
            }
            sw.playSound(null, pos, SoundEvents.ENTITY_ITEM_PICKUP, SoundCategory.BLOCKS, 0.7f, 1.25f);
            player.sendMessage(Text.literal("🛠 已从充能底座弹出：" + out.getName().getString()).formatted(Formatting.GREEN), true);
            return;
        }
        if (wires > 0) {
            WireNetworkState.removeAllFor(sw, pos);
            sw.playSound(null, pos, SoundEvents.BLOCK_CHAIN_BREAK, SoundCategory.BLOCKS, 0.8f, 1.3f);
            player.sendMessage(Text.literal("🛠 已拆除该节点全部 " + wires + " 条架空导线并退还线圈").formatted(Formatting.GOLD), true);
            return;
        }
        player.sendMessage(Text.literal("🛠 该方块无可清罐/断线维护项（潜行右键空气切换回快拆或遥测模式）")
                .formatted(Formatting.GRAY), true);
    }

    private static long purgeTank(SingleVariantStorage<FluidVariant> tank) {
        if (tank.isResourceBlank() || tank.amount <= 0) return 0L;
        long amt = tank.amount;
        try (Transaction tx = Transaction.openOuter()) {
            long out = tank.extract(tank.variant, amt, tx);
            if (out > 0) {
                tx.commit();
                return out;
            }
        }
        return 0L;
    }

    private static String fmtE(long e) {
        return UegChargingDockBlockEntity.formatEnergy(e);
    }
}
