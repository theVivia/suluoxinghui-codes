package com.annihilation.client;

import com.annihilation.Block.ScreenHandler.FissionReactorControllerScreenHandler;
import com.annihilation.Block.ScreenHandler.FurnaceGeneratorScreenHandler;
import com.annihilation.Block.ScreenHandler.ReactorPortScreenHandler;
import com.annihilation.Block.ScreenHandler.ReactorEnergyPortScreenHandler;
import com.annihilation.Block.ScreenHandler.ReactorCoolantPortScreenHandler;
import com.annihilation.Block.ScreenHandler.CoolantProcessorScreenHandler;
import com.annihilation.Block.ScreenHandler.SimpleMachineScreenHandler;
import com.annihilation.client.ui.FissionReactorControllerScreen;
import com.annihilation.client.ui.machines.CoolantProcessorUegScreen;
import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.machines.ReactorItemPortUegScreen;
import com.annihilation.client.ui.machines.ReactorEnergyPortUegScreen;
import com.annihilation.client.ui.machines.ReactorCoolantPortUegScreen;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.machines.*;
import com.annihilation.registry.ModFluids;
import com.annihilation.registry.ModScreenHandlers;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.render.fluid.v1.FluidRenderHandlerRegistry;
import net.fabricmc.fabric.api.client.render.fluid.v1.SimpleFluidRenderHandler;
import net.minecraft.client.gui.screen.ingame.HandledScreens;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

public class AnnihilationClient implements ClientModInitializer {

