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
 * 15 台现代化工、正反物质奇点与 E6 终局机器统一 UEG 工业终端界面：
 * - 为 `EP 环境多相捕集塔` 专门渲染 11 柱全彩实时群系丰度光谱仪（CRT Abundance Spectrometer）；
 * - 为其余 14 台设备渲染双流体储罐、动态工艺进度指示器、CRT 示波器波形、失超/高空/约束环诊断信标。
 */
public class AetherMachineUegScreen extends UegMachineScreen<AetherMachineScreenHandler> {

    public static final Identifier TEXTURE = Identifier.of(Annihilation.MOD_ID, "textures/gui/machines/aether_chemical_unit.png");
    public static final int PANEL_W = 210;
    public static final int PANEL_H = 204;

    private static final UegMotion.Spec MOTION_SPEC = new UegMotion.Spec(
            UegMotion.BootMode.TELEMETRY_LOCK,
            260, "ease_out_expo", true,
            true, 24.0f, 0.13f,
            950, 140, 2.0f, 2.4f,
            2100, 950, 420, true
    );

    public AetherMachineUegScreen(AetherMachineScreenHandler handler, PlayerInventory inventory, Text title) {
        super(handler, inventory, title, TEXTURE, PANEL_W, PANEL_H, themeFor(handler.kind()), MOTION_SPEC);
    }

    private static UegTheme themeFor(AetherMachineKind kind) {
        return switch (kind) {
            case INDUSTRIAL_ELECTROLYZER, CHEMICAL_LEACHING_REACTOR -> UegTheme.E2_ELECTRIC;
            case ELEMENT_PURIFIER, MIXER_SETTLER_BANK, CRYOGENIC_DISTILLATION_COLUMN, MATTER_COMPRESSOR -> UegTheme.E3_NUCLEAR;
            case CZOCHRALSKI_PULLER, SUPERCRITICAL_LYOPHILIZER, HIP_ELEMENT_COMPRESSOR, ANTIMATTER_COLLECTOR -> UegTheme.E4_FUSION;
            default -> UegTheme.E6_ANNIHILATION;
        };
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

        // 顶栏设备代号与状态信标
        UegPrimitives.drawTelemetryText(context, this.textRenderer,
                kind.uegCode(), left + 10, top + 8, 160, "left", this.theme.accentSecondary());
        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 24, 10, resolveStatus(), this.theme, this.motion);

