package com.annihilation.aether.registry;

import com.annihilation.Annihilation;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.core.PurityGrade;
import com.annihilation.aether.item.ElementMaterialItem;
import com.annihilation.aether.item.SanctumMasteryChipItem;
import com.annihilation.aether.item.UegLoreLogItem;
import com.annihilation.aether.weapon.AnnihilationArmorItem;
import com.annihilation.aether.weapon.AnnihilationArmorMaterial;
import com.annihilation.aether.weapon.AnnihilationSwordItem;
import com.annihilation.aether.weapon.ElementalArtifactItem;
import com.annihilation.aether.weapon.ElementalBladeItem;
import com.annihilation.aether.weapon.ElementalRailbowItem;
import com.annihilation.aether.weapon.EnergyRecoveryCoreItem;
import com.annihilation.registry.ModItems;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.item.ArmorItem;
import net.minecraft.item.BucketItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.item.SpawnEggItem;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.text.Text;
import net.minecraft.util.Rarity;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * 《以太纪元 × 现代重工业》全套物品、化工母液单元、1N~9N 本征物料、36 件充能神兵与超模湮灭武装注册表。
 */
public final class AetherItems {

    public static final List<Item> AETHER_CHEM_ENTRIES = new ArrayList<>();
    public static final List<Item> ALL_AETHER_ITEMS = new ArrayList<>();

    /* ===== 1. 化工流体桶 (4) ===== */
    public static Item LIQUID_AETHER_BUCKET;
    public static Item SULFURIC_ACID_BUCKET;
    public static Item HYDROFLUORIC_ACID_BUCKET;
    public static Item P507_EXTRACTANT_BUCKET;

    /* ===== 2. 耐压气液化工钢瓶 (11) ===== */
    public static final Item EMPTY_GAS_CELL = new Item(new Item.Settings());
    public static final Item PRESSURIZED_H2_CELL = new Item(new Item.Settings().recipeRemainder(EMPTY_GAS_CELL));
    public static final Item PRESSURIZED_O2_CELL = new Item(new Item.Settings().recipeRemainder(EMPTY_GAS_CELL));
    public static final Item HCL_ACID_CELL = new Item(new Item.Settings().recipeRemainder(EMPTY_GAS_CELL));
    public static final Item SULFURIC_ACID_CELL = new Item(new Item.Settings().recipeRemainder(EMPTY_GAS_CELL));
    public static final Item AHF_ACID_CELL = new Item(new Item.Settings().recipeRemainder(EMPTY_GAS_CELL));
    public static final Item P507_EXTRACTANT_CELL = new Item(new Item.Settings().recipeRemainder(EMPTY_GAS_CELL));
    public static final Item DEUTERIUM_CELL = new Item(new Item.Settings().recipeRemainder(EMPTY_GAS_CELL));
    public static final Item TRITIUM_CELL = new Item(new Item.Settings().recipeRemainder(EMPTY_GAS_CELL));
    public static final Item UF6_GAS_CELL = new Item(new Item.Settings().recipeRemainder(EMPTY_GAS_CELL));
    public static final Item TRICHLOROSILANE_CELL = new Item(new Item.Settings().recipeRemainder(EMPTY_GAS_CELL));

    /* ===== 3. 无机试剂、沸石筛网、副产渣与半导体晶圆链 (11) ===== */
    public static final Item BRINE_SALT = new Item(new Item.Settings());
    public static final Item SULFUR_DUST = new Item(new Item.Settings());
    public static final Item CAUSTIC_SODA = new Item(new Item.Settings());
    public static final Item GYPSUM_SLAG = new Item(new Item.Settings());
    public static final Item ZEOLITE_SIEVE_EMPTY = new Item(new Item.Settings());
    public static final Item POLYMORPHIC_TAILINGS = new Item(new Item.Settings());
    public static final Item CARBON_ASH_SLAG = new Item(new Item.Settings());
    public static final Item RAW_SILICON_BOULE = new Item(new Item.Settings());
    public static final Item SILICON_WAFER = new Item(new Item.Settings());
    public static final Item ETCHED_PHASE_WAFER = new Item(new Item.Settings().rarity(Rarity.UNCOMMON));
    public static final Item PHASE_CIRCUIT = new Item(new Item.Settings().rarity(Rarity.RARE));

