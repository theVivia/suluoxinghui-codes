package com.annihilation.aether.client;

import com.annihilation.aether.network.MonumentSyncPayload;

import java.util.Collections;
import java.util.List;

/**
 * 客户端 11+1 唯一巨构博物馆星图缓存（供随身 UEG 终端「星图」页展示）。
 */
public final class ClientMonumentCache {

    private static volatile List<MonumentSyncPayload.Entry> entries = List.of();

    public static void update(List<MonumentSyncPayload.Entry> list) {
        entries = list == null ? List.of() : List.copyOf(list);
    }

    public static List<MonumentSyncPayload.Entry> entries() {
        return Collections.unmodifiableList(entries);
    }

    public static void reset() {
        entries = List.of();
    }

    private ClientMonumentCache() {
    }
}
