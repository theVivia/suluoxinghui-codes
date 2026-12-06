package com.annihilation.aether.core;

/**
 * 全部 C(11, 2) = 55 种无重名二字双元素反应枚举与对称查表矩阵。
 * 归属于六大底层结算机制模板：
 * - BLAST (聚爆冲击)
 * - BREACH (相变破甲)
 * - FIELD (场域控制)
 * - ENTROPY (熵增侵蚀)
 * - RESONANCE (谐振赋能)
 * - COLLAPSE (奇点坍缩)
 */
public enum ElementReaction {
    // 空 (VOIDO) × 10
    SUBMERGE(ElementType.VOIDO, ElementType.HYDRO, "淹没", "Submerge", Archetype.FIELD, 1.45f, 4.5f, 80),
    TURBULENCE(ElementType.VOIDO, ElementType.ANEMO, "湍流", "Turbulence", Archetype.FIELD, 1.40f, 5.0f, 60),
    COMPACTION(ElementType.VOIDO, ElementType.GEO, "压实", "Compaction", Archetype.BREACH, 1.55f, 3.5f, 160),
    WARP_SHUTTLE(ElementType.VOIDO, ElementType.OPTICO, "飞梭", "Warp Shuttle", Archetype.RESONANCE, 1.50f, 0.0f, 60),
    CRYO_STASIS(ElementType.VOIDO, ElementType.CRYO, "寂冷", "Cryo Stasis", Archetype.FIELD, 1.60f, 3.5f, 50),
    HEAT_DEATH(ElementType.VOIDO, ElementType.PYRO, "热寂", "Heat Death", Archetype.BLAST, 2.20f, 4.0f, 40),
    CHRONO_WITHER(ElementType.VOIDO, ElementType.DENDRO, "枯荣", "Chrono Wither", Archetype.ENTROPY, 1.90f, 3.0f, 80),
    IONIZATION(ElementType.VOIDO, ElementType.ELECTRO, "电离", "Ionization", Archetype.BREACH, 1.65f, 4.0f, 140),
    ZERO_POINT(ElementType.VOIDO, ElementType.BIRTHO, "零点", "Zero Point", Archetype.RESONANCE, 1.45f, 0.0f, 120),
    ERASURE(ElementType.VOIDO, ElementType.DEATHO, "抹除", "Erasure", Archetype.COLLAPSE, 2.60f, 3.0f, 40),

    // 水 (HYDRO) × 9
    STEAM_BURST(ElementType.HYDRO, ElementType.ANEMO, "蒸汽", "Steam Burst", Archetype.BLAST, 1.55f, 4.0f, 60),
    MIRE(ElementType.HYDRO, ElementType.GEO, "浊化", "Mire", Archetype.FIELD, 1.30f, 4.0f, 100),
    PURIFY(ElementType.HYDRO, ElementType.OPTICO, "净化", "Purify", Archetype.RESONANCE, 1.40f, 5.0f, 60),
    FREEZE(ElementType.HYDRO, ElementType.CRYO, "凝固", "Freeze", Archetype.FIELD, 1.60f, 3.0f, 60),
    VAPORIZE(ElementType.HYDRO, ElementType.PYRO, "蒸发", "Vaporize", Archetype.BLAST, 1.85f, 2.5f, 20),
    BLOOM(ElementType.HYDRO, ElementType.DENDRO, "绽放", "Bloom", Archetype.RESONANCE, 1.65f, 4.0f, 80),
    ELECTROLYSIS(ElementType.HYDRO, ElementType.ELECTRO, "电解", "Electrolysis", Archetype.ENTROPY, 1.70f, 5.0f, 80),
    VITAL_TIDE(ElementType.HYDRO, ElementType.BIRTHO, "源润", "Vital Tide", Archetype.RESONANCE, 1.35f, 0.0f, 100),
    DISSOLVE(ElementType.HYDRO, ElementType.DEATHO, "溶解", "Dissolve", Archetype.BREACH, 1.60f, 3.5f, 160),

