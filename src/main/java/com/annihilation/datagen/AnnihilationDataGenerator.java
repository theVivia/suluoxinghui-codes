package com.annihilation.datagen;

import net.fabricmc.fabric.api.datagen.v1.DataGeneratorEntrypoint;
import net.fabricmc.fabric.api.datagen.v1.FabricDataGenerator;

/**
 * 数据生成入口（fabric-datagen）。
 *
 * 运行：.\gradlew.bat runDatagen
 * 输出：src/main/resources（直接覆盖手写资源，避免与 src/main/generated 产生重复文件）
 */
public class AnnihilationDataGenerator implements DataGeneratorEntrypoint {

    @Override
    public void onInitializeDataGenerator(FabricDataGenerator generator) {
        FabricDataGenerator.Pack pack = generator.createPack();

        pack.addProvider(ModBlockTagsProvider::new);
        pack.addProvider(ModItemTagsProvider::new);
        pack.addProvider(ModLootTableProvider::new);
        pack.addProvider(ModModelsProvider::new);
        pack.addProvider(ModENUSLanProvider::new);
        pack.addProvider(ModZHCNLanProvider::new);
    }
}
