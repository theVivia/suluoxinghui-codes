package com.annihilation.aether.registry;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.AetherDevourerEntity;
import com.annihilation.aether.entity.SanctumGuardianEntity;
import com.annihilation.aether.entity.VoidspawnEntity;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnGroup;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;

public final class AetherEntities {

    public static final EntityType<VoidspawnEntity> VOIDSPAWN = Registry.register(
            Registries.ENTITY_TYPE,
            Annihilation.id("voidspawn"),
            EntityType.Builder.create(VoidspawnEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.85f, 0.95f)
                    .maxTrackingRange(8)
                    .build("voidspawn"));

    public static final EntityType<SanctumGuardianEntity> SANCTUM_GUARDIAN = Registry.register(
            Registries.ENTITY_TYPE,
            Annihilation.id("sanctum_guardian"),
            EntityType.Builder.create(SanctumGuardianEntity::new, SpawnGroup.MONSTER)
                    .dimensions(1.15f, 2.55f)
                    .makeFireImmune()
                    .maxTrackingRange(10)
                    .build("sanctum_guardian"));

    public static final EntityType<AetherDevourerEntity> AETHER_DEVOURER = Registry.register(
            Registries.ENTITY_TYPE,
            Annihilation.id("aether_devourer"),
            EntityType.Builder.create(AetherDevourerEntity::new, SpawnGroup.MONSTER)
                    .dimensions(2.6f, 2.8f)
                    .makeFireImmune()
                    .maxTrackingRange(12)
                    .build("aether_devourer"));

    public static void register() {
        FabricDefaultAttributeRegistry.register(VOIDSPAWN, VoidspawnEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(SANCTUM_GUARDIAN, SanctumGuardianEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(AETHER_DEVOURER, AetherDevourerEntity.createAttributes());
    }

    private AetherEntities() {
    }
}
