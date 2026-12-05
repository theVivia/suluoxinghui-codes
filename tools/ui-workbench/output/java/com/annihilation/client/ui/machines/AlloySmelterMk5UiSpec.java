package com.annihilation.client.ui.machines;

import com.annihilation.Annihilation;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegTheme;
import net.minecraft.util.Identifier;

/**
 * 自动生成自 tools/ui-workbench/blueprints/alloy_smelter_mk5.json。
 * 合金冶炼炉 Mk.V (ALLOY-MK5) — 坐标与动效语言常量。
 *
 * ScreenHandler 中可直接引用 SLOT_*_X / SLOT_*_Y 与 PLAYER_INV_X / Y，确保与贴图零像素错位。
 */
public final class AlloySmelterMk5UiSpec {

    public static final String MACHINE_ID = "alloy_smelter_mk5";
    public static final int WIDTH = 210;
    public static final int HEIGHT = 184;
    public static final Identifier TEXTURE = Identifier.of(Annihilation.MOD_ID, "textures/gui/machines/alloy_smelter_mk5.png");
    public static final UegTheme THEME = UegTheme.E6_ANNIHILATION;

    // 机器物品槽位坐标（已按 MC 16x16 物品居中偏移 +1px）
    public static final int SLOT_IN_0_INDEX = 0;
    public static final int SLOT_IN_0_X = 18;
    public static final int SLOT_IN_0_Y = 37;
    public static final int SLOT_IN_1_INDEX = 1;
    public static final int SLOT_IN_1_X = 37;
    public static final int SLOT_IN_1_Y = 37;
    public static final int SLOT_IN_2_INDEX = 2;
    public static final int SLOT_IN_2_X = 56;
    public static final int SLOT_IN_2_Y = 37;
    public static final int SLOT_IN_3_INDEX = 3;
    public static final int SLOT_IN_3_X = 75;
    public static final int SLOT_IN_3_Y = 37;
    public static final int SLOT_IN_4_INDEX = 4;
    public static final int SLOT_IN_4_X = 27;
    public static final int SLOT_IN_4_Y = 57;
    public static final int SLOT_IN_5_INDEX = 5;
    public static final int SLOT_IN_5_X = 46;
    public static final int SLOT_IN_5_Y = 57;
    public static final int SLOT_IN_6_INDEX = 6;
    public static final int SLOT_IN_6_X = 65;
    public static final int SLOT_IN_6_Y = 57;
    public static final int SLOT_OUT_0_INDEX = 7;
    public static final int SLOT_OUT_0_X = 136;
    public static final int SLOT_OUT_0_Y = 47;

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

    private AlloySmelterMk5UiSpec() {
    }
}
