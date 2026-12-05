package com.annihilation.client.ui.machines;

import com.annihilation.Annihilation;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegTheme;
import net.minecraft.util.Identifier;

/**
 * 自动生成自 tools/ui-workbench/blueprints/gear_cutter_mk5.json。
 * 齿轮加工机 Mk.V (GEARCUT-MK5) — 坐标与动效语言常量。
 *
 * ScreenHandler 中可直接引用 SLOT_*_X / SLOT_*_Y 与 PLAYER_INV_X / Y，确保与贴图零像素错位。
 */
public final class GearCutterMk5UiSpec {

    public static final String MACHINE_ID = "gear_cutter_mk5";
    public static final int WIDTH = 210;
    public static final int HEIGHT = 184;
    public static final Identifier TEXTURE = Identifier.of(Annihilation.MOD_ID, "textures/gui/machines/gear_cutter_mk5.png");
    public static final UegTheme THEME = UegTheme.E6_ANNIHILATION;

    // 机器物品槽位坐标（已按 MC 16x16 物品居中偏移 +1px）
    public static final int SLOT_IN_0_INDEX = 0;
    public static final int SLOT_IN_0_X = 19;
    public static final int SLOT_IN_0_Y = 37;
    public static final int SLOT_OUT_0_INDEX = 7;
    public static final int SLOT_OUT_0_X = 19;
    public static final int SLOT_OUT_0_Y = 69;
    public static final int SLOT_IN_1_INDEX = 1;
    public static final int SLOT_IN_1_X = 39;
    public static final int SLOT_IN_1_Y = 37;
    public static final int SLOT_OUT_1_INDEX = 8;
    public static final int SLOT_OUT_1_X = 39;
    public static final int SLOT_OUT_1_Y = 69;
    public static final int SLOT_IN_2_INDEX = 2;
    public static final int SLOT_IN_2_X = 59;
    public static final int SLOT_IN_2_Y = 37;
    public static final int SLOT_OUT_2_INDEX = 9;
    public static final int SLOT_OUT_2_X = 59;
    public static final int SLOT_OUT_2_Y = 69;
    public static final int SLOT_IN_3_INDEX = 3;
    public static final int SLOT_IN_3_X = 79;
    public static final int SLOT_IN_3_Y = 37;
    public static final int SLOT_OUT_3_INDEX = 10;
    public static final int SLOT_OUT_3_X = 79;
    public static final int SLOT_OUT_3_Y = 69;
    public static final int SLOT_IN_4_INDEX = 4;
    public static final int SLOT_IN_4_X = 99;
    public static final int SLOT_IN_4_Y = 37;
    public static final int SLOT_OUT_4_INDEX = 11;
    public static final int SLOT_OUT_4_X = 99;
    public static final int SLOT_OUT_4_Y = 69;
    public static final int SLOT_IN_5_INDEX = 5;
    public static final int SLOT_IN_5_X = 119;
    public static final int SLOT_IN_5_Y = 37;
    public static final int SLOT_OUT_5_INDEX = 12;
    public static final int SLOT_OUT_5_X = 119;
    public static final int SLOT_OUT_5_Y = 69;
    public static final int SLOT_IN_6_INDEX = 6;
    public static final int SLOT_IN_6_X = 139;
    public static final int SLOT_IN_6_Y = 37;
    public static final int SLOT_OUT_6_INDEX = 13;
    public static final int SLOT_OUT_6_X = 139;
    public static final int SLOT_OUT_6_Y = 69;

    // 玩家背包与快捷栏坐标
    public static final int PLAYER_INV_X = 25;
    public static final int PLAYER_INV_Y = 105;
    public static final int PLAYER_HOTBAR_Y = 163;

    // UEG Motion Language 动效规范
    public static final UegMotion.Spec MOTION = new UegMotion.Spec(
            UegMotion.BootMode.CENTER_EXPAND,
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

    private GearCutterMk5UiSpec() {
    }
}