    /* ===== 4. 双元素工业合成高阶母材 (6) ===== */
    public static final Item SUPERCONDUCTING_COIL = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item AQUA_REGIA_ETCHANT = new Item(new Item.Settings().rarity(Rarity.UNCOMMON));
    public static final Item STELLAR_FIRST_WALL = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item BARYON_CONFINEMENT_LINING = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item WARP_PRISM = new Item(new Item.Settings().rarity(Rarity.EPIC));
    public static final Item DUALITY_CATALYST = new Item(new Item.Settings().rarity(Rarity.EPIC));

    /* ===== 5. 以太高维本源金属系、高阶阶梯机壳、终局核心与 UEG 纪元黑匣子 (19) ===== */
    public static final Item STARHEART_ALLOY_CASING = new Item(new Item.Settings().rarity(Rarity.UNCOMMON));
    public static final Item VOIDREACH_ALLOY_CASING = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item ANNIHILATION_ALLOY_CASING = new Item(new Item.Settings().rarity(Rarity.EPIC));

    public static final Item PHASE_ENGINE_SCRAP = new Item(new Item.Settings().rarity(Rarity.UNCOMMON));
    public static final Item AETHER_DUST = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item AETHER_INGOT = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item AETHER_PLATE = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item AETHER_GEAR = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item AETHER_COIL = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item ROGUE_PHASE_CORE = new Item(new Item.Settings().maxCount(16).fireproof().rarity(Rarity.EPIC));
    public static final Item WORLD_GENE_SEED = new Item(new Item.Settings().maxCount(16).fireproof().rarity(Rarity.EPIC));

