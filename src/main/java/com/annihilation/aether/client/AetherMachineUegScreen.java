package com.annihilation.aether.client;

import com.annihilation.Annihilation;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.machine.AetherMachineBlockEntity;
import com.annihilation.aether.machine.AetherMachineKind;
import com.annihilation.aether.machine.AetherMachineScreenHandler;
import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegPrimitives;
import com.annihilation.client.ui.UegTheme;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

import java.util.ArrayList;
import java.util.List;

/**
 * 15 台现代化工、正反物质奇点与 E6 终局机器统一官方 UEG 终端界面：
 * - 100% 沿用 tools/ui-workbench 生成的 210×184 分时代 UEG 底图（斜切时代徽章、像素代号/序列号、
 *   切角子舱、刻度储罐、斜纹警示带 LOGISTICS BAY // 36-SLOT），与 Mk.1~Mk.5 及冷却液加工器视觉完全一致；
 * - EP 环境多相捕集塔在中央 CRT 窗口实时绘制 11 柱全彩丰度光谱仪（按 12 宫格原设精确色值）。
 */
public class AetherMachineUegScreen extends UegMachineScreen<AetherMachineScreenHandler> {

    public static final int PANEL_W = 210;
    public static final int PANEL_H = 184;

    public AetherMachineUegScreen(AetherMachineScreenHandler handler, PlayerInventory inventory, Text title) {
        super(handler, inventory, title,
                textureFor(handler.kind()),
                PANEL_W,
                PANEL_H,
                themeFor(handler.kind()),
                motionFor(handler.kind()));
    }

    private static Identifier textureFor(AetherMachineKind kind) {
        return Identifier.of(Annihilation.MOD_ID, "textures/gui/machines/" + kind.id() + ".png");
    }

    private static UegTheme themeFor(AetherMachineKind kind) {
        return switch (kind) {
            case INDUSTRIAL_ELECTROLYZER, WET_ACID_SYNTHESIZER, CHEMICAL_LEACHING_REACTOR,
                 DATA_RESEARCH_TERMINAL -> UegTheme.E2_ELECTRIC;
            case ELEMENT_PURIFIER, MIXER_SETTLER_BANK, CRYOGENIC_DISTILLATION_COLUMN,
                 MATTER_COMPRESSOR, TOKAMAK_FUSION_REACTOR -> UegTheme.E3_NUCLEAR;
            case CZOCHRALSKI_PULLER, SUPERCRITICAL_LYOPHILIZER, HIP_ELEMENT_COMPRESSOR,
                 AETHER_PHASE_REACTOR, ANTIMATTER_COLLECTOR -> UegTheme.E4_FUSION;
            case ANNIHILATION_CHAMBER, SINGULARITY_PRESS, ANNIHILATION_POWER_CORE -> UegTheme.E6_ANNIHILATION;
            case VOID_CREATION_FURNACE, WORLD_GENE_BANK, WORLD_ENVIRONMENT_BANK -> UegTheme.E6_GENESIS;
        };
    }

    private static UegMotion.Spec motionFor(AetherMachineKind kind) {
        UegMotion.BootMode mode = switch (kind) {
            case DATA_RESEARCH_TERMINAL, ELEMENT_PURIFIER, CZOCHRALSKI_PULLER, SUPERCRITICAL_LYOPHILIZER,
                 ANTIMATTER_COLLECTOR, WORLD_GENE_BANK, WORLD_ENVIRONMENT_BANK -> UegMotion.BootMode.TELEMETRY_LOCK;
            case HIP_ELEMENT_COMPRESSOR, AETHER_PHASE_REACTOR, ANNIHILATION_CHAMBER,
                 SINGULARITY_PRESS, VOID_CREATION_FURNACE,
                 TOKAMAK_FUSION_REACTOR, ANNIHILATION_POWER_CORE -> UegMotion.BootMode.CENTER_EXPAND;
            default -> UegMotion.BootMode.SCAN_REVEAL;
        };
        return new UegMotion.Spec(
                mode, 280, "ease_out_expo", true,
                true, 22.0f, 0.13f,
                1050, 150, 1.8f, 2.2f,
                2300, 1050, 480, true
        );
    }

    private float progress01() {
        return Math.min(1.0f, handler.getProgress() / (float) handler.getMaxProgress());
    }

    private float energy01() {
        long cap = Math.max(1L, handler.getCapacity());
        return (float) Math.min(1.0, handler.getEnergy() / (double) cap);
    }

    private float inTank01() {
        return Math.min(1.0f, handler.getInputTankMb() / 16000.0f);
    }

    private float outTank01() {
        return Math.min(1.0f, handler.getOutputTankMb() / 16000.0f);
    }

    private UegMotion.MachineStatus resolveStatus() {
        int code = handler.getStatusCode();
        if (code == 2) return UegMotion.MachineStatus.ALERT;
        if (code == 3) return UegMotion.MachineStatus.WARNING;
        if (code == 4 || code == 1 || handler.getProgress() > 0) return UegMotion.MachineStatus.ACTIVE;
        return UegMotion.MachineStatus.IDLE;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        AetherMachineKind kind = handler.kind();

        // 顶栏右侧状态心跳灯（严格对齐 blueprints/*.json: x=176, y=7, w=22, h=9）
        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, resolveStatus(), this.theme, this.motion);

        // 左舱 IN-L 进料流体罐（x=15, y=38, w=18, h=30）
        UegPrimitives.drawFluidTank(context, left + 15, top + 38, 18, 30, inTank01(), this.theme, this.motion);

