package com.annihilation.registry;

import com.annihilation.Annihilation;
import com.annihilation.Block.Machines.MachineKind;
import com.annihilation.Block.ScreenHandler.FurnaceGeneratorScreenHandler;
import com.annihilation.Block.ScreenHandler.SimpleMachineScreenHandler;
import com.annihilation.Block.data.FurnaceGeneratorData;
import com.annihilation.Block.data.SimpleMachineData;
import com.annihilation.Block.ScreenHandler.FissionReactorControllerScreenHandler;
import com.annihilation.Block.data.FissionReactorData;
import com.annihilation.Block.ScreenHandler.ReactorPortScreenHandler;
import com.annihilation.Block.data.ReactorPortData;
import com.annihilation.Block.ScreenHandler.ReactorEnergyPortScreenHandler;
import com.annihilation.Block.ScreenHandler.ReactorCoolantPortScreenHandler;
import com.annihilation.Block.ScreenHandler.CoolantProcessorScreenHandler;
import com.annihilation.Block.data.CoolantProcessorData;
import net.fabricmc.fabric.api.screenhandler.v1.ExtendedScreenHandlerType;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.screen.ScreenHandlerType;
import net.minecraft.util.Identifier;

import java.util.EnumMap;
import java.util.Map;

public final class ModScreenHandlers {

    private static final Map<MachineKind, ScreenHandlerType<SimpleMachineScreenHandler>> TYPES =
            new EnumMap<>(MachineKind.class);

    public static final ScreenHandlerType<SimpleMachineScreenHandler> CRUSHER_MK1_SCREEN_HANDLER =
            simple(MachineKind.CRUSHER_MK1);

    public static final ScreenHandlerType<SimpleMachineScreenHandler> CENTRIFUGE_SCREEN_HANDLER =
            simple(MachineKind.CENTRIFUGE);

    public static final ScreenHandlerType<SimpleMachineScreenHandler> FUEL_ASSEMBLER_SCREEN_HANDLER =
            simple(MachineKind.FUEL_ASSEMBLER);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> CRUSHER_MK2_SCREEN_HANDLER =
            simple(MachineKind.CRUSHER_MK2);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> CRUSHER_MK3_SCREEN_HANDLER =
            simple(MachineKind.CRUSHER_MK3);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> CRUSHER_MK4_SCREEN_HANDLER =
            simple(MachineKind.CRUSHER_MK4);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> CRUSHER_MK5_SCREEN_HANDLER =
            simple(MachineKind.CRUSHER_MK5);

    public static final ScreenHandlerType<FurnaceGeneratorScreenHandler> FURNACE_GENERATOR_SCREEN_HANDLER =
            Registry.register(Registries.SCREEN_HANDLER, Identifier.of(Annihilation.MOD_ID, "furnace_generator"),
                    new ExtendedScreenHandlerType<>(FurnaceGeneratorScreenHandler::new, FurnaceGeneratorData.CODEC));

    public static final ScreenHandlerType<FissionReactorControllerScreenHandler> FISSION_REACTOR_CONTROLLER_SCREEN_HANDLER =
            Registry.register(Registries.SCREEN_HANDLER, Identifier.of(Annihilation.MOD_ID, "fission_reactor_controller"),
                    new ExtendedScreenHandlerType<>(FissionReactorControllerScreenHandler::new, FissionReactorData.CODEC));

    public static final ScreenHandlerType<ReactorPortScreenHandler> REACTOR_ITEM_PORT_SCREEN_HANDLER =
            Registry.register(Registries.SCREEN_HANDLER, Identifier.of(Annihilation.MOD_ID, "reactor_item_port"),
                    new ExtendedScreenHandlerType<>(ReactorPortScreenHandler::new, ReactorPortData.CODEC));

    public static final ScreenHandlerType<ReactorEnergyPortScreenHandler> REACTOR_ENERGY_PORT_SCREEN_HANDLER =
            Registry.register(Registries.SCREEN_HANDLER, Identifier.of(Annihilation.MOD_ID, "reactor_energy_port"),
                    new ExtendedScreenHandlerType<>(ReactorEnergyPortScreenHandler::new, ReactorPortData.CODEC));

    public static final ScreenHandlerType<ReactorCoolantPortScreenHandler> REACTOR_COOLANT_PORT_SCREEN_HANDLER =
            Registry.register(Registries.SCREEN_HANDLER, Identifier.of(Annihilation.MOD_ID, "reactor_coolant_port"),
                    new ExtendedScreenHandlerType<>(ReactorCoolantPortScreenHandler::new, ReactorPortData.CODEC));

    public static final ScreenHandlerType<CoolantProcessorScreenHandler> COOLANT_PROCESSOR_SCREEN_HANDLER =
            Registry.register(Registries.SCREEN_HANDLER, Identifier.of(Annihilation.MOD_ID, "coolant_processor"),
                    new ExtendedScreenHandlerType<>(CoolantProcessorScreenHandler::new, CoolantProcessorData.CODEC));

