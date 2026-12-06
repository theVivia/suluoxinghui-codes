package com.annihilation.registry;

import com.annihilation.Annihilation;
import com.annihilation.fluid.CoolantFluid;
import net.minecraft.fluid.Fluid;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;

public final class ModFluids {

    public static final Fluid COOLANT = new CoolantFluid.Still();
    public static final Fluid FLOWING_COOLANT = new CoolantFluid.Flowing();

    public static void register() {
        Registry.register(Registries.FLUID, Annihilation.id("coolant"), COOLANT);
        Registry.register(Registries.FLUID, Annihilation.id("flowing_coolant"), FLOWING_COOLANT);
    }

    private ModFluids() {
    }
}
