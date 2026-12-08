package com.annihilation.mixin.client;

import net.minecraft.advancement.AdvancementEntry;
import net.minecraft.advancement.AdvancementProgress;
import net.minecraft.client.network.ClientAdvancementManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

import java.util.Map;

/**
 * 读取客户端已同步的持久化原版成就进度，确保科技树节点基于真实已完成成就永久点亮，
 * 消耗或摆放物品后绝不倒退为“未推进”。
 */
@Mixin(ClientAdvancementManager.class)
public interface ClientAdvancementManagerAccessor {

    @Accessor("advancementProgresses")
    Map<AdvancementEntry, AdvancementProgress> annihilation$getAdvancementProgresses();
}