    public static final Item UEG_LORE_CHIP_1 = new UegLoreLogItem(1,
            "黄金纪元 · 以太相位引擎与地球联邦",
            List.of(
                    "[联邦科学院档案 A-01] 当人类首次从亚空间真空涨落中虹吸出『液态以太』，能源危机在一夜间终结。",
                    "需切记：以太并非物质元素，而是凌驾于十一种本征物相之上的高维激发本源。",
                    "我们在全球极端群系建立了十一座元素分研院，将深冷空分、湿法萃取与柴氏单晶推向了 9N 极限。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_2 = new UegLoreLogItem(2,
            "混乱纪元 · 失控主机与噬元灾变",
            List.of(
                    "[紧急事故报告 B-19] 中央零号『以太相位引擎』在全功率自催化增殖时遭遇冷却剂断流。",
                    "失超撕裂了现实维度，亚空间畸变体『噬元生物』涌入厂区啃食电网，而引擎主机自我演化成了四环巨构【以太吞噬者】。",
                    "以太神教将其奉为神罚，而统一共合体决定启动最后的『世界基因库』封存协议。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_3 = new UegLoreLogItem(3,
            "新纪元 · 十一份统御芯片与五十五相反应",
            List.of(
                    "[总工程师留言 C-07] 为防止吞噬者夺取高纯本征块，我将十一枚《统御定标芯片》锁进了各地分研院的防卫构装体核心。",
                    "若后来者重建了氯碱、酸浸、深冷精馏与超临界冻干管网，请切勿将『木/生/凋』投入高温电炉——那只会烧成废灰！",
                    "唯有集齐统御芯片在 EC 热等静压机中压制本征块，铸造 33 把元素神兵触发 55 种异相反应，方能击碎吞噬者的相位防护协议！"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_4 = new UegLoreLogItem(4,
            "末法世代 · 正反物质对撞与『不存在』之剑",
            List.of(
                    "[绝密蓝图 D-00 · 湮灭计划] 即便拥有以太与十一元素，想要彻底终结吞噬者，仍需触碰宇宙终极法则——",
                    "在 Y>=128 高空捕集反物质，于四座磁约束环与奇点稳定器拱卫下同物质团对撞凝结『湮灭物质』，再以生灭媒质将其坍缩为【湮灭奇点】！",
                    "当你用奇点铸出超模《湮灭合金》，击败以太吞噬者夺回火种，请点亮【世界基因库】与【空元造物炉】，替我们看一眼重启后的蓝天。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_5 = new UegLoreLogItem(5,
            "阶梯密钥 · 六代合金机壳的封印铁律",
            List.of(
                    "[工程院标准规范 E-05] 为什么每一代机器都必须先锻造上一代合金外壳？",
                    "从『钢外壳 → 雷纹外壳 → 暮影外壳 → 星核外壳 → 虚界外壳 → 湮灭外壳』，每一层壳体都是为禁锢更高能级相变而设计的法拉第-重子屏蔽笼。",
                    "强行用低阶外壳承载高维以太或反物质，只会在微秒内发生晶格蒸散——合金外壳，就是文明攀登下一纪元的物理钥匙。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_6 = new UegLoreLogItem(6,
            "核化闭环 · 裂变超频与 PUREX 衰变收割",
            List.of(
                    "[核燃料后处理日志 F-11] 不要丢弃裂变堆烧完的『乏燃料棒』！将其投入衬铅酸浸釜再进 P507 萃取箱，可闭环再生浓缩铀并提取核衰变副产物『凋』相精炼晶粉。",
                    "更惊人的发现是：把液态以太注入裂变堆冷却端口，不仅散热翻倍，还会使裂变堆进入『以太超频 2×』态——旧时代的核电站，足以点亮星际聚变！"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_7 = new UegLoreLogItem(7,
            "创世级联 · 托卡马克与湮灭发电核",
            List.of(
                    "[能源司绝密档案 G-09] 空元造物炉每秒吞噬 1 亿 E，常规核电杯水车薪。",
                    "深冷精馏副产的『氘』与锂增殖『氚』点亮 50万 E/t 的【托卡马克聚变堆】，供能高空反物质捕集；再将物质团、反物质团乃至湮灭奇点送入【正反物质湮灭发电核】，直接释放 2.5亿 E/t 霍金辐射级功率！"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_8 = new UegLoreLogItem(8,
            "灾变生态 · 失落地球的六大异变体图鉴",
            List.of(
                    "[生态观测站终章 H-99] 大灾变让轨道以太阵列碎裂，催生出六种与工业能源共生的异变体：",
                    "啃食电网的『噬元生物』、高空反物质带的『相位织网水母』、矿脉地热的『熔核锻造傀儡』、核废土的『衰变辐射畸变体』、守卫遗迹的『防卫构装体』——以及一切的源头：四环巨构『以太吞噬者』。"
            ), new Item.Settings());

    /* ===== 6. 11 大本征元素 1N -> 3N -> 5N/9N -> 本征压块 + 遗迹硬门禁芯片 ===== */
    public static final Map<ElementType, Item> CRUDE_CONCENTRATES = new EnumMap<>(ElementType.class);
    public static final Map<ElementType, Item> LEACH_LIQUORS = new EnumMap<>(ElementType.class);
    public static final Map<ElementType, Item> REFINED_DUSTS = new EnumMap<>(ElementType.class);
    public static final Map<ElementType, Item> COMPACTS = new EnumMap<>(ElementType.class);
    public static final Map<ElementType, Item> MASTERY_CHIPS = new EnumMap<>(ElementType.class);

    /* ===== 7. 33 把元素神兵 + 3 件以太能量恢复核心 + 湮灭之剑与四件套神装 ===== */
    public static final Map<ElementType, Item> ELEMENT_BLADES = new EnumMap<>(ElementType.class);
    public static final Map<ElementType, Item> ELEMENT_RAILBOWS = new EnumMap<>(ElementType.class);
    public static final Map<ElementType, Item> ELEMENT_ARTIFACTS = new EnumMap<>(ElementType.class);

    public static Item ENERGY_RECOVERY_INTERFACE;
    public static Item ENERGY_RECOVERY_PROTOCOL;
    public static Item ENERGY_RECOVERY_TRANSMISSION;

    public static Item ANNIHILATION_SWORD;
    public static Item ANNIHILATION_HELMET;
    public static Item ANNIHILATION_CHESTPLATE;
    public static Item ANNIHILATION_LEGGINGS;
    public static Item ANNIHILATION_BOOTS;

    public static Item VOIDSPAWN_SPAWN_EGG;
    public static Item SANCTUM_GUARDIAN_SPAWN_EGG;
    public static Item AETHER_DEVOURER_SPAWN_EGG;
    public static Item PHASE_JELLY_SPAWN_EGG;
    public static Item PYROCLAST_AUTOMATON_SPAWN_EGG;
    public static Item ISOTOPE_WRAITH_SPAWN_EGG;

    public static ItemGroup AETHER_GROUP;

    public static void register() {
        AnnihilationArmorMaterial.init();

        LIQUID_AETHER_BUCKET = regChem("liquid_aether_bucket",
                new BucketItem(AetherFluids.LIQUID_AETHER, new Item.Settings().recipeRemainder(Items.BUCKET).maxCount(1)));
        SULFURIC_ACID_BUCKET = regChem("sulfuric_acid_bucket",
                new BucketItem(AetherFluids.SULFURIC_ACID, new Item.Settings().recipeRemainder(Items.BUCKET).maxCount(1)));
        HYDROFLUORIC_ACID_BUCKET = regChem("hydrofluoric_acid_bucket",
                new BucketItem(AetherFluids.HYDROFLUORIC_ACID, new Item.Settings().recipeRemainder(Items.BUCKET).maxCount(1)));
        P507_EXTRACTANT_BUCKET = regChem("p507_extractant_bucket",
                new BucketItem(AetherFluids.P507_EXTRACTANT, new Item.Settings().recipeRemainder(Items.BUCKET).maxCount(1)));

        regChem("empty_gas_cell", EMPTY_GAS_CELL);
        regChem("pressurized_h2_cell", PRESSURIZED_H2_CELL);
        regChem("pressurized_o2_cell", PRESSURIZED_O2_CELL);
        regChem("hcl_acid_cell", HCL_ACID_CELL);
        regChem("sulfuric_acid_cell", SULFURIC_ACID_CELL);
        regChem("ahf_acid_cell", AHF_ACID_CELL);
        regChem("p507_extractant_cell", P507_EXTRACTANT_CELL);
        regChem("deuterium_cell", DEUTERIUM_CELL);
        regChem("tritium_cell", TRITIUM_CELL);
        regChem("uf6_gas_cell", UF6_GAS_CELL);
        regChem("trichlorosilane_cell", TRICHLOROSILANE_CELL);

        regChem("brine_salt", BRINE_SALT);
        regChem("sulfur_dust", SULFUR_DUST);
        regChem("caustic_soda", CAUSTIC_SODA);
        regChem("gypsum_slag", GYPSUM_SLAG);
        regChem("zeolite_sieve_empty", ZEOLITE_SIEVE_EMPTY);
        regChem("polymorphic_tailings", POLYMORPHIC_TAILINGS);
        regChem("carbon_ash_slag", CARBON_ASH_SLAG);
        regChem("raw_silicon_boule", RAW_SILICON_BOULE);
        regChem("silicon_wafer", SILICON_WAFER);
        regChem("etched_phase_wafer", ETCHED_PHASE_WAFER);
        regChem("phase_circuit", PHASE_CIRCUIT);

        regChem("superconducting_coil", SUPERCONDUCTING_COIL);
        regChem("aqua_regia_etchant", AQUA_REGIA_ETCHANT);
        regChem("stellar_first_wall", STELLAR_FIRST_WALL);
        regChem("baryon_confinement_lining", BARYON_CONFINEMENT_LINING);
        regChem("warp_prism", WARP_PRISM);
        regChem("duality_catalyst", DUALITY_CATALYST);

        regChem("starheart_alloy_casing", STARHEART_ALLOY_CASING);
        regChem("voidreach_alloy_casing", VOIDREACH_ALLOY_CASING);
        regChem("annihilation_alloy_casing", ANNIHILATION_ALLOY_CASING);

        regChem("phase_engine_scrap", PHASE_ENGINE_SCRAP);
        regChem("aether_dust", AETHER_DUST);
        regChem("aether_ingot", AETHER_INGOT);
        regChem("aether_plate", AETHER_PLATE);
        regChem("aether_gear", AETHER_GEAR);
        regChem("aether_coil", AETHER_COIL);
        regChem("rogue_phase_core", ROGUE_PHASE_CORE);
        regChem("world_gene_seed", WORLD_GENE_SEED);

        regChem("ueg_lore_chip_1", UEG_LORE_CHIP_1);
        regChem("ueg_lore_chip_2", UEG_LORE_CHIP_2);
        regChem("ueg_lore_chip_3", UEG_LORE_CHIP_3);
        regChem("ueg_lore_chip_4", UEG_LORE_CHIP_4);
        regChem("ueg_lore_chip_5", UEG_LORE_CHIP_5);
        regChem("ueg_lore_chip_6", UEG_LORE_CHIP_6);
        regChem("ueg_lore_chip_7", UEG_LORE_CHIP_7);
        regChem("ueg_lore_chip_8", UEG_LORE_CHIP_8);

        for (ElementType el : ElementType.VALUES) {
            PurityGrade refinedGrade = el.eraTier() == 3 ? PurityGrade.GRADE_3N
                    : (el.eraTier() == 4 ? PurityGrade.GRADE_5N : PurityGrade.GRADE_9N);

            CRUDE_CONCENTRATES.put(el, regChem(el.id() + "_crude_concentrate",
                    new ElementMaterialItem(el, PurityGrade.CRUDE, new Item.Settings())));

            if (el.route() == ElementType.ProcessRoute.HYDROMETALLURGY_SX) {
                LEACH_LIQUORS.put(el, regChem(el.id() + "_leach_liquor",
                        new ElementMaterialItem(el, PurityGrade.GRADE_3N, new Item.Settings())));
            }

            REFINED_DUSTS.put(el, regChem(el.id() + "_refined_dust",
                    new ElementMaterialItem(el, refinedGrade, new Item.Settings().rarity(Rarity.UNCOMMON))));

            COMPACTS.put(el, regChem(el.id() + "_compact",
                    new ElementMaterialItem(el, PurityGrade.EIGEN, new Item.Settings().rarity(Rarity.RARE))));

            MASTERY_CHIPS.put(el, regChem(el.id() + "_mastery_chip",
                    new SanctumMasteryChipItem(el, new Item.Settings())));
        }

        // 超模终局冠名武装（排在装备栏最前！）
        ANNIHILATION_SWORD = regCombat("annihilation_sword", new AnnihilationSwordItem(new Item.Settings()));
        ANNIHILATION_HELMET = regCombat("annihilation_helmet",
                new AnnihilationArmorItem(ArmorItem.Type.HELMET, new Item.Settings()));
        ANNIHILATION_CHESTPLATE = regCombat("annihilation_chestplate",
                new AnnihilationArmorItem(ArmorItem.Type.CHESTPLATE, new Item.Settings()));
        ANNIHILATION_LEGGINGS = regCombat("annihilation_leggings",
                new AnnihilationArmorItem(ArmorItem.Type.LEGGINGS, new Item.Settings()));
        ANNIHILATION_BOOTS = regCombat("annihilation_boots",
                new AnnihilationArmorItem(ArmorItem.Type.BOOTS, new Item.Settings()));

        // 以太供能三件套
        ENERGY_RECOVERY_INTERFACE = regCombat("energy_recovery_interface",
                new EnergyRecoveryCoreItem(1, 1_000_000L, new Item.Settings().rarity(Rarity.UNCOMMON)));
        ENERGY_RECOVERY_PROTOCOL = regCombat("energy_recovery_protocol",
                new EnergyRecoveryCoreItem(2, 10_000_000L, new Item.Settings().rarity(Rarity.RARE)));
        ENERGY_RECOVERY_TRANSMISSION = regCombat("energy_recovery_transmission",
                new EnergyRecoveryCoreItem(3, 100_000_000L, new Item.Settings().rarity(Rarity.EPIC)));

        // 11 × 3 = 33 把元素神兵
        for (ElementType el : ElementType.VALUES) {
            Rarity r = el.eraTier() == 3 ? Rarity.UNCOMMON : (el.eraTier() == 4 ? Rarity.RARE : Rarity.EPIC);
            ELEMENT_BLADES.put(el, regCombat(el.id() + "_blade",
                    new ElementalBladeItem(el, new Item.Settings().rarity(r))));
            ELEMENT_RAILBOWS.put(el, regCombat(el.id() + "_railbow",
                    new ElementalRailbowItem(el, new Item.Settings().rarity(r))));
            ELEMENT_ARTIFACTS.put(el, regCombat(el.id() + "_artifact",
                    new ElementalArtifactItem(el, new Item.Settings().rarity(r))));
        }

        // 6 种独立生物刷怪蛋
        VOIDSPAWN_SPAWN_EGG = regChem("voidspawn_spawn_egg",
                new SpawnEggItem(AetherEntities.VOIDSPAWN, 0x18181C, 0x8891AF, new Item.Settings()));
        SANCTUM_GUARDIAN_SPAWN_EGG = regChem("sanctum_guardian_spawn_egg",
                new SpawnEggItem(AetherEntities.SANCTUM_GUARDIAN, 0x2B3340, 0xFFDE00, new Item.Settings()));
        AETHER_DEVOURER_SPAWN_EGG = regChem("aether_devourer_spawn_egg",
                new SpawnEggItem(AetherEntities.AETHER_DEVOURER, 0x444874, 0xDE00FF, new Item.Settings()));
        PHASE_JELLY_SPAWN_EGG = regChem("phase_jelly_spawn_egg",
                new SpawnEggItem(AetherEntities.PHASE_JELLY, 0x63688F, 0xB2FFEA, new Item.Settings()));
        PYROCLAST_AUTOMATON_SPAWN_EGG = regChem("pyroclast_automaton_spawn_egg",
                new SpawnEggItem(AetherEntities.PYROCLAST_AUTOMATON, 0x3D2622, 0xFF3000, new Item.Settings()));
        ISOTOPE_WRAITH_SPAWN_EGG = regChem("isotope_wraith_spawn_egg",
                new SpawnEggItem(AetherEntities.ISOTOPE_WRAITH, 0x243326, 0x65FF70, new Item.Settings()));
    }

    public static void registerCreativeTab() {
        RegistryKey<ItemGroup> key = RegistryKey.of(RegistryKeys.ITEM_GROUP, Annihilation.id("aether"));
        AETHER_GROUP = Registry.register(Registries.ITEM_GROUP, key, FabricItemGroup.builder()
                .icon(() -> new ItemStack(COMPACTS.get(ElementType.VOIDO)))
                .displayName(Text.translatable("itemGroup.annihilation.aether"))
                .build());
        ItemGroupEvents.modifyEntriesEvent(key).register(entries -> {
            AETHER_CHEM_ENTRIES.forEach(entries::add);
            AetherBlocks.AETHER_BLOCK_ITEMS.forEach(entries::add);
        });
    }

    public static Item crude(ElementType el) {
        return CRUDE_CONCENTRATES.get(el);
    }

    public static Item leachLiquor(ElementType el) {
        return LEACH_LIQUORS.get(el);
    }

    public static Item refined(ElementType el) {
        return REFINED_DUSTS.get(el);
    }

    public static Item compact(ElementType el) {
        return COMPACTS.get(el);
    }

    public static Item masteryChip(ElementType el) {
        return MASTERY_CHIPS.get(el);
    }

    public static Item loreChip(int idx1Based) {
        return switch (idx1Based) {
            case 1 -> UEG_LORE_CHIP_1;
            case 2 -> UEG_LORE_CHIP_2;
            case 3 -> UEG_LORE_CHIP_3;
            case 4 -> UEG_LORE_CHIP_4;
            case 5 -> UEG_LORE_CHIP_5;
            case 6 -> UEG_LORE_CHIP_6;
            case 7 -> UEG_LORE_CHIP_7;
            default -> UEG_LORE_CHIP_8;
        };
    }

    private static Item regChem(String id, Item item) {
        Registry.register(Registries.ITEM, Annihilation.id(id), item);
        ALL_AETHER_ITEMS.add(item);
        ModItems.ITEMS.add(item);
        AETHER_CHEM_ENTRIES.add(item);
        return item;
    }

    private static Item regCombat(String id, Item item) {
        Registry.register(Registries.ITEM, Annihilation.id(id), item);
        ALL_AETHER_ITEMS.add(item);
        ModItems.ITEMS.add(item);
        ModItems.COMBAT_ENTRIES.add(item);
        return item;
    }

    private AetherItems() {
    }
}
