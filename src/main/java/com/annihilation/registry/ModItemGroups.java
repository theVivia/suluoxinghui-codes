package com.annihilation.registry;

import com.annihilation.Annihilation;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.text.Text;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

/**
 * 创造模式物品栏分组（标签页）。
 *
 * 1.21.1 的写法：
 * - 分组本身是一个注册项（Registries.ITEM_GROUP），用 FabricItemGroup.builder() 构建；
 * - 物品不再在构造时指定分组，而是通过 ItemGroupEvents.modifyEntriesEvent(key)
 *   在标签页展开时批量加入；
 * - 图标必须用 lambda 延迟求值，因为创建分组时物品还没注册完。
 *
 * 三个标签页的中文名在 lang 文件里：itemGroup.annihilation.materials / combat / tools。
 */
public final class ModItemGroups {

    /* ===== 材料 ===== */
    public static final ItemGroup MATERIALS = register(
            "materials",
            () -> new ItemStack(ModItems.ANNIHILATION_NUGGET),
            materialsEntries());

    /* ===== 装备 ===== */
    public static final ItemGroup COMBAT = register(
            "combat",
            () -> new ItemStack(com.annihilation.aether.registry.AetherItems.ANNIHILATION_SWORD),
            ModItems.COMBAT_ENTRIES);

    /* ===== 工具 ===== */
    public static final ItemGroup TOOLS = register(
            "tools",
            () -> new ItemStack(ModItems.ANNIHILATION_NUGGET),
            ModItems.TOOLS_ENTRIES);

    /* ===== 机器（含核电与反应堆部件） ===== */
    public static final ItemGroup MACHINES = register(
            "machines",
            () -> new ItemStack(ModMachines.CRUSHER_MK1),
            machineEntries());

    /* ===== 管道（E1–E5 物品/流体/气体/能量/导能复合管） ===== */
    public static final ItemGroup PIPES = register(
            "pipes",
            () -> new ItemStack(ModBlocks.PIPE_ITEMS.get(0)),
            ModBlocks.PIPE_ITEMS);

    /* ===== UEG 建筑与内饰（48 种科幻幕墙/灯带/3D 科研与博物馆家具） ===== */
    public static final ItemGroup ARCHITECTURE = register(
            "architecture",
            () -> new ItemStack(com.annihilation.aether.registry.UegDecorBlocks.UEG_ELEMENT_ORRERY),
            com.annihilation.aether.registry.UegDecorBlocks.ARCH_ITEMS);

    /**
     * 显式入口：访问本类即触发静态字段初始化。
     * 调用时机必须在 ModItems / ModBlocks 注册完成之后。
     */
    public static void register() {
        // 分组在静态字段初始化时完成注册，无需额外动作。
    }

    /**
     * 材料标签页：先物品，再方块（方块由 ModBlocks 单独注册）。
     * 在静态字段初始化时调用，此时 ModItems / ModBlocks 已注册完毕。
     */
    private static List<Item> materialsEntries() {
        List<Item> entries = new ArrayList<>(ModItems.MATERIALS_ENTRIES);
        entries.addAll(ModBlocks.BLOCK_ITEMS);
        entries.removeAll(ModBlocks.PIPE_ITEMS);
        entries.removeIf(ModItemGroups::isNuclear);
        entries.removeAll(ModMachines.MACHINE_ITEMS);
        return entries;
    }

    private static List<Item> machineEntries() {
        List<Item> entries = new ArrayList<>(ModMachines.MACHINE_ITEMS);
        for (Item item : ModItems.MATERIALS_ENTRIES) {
            if (isNuclear(item) && !entries.contains(item)) {
                entries.add(item);
            }
        }
        for (Item item : ModBlocks.BLOCK_ITEMS) {
            if (isNuclear(item) && !entries.contains(item)) {
                entries.add(item);
            }
        }
        return entries;
    }

    private static boolean isNuclear(Item item) {
        String path = Registries.ITEM.getId(item).getPath();
        return switch (path) {
            case "uranium_dust", "enriched_uranium", "depleted_uranium",
                    "empty_fuel_rod", "fuel_rod", "spent_fuel_rod", "six_fuel_rod",
                    "fluorite_dust", "coolant_bucket", "infinite_coolant",
                    "reactor_casing", "reactor_fuel_port", "reactor_waste_port",
                    "reactor_energy_port", "coolant_port", "fission_reactor_controller" -> true;
            default -> false;
        };
    }

    private static ItemGroup register(String path, Supplier<ItemStack> icon, List<Item> entries) {
        RegistryKey<ItemGroup> key = RegistryKey.of(RegistryKeys.ITEM_GROUP, Annihilation.id(path));

        ItemGroup group = Registry.register(Registries.ITEM_GROUP, key, FabricItemGroup.builder()
                .icon(icon)
                .displayName(Text.translatable("itemGroup.annihilation." + path))
                .build());

        ItemGroupEvents.modifyEntriesEvent(key).register(displayEntries -> entries.forEach(displayEntries::add));

        return group;
    }

    private ModItemGroups() {
    }
}
