package com.annihilation.datagen;

import com.annihilation.Annihilation;
import com.annihilation.registry.ModBlocks;
import com.annihilation.registry.ModItems;
import com.annihilation.registry.ModMachines;
import net.fabricmc.fabric.api.datagen.v1.FabricDataOutput;
import net.fabricmc.fabric.api.datagen.v1.provider.FabricLanguageProvider;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.registry.RegistryWrapper;

import java.util.concurrent.CompletableFuture;

/**
 * en_us 语言文件，由 datagen 生成。
 * 键来自 ModItems / ModBlocks 与三个创造模式标签页。
 */
public class ModENUSLanProvider extends FabricLanguageProvider {

    public ModENUSLanProvider(FabricDataOutput dataOutput, CompletableFuture<RegistryWrapper.WrapperLookup> registryLookup) {
        super(dataOutput, "en_us", registryLookup);
    }

    @Override
    public void generateTranslations(RegistryWrapper.WrapperLookup registryLookup, TranslationBuilder translationBuilder) {
        translationBuilder.add(ModBlocks.ALUMINIUM_BLOCK, "Block of Aluminium");
        translationBuilder.add(ModBlocks.ALUMINIUM_ORE, "Aluminium Ore");
        translationBuilder.add(ModBlocks.ANNIHILATION_ALLOY_BLOCK, "Block of Annihilation Alloy");
        translationBuilder.add(ModBlocks.ANNIHILATION_BLOCK, "Annihilation Block");
        translationBuilder.add(ModBlocks.CHROMIUM_BLOCK, "Block of Chromium");
        translationBuilder.add(ModBlocks.CHROMIUM_ORE, "Chromium Ore");
        translationBuilder.add(ModBlocks.LEAD_BLOCK, "Block of Lead");
        translationBuilder.add(ModBlocks.LEAD_ORE, "Lead Ore");
        translationBuilder.add(ModBlocks.LITHIUM_BLOCK, "Block of Lithium");
        translationBuilder.add(ModBlocks.LITHIUM_ORE, "Lithium Ore");
        translationBuilder.add(ModBlocks.NICKEL_BLOCK, "Block of Nickel");
translationBuilder.add(ModBlocks.COBALT_BLOCK, "Block of Cobalt");
        translationBuilder.add(ModBlocks.NICKEL_ORE, "Nickel Ore");
translationBuilder.add(ModBlocks.COBALT_ORE, "Cobalt Ore");
        translationBuilder.add(ModBlocks.SILVER_BLOCK, "Block of Silver");
        translationBuilder.add(ModBlocks.SILVER_ORE, "Silver Ore");
        translationBuilder.add(ModBlocks.STEEL_BLOCK, "Block of Steel");
        translationBuilder.add(ModBlocks.TIN_BLOCK, "Block of Tin");
        translationBuilder.add(ModBlocks.TIN_ORE, "Tin Ore");
        translationBuilder.add(ModBlocks.TUNGSTEN_BLOCK, "Block of Tungsten");
        translationBuilder.add(ModBlocks.TUNGSTEN_ORE, "Tungsten Ore");
        translationBuilder.add(ModBlocks.URANIUM_ORE, "Uranium Ore");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY_DUST, "Annihilation Alloy Dust");
        translationBuilder.add(ModItems.ALUMINIUM_DUST, "Aluminium Dust");
        translationBuilder.add(ModItems.ALUMINIUM_INGOT, "Aluminium Ingot");
        translationBuilder.add(ModItems.ALUMINIUM_NUGGET, "Aluminium Nugget");
        translationBuilder.add(ModItems.ALUMINIUM_PLATE, "Aluminium Plate");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY, "Annihilation Alloy Ingot");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY_NUGGET, "Annihilation Alloy Nugget");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY_PLATE, "Annihilation Alloy Plate");
        translationBuilder.add(ModItems.ANNIHILATION_INGOT, "Annihilation Ingot");
        translationBuilder.add(ModItems.ANNIHILATION_NUGGET, "Annihilation Nugget");
        translationBuilder.add(ModItems.ANNIHILATION_SINGULARITY, "Annihilation Singularity");
        translationBuilder.add(ModItems.ANTIMATTER_CLUMP, "Antimatter Clump");
        translationBuilder.add(ModItems.CHROMIUM_DUST, "Chromium Dust");
        translationBuilder.add(ModItems.CHROMIUM_INGOT, "Chromium Ingot");
        translationBuilder.add(ModItems.CHROMIUM_NUGGET, "Chromium Nugget");
        translationBuilder.add(ModItems.CHROMIUM_PLATE, "Chromium Plate");
        translationBuilder.add(ModItems.COAL_DUST, "Coal Dust");
        translationBuilder.add(ModItems.COPPER_DUST, "Copper Dust");
        translationBuilder.add(ModItems.COPPER_PLATE, "Copper Plate");
        translationBuilder.add(ModItems.DIAMOND_DUST, "Diamond Dust");
        translationBuilder.add(ModItems.EMERALD_DUST, "Emerald Dust");
        translationBuilder.add(ModItems.FORGING_HAMMER, "Forging Hammer");
        translationBuilder.add(ModItems.FILE, "File");
        translationBuilder.add(ModItems.GOLD_DUST, "Gold Dust");
        translationBuilder.add(ModItems.IRON_DUST, "Iron Dust");
        translationBuilder.add(ModItems.IRON_PLATE, "Iron Plate");
        translationBuilder.add(ModItems.GOLD_PLATE, "Gold Plate");
        translationBuilder.add(ModItems.LAPIS_DUST, "Lapis Dust");
        translationBuilder.add(ModItems.LEAD_DUST, "Lead Dust");
        translationBuilder.add(ModItems.LEAD_INGOT, "Lead Ingot");
        translationBuilder.add(ModItems.LEAD_NUGGET, "Lead Nugget");
        translationBuilder.add(ModItems.LEAD_PLATE, "Lead Plate");
        translationBuilder.add(ModItems.LITHIUM_DUST, "Lithium Dust");
        translationBuilder.add(ModItems.LITHIUM_INGOT, "Lithium Ingot");
        translationBuilder.add(ModItems.LITHIUM_NUGGET, "Lithium Nugget");
        translationBuilder.add(ModItems.LITHIUM_PLATE, "Lithium Plate");
        translationBuilder.add(ModItems.MASS_CLUMP, "Mass Clump");
        translationBuilder.add(ModItems.NICKEL_DUST, "Nickel Dust");
