package com.annihilation.datagen;

import com.annihilation.registry.ModBlocks;
import net.fabricmc.fabric.api.datagen.v1.FabricDataOutput;
import net.fabricmc.fabric.api.datagen.v1.provider.FabricTagProvider;
import net.minecraft.block.Block;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.registry.tag.BlockTags;

import java.util.concurrent.CompletableFuture;

public class ModBlockTagsProvider extends FabricTagProvider.BlockTagProvider {

    public ModBlockTagsProvider(FabricDataOutput output, CompletableFuture<RegistryWrapper.WrapperLookup> registriesFuture) {
        super(output, registriesFuture);
    }

    @Override
    protected void configure(RegistryWrapper.WrapperLookup lookup) {
        getOrCreateTagBuilder(BlockTags.PICKAXE_MINEABLE)
                .add(ModBlocks.BLOCKS.toArray(new Block[0]));

        getOrCreateTagBuilder(BlockTags.NEEDS_STONE_TOOL)
                .add(ModBlocks.COPPER_ORE, ModBlocks.TIN_ORE, ModBlocks.ALUMINIUM_ORE)
                // 金属块跟对应矿物同档：铜/锡/铝为石镐；铝铜合金按成分最高档取石镐
                .add(ModBlocks.COPPER_BLOCK, ModBlocks.TIN_BLOCK, ModBlocks.ALUMINIUM_BLOCK);

        getOrCreateTagBuilder(BlockTags.NEEDS_IRON_TOOL)
                .add(ModBlocks.SILVER_ORE, ModBlocks.LEAD_ORE, ModBlocks.NICKEL_ORE,
                        ModBlocks.CHROMIUM_ORE, ModBlocks.URANIUM_ORE, ModBlocks.LITHIUM_ORE)
                // 金属块：银/铅/镍/铬/锂按对应矿；钢按铁；镍铬按成分最高档
                .add(ModBlocks.SILVER_BLOCK, ModBlocks.LEAD_BLOCK, ModBlocks.NICKEL_BLOCK,
                        ModBlocks.CHROMIUM_BLOCK, ModBlocks.LITHIUM_BLOCK, ModBlocks.STEEL_BLOCK);

        getOrCreateTagBuilder(BlockTags.NEEDS_DIAMOND_TOOL)
                .add(ModBlocks.TUNGSTEN_ORE)
                // 含钨的金属块：钨块、钨钢
                .add(ModBlocks.TUNGSTEN_BLOCK);
    }
}