    @Override
    public void onInitializeClient() {
        HandledScreens.<FurnaceGeneratorScreenHandler, ThermalGeneratorUegScreen<FurnaceGeneratorScreenHandler>>register(
                ModScreenHandlers.FURNACE_GENERATOR_SCREEN_HANDLER,
                (handler, inventory, title) -> new ThermalGeneratorUegScreen<>(handler, inventory, title,
                        new ThermalGeneratorUegScreen.TelemetrySource() {
                            @Override
                            public float progress() {
                                return handler.getBurnProgress(100) / 100.0f;
                            }

                            @Override
                            public float burnRatio() {
                                return progress();
                            }

                            @Override
                            public float energyRatio() {
                                long cap = handler.getCapacityLong();
                                if (cap <= 0L) {
                                    return 0.0f;
                                }
                                return Math.max(0.0f, Math.min(1.0f, (float) ((double) handler.getEnergyLong() / cap)));
                            }

                            @Override
                            public long energyNow() {
                                return handler.getEnergyLong();
                            }

                            @Override
                            public long energyMax() {
                                return handler.getCapacityLong();
                            }

                            @Override
                            public int powerRate() {
                                return com.annihilation.Block.Machines.Entity.FurnaceGeneratorBlockEntity.ENERGY_PER_TICK;
                            }

                            @Override
                            public UegMotion.MachineStatus status() {
                                if (handler.getCapacityLong() > 0 && handler.getEnergyLong() >= handler.getCapacityLong()) {
                                    return UegMotion.MachineStatus.FULL;
                                }
                                return handler.getBurnTime() > 0
                                        ? UegMotion.MachineStatus.ACTIVE
                                        : UegMotion.MachineStatus.IDLE;
                            }

                            @Override
                            public String format(String template) {
                                long energy = handler.getEnergyLong();
                                long capacity = handler.getCapacityLong();
                                int burnPct = Math.round(burnRatio() * 100);
                                int energyPct = capacity <= 0 ? 0 : (int) Math.max(0L, Math.min(100L, (energy * 100L) / capacity));
                                return template
                                        .replace("{burn_pct}", String.valueOf(burnPct))
                                        .replace("{energy_pct}", String.valueOf(energyPct))
                                        .replace("{energy_now}", String.valueOf(energy))
                                        .replace("{energy_max}", String.valueOf(capacity))
                                        .replace("{power_rate}", String.valueOf(powerRate()));
                            }
                        }));

        HandledScreens.<FissionReactorControllerScreenHandler, FissionReactorControllerScreen>register(
                ModScreenHandlers.FISSION_REACTOR_CONTROLLER_SCREEN_HANDLER,
                FissionReactorControllerScreen::new);

        HandledScreens.<ReactorPortScreenHandler, ReactorItemPortUegScreen<ReactorPortScreenHandler>>register(
                ModScreenHandlers.REACTOR_ITEM_PORT_SCREEN_HANDLER,
                (handler, inventory, title) -> new ReactorItemPortUegScreen<>(handler, inventory, title,
                        new UegMachineScreen.TelemetrySource() {
                            @Override
                            public float progress() {
                                return 0.0f;
                            }

                            @Override
                            public UegMotion.MachineStatus status() {
                                return handler.blockEntity().isOutput()
                                        ? UegMotion.MachineStatus.IDLE
                                        : UegMotion.MachineStatus.ACTIVE;
                            }

                            @Override
                            public String format(String template) {
                                return template;
                            }
                        }));

        HandledScreens.<ReactorEnergyPortScreenHandler, ReactorEnergyPortUegScreen<ReactorEnergyPortScreenHandler>>register(
                ModScreenHandlers.REACTOR_ENERGY_PORT_SCREEN_HANDLER,
                (handler, inventory, title) -> new ReactorEnergyPortUegScreen<>(handler, inventory, title,
                        new UegMachineScreen.TelemetrySource() {
                            @Override
                            public float progress() {
                                return handler.energyRatio();
                            }

                            @Override
                            public float energyRatio() {
                                return handler.energyRatio();
                            }

                            @Override
                            public long energyNow() {
                                return handler.getEnergy();
                            }

                            @Override
                            public long energyMax() {
                                return handler.getCapacity();
                            }

                            @Override
                            public String format(String template) {
                                return template
                                        .replace("{energy_pct}", String.valueOf(Math.round(handler.energyRatio() * 100)))
                                        .replace("{energy_now}", String.valueOf(handler.getEnergy()))
                                        .replace("{energy_max}", String.valueOf(handler.getCapacity()))
                                        .replace("{power_rate}", "0");
                            }
                        }));

        HandledScreens.<ReactorCoolantPortScreenHandler, ReactorCoolantPortUegScreen<ReactorCoolantPortScreenHandler>>register(
                ModScreenHandlers.REACTOR_COOLANT_PORT_SCREEN_HANDLER,
                (handler, inventory, title) -> new ReactorCoolantPortUegScreen<>(handler, inventory, title,
                        new UegMachineScreen.TelemetrySource() {
                            @Override
                            public float progress() {
                                return handler.fluidRatio();
                            }

                            @Override
                            public float fluidRatio() {
                                return handler.fluidRatio();
                            }

                            @Override
                            public int fluidMb() {
                                return (int) handler.getAmountMb();
                            }

                            @Override
                            public String format(String template) {
                                return template
                                        .replace("{fluid_pct}", String.valueOf(Math.round(handler.fluidRatio() * 100)))
                                        .replace("{fluid_mb}", String.valueOf(handler.getAmountMb()))
                                        .replace("{fluid_max}", String.valueOf(handler.getCapacityMb()));
                            }
                        }));

        HandledScreens.<CoolantProcessorScreenHandler, CoolantProcessorUegScreen>register(
                ModScreenHandlers.COOLANT_PROCESSOR_SCREEN_HANDLER,
                (handler, inventory, title) -> new CoolantProcessorUegScreen(handler, inventory, title,
                        new UegMachineScreen.TelemetrySource() {
                            @Override
                            public float progress() {
                                return handler.getProgress()
                                        / (float) com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity.PROCESS_TICKS;
                            }

                            @Override
                            public float energyRatio() {
                                return handler.getEnergy()
                                        / (float) com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity.ENERGY_CAPACITY;
                            }

                            @Override
                            public long energyNow() {
                                return handler.getEnergy();
                            }

                            @Override
                            public long energyMax() {
                                return com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity.ENERGY_CAPACITY;
                            }

                            @Override
                            public String format(String template) {
                                return template
                                        .replace("{progress_pct}", String.valueOf(Math.round(progress() * 100)))
                                        .replace("{energy_pct}", String.valueOf(Math.round(energyRatio() * 100)))
                                        .replace("{energy_now}", String.valueOf(handler.getEnergy()))
                                        .replace("{energy_max}", String.valueOf(
                                                com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity.ENERGY_CAPACITY))
                                        .replace("{power_rate}", "2000");
                            }
                        }));

        FluidRenderHandlerRegistry.INSTANCE.register(
                ModFluids.COOLANT,
                ModFluids.FLOWING_COOLANT,
                SimpleFluidRenderHandler.coloredWater(0x36E8D8)
        );
        BlockRenderLayerMap.INSTANCE.putFluids(
                RenderLayer.getTranslucent(),
                ModFluids.COOLANT,
                ModFluids.FLOWING_COOLANT
        );

        registerSimple(ModScreenHandlers.CRUSHER_MK1_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.CENTRIFUGE_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.FUEL_ASSEMBLER_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.CRUSHER_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.CRUSHER_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.CRUSHER_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.CRUSHER_MK5_SCREEN_HANDLER);

        registerSimple(ModScreenHandlers.PLATE_PRESS_MK1_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.PLATE_PRESS_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.PLATE_PRESS_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.PLATE_PRESS_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.PLATE_PRESS_MK5_SCREEN_HANDLER);

        registerSimple(ModScreenHandlers.GEAR_CUTTER_MK1_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.GEAR_CUTTER_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.GEAR_CUTTER_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.GEAR_CUTTER_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.GEAR_CUTTER_MK5_SCREEN_HANDLER);

        registerSimple(ModScreenHandlers.COIL_FORMER_MK1_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.COIL_FORMER_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.COIL_FORMER_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.COIL_FORMER_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.COIL_FORMER_MK5_SCREEN_HANDLER);

        registerSimple(ModScreenHandlers.ELECTRIC_FURNACE_MK1_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ELECTRIC_FURNACE_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ELECTRIC_FURNACE_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ELECTRIC_FURNACE_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ELECTRIC_FURNACE_MK5_SCREEN_HANDLER);

        registerSimple(ModScreenHandlers.ALLOY_SMELTER_MK1_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ALLOY_SMELTER_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ALLOY_SMELTER_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ALLOY_SMELTER_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ALLOY_SMELTER_MK5_SCREEN_HANDLER);
        com.annihilation.aether.client.AetherClientInit.initClient();
    }

