package com.annihilation.aether.registry;

import com.annihilation.Annihilation;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.SoundEvent;
import net.minecraft.util.Identifier;

/**
 * 全模组 16 套专属工业机器、UI 全息交互、魔导神兵、元素反应与亚空间生物音效注册表。
 */
public final class AetherSounds {

    public static final SoundEvent AETHER_PULSE = reg("aether_pulse");
    public static final SoundEvent MACHINE_ELECTROLYZER_HUM = reg("machine_electrolyzer_hum");
    public static final SoundEvent MACHINE_CHEMICAL_BUBBLE = reg("machine_chemical_bubble");
    public static final SoundEvent MACHINE_CRYO_HISS = reg("machine_cryo_hiss");
    public static final SoundEvent MACHINE_PRESS_THUMP = reg("machine_press_thump");
    public static final SoundEvent MACHINE_COLLIDER_CHARGE = reg("machine_collider_charge");
    public static final SoundEvent MACHINE_VOID_GENESIS = reg("machine_void_genesis");
    public static final SoundEvent WEAPON_BLADE_SLASH = reg("weapon_blade_slash");
    public static final SoundEvent WEAPON_RAILBOW_FIRE = reg("weapon_railbow_fire");
    public static final SoundEvent WEAPON_ANNIHILATION_ERASE = reg("weapon_annihilation_erase");
    public static final SoundEvent REACTION_TRIGGER = reg("reaction_trigger");
    public static final SoundEvent ENTITY_VOIDSPAWN_SCREECH = reg("entity_voidspawn_screech");
    public static final SoundEvent UI_OPEN_BOOT = reg("ui_open_boot");
    public static final SoundEvent UI_CLOSE_SHUT = reg("ui_close_shut");
    public static final SoundEvent UI_CLICK_BLIP = reg("ui_click_blip");
    public static final SoundEvent UI_RESEARCH_UNLOCK = reg("ui_research_unlock");

    private static SoundEvent reg(String path) {
        Identifier id = Annihilation.id(path);
        return Registry.register(Registries.SOUND_EVENT, id, SoundEvent.of(id));
    }

    public static void register() {
        // 静态初始化即完成全部注册
    }

    private AetherSounds() {
    }
}
