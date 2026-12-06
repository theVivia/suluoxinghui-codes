package com.annihilation.aether.registry;

import com.annihilation.Annihilation;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.SoundEvent;
import net.minecraft.util.Identifier;

public final class AetherSounds {

    public static final Identifier AETHER_PULSE_ID = Annihilation.id("aether_pulse");
    public static final SoundEvent AETHER_PULSE = SoundEvent.of(AETHER_PULSE_ID);

    public static void register() {
        Registry.register(Registries.SOUND_EVENT, AETHER_PULSE_ID, AETHER_PULSE);
    }

    private AetherSounds() {
    }
}
