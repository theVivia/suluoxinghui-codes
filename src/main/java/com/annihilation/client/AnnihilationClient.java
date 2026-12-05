package com.annihilation.client;

import com.annihilation.Block.ScreenHandler.FurnaceGeneratorScreenHandler;
import com.annihilation.Block.ScreenHandler.SimpleMachineScreenHandler;
import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.machines.AlloySmelterMk1UegScreen;
import com.annihilation.client.ui.machines.CoilFormerMk1UegScreen;
import com.annihilation.client.ui.machines.CrusherMk1UegScreen;
import com.annihilation.client.ui.machines.CrusherMk2UegScreen;
import com.annihilation.client.ui.machines.ElectricFurnaceMk1UegScreen;
import com.annihilation.client.ui.machines.GearCutterMk1UegScreen;
import com.annihilation.client.ui.machines.PlatePressMk1UegScreen;
import com.annihilation.client.ui.machines.PlatePressMk2UegScreen;
import com.annihilation.client.ui.machines.ThermalGeneratorUegScreen;
import com.annihilation.registry.ModScreenHandlers;
import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.gui.screen.ingame.HandledScreens;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

public class AnnihilationClient implements ClientModInitializer {

    @Override
    public void onInitializeClient() {
        registerSimple(ModScreenHandlers.CRUSHER_MK1_SCREEN_HANDLER);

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
                                return handler.getEnergyScaled(100) / 100.0f;
                            }

                            @Override
                            public UegMotion.MachineStatus status() {
                                if (handler.getCapacity() > 0 && handler.getEnergy() >= handler.getCapacity()) {
                                    return UegMotion.MachineStatus.FULL;
                                }
                                return progress() > 0.0f
                                        ? UegMotion.MachineStatus.ACTIVE
                                        : UegMotion.MachineStatus.IDLE;
                            }

