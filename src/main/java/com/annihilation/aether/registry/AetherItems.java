package com.annihilation.aether.registry;

import com.annihilation.Annihilation;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.core.PurityGrade;
import com.annihilation.aether.item.ElementMaterialItem;
import com.annihilation.aether.item.SanctumMasteryChipItem;
import com.annihilation.aether.item.UegLoreLogItem;
import com.annihilation.aether.item.UegOmniWrenchItem;
import com.annihilation.aether.weapon.AnnihilationArmorItem;
import com.annihilation.aether.weapon.AnnihilationArmorMaterial;
import com.annihilation.aether.weapon.AnnihilationSwordItem;
import com.annihilation.aether.weapon.ElementalArtifactItem;
import com.annihilation.aether.weapon.ElementalBladeItem;
import com.annihilation.aether.weapon.ElementalRailbowItem;
import com.annihilation.aether.weapon.EnergyRecoveryCoreItem;
import com.annihilation.aether.wire.UegWireSpoolItem;
import com.annihilation.registry.ModMachines;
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

    /* ===== 5. 以太高维本源金属系、高阶阶梯机壳（复用 ModItems 单一注册防重名）、终局核心与 UEG 纪元黑匣子 (19) ===== */
    public static final Item STARHEART_ALLOY_CASING = com.annihilation.registry.ModItems.STARHEART_ALLOY_CASING;
    public static final Item VOIDREACH_ALLOY_CASING = com.annihilation.registry.ModItems.VOIDREACH_ALLOY_CASING;
    public static final Item ANNIHILATION_ALLOY_CASING = com.annihilation.registry.ModItems.ANNIHILATION_ALLOY_CASING;

    public static final Item PHASE_ENGINE_SCRAP = new Item(new Item.Settings().rarity(Rarity.UNCOMMON));
    public static final Item AETHER_DUST = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item AETHER_INGOT = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item AETHER_PLATE = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item AETHER_GEAR = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item AETHER_COIL = new Item(new Item.Settings().rarity(Rarity.RARE));
    public static final Item ROGUE_PHASE_CORE = new Item(new Item.Settings().maxCount(16).fireproof().rarity(Rarity.EPIC));
    public static final Item WORLD_GENE_SEED = new Item(new Item.Settings().maxCount(16).fireproof().rarity(Rarity.EPIC));

    /* ===== 5b. 《UEG 数据衍化算力终端》启动光盘与 4 档可升级算力配件 ===== */
    public static final Item POD_BOOT_DISC = new Item(new Item.Settings().maxCount(1).rarity(Rarity.UNCOMMON));
    public static final Item COMPUTE_MODULE_T1 = new Item(new Item.Settings().maxCount(1).rarity(Rarity.UNCOMMON));
    public static final Item COMPUTE_MODULE_T2 = new Item(new Item.Settings().maxCount(1).rarity(Rarity.RARE));
    public static final Item COMPUTE_MODULE_T3 = new Item(new Item.Settings().maxCount(1).rarity(Rarity.RARE));
    public static final Item COMPUTE_MODULE_T4 = new Item(new Item.Settings().maxCount(1).rarity(Rarity.EPIC));

    public static final Item UEG_LORE_CHIP_1 = new UegLoreLogItem(1,
            "镜像宇宙假说 · 物质界、能量界与以太媒介",
            List.of(
                    "[UEG 宇宙学档案 A-01] 我们所栖居的「物质宇宙」之外，存在一片以纯能量法则构筑的镜像「能量宇宙」。",
                    "『以太』并非任何一种普通元素，而是贯穿双宇宙连接通道的跨维基础媒介——在物质界显现为高能激发源，在对岸则凝结为实体物质。",
                    "十一大本征元素天生平等共存于世界各处；区分文明层级的从不是元素高低，而是解析、提纯并约束它们的应用技术。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_2 = new UegLoreLogItem(2,
            "黄金时代 · 双界沙漏引擎的诞生",
            List.of(
                    "[联邦能源署档案 B-04] 依靠深冷精馏、湿法酸浸与单晶拉制构建的精密管网，前文明在连接点上架设了【以太相位引擎】。",
                    "它像一只完美的双界沙漏：温和地从能量宇宙虹吸以太，支撑起覆盖全星球的近无限洁净能网。",
                    "然而，学术界发出警告：空间对以太密度的承载存在绝对上限——「空间以太奇变阈值」。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_3 = new UegLoreLogItem(3,
            "沙漏翻面 · 奇变阈值与以太吞噬者",
            List.of(
                    "[绝密事故黑匣子 C-19] 贪婪的无节制虹吸终于击穿了「空间以太奇变阈值」。通道没有闭合，而是像失衡的沙漏猛然翻面！",
                    "原本向外吐出以太的引擎反转成了只吃不吐的恐怖奇点，在能量潮汐中自我畸变为四环巨构——【以太吞噬者】。",
                    "它开始疯狂倒吸物质宇宙的一切能源、热能与元素结构，并从裂隙里甩出啃食能网的亚空间畸变体『噬元生物』。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_4 = new UegLoreLogItem(4,
            "失落终局 · 休眠舱火种与重启光盘",
            List.of(
                    "[休眠舱日志 D-00 · BAD ENDING] 前文明倾尽最后一座世界基因库的算力，也未能合上撕裂的双界连接点。",
                    "在能网彻底熄灭前，总工程师把你——最后的火种——封入休眠舱，并在舱内留下一台基础版【UEG 数据衍化算力终端】与一枚【启动光盘】。",
                    "你醒来时一切工业蓝图都已加密休眠；重燃星辉重工的燃炉与核裂变、升级算力配件，才能一步步把失落的技术树重新演算出来。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_5 = new UegLoreLogItem(5,
            "合金阶梯 · 能源驱动新材的工业铁律",
            List.of(
                    "[星辉重工规范 E-05] 合金限制时代，能源限制合金。燃炉起步，跨入 E2 雷纹合金后即可率先建立【核裂变反应堆】托起整座化工厂；",
                    "从钢外壳 → 雷纹外壳 → 暮影外壳 → 恒星外壳 → 虚界外壳 → 湮灭外壳，每一代壳体都对应更庞大的产能与更精密的管网吞吐。",
                    "合理布设物品、流体、能量与导能复合管道，是把零散单机蜕变为全自动工业基地的唯一途径。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_6 = new UegLoreLogItem(6,
            "十一圣所 · 平等元素的破盾协议",
            List.of(
                    "[UEG 分研院备忘 F-11] 十一座风格各异的元素超级分研院分布于破碎主世界、核废土旧世与以太彼岸，各由一名本征守卫者看守【统御定标芯片】。",
                    "将芯片送入【UEG 数据衍化算力终端】可极速破译对应分支，也可直接作为 EC 热等静压机的定标模具（不消耗），压制本征压块。",
                    "唯有掌握 11 种平等元素的复合神兵与 55 种异相反应，才能击穿【以太吞噬者】的多层跨维护盾。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_7 = new UegLoreLogItem(7,
            "核聚变与正反物质 · 封堵连接点的终极能源",
            List.of(
                    "[UEG 能源司档案 G-09] 想要永久封堵撕裂的双界连接点，单靠裂变远远不够。",
                    "用深冷精馏副产的『氘』与锂增殖『氚』点亮 E3【托卡马克聚变堆】，再在 Y>=128 高空捕集反物质、以磁约束环压制【湮灭奇点】，",
                    "借由 2.5亿 E/t 的【湮灭产能核】与终局【湮灭合金】，你将握有把翻面沙漏强行掰回正轨的绝对力量。"
            ), new Item.Settings());
    public static final Item UEG_LORE_CHIP_8 = new UegLoreLogItem(8,
            "封堵彼岸 · 世界双环与新纪元",
            List.of(
                    "[终章日志 H-99] 击败四环巨构【以太吞噬者】、夺回【失控相位核心】的那一刻，双界连接点终于停止倒吸，被永久封堵。",
                    "将你从吞噬者核心提取的火种注入【世界环境库还原终端】与【世界基因库复苏终端】，双环共振将让破碎荒芜的主世界重新复原为蔚蓝大地。",
                    "前文明没能走完的结局，由你亲手画上了句号。"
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
    public static Item UEG_WIRE_SPOOL;
    public static Item UEG_OMNI_WRENCH;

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

        // starheart / voidreach / annihilation_alloy_casing 已统一归口 ModItems.register() 注册，避免重名崩溃

        regChem("phase_engine_scrap", PHASE_ENGINE_SCRAP);
        regChem("aether_dust", AETHER_DUST);
        regChem("aether_ingot", AETHER_INGOT);
        regChem("aether_plate", AETHER_PLATE);
        regChem("aether_gear", AETHER_GEAR);
        regChem("aether_coil", AETHER_COIL);
        regChem("rogue_phase_core", ROGUE_PHASE_CORE);
        regChem("world_gene_seed", WORLD_GENE_SEED);

        regChem("pod_boot_disc", POD_BOOT_DISC);
        regChem("compute_module_t1", COMPUTE_MODULE_T1);
        regChem("compute_module_t2", COMPUTE_MODULE_T2);
        regChem("compute_module_t3", COMPUTE_MODULE_T3);
        regChem("compute_module_t4", COMPUTE_MODULE_T4);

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

        // 终末地式高空架空输电拉线卷轴 & UEG 多功能工程调试拆解器（同时加入机器标签页方便随取）
        UEG_WIRE_SPOOL = regChem("ueg_wire_spool", new UegWireSpoolItem(new Item.Settings().rarity(Rarity.UNCOMMON)));
        ModMachines.MACHINE_ITEMS.add(UEG_WIRE_SPOOL);
        UEG_OMNI_WRENCH = regChem("ueg_omni_wrench", new UegOmniWrenchItem(new Item.Settings().rarity(Rarity.UNCOMMON)));
        ModMachines.MACHINE_ITEMS.add(UEG_OMNI_WRENCH);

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