        // 左侧输入流体罐 (15, 34, 18×44)
        UegPrimitives.drawFluidTank(context, left + 15, top + 34, 18, 44, inTank01(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer,
                Math.round(inTank01() * 100) + "%", left + 10, top + 103, 28, "center", this.theme.accentPrimary());

        // 中央工艺遥测 / 11 柱光谱区 (64, 32, 56×66)
        if (kind == AetherMachineKind.ELEMENT_PURIFIER) {
            renderEpSpectrometer(context, left + 64, top + 32, 56, 52);
            UegPrimitives.drawProgressIndicator(context, left + 66, top + 86, 52, 10,
                    progress01(), "alloy_merge", this.theme, this.motion);
        } else {
            UegPrimitives.drawWaveform(context, left + 65, top + 33, 54, 22,
                    progress01() > 0 ? 0.88f : 0.22f, "electric", this.theme);
            UegPrimitives.drawProgressIndicator(context, left + 66, top + 58, 52, 16,
                    progress01(), kind.progressStyle(), this.theme, this.motion);
            String diag = diagnosticLine(kind);
            UegPrimitives.drawTelemetryText(context, this.textRenderer,
                    diag, left + 63, top + 78, 58, "center",
                    handler.getStatusCode() == 2 ? this.theme.statusAlert() : this.theme.accentPrimary());
            UegPrimitives.drawTelemetryText(context, this.textRenderer,
                    formatPower(kind.energyPerTick()) + "/t", left + 63, top + 89, 58, "center", this.theme.textSecondary());
        }

        // 右侧输出流体罐 (150, 34, 18×44)
        UegPrimitives.drawFluidTank(context, left + 150, top + 34, 18, 44, outTank01(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer,
                Math.round(outTank01() * 100) + "%", left + 145, top + 80, 28, "center", this.theme.accentPrimary());

        // 右侧分段式储能柱 (176, 34, 16×58)
        UegPrimitives.drawSegmentedEnergyBar(context, left + 176, top + 34, 16, 58, energy01(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer,
                Math.round(energy01() * 100) + "%", left + 170, top + 95, 28, "center", this.theme.accentPrimary());
    }

    private void renderEpSpectrometer(DrawContext ctx, int x, int y, int w, int h) {
        ctx.fill(x, y, x + w, y + h, UegTheme.withAlpha(this.theme.bgOuter(), 0.85f));
        UegPrimitives.drawCornerBrackets(ctx, x, y, w, h, 3, this.theme.accentSecondary());

        int maxPermille = 150;
        for (int i = 0; i < ElementType.VALUES.length; i++) {
            maxPermille = Math.max(maxPermille, handler.getSpectrumPermille(i));
        }

        int barTop = y + 10;
        int barBottom = y + h - 4;
        int availH = Math.max(8, barBottom - barTop);

        UegPrimitives.drawTelemetryText(ctx, this.textRenderer,
                "11-EL SPECTRUM", x + 2, y + 2, w - 4, "center", this.theme.accentSecondary());

        for (int i = 0; i < ElementType.VALUES.length; i++) {
            ElementType el = ElementType.VALUES[i];
            int bx = x + 3 + i * 5;
            int permille = handler.getSpectrumPermille(i);
            int fillH = Math.max(2, Math.round((permille / (float) maxPermille) * availH));
            ctx.fill(bx, barTop, bx + 3, barBottom, 0x441A2430);
            ctx.fill(bx, barBottom - fillH, bx + 3, barBottom, el.primaryColor());
            ctx.fill(bx, barBottom - fillH, bx + 3, barBottom - fillH + 1, el.secondaryColor());
        }
    }

    private String diagnosticLine(AetherMachineKind kind) {
        int st = handler.getStatusCode();
        if (st == 2) return "QUENCH ALERT!";
        if (st == 3) return "REQ Y>=128 SKY";
        if (st == 4) return "MAG-LOCK OK";
        if (kind == AetherMachineKind.ANTIMATTER_COLLECTOR) {
            return "ALT Y=" + handler.getAltitudeY();
        }
        return "PROC " + Math.round(progress01() * 100) + "%";
    }

    private static String formatPower(long e) {
        if (e >= 1_000_000_000L) return (e / 1_000_000_000L) + "G E";
        if (e >= 1_000_000L) return (e / 1_000_000L) + "M E";
        if (e >= 1_000L) return (e / 1_000L) + "k E";
        return e + " E";
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 15, top + 34, 18, 44)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("INPUT SOLVENT // 进料储罐"),
                    Text.literal(AetherMachineBlockEntity.fluidLabel(handler.getInputFluidCode())),
                    Text.literal(handler.getInputTankMb() + " / 16000 mB")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 150, top + 34, 18, 44)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("OUTPUT LIQUOR // 产出储罐"),
                    Text.literal(AetherMachineBlockEntity.fluidLabel(handler.getOutputFluidCode())),
                    Text.literal(handler.getOutputTankMb() + " / 16000 mB")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 176, top + 34, 16, 58)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("POWER MATRIX // 64-BIT 储能监控"),
                    Text.literal(formatPower(handler.getEnergy()) + " / " + formatPower(handler.getCapacity())
                            + " (" + Math.round(energy01() * 100) + "%)"),
                    Text.literal("额定功率: " + formatPower(handler.kind().energyPerTick()) + "/t")
            ));
            return;
        }
        if (handler.kind() == AetherMachineKind.ELEMENT_PURIFIER
                && UegPrimitives.isInside(mouseX, mouseY, left + 64, top + 32, 56, 52)) {
            List<Text> specLines = new ArrayList<>();
            specLines.add(Text.literal("EP // 当前坐标 11 本征元素实时丰度谱"));
            for (int i = 0; i < ElementType.VALUES.length; i++) {
                ElementType el = ElementType.VALUES[i];
                float pct = handler.getSpectrumPermille(i) / 10.0f;
                specLines.add(Text.literal(String.format("• [%s · E%d] %5.1f%%", el.nameZh(), el.eraTier(), pct))
                        .styled(s -> s.withColor(el.primaryColor())));
            }
            specLines.add(Text.literal("溶剂门限: 水(E3) / 冷却液(E4) / 液态以太(全11相)"));
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, specLines);
        }
    }
}
