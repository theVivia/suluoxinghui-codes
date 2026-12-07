package com.annihilation.aether.research;

import com.annihilation.aether.core.ElementType;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtElement;
import net.minecraft.nbt.NbtList;
import net.minecraft.nbt.NbtString;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.world.PersistentState;
import net.minecraft.world.World;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

/**
 * 世界级《UEG 数据衍化算力终端》蓝图破译进度持久化状态：
 * - maxUnlockedEra (0..6)：已解锁的纪元配方等级（E0 手搓默认开放；投入休眠舱启动光盘解锁 E1；升级 4 档算力配件依次解锁 E2~E6）
 * - elementMask (11 bit)：11 种本征元素对应精炼/压块/神兵蓝图破译位图（投入对应圣所统御芯片或相位残片解锁）
 * - starterGrantedPlayers：记录已领取开局「算力终端 + 休眠舱启动光盘」的玩家 UUID，防止重复发放
 */
public class ResearchProgressState extends PersistentState {

    private static final String STATE_KEY = "annihilation_ueg_research";

    public static final Type<ResearchProgressState> TYPE = new Type<>(
            ResearchProgressState::new,
            ResearchProgressState::fromNbt,
            null
    );

    private int maxUnlockedEra = 0;
    private int elementMask = 0;
    private final Set<UUID> starterGrantedPlayers = new HashSet<>();

    public ResearchProgressState() {
    }

    public static ResearchProgressState get(ServerWorld world) {
        MinecraftServer server = world.getServer();
        ServerWorld overworld = server.getWorld(World.OVERWORLD);
        ServerWorld storageWorld = overworld != null ? overworld : world;
        return storageWorld.getPersistentStateManager().getOrCreate(TYPE, STATE_KEY);
    }

    public int getMaxUnlockedEra() {
        return maxUnlockedEra;
    }

    public int getElementMask() {
        return elementMask;
    }

    public boolean isEraUnlocked(int era) {
        return era <= maxUnlockedEra;
    }

    public boolean isElementUnlocked(ElementType element) {
        return (elementMask & (1 << element.ordinal())) != 0;
    }

    public boolean unlockEra(int era) {
        int clamped = Math.max(0, Math.min(6, era));
        if (clamped > this.maxUnlockedEra) {
            this.maxUnlockedEra = clamped;
            markDirty();
            return true;
        }
        return false;
    }

    public boolean unlockElement(ElementType element) {
        int bit = 1 << element.ordinal();
        if ((this.elementMask & bit) == 0) {
            this.elementMask |= bit;
            markDirty();
            return true;
        }
        return false;
    }

    public boolean markStarterGranted(UUID playerUuid) {
        if (starterGrantedPlayers.add(playerUuid)) {
            markDirty();
            return true;
        }
        return false;
    }

    public ResearchSyncPayload toPayload() {
        return new ResearchSyncPayload(maxUnlockedEra, elementMask);
    }

    public void syncTo(ServerPlayerEntity player) {
        ServerPlayNetworking.send(player, toPayload());
    }

    public void broadcast(MinecraftServer server) {
        ResearchSyncPayload payload = toPayload();
        for (ServerPlayerEntity sp : server.getPlayerManager().getPlayerList()) {
            ServerPlayNetworking.send(sp, payload);
        }
    }

    @Override
    public NbtCompound writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        nbt.putInt("MaxUnlockedEra", maxUnlockedEra);
        nbt.putInt("ElementMask", elementMask);
        NbtList list = new NbtList();
        for (UUID uuid : starterGrantedPlayers) {
            list.add(NbtString.of(uuid.toString()));
        }
        nbt.put("StarterGranted", list);
        return nbt;
    }

    public static ResearchProgressState fromNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        ResearchProgressState st = new ResearchProgressState();
        st.maxUnlockedEra = Math.max(0, Math.min(6, nbt.getInt("MaxUnlockedEra")));
        st.elementMask = nbt.getInt("ElementMask");
        NbtList list = nbt.getList("StarterGranted", NbtElement.STRING_TYPE);
        for (int i = 0; i < list.size(); i++) {
            try {
                st.starterGrantedPlayers.add(UUID.fromString(list.getString(i)));
            } catch (IllegalArgumentException ignored) {
            }
        }
        return st;
    }
}