                            @Override
                            public String format(String template) {
                                int energy = handler.getEnergy();
                                int capacity = handler.getCapacity();
                                int burnPct = Math.round(burnRatio() * 100);
                                int energyPct = capacity == 0 ? 0 : energy * 100 / capacity;
                                return template
                                        .replace("{burn_pct}", String.valueOf(burnPct))
                                        .replace("{energy_pct}", String.valueOf(energyPct))
                                        .replace("{energy_now}", String.valueOf(energy))
                                        .replace("{energy_max}", String.valueOf(capacity))
                                        .replace("{power_rate}", "120");
                            }
                        }));

        registerSimple(ModScreenHandlers.PLATE_PRESS_MK1_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.GEAR_CUTTER_MK1_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.COIL_FORMER_MK1_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ELECTRIC_FURNACE_MK1_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.CRUSHER_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.PLATE_PRESS_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ALLOY_SMELTER_MK1_SCREEN_HANDLER);

        registerSimple(ModScreenHandlers.CRUSHER_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.CRUSHER_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.CRUSHER_MK5_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.PLATE_PRESS_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.PLATE_PRESS_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.PLATE_PRESS_MK5_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.GEAR_CUTTER_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.GEAR_CUTTER_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.GEAR_CUTTER_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.GEAR_CUTTER_MK5_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.COIL_FORMER_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.COIL_FORMER_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.COIL_FORMER_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.COIL_FORMER_MK5_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ELECTRIC_FURNACE_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ELECTRIC_FURNACE_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ELECTRIC_FURNACE_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ELECTRIC_FURNACE_MK5_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ALLOY_SMELTER_MK2_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ALLOY_SMELTER_MK3_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ALLOY_SMELTER_MK4_SCREEN_HANDLER);
        registerSimple(ModScreenHandlers.ALLOY_SMELTER_MK5_SCREEN_HANDLER);
    }

    private static void registerSimple(net.minecraft.screen.ScreenHandlerType<SimpleMachineScreenHandler> type) {
        HandledScreens.<SimpleMachineScreenHandler, UegMachineScreen<SimpleMachineScreenHandler>>register(
                type, (handler, inventory, title) -> createScreen(handler, inventory, title));
    }

    private static UegMachineScreen<SimpleMachineScreenHandler> createScreen(
            SimpleMachineScreenHandler handler, PlayerInventory inventory, Text title) {
        return switch (handler.kind()) {
            case CRUSHER_MK1 -> new CrusherMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case PLATE_PRESS_MK1 -> new PlatePressMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case GEAR_CUTTER_MK1 -> new GearCutterMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case COIL_FORMER_MK1 -> new CoilFormerMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case ELECTRIC_FURNACE_MK1 -> new ElectricFurnaceMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case CRUSHER_MK2 -> new CrusherMk2UegScreen<>(handler, inventory, title,
                    new CrusherMk2UegScreen.TelemetrySource() {
                        @Override
                        public float progress() {
                            return handler.progress();
                        }

                        @Override
                        public float secondaryProgress() {
                            return handler.secondaryProgress();
                        }

                        @Override
                        public float energyRatio() {
                            return handler.energyRatio();
                        }

                        @Override
                        public String format(String template) {
                            return handler.format(template);
                        }
                    });
            case PLATE_PRESS_MK2 -> new PlatePressMk2UegScreen<>(handler, inventory, title,
                    new PlatePressMk2UegScreen.TelemetrySource() {
                        @Override
                        public float progress() {
                            return handler.progress();
                        }

                        @Override
                        public float secondaryProgress() {
                            return handler.secondaryProgress();
                        }

                        @Override
                        public float energyRatio() {
                            return handler.energyRatio();
                        }

                        @Override
                        public String format(String template) {
                            return handler.format(template);
                        }
                    });
            case ALLOY_SMELTER_MK1 -> new AlloySmelterMk1UegScreen<>(handler, inventory, title, () -> handler.progress());

            case CRUSHER_MK3 -> new CrusherMk2UegScreen<>(handler, inventory, title, () -> handler.progress());
            case CRUSHER_MK4 -> new CrusherMk2UegScreen<>(handler, inventory, title, () -> handler.progress());
            case CRUSHER_MK5 -> new CrusherMk2UegScreen<>(handler, inventory, title, () -> handler.progress());
            case PLATE_PRESS_MK3 -> new PlatePressMk2UegScreen<>(handler, inventory, title, () -> handler.progress());
            case PLATE_PRESS_MK4 -> new PlatePressMk2UegScreen<>(handler, inventory, title, () -> handler.progress());
            case PLATE_PRESS_MK5 -> new PlatePressMk2UegScreen<>(handler, inventory, title, () -> handler.progress());
            case GEAR_CUTTER_MK2 -> new GearCutterMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case GEAR_CUTTER_MK3 -> new GearCutterMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case GEAR_CUTTER_MK4 -> new GearCutterMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case GEAR_CUTTER_MK5 -> new GearCutterMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case COIL_FORMER_MK2 -> new CoilFormerMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case COIL_FORMER_MK3 -> new CoilFormerMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case COIL_FORMER_MK4 -> new CoilFormerMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case COIL_FORMER_MK5 -> new CoilFormerMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case ELECTRIC_FURNACE_MK2 -> new ElectricFurnaceMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case ELECTRIC_FURNACE_MK3 -> new ElectricFurnaceMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case ELECTRIC_FURNACE_MK4 -> new ElectricFurnaceMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case ELECTRIC_FURNACE_MK5 -> new ElectricFurnaceMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case ALLOY_SMELTER_MK2 -> new AlloySmelterMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case ALLOY_SMELTER_MK3 -> new AlloySmelterMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case ALLOY_SMELTER_MK4 -> new AlloySmelterMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            case ALLOY_SMELTER_MK5 -> new AlloySmelterMk1UegScreen<>(handler, inventory, title, () -> handler.progress());
            default -> null;
        };
    }
}
