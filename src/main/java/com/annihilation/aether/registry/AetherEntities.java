package com.annihilation.aether.registry;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.AetherDevourerEntity;
import com.annihilation.aether.entity.IsotopeWraithEntity;
import com.annihilation.aether.entity.PhaseJellyEntity;
import com.annihilation.aether.entity.PyroclastAutomatonEntity;
import com.annihilation.aether.entity.SanctumGuardianEntity;
import com.annihilation.aether.entity.VoidspawnEntity;
import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnGroup;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.tag.BiomeTags;

public final class AetherEntities {

    public static final EntityType<VoidspawnEntity> VOIDSPAWN = Registry.register(
            Registries.ENTITY_TYPE,
            Annihilation.id("voidspawn"),
            EntityType.Builder.create(VoidspawnEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.95f, 0.95f)
                    .maxTrackingRange(8)
                    .build("voidspawn"));

    public static final EntityType<SanctumGuardianEntity> SANCTUM_GUARDIAN = Registry.register(
            Registries.ENTITY_TYPE,
            Annihilation.id("sanctum_guardian"),
            EntityType.Builder.create(SanctumGuardianEntity::new, SpawnGroup.MONSTER)
                    .dimensions(1.2f, 2.65f)
                    .makeFireImmune()
                    .maxTrackingRange(10)
                    .build("sanctum_guardian"));

    public static final EntityType<AetherDevourerEntity> AETHER_DEVOURER = Registry.register(
            Registries.ENTITY_TYPE,
            Annihilation.id("aether_devourer"),
            EntityType.Builder.create(AetherDevourerEntity::new, SpawnGroup.MONSTER)
                    .dimensions(4.8f, 5.2f)
                    .makeFireImmune()
                    .maxTrackingRange(24)
                    .build("aether_devourer"));

    public static final EntityType<PhaseJellyEntity> PHASE_JELLY = Registry.register(
            Registries.ENTITY_TYPE,
            Annihilation.id("phase_jelly"),
            EntityType.Builder.create(PhaseJellyEntity::new, SpawnGroup.MONSTER)
                    .dimensions(1.05f, 1.55f)
                    .maxTrackingRange(10)
                    .build("phase_jelly"));

    public static final EntityType<PyroclastAutomatonEntity> PYROCLAST_AUTOMATON = Registry.register(
            Registries.ENTITY_TYPE,
            Annihilation.id("pyroclast_automaton"),
            EntityType.Builder.create(PyroclastAutomatonEntity::new, SpawnGroup.MONSTER)
                    .dimensions(1.25f, 2.35f)
                    .makeFireImmune()
                    .maxTrackingRange(10)
                    .build("pyroclast_automaton"));

    public static final EntityType<IsotopeWraithEntity> ISOTOPE_WRAITH = Registry.register(
            Registries.ENTITY_TYPE,
            Annihilation.id("isotope_wraith"),
            EntityType.Builder.create(IsotopeWraithEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.95f, 2.15f)
                    .makeFireImmune()
                    .maxTrackingRange(10)
                    .build("isotope_wraith"));

    public static void register() {
        FabricDefaultAttributeRegistry.register(VOIDSPAWN, VoidspawnEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(SANCTUM_GUARDIAN, SanctumGuardianEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(AETHER_DEVOURER, AetherDevourerEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(PHASE_JELLY, PhaseJellyEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(PYROCLAST_AUTOMATON, PyroclastAutomatonEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(ISOTOPE_WRAITH, IsotopeWraithEntity.createAttributes());

        // 自然生态分布：山地高空水母 / 下界与恶地熔核傀儡 / 深层暗域同位素辐射畸变体
        BiomeModifications.addSpawn(BiomeSelectors.tag(BiomeTags.IS_MOUNTAIN), SpawnGroup.MONSTER, PHASE_JELLY, 12, 1, 2);
        BiomeModifications.addSpawn(BiomeSelectors.foundInTheNether(), SpawnGroup.MONSTER, PYROCLAST_AUTOMATON, 10, 1, 1);
        BiomeModifications.addSpawn(BiomeSelectors.tag(BiomeTags.IS_BADLANDS), SpawnGroup.MONSTER, PYROCLAST_AUTOMATON, 8, 1, 1);
        BiomeModifications.addSpawn(BiomeSelectors.foundInOverworld(), SpawnGroup.MONSTER, ISOTOPE_WRAITH, 5, 1, 1);
    }

    private AetherEntities() {
    }
}
