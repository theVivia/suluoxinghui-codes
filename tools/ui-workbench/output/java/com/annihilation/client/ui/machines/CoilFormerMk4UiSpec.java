package com.annihilation.client.ui.machines;

import com.annihilation.Annihilation;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegTheme;
import net.minecraft.util.Identifier;

/**
 * 自动生成自 tools/ui-workbench/blueprints/coil_former_mk4.json。
 * 线圈成型器 Mk.IV (COILFRM-MK4) — 坐标与动效语言常量。
 *
 * ScreenHandler 中可直接引用 SLOT_*_X / SLOT_*_Y 与 PLAYER_INV_X / Y，确保与贴图零像素错位。
 */
public final class CoilFormerMk4UiSpec {

    public static final String MACHINE_ID = "coil_former_mk4";
    public static final int WIDTH = 210;
    public static final int HEIGHT = 184;
    public static final Identifier TEXTURE = Identifier.of(Annihilation.MOD_ID, "textures/gui/machines/coil_former_mk4.png");
    public static final UegTheme THEME = UegTheme.E4_FUSION;

    // 机器物品槽位坐标（已按 MC 16x16 物品居中偏移 +1px）
    public static final int SLOT_IN_0_INDEX = 0;
    public static final int SLOT_IN_0_X = 27;
    public static final int SLOT_IN_0_Y = 37;
    public static final int SLOT_OUT_0_INDEX = 5;
    public static final int SLOT_OUT_0_X = 27;
    public static final int SLOT_OUT_0_Y = 69;
    public static final int SLOT_IN_1_INDEX = 1;
    public static final int SLOT_IN_1_X = 53;
    public static final int SLOT_IN_1_Y = 37;
    public static final int SLOT_OUT_1_INDEX = 6;
    public static final int SLOT_OUT_1_X = 53;
    public static final int SLOT_OUT_1_Y = 69;
    public static final int SLOT_IN_2_INDEX = 2;
    public static final int SLOT_IN_2_X = 79;
    public static final int SLOT_IN_2_Y = 37;
    public static final int SLOT_OUT_2_INDEX = 7;
    public static final int SLOT_OUT_2_X = 79;
    public static final int SLOT_OUT_2_Y = 69;
    public static final int SLOT_IN_3_INDEX = 3;
    public static final int SLOT_IN_3_X = 105;
    public static final int SLOT_IN_3_Y = 37;
    public static final int SLOT_OUT_3_INDEX = 8;
    public static final int SLOT_OUT_3_X = 105;
    public static final int SLOT_OUT_3_Y = 69;
    public static final int SLOT_IN_4_INDEX = 4;
    public static final int SLOT_IN_4_X = 131;
    public static final int SLOT_IN_4_Y = 37;
    public static final int SLOT_OUT_4_INDEX = 9;
    public static final int SLOT_OUT_4_X = 131;
    public static final int SLOT_OUT_4_Y = 69;

    // 玩家背包与快捷栏坐标
    public static final int PLAYER_INV_X = 25;
    public static final int PLAYER_INV_Y = 105;
    public static final int PLAYER_HOTBAR_Y = 163;

    // UEG Motion Language 动效规范
    public static final UegMotion.Spec MOTION = new UegMotion.Spec(
            UegMotion.BootMode.TELEMETRY_LOCK,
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

    private CoilFormerMk4UiSpec() {
    }
}