    private static void registerSimple(net.minecraft.screen.ScreenHandlerType<SimpleMachineScreenHandler> type) {
        HandledScreens.<SimpleMachineScreenHandler, UegMachineScreen<SimpleMachineScreenHandler>>register(
                type, AnnihilationClient::createScreen);
    }

    private static UegMachineScreen.TelemetrySource telemetryOf(SimpleMachineScreenHandler handler) {
        return new UegMachineScreen.TelemetrySource() {
            @Override
            public float progress() {
                return handler.progress();
            }

            @Override
            public float secondaryProgress() {
                return handler.secondaryProgress();
            }

            @Override
            public float laneProgress(int lane) {
                return handler.laneProgress(lane);
            }

            @Override
            public float energyRatio() {
                return handler.energyRatio();
            }

            @Override
            public long energyNow() {
                return handler.getEnergy();
            }

            @Override
            public long energyMax() {
                return handler.energyMax();
            }

            @Override
            public int powerRate() {
                return handler.powerRate();
            }

            @Override
            public UegMotion.MachineStatus status() {
                return handler.status();
            }

            @Override
            public String format(String template) {
                return handler.format(template);
            }
        };
    }

    private static UegMachineScreen<SimpleMachineScreenHandler> createScreen(
            SimpleMachineScreenHandler handler, PlayerInventory inventory, Text title) {
        UegMachineScreen.TelemetrySource data = telemetryOf(handler);
        return switch (handler.kind()) {
            case CENTRIFUGE -> new CentrifugeUegScreen<>(handler, inventory, title, data);
            case FUEL_ASSEMBLER -> new FuelAssemblerUegScreen<>(handler, inventory, title, data);
            case CRUSHER_MK1 -> new CrusherMk1UegScreen<>(handler, inventory, title, data);
            case CRUSHER_MK2 -> new CrusherMk2UegScreen<>(handler, inventory, title, data);
            case CRUSHER_MK3 -> new CrusherMk3UegScreen<>(handler, inventory, title, data);
            case CRUSHER_MK4 -> new CrusherMk4UegScreen<>(handler, inventory, title, data);
            case CRUSHER_MK5 -> new CrusherMk5UegScreen<>(handler, inventory, title, data);

            case PLATE_PRESS_MK1 -> new PlatePressMk1UegScreen<>(handler, inventory, title, data);
            case PLATE_PRESS_MK2 -> new PlatePressMk2UegScreen<>(handler, inventory, title, data);
            case PLATE_PRESS_MK3 -> new PlatePressMk3UegScreen<>(handler, inventory, title, data);
            case PLATE_PRESS_MK4 -> new PlatePressMk4UegScreen<>(handler, inventory, title, data);
            case PLATE_PRESS_MK5 -> new PlatePressMk5UegScreen<>(handler, inventory, title, data);

            case GEAR_CUTTER_MK1 -> new GearCutterMk1UegScreen<>(handler, inventory, title, data);
            case GEAR_CUTTER_MK2 -> new GearCutterMk2UegScreen<>(handler, inventory, title, data);
            case GEAR_CUTTER_MK3 -> new GearCutterMk3UegScreen<>(handler, inventory, title, data);
            case GEAR_CUTTER_MK4 -> new GearCutterMk4UegScreen<>(handler, inventory, title, data);
            case GEAR_CUTTER_MK5 -> new GearCutterMk5UegScreen<>(handler, inventory, title, data);

            case COIL_FORMER_MK1 -> new CoilFormerMk1UegScreen<>(handler, inventory, title, data);
            case COIL_FORMER_MK2 -> new CoilFormerMk2UegScreen<>(handler, inventory, title, data);
            case COIL_FORMER_MK3 -> new CoilFormerMk3UegScreen<>(handler, inventory, title, data);
            case COIL_FORMER_MK4 -> new CoilFormerMk4UegScreen<>(handler, inventory, title, data);
            case COIL_FORMER_MK5 -> new CoilFormerMk5UegScreen<>(handler, inventory, title, data);

            case ELECTRIC_FURNACE_MK1 -> new ElectricFurnaceMk1UegScreen<>(handler, inventory, title, data);
            case ELECTRIC_FURNACE_MK2 -> new ElectricFurnaceMk2UegScreen<>(handler, inventory, title, data);
            case ELECTRIC_FURNACE_MK3 -> new ElectricFurnaceMk3UegScreen<>(handler, inventory, title, data);
            case ELECTRIC_FURNACE_MK4 -> new ElectricFurnaceMk4UegScreen<>(handler, inventory, title, data);
            case ELECTRIC_FURNACE_MK5 -> new ElectricFurnaceMk5UegScreen<>(handler, inventory, title, data);

            case ALLOY_SMELTER_MK1 -> new AlloySmelterMk1UegScreen<>(handler, inventory, title, data);
            case ALLOY_SMELTER_MK2 -> new AlloySmelterMk2UegScreen<>(handler, inventory, title, data);
            case ALLOY_SMELTER_MK3 -> new AlloySmelterMk3UegScreen<>(handler, inventory, title, data);
            case ALLOY_SMELTER_MK4 -> new AlloySmelterMk4UegScreen<>(handler, inventory, title, data);
            case ALLOY_SMELTER_MK5 -> new AlloySmelterMk5UegScreen<>(handler, inventory, title, data);
        };
    }
}