    // 风 (ANEMO) × 8
    DUST_VEIL(ElementType.ANEMO, ElementType.GEO, "扬尘", "Dust Veil", Archetype.FIELD, 1.35f, 4.5f, 100),
    REFRACT_VEIL(ElementType.ANEMO, ElementType.OPTICO, "偏折", "Refract Veil", Archetype.RESONANCE, 1.35f, 0.0f, 80),
    SUBLIMATE(ElementType.ANEMO, ElementType.CRYO, "升华", "Sublimate", Archetype.BREACH, 1.55f, 4.0f, 120),
    DEFLAGRATE(ElementType.ANEMO, ElementType.PYRO, "爆燃", "Deflagrate", Archetype.BLAST, 1.90f, 5.0f, 100),
    BLADE_WHIRL(ElementType.ANEMO, ElementType.DENDRO, "叶旋", "Blade Whirl", Archetype.ENTROPY, 1.75f, 3.5f, 80),
    THUNDERCLAP(ElementType.ANEMO, ElementType.ELECTRO, "霹雳", "Thunderclap", Archetype.BLAST, 2.10f, 4.5f, 40),
    AERO_SIPHON(ElementType.ANEMO, ElementType.BIRTHO, "涡旋", "Aero Siphon", Archetype.RESONANCE, 1.35f, 8.0f, 100),
    ASPHYXIA(ElementType.ANEMO, ElementType.DEATHO, "窒息", "Asphyxia", Archetype.ENTROPY, 1.80f, 4.0f, 80),

    // 地 (GEO) × 7
    FRACTURE(ElementType.GEO, ElementType.OPTICO, "皲裂", "Fracture", Archetype.BREACH, 2.00f, 3.0f, 120),
    PERMAFROST(ElementType.GEO, ElementType.CRYO, "冻土", "Permafrost", Archetype.FIELD, 1.50f, 4.0f, 100),
    MAGMA_ERUPT(ElementType.GEO, ElementType.PYRO, "迸发", "Magma Erupt", Archetype.BLAST, 2.00f, 4.0f, 80),
    ROOT_SNARE(ElementType.GEO, ElementType.DENDRO, "生长", "Root Snare", Archetype.FIELD, 1.45f, 3.5f, 60),
    MAG_GROUND(ElementType.GEO, ElementType.ELECTRO, "接地", "Magnetic Ground", Archetype.BREACH, 1.65f, 4.0f, 80),
    CRYSTALLIZE(ElementType.GEO, ElementType.BIRTHO, "结晶", "Crystallize", Archetype.RESONANCE, 1.35f, 0.0f, 200),
    WEATHERING(ElementType.GEO, ElementType.DEATHO, "崩解", "Weathering", Archetype.COLLAPSE, 2.25f, 3.5f, 60),

    // 光 (OPTICO) × 6
    CRYO_PRISM(ElementType.OPTICO, ElementType.CRYO, "反射", "Cryo Prism", Archetype.BLAST, 1.85f, 5.0f, 40),
    SOLAR_FLARE(ElementType.OPTICO, ElementType.PYRO, "耀斑", "Solar Flare", Archetype.BLAST, 2.10f, 4.5f, 60),
    PHOTOSYNTH(ElementType.OPTICO, ElementType.DENDRO, "光合", "Photosynthesis", Archetype.RESONANCE, 1.35f, 0.0f, 80),
    PLASMA_LANCE(ElementType.OPTICO, ElementType.ELECTRO, "电浆", "Plasma Lance", Archetype.BLAST, 2.05f, 6.0f, 40),
    RADIANT_PULSE(ElementType.OPTICO, ElementType.BIRTHO, "圣辉", "Radiant Pulse", Archetype.RESONANCE, 1.50f, 0.0f, 120),
    PHOTO_DECAY(ElementType.OPTICO, ElementType.DEATHO, "光蚀", "Photo Decay", Archetype.ENTROPY, 2.40f, 3.5f, 100),

    // 冰 (CRYO) × 5
    THERMAL_MELT(ElementType.CRYO, ElementType.PYRO, "熔化", "Thermal Melt", Archetype.BLAST, 2.00f, 2.5f, 20),
    HOARFROST(ElementType.CRYO, ElementType.DENDRO, "挂霜", "Hoarfrost", Archetype.FIELD, 1.45f, 3.5f, 120),
    SUPERCONDUCT(ElementType.CRYO, ElementType.ELECTRO, "超导", "Superconduct", Archetype.BREACH, 1.65f, 4.5f, 160),
    CRYO_HIBERNATE(ElementType.CRYO, ElementType.BIRTHO, "休眠", "Cryo Hibernate", Archetype.RESONANCE, 1.35f, 0.0f, 120),
    FROSTBITE(ElementType.CRYO, ElementType.DEATHO, "冻伤", "Frostbite", Archetype.ENTROPY, 1.85f, 3.0f, 120),