translationBuilder.add(ModItems.COBALT_DUST, "Cobalt Dust");
        translationBuilder.add(ModItems.NICKEL_INGOT, "Nickel Ingot");
translationBuilder.add(ModItems.COBALT_INGOT, "Cobalt Ingot");
        translationBuilder.add(ModItems.NICKEL_NUGGET, "Nickel Nugget");
translationBuilder.add(ModItems.COBALT_NUGGET, "Cobalt Nugget");
        translationBuilder.add(ModItems.NICKEL_PLATE, "Nickel Plate");
translationBuilder.add(ModItems.COBALT_PLATE, "Cobalt Plate");
        translationBuilder.add(ModItems.QUARTZ_DUST, "Quartz Dust");
        translationBuilder.add(ModItems.SILVER_DUST, "Silver Dust");
        translationBuilder.add(ModItems.SILVER_INGOT, "Silver Ingot");
        translationBuilder.add(ModItems.SILVER_NUGGET, "Silver Nugget");
        translationBuilder.add(ModItems.SILVER_PLATE, "Silver Plate");
        translationBuilder.add(ModItems.STEEL_DUST, "Steel Dust");
        translationBuilder.add(ModItems.STEEL_INGOT, "Steel Ingot");
        translationBuilder.add(ModItems.STEEL_NUGGET, "Steel Nugget");
        translationBuilder.add(ModItems.STEEL_PLATE, "Steel Plate");
        translationBuilder.add(ModItems.TIN_DUST, "Tin Dust");
        translationBuilder.add(ModItems.TIN_INGOT, "Tin Ingot");
        translationBuilder.add(ModItems.TIN_NUGGET, "Tin Nugget");
        translationBuilder.add(ModItems.TIN_PLATE, "Tin Plate");
        translationBuilder.add(ModItems.TUNGSTEN_DUST, "Tungsten Dust");
        translationBuilder.add(ModItems.TUNGSTEN_INGOT, "Tungsten Ingot");
        translationBuilder.add(ModItems.TUNGSTEN_NUGGET, "Tungsten Nugget");
        translationBuilder.add(ModItems.TUNGSTEN_PLATE, "Tungsten Plate");
        translationBuilder.add(ModItems.URANIUM_DUST, "Uranium Dust");
        translationBuilder.add(ModItems.ENRICHED_URANIUM, "Enriched Uranium");
        translationBuilder.add(ModItems.COPPER_GEAR, "Copper Gear");
        translationBuilder.add(ModItems.TIN_GEAR, "Tin Gear");
        translationBuilder.add(ModItems.SILVER_GEAR, "Silver Gear");
        translationBuilder.add(ModItems.ALUMINIUM_GEAR, "Aluminium Gear");
        translationBuilder.add(ModItems.LEAD_GEAR, "Lead Gear");
        translationBuilder.add(ModItems.NICKEL_GEAR, "Nickel Gear");