        // 中央工艺舱动态遥测 / EP 11 柱光谱仪
        if (kind == AetherMachineKind.ELEMENT_PURIFIER) {
            renderEpSpectrometer(context, left + 66, top + 38, 49, 26);
            UegPrimitives.drawProgressIndicator(context, left + 85, top + 69, 30, 15,
                    progress01(), kind.progressStyle(), this.theme, this.motion);
        } else {
            UegPrimitives.drawProgressIndicator(context, left + 67, top + 40, 47, 15,
                    progress01(), kind.progressStyle(), this.theme, this.motion);
            UegPrimitives.drawTelemetryText(context, this.textRenderer,
                    diagnosticLine(kind), left + 66, top + 58, 49, "center",
                    handler.getStatusCode() == 2 ? this.theme.statusAlert() : this.theme.accentPrimary());
            UegPrimitives.drawTelemetryText(context, this.textRenderer,
                    (kind.isGenerator() ? "+" : "") + formatPower(kind.energyPerTick()) + "/t",
                    left + 85, top + 73, 31, "center",
                    kind.isGenerator() ? this.theme.statusOk() : this.theme.textSecondary());
        }

        // 右中舱 OUT 产出流体罐（x=149, y=38, w=18, h=38）+ 底部读数（x=145, y=79, w=26）
        UegPrimitives.drawFluidTank(context, left + 149, top + 38, 18, 38, outTank01(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer,
                Math.round(outTank01() * 100) + "%", left + 145, top + 79, 26, "center", this.theme.accentPrimary());

        // 最右舱 PWR 分段储能柱（x=180, y=38, w=14, h=38）+ 底部读数（x=175, y=79, w=24）
        UegPrimitives.drawSegmentedEnergyBar(context, left + 180, top + 38, 14, 38, energy01(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer,
                Math.round(energy01() * 100) + "%", left + 175, top + 79, 24, "center", this.theme.accentPrimary());
    }

    private void renderEpSpectrometer(DrawContext ctx, int x, int y, int w, int h) {
        int maxPermille = 150;
        for (int i = 0; i < ElementType.VALUES.length; i++) {
            maxPermille = Math.max(maxPermille, handler.getSpectrumPermille(i));
        }
        int barTop = y + 3;
        int barBottom = y + h - 3;
        int availH = Math.max(6, barBottom - barTop);

        // 11 柱 × (3px 宽 + 1px 间距) = 43px，居中于 49px 视窗内
        int startX = x + 3;
        for (int i = 0; i < ElementType.VALUES.length; i++) {
            ElementType el = ElementType.VALUES[i];
            int bx = startX + i * 4;
            int permille = handler.getSpectrumPermille(i);
            int fillH = Math.max(2, Math.round((permille / (float) maxPermille) * availH));
            ctx.fill(bx, barTop, bx + 3, barBottom, 0x33162028);
            ctx.fill(bx, barBottom - fillH, bx + 3, barBottom, el.primaryColor());
            ctx.fill(bx, barBottom - fillH, bx + 3, barBottom - fillH + 1, el.secondaryColor());
        }
    }

    private String diagnosticLine(AetherMachineKind kind) {
        int st = handler.getStatusCode();
        if (st == 2) return "QUENCH!";
        if (st == 3) return "REQ Y>=128";
        if (st == 4) return "MAG-LOCK";
        if (kind == AetherMachineKind.ANTIMATTER_COLLECTOR) {
            return "Y=" + handler.getAltitudeY();
        }
        return "PROC " + Math.round(progress01() * 100) + "%";
    }

    private static String formatPower(long e) {
        if (e >= 1_000_000_000L) return (e / 1_000_000_000L) + "GE";
        if (e >= 1_000_000L) return (e / 1_000_000L) + "ME";
        if (e >= 1_000L) return (e / 1_000L) + "kE";
        return e + "E";
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 15, top + 38, 18, 30)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("INPUT SOLVENT // 进料储罐"),
                    Text.literal(AetherMachineBlockEntity.fluidLabel(handler.getInputFluidCode())),
                    Text.literal(handler.getInputTankMb() + " / 16000 mB")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 149, top + 38, 18, 38)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("OUTPUT LIQUOR // 产出储罐"),
                    Text.literal(AetherMachineBlockEntity.fluidLabel(handler.getOutputFluidCode())),
                    Text.literal(handler.getOutputTankMb() + " / 16000 mB")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 180, top + 38, 14, 38)) {
            String ratePrefix = handler.kind().isGenerator() ? "基础产能: +" : "额定功率: ";
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal(handler.kind().isGenerator() ? "OUTPUT BUS // 产能并网总线" : "POWER CORE // 储能监控"),
                    Text.literal(formatPower(handler.getEnergy()) + " / " + formatPower(handler.getCapacity())
                            + " (" + Math.round(energy01() * 100) + "%)"),
                    Text.literal(ratePrefix + formatPower(handler.kind().energyPerTick()) + "/t")
            ));
            return;
        }
        if (handler.kind() == AetherMachineKind.ELEMENT_PURIFIER
                && UegPrimitives.isInside(mouseX, mouseY, left + 66, top + 38, 49, 26)) {
            List<Text> specLines = new ArrayList<>();
            specLines.add(Text.literal("EP // 当前坐标 11 本征元素实时丰度谱"));
            for (int i = 0; i < ElementType.VALUES.length; i++) {
                ElementType el = ElementType.VALUES[i];
                float pct = handler.getSpectrumPermille(i) / 10.0f;
                specLines.add(Text.literal(String.format("• [%s · E%d] %5.1f%%", el.nameZh(), el.eraTier(), pct))
                        .styled(s -> s.withColor(el.primaryColor())));
            }
            specLines.add(Text.literal("元素平等: 全11相按地貌抽取 | 倍率: 水1× / 冷却液2× / 以太4×"));
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, specLines);
        }
    }
}