    // 火 (PYRO) × 4
    WILDFIRE(ElementType.PYRO, ElementType.DENDRO, "燃烧", "Wildfire", Archetype.ENTROPY, 1.80f, 4.0f, 100),
    OVERLOAD(ElementType.PYRO, ElementType.ELECTRO, "爆炸", "Overload", Archetype.BLAST, 2.15f, 4.5f, 40),
    PHOENIX_SURGE(ElementType.PYRO, ElementType.BIRTHO, "浴火", "Phoenix Surge", Archetype.RESONANCE, 1.65f, 0.0f, 120),
    INCINERATE(ElementType.PYRO, ElementType.DEATHO, "焚化", "Incinerate", Archetype.COLLAPSE, 2.35f, 3.5f, 200),

    // 木 (DENDRO) × 3
    CATALYZE(ElementType.DENDRO, ElementType.ELECTRO, "激化", "Catalyze", Archetype.BREACH, 1.75f, 3.5f, 120),
    OVERGROWTH(ElementType.DENDRO, ElementType.BIRTHO, "蔓延", "Overgrowth", Archetype.RESONANCE, 1.40f, 5.0f, 120),
    BLIGHT(ElementType.DENDRO, ElementType.DEATHO, "枯萎", "Blight", Archetype.ENTROPY, 1.95f, 4.0f, 80),

    // 雷 (ELECTRO) × 2
    BIO_SURGE(ElementType.ELECTRO, ElementType.BIRTHO, "电涌", "Bio Surge", Archetype.RESONANCE, 1.45f, 0.0f, 120),
    PARALYSIS(ElementType.ELECTRO, ElementType.DEATHO, "麻痹", "Paralysis", Archetype.FIELD, 1.55f, 3.5f, 80),

    // 生 (BIRTHO) × 1
    ANNIHILATE_LIFE(ElementType.BIRTHO, ElementType.DEATHO, "归寂", "Annihilate Life", Archetype.COLLAPSE, 2.80f, 5.0f, 60);

    public enum Archetype {
        BLAST("聚爆冲击"),
        BREACH("相变破甲"),
        FIELD("场域控制"),
        ENTROPY("熵增侵蚀"),
        RESONANCE("谐振赋能"),
        COLLAPSE("奇点坍缩");

        private final String labelZh;

        Archetype(String labelZh) {
            this.labelZh = labelZh;
        }

        public String labelZh() {
            return labelZh;
        }
    }

    private static final ElementReaction[][] MATRIX = new ElementReaction[11][11];

    static {
        for (ElementReaction r : values()) {
            int i = r.first.ordinal();
            int j = r.second.ordinal();
            MATRIX[i][j] = r;
            MATRIX[j][i] = r;
        }
    }

    private final ElementType first;
    private final ElementType second;
    private final String nameZh;
    private final String nameEn;
    private final Archetype archetype;
    private final float damageMultiplier;
    private final float radius;
    private final int durationTicks;

    ElementReaction(ElementType first, ElementType second, String nameZh, String nameEn,
                    Archetype archetype, float damageMultiplier, float radius, int durationTicks) {
        this.first = first;
        this.second = second;
        this.nameZh = nameZh;
        this.nameEn = nameEn;
        this.archetype = archetype;
        this.damageMultiplier = damageMultiplier;
        this.radius = radius;
        this.durationTicks = durationTicks;
    }

    public static ElementReaction lookup(ElementType a, ElementType b) {
        if (a == null || b == null || a == b) {
            return null;
        }
        return MATRIX[a.ordinal()][b.ordinal()];
    }

    public ElementType first() {
        return first;
    }

    public ElementType second() {
        return second;
    }

    public String nameZh() {
        return nameZh;
    }

    public String nameEn() {
        return nameEn;
    }

    public Archetype archetype() {
        return archetype;
    }

    public float damageMultiplier() {
        return damageMultiplier;
    }

    public float radius() {
        return radius;
    }

    public int durationTicks() {
        return durationTicks;
    }
}
