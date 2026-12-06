package com.annihilation.client.ui;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.narration.NarrationMessageBuilder;
import net.minecraft.client.gui.widget.PressableWidget;
import net.minecraft.text.Text;

/**
 * 流浪地球 / UEG 硬科幻战术开关按钮（Minecraft 1.21.1 Fabric）。
 *
 * 彻底替代突兀的原版石灰色 ButtonWidget：
 * - 深钢凹陷面板 + 警示/正常双态边线 + 四角 L 型准星括号
 * - 左侧状态 LED 灯珠 + 悬停微辉光 + 0.75f 自动缩窄精密居中字体
 */
public class UegButtonWidget extends PressableWidget {

    public enum Style {
        PRIMARY,
        DANGER,
        SAFE
    }

    private final UegTheme theme;
    private final Runnable onPressAction;
    private Style style;

    public UegButtonWidget(
            int x,
            int y,
            int width,
            int height,
            Text message,
            UegTheme theme,
            Style style,
            Runnable onPressAction
    ) {
        super(x, y, width, height, message);
        this.theme = theme;
        this.style = style;
        this.onPressAction = onPressAction;
    }

    public void setStyle(Style style) {
        this.style = style;
    }

    @Override
    public void onPress() {
        if (this.onPressAction != null) {
            this.onPressAction.run();
        }
    }

    @Override
    protected void renderWidget(DrawContext context, int mouseX, int mouseY, float delta) {
        int x = getX();
        int y = getY();
        int w = getWidth();
        int h = getHeight();
        boolean hovered = isHovered();

        int accent = switch (this.style) {
            case DANGER -> this.theme.statusAlert();
            case SAFE -> this.theme.statusOk();
            case PRIMARY -> this.theme.accentPrimary();
        };

        // 深钢凹陷底板 + 悬停柔和染色层
        int bg = hovered
                ? UegTheme.withAlpha(this.theme.bgPanel(), 0.98f)
                : UegTheme.withAlpha(this.theme.bgOuter(), 0.96f);
        context.fill(x, y, x + w, y + h, bg);
        context.fill(x + 1, y + 1, x + w - 1, y + h - 1,
                UegTheme.withAlpha(accent, hovered ? 0.22f : 0.10f));

        // 1px 外框 + 四角亮色定位括号
        int borderCol = hovered ? accent : UegTheme.withAlpha(accent, 0.72f);
        context.fill(x, y, x + w, y + 1, borderCol);
        context.fill(x, y + h - 1, x + w, y + h, borderCol);
        context.fill(x, y, x + 1, y + h, borderCol);
        context.fill(x + w - 1, y, x + w, y + h, borderCol);
        UegPrimitives.drawCornerBrackets(context, x, y, w, h, 3, hovered ? 0xFFFFFFFF : accent);

        // 左侧战术指示 LED 灯珠
        int ledX = x + 5;
        int ledY = y + Math.max(3, (h - 6) / 2);
        context.fill(ledX, ledY, ledX + 3, ledY + 6, accent);
        context.fill(ledX + 1, ledY + 1, ledX + 2, ledY + 3, 0xCCFFFFFF);

        // 右侧装饰微刻度
        context.fill(x + w - 6, y + 4, x + w - 4, y + h - 4, UegTheme.withAlpha(accent, 0.45f));

        // 居中紧凑工业字体（自动缩窄防溢出）
        TextRenderer tr = MinecraftClient.getInstance().textRenderer;
        String label = getMessage().getString();
        int textAreaX = x + 11;
        int textAreaW = Math.max(10, w - 20);
        int textY = y + Math.max(2, Math.round((h - 6.0f) * 0.5f));
        int textCol = hovered ? 0xFFFFFFFF : this.theme.textPrimary();
        UegPrimitives.drawTelemetryText(context, tr, label, textAreaX, textY, textAreaW, "center", textCol);
    }

    @Override
    protected void appendClickableNarrations(NarrationMessageBuilder builder) {
        appendDefaultNarrations(builder);
    }
}