translationBuilder.add(ModItems.COBALT_GEAR, "Cobalt Gear");
        translationBuilder.add(ModItems.CHROMIUM_GEAR, "Chromium Gear");
        translationBuilder.add(ModItems.TUNGSTEN_GEAR, "Tungsten Gear");
        translationBuilder.add(ModItems.LITHIUM_GEAR, "Lithium Gear");
        translationBuilder.add(ModItems.STEEL_GEAR, "Steel Gear");
        translationBuilder.add(ModItems.GOLD_GEAR, "Gold Gear");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY_GEAR, "Annihilation Alloy Gear");
        translationBuilder.add(ModItems.PLIERS, "Pliers");
        translationBuilder.add(ModItems.COPPER_COIL, "Copper Coil");
        translationBuilder.add(ModItems.TIN_COIL, "Tin Coil");
        translationBuilder.add(ModItems.SILVER_COIL, "Silver Coil");
        translationBuilder.add(ModItems.ALUMINIUM_COIL, "Aluminium Coil");
        translationBuilder.add(ModItems.LEAD_COIL, "Lead Coil");
        translationBuilder.add(ModItems.NICKEL_COIL, "Nickel Coil");
translationBuilder.add(ModItems.COBALT_COIL, "Cobalt Coil");
        translationBuilder.add(ModItems.CHROMIUM_COIL, "Chromium Coil");
        translationBuilder.add(ModItems.TUNGSTEN_COIL, "Tungsten Coil");
        translationBuilder.add(ModItems.LITHIUM_COIL, "Lithium Coil");
        translationBuilder.add(ModItems.STEEL_COIL, "Steel Coil");
        translationBuilder.add(ModItems.IRON_COIL, "Iron Coil");
        translationBuilder.add(ModItems.GOLD_COIL, "Gold Coil");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY_COIL, "Annihilation Alloy Coil");
        translationBuilder.add(ModMachines.CRUSHER_MK1, "Crusher Mk.I");
        translationBuilder.add("container.crusher_mk1", "Crusher Mk.I");
        translationBuilder.add(ModMachines.FURNACE_GENERATOR, "Furnace Generator Mk.I");
        translationBuilder.add(ModMachines.INFINITE_ENERGY, "Infinite Energy (Test)");
        translationBuilder.add("container.furnace_generator", "Furnace Generator Mk.I");
        translationBuilder.add(ModMachines.PLATE_PRESS_MK1, "Plate Press Mk.I");
        translationBuilder.add(ModMachines.GEAR_CUTTER_MK1, "Gear Cutter Mk.I");
        translationBuilder.add(ModMachines.COIL_FORMER_MK1, "Coil Former Mk.I");
        translationBuilder.add(ModMachines.ELECTRIC_FURNACE_MK1, "Electric Furnace Mk.I");
        translationBuilder.add(ModMachines.CRUSHER_MK2, "Crusher Mk.II");
        translationBuilder.add(ModMachines.PLATE_PRESS_MK2, "Plate Press Mk.II");
        translationBuilder.add(ModMachines.ALLOY_SMELTER_MK1, "Alloy Smelter Mk.I");
        translationBuilder.add(RegistryKey.of(RegistryKeys.ITEM_GROUP, Annihilation.id("combat")), "Annihilation Combat");
        translationBuilder.add(RegistryKey.of(RegistryKeys.ITEM_GROUP, Annihilation.id("materials")), "Annihilation Materials");
        translationBuilder.add(RegistryKey.of(RegistryKeys.ITEM_GROUP, Annihilation.id("tools")), "Annihilation Tools");
        translationBuilder.add(RegistryKey.of(RegistryKeys.ITEM_GROUP,Annihilation.id("machines")),"Annihilation Machines");
    }
}
