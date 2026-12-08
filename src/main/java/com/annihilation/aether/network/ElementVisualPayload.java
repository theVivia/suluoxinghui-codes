package com.annihilation.aether.network;

import com.annihilation.Annihilation;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

/**
 * S2C 元素附着印记与双元素反应 3D 头顶飘字同步载荷：
 * - markElementOrd >= 0：在实体头顶显示对应元素印记徽章与倒计时条
 * - markElementOrd == -1：清除实体头顶元素印记
 * - popupText 非空：在 (x, y, z) 弹出原神风格 3D 反应名称、伤害与效果飘字
 */
public record ElementVisualPayload(
        int entityId,
        int markElementOrd,
        int markDurationTicks,
        int reactionColor,
        String popupText,
        double x,
        double y,
        double z
) implements CustomPayload {

    public static final Id<ElementVisualPayload> ID =
            new Id<>(Annihilation.id("element_visual"));

    public static final PacketCodec<RegistryByteBuf, ElementVisualPayload> CODEC =
            PacketCodec.ofStatic(ElementVisualPayload::write, ElementVisualPayload::read);

    private static void write(RegistryByteBuf buf, ElementVisualPayload p) {
        buf.writeVarInt(p.entityId);
        buf.writeVarInt(p.markElementOrd);
        buf.writeVarInt(p.markDurationTicks);
        buf.writeInt(p.reactionColor);
        buf.writeString(p.popupText == null ? "" : p.popupText, 96);
        buf.writeDouble(p.x);
        buf.writeDouble(p.y);
        buf.writeDouble(p.z);
    }

    private static ElementVisualPayload read(RegistryByteBuf buf) {
        int entityId = buf.readVarInt();
        int markElementOrd = buf.readVarInt();
        int markDurationTicks = buf.readVarInt();
        int reactionColor = buf.readInt();
        String popupText = buf.readString(96);
        double x = buf.readDouble();
        double y = buf.readDouble();
        double z = buf.readDouble();
        return new ElementVisualPayload(entityId, markElementOrd, markDurationTicks, reactionColor, popupText, x, y, z);
    }

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