    public static final ScreenHandlerType<SimpleMachineScreenHandler> PLATE_PRESS_MK1_SCREEN_HANDLER =
            simple(MachineKind.PLATE_PRESS_MK1);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> PLATE_PRESS_MK2_SCREEN_HANDLER =
            simple(MachineKind.PLATE_PRESS_MK2);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> PLATE_PRESS_MK3_SCREEN_HANDLER =
            simple(MachineKind.PLATE_PRESS_MK3);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> PLATE_PRESS_MK4_SCREEN_HANDLER =
            simple(MachineKind.PLATE_PRESS_MK4);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> PLATE_PRESS_MK5_SCREEN_HANDLER =
            simple(MachineKind.PLATE_PRESS_MK5);

    public static final ScreenHandlerType<SimpleMachineScreenHandler> GEAR_CUTTER_MK1_SCREEN_HANDLER =
            simple(MachineKind.GEAR_CUTTER_MK1);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> GEAR_CUTTER_MK2_SCREEN_HANDLER =
            simple(MachineKind.GEAR_CUTTER_MK2);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> GEAR_CUTTER_MK3_SCREEN_HANDLER =
            simple(MachineKind.GEAR_CUTTER_MK3);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> GEAR_CUTTER_MK4_SCREEN_HANDLER =
            simple(MachineKind.GEAR_CUTTER_MK4);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> GEAR_CUTTER_MK5_SCREEN_HANDLER =
            simple(MachineKind.GEAR_CUTTER_MK5);

    public static final ScreenHandlerType<SimpleMachineScreenHandler> COIL_FORMER_MK1_SCREEN_HANDLER =
            simple(MachineKind.COIL_FORMER_MK1);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> COIL_FORMER_MK2_SCREEN_HANDLER =
            simple(MachineKind.COIL_FORMER_MK2);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> COIL_FORMER_MK3_SCREEN_HANDLER =
            simple(MachineKind.COIL_FORMER_MK3);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> COIL_FORMER_MK4_SCREEN_HANDLER =
            simple(MachineKind.COIL_FORMER_MK4);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> COIL_FORMER_MK5_SCREEN_HANDLER =
            simple(MachineKind.COIL_FORMER_MK5);

    public static final ScreenHandlerType<SimpleMachineScreenHandler> ELECTRIC_FURNACE_MK1_SCREEN_HANDLER =
            simple(MachineKind.ELECTRIC_FURNACE_MK1);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> ELECTRIC_FURNACE_MK2_SCREEN_HANDLER =
            simple(MachineKind.ELECTRIC_FURNACE_MK2);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> ELECTRIC_FURNACE_MK3_SCREEN_HANDLER =
            simple(MachineKind.ELECTRIC_FURNACE_MK3);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> ELECTRIC_FURNACE_MK4_SCREEN_HANDLER =
            simple(MachineKind.ELECTRIC_FURNACE_MK4);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> ELECTRIC_FURNACE_MK5_SCREEN_HANDLER =
            simple(MachineKind.ELECTRIC_FURNACE_MK5);

    public static final ScreenHandlerType<SimpleMachineScreenHandler> ALLOY_SMELTER_MK1_SCREEN_HANDLER =
            simple(MachineKind.ALLOY_SMELTER_MK1);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> ALLOY_SMELTER_MK2_SCREEN_HANDLER =
            simple(MachineKind.ALLOY_SMELTER_MK2);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> ALLOY_SMELTER_MK3_SCREEN_HANDLER =
            simple(MachineKind.ALLOY_SMELTER_MK3);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> ALLOY_SMELTER_MK4_SCREEN_HANDLER =
            simple(MachineKind.ALLOY_SMELTER_MK4);
    public static final ScreenHandlerType<SimpleMachineScreenHandler> ALLOY_SMELTER_MK5_SCREEN_HANDLER =
            simple(MachineKind.ALLOY_SMELTER_MK5);

    private static ScreenHandlerType<SimpleMachineScreenHandler> simple(MachineKind kind) {
        ScreenHandlerType<SimpleMachineScreenHandler> type = Registry.register(
                Registries.SCREEN_HANDLER,
                Identifier.of(Annihilation.MOD_ID, kind.id()),
                new ExtendedScreenHandlerType<>(
                        (syncId, inventory, data) -> new SimpleMachineScreenHandler(syncId, inventory, data),
                        SimpleMachineData.CODEC));
        TYPES.put(kind, type);
        return type;
    }

    public static ScreenHandlerType<SimpleMachineScreenHandler> typeFor(MachineKind kind) {
        return TYPES.get(kind);
    }

    /** 显式入口：访问本类即触发静态字段初始化。 */
    public static void register() {
    }

    private ModScreenHandlers() {
    }
}
