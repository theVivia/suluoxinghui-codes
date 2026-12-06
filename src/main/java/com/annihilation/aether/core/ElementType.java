package com.annihilation.aether.core;

/**
 * 11 大本征元素定义（严格遵循设定：「以太 Aether」为独立高维能量本源，不属于本征元素，不列入此枚举）。
 * 每个元素绑定：
 * - 所属硬门禁解锁时代（E3 能量四相 / E4 物象四相 / E5 法则三相）
 * - 对应现代重工业精炼路线（深冷空分 ASU / 稀土湿法串级萃取 SX / 柴氏区熔拉晶 CZ / 超临界冻干 SFE / 潘宁超导磁阱）
 * - 主副 UI 与粒子色彩
 */
public enum ElementType {
    // E3 能量四相（严格采样对齐 12 宫格原设色板）
    PYRO("pyro", "火", "Pyro", 3, ProcessRoute.HYDROMETALLURGY_SX, 0xFFFF3000, 0xFF560000),
    CRYO("cryo", "冰", "Cryo", 3, ProcessRoute.CRYOGENIC_ASU, 0xFFC8FFFD, 0xFF97BFC4),
    HYDRO("hydro", "水", "Hydro", 3, ProcessRoute.CRYOGENIC_ASU, 0xFF3151DB, 0xFF102F96),
    ELECTRO("electro", "雷", "Electro", 3, ProcessRoute.HYDROMETALLURGY_SX, 0xFFDE00FF, 0xFF840079),

    // E4 物象四相
    ANEMO("anemo", "风", "Anemo", 4, ProcessRoute.CRYOGENIC_ASU, 0xFFB2FFEA, 0xFF83BCAD),
    GEO("geo", "地", "Geo", 4, ProcessRoute.HYDROMETALLURGY_SX, 0xFFFFDE00, 0xFF847300),
    DENDRO("dendro", "木", "Dendro", 4, ProcessRoute.SUPERCRITICAL_BIO, 0xFF416B22, 0xFF1E4F00),
    OPTICO("optico", "光", "Optico", 4, ProcessRoute.CZOCHRALSKI_CRYSTAL, 0xFFFFFFFF, 0xFFADADAD),

    // E5 法则三相
    BIRTHO("birtho", "生", "Birtho", 5, ProcessRoute.SUPERCRITICAL_BIO, 0xFF65FF70, 0xFF5FB85D),
    DEATHO("deatho", "凋", "Deatho", 5, ProcessRoute.SUPERCRITICAL_BIO, 0xFF796152, 0xFF352922),
    VOIDO("voido", "空", "Voido", 5, ProcessRoute.PENNING_TRAP, 0xFF42424A, 0xFFFFFFFF);

    public enum ProcessRoute {
        CRYOGENIC_ASU("林德双塔深冷精馏"),
        HYDROMETALLURGY_SX("湿法酸浸与P507串级萃取"),
        CZOCHRALSKI_CRYSTAL("悬浮区熔与柴氏单晶提拉"),
        SUPERCRITICAL_BIO("超临界萃取与真空升华冻干"),
        PENNING_TRAP("潘宁超导电磁离子阱");

        private final String labelZh;

        ProcessRoute(String labelZh) {
            this.labelZh = labelZh;
        }

        public String labelZh() {
            return labelZh;
        }
    }

    public static final ElementType[] VALUES = values();

    private final String id;
    private final String nameZh;
    private final String nameEn;
    private final int eraTier;
    private final ProcessRoute route;
    private final int primaryColor;
    private final int secondaryColor;

    ElementType(String id, String nameZh, String nameEn, int eraTier,
                ProcessRoute route, int primaryColor, int secondaryColor) {
        this.id = id;
        this.nameZh = nameZh;
        this.nameEn = nameEn;
        this.eraTier = eraTier;
        this.route = route;
        this.primaryColor = primaryColor;
        this.secondaryColor = secondaryColor;
    }

    public String id() {
        return id;
    }

    public String nameZh() {
        return nameZh;
    }

    public String nameEn() {
        return nameEn;
    }

    public int eraTier() {
        return eraTier;
    }

    public ProcessRoute route() {
        return route;
    }

    public int primaryColor() {
        return primaryColor;
    }

    public int secondaryColor() {
        return secondaryColor;
    }

    /** 热敏生物/熵变相：进入高温熔炉或电炉会直接热变性碳化为废灰 */
    public boolean isThermallyLabile() {
        return this == DENDRO || this == BIRTHO || this == DEATHO;
    }

    public static ElementType byId(String id) {
        for (ElementType t : VALUES) {
            if (t.id.equals(id)) {
                return t;
            }
        }
        return null;
    }

    public static ElementType byOrdinalSafe(int ord) {
        if (ord < 0 || ord >= VALUES.length) {
            return PYRO;
        }
        return VALUES[ord];
    }
}
