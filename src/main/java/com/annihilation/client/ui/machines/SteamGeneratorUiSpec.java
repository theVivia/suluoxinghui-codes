package com.annihilation.client.ui.machines;

import com.annihilation.Annihilation;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegTheme;
import net.minecraft.util.Identifier;

/**
 * 自动生成自 tools/ui-workbench/blueprints/steam_generator.json。
 * 蒸汽发电机 (STEAMGEN-01) — 坐标与动效语言常量。
 *
 * ScreenHandler 中可直接引用 SLOT_*_X / SLOT_*_Y 与 PLAYER_INV_X / Y，确保与贴图零像素错位。
 */
public final class SteamGeneratorUiSpec {

    public static final String MACHINE_ID = "steam_generator";
    public static final int WIDTH = 210;
    public static final int HEIGHT = 184;
    public static final Identifier TEXTURE = Identifier.of(Annihilation.MOD_ID, "textures/gui/machines/steam_generator.png");
    public static final UegTheme THEME = UegTheme.E2_ELECTRIC;

    // 机器物品槽位坐标（已按 MC 16x16 物品居中偏移 +1px）
    public static final int SLOT_FLUID_IN_INDEX = 0;
    public static final int SLOT_FLUID_IN_X = 43;
    public static final int SLOT_FLUID_IN_Y = 49;

    // 玩家背包与快捷栏坐标
    public static final int PLAYER_INV_X = 25;
    public static final int PLAYER_INV_Y = 105;
    public static final int PLAYER_HOTBAR_Y = 163;

    // UEG Motion Language 动效规范
    public static final UegMotion.Spec MOTION = new UegMotion.Spec(
            UegMotion.BootMode.SCAN_REVEAL,
            280,
            "ease_out_expo",
            true,
            true,
            22.0f,
            0.13f,
            1050,
            150,
            1.8f,
            2.2f,
            2300,
            1050,
            480,
            true
    );

    private SteamGeneratorUiSpec() {
    }
}
