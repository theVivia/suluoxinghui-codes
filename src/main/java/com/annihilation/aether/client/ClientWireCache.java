package com.annihilation.aether.client;

import com.annihilation.aether.wire.WireEdge;
import net.minecraft.util.Identifier;

import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 客户端各维度架空电网拓扑缓存（由 S2C WireNetworkSyncPayload 实时更新）。
 */
public final class ClientWireCache {

    private static final Map<Identifier, List<WireEdge>> BY_DIM = new ConcurrentHashMap<>();

    public static void update(Identifier dimId, List<WireEdge> edges) {
        BY_DIM.put(dimId, List.copyOf(edges));
    }

    public static List<WireEdge> edgesFor(Identifier dimId) {
        return BY_DIM.getOrDefault(dimId, Collections.emptyList());
    }

    public static void clear() {
        BY_DIM.clear();
    }

    private ClientWireCache() {
    }
}
