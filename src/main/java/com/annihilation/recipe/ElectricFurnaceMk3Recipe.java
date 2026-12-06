package com.annihilation.recipe;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.item.ItemStack;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.recipe.Ingredient;
import net.minecraft.recipe.Recipe;
import net.minecraft.recipe.RecipeSerializer;
import net.minecraft.recipe.RecipeType;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.util.collection.DefaultedList;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class ElectricFurnaceMk3Recipe implements Recipe<MachineRecipeInput>, MachineRecipeView {

    private final List<Ingredient> items;
    private final List<Integer> counts;
    private final ItemStack output;

    public ElectricFurnaceMk3Recipe(List<Ingredient> items, List<Integer> counts, ItemStack output) {
        this.items = items;
        this.counts = counts.isEmpty() ? Collections.nCopies(items.size(), 1) : counts;
        this.output = output;
    }

    @Override
    public boolean matches(MachineRecipeInput input, World world) {
        for (int i = 0; i < items.size(); i++) {
            if (!items.get(i).test(input.getStackInSlot(i))
                    || input.getStackInSlot(i).getCount() < counts.get(i)) {
                return false;
            }
        }
        return true;
    }

    @Override
    public ItemStack craft(MachineRecipeInput input, RegistryWrapper.WrapperLookup lookup) {
        return output.copy();
    }

    @Override
    public boolean fits(int width, int height) {
        return true;
    }

    @Override
    public ItemStack getResult(RegistryWrapper.WrapperLookup registriesLookup) {
        return output;
    }

    @Override
    public DefaultedList<Ingredient> getIngredients() {
        DefaultedList<Ingredient> list = DefaultedList.ofSize(items.size(), Ingredient.EMPTY);
        for (int i = 0; i < items.size(); i++) {
            list.set(i, items.get(i));
        }
        return list;
    }

    public List<Integer> counts() {
        return counts;
    }

    public ItemStack output() {
        return output;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return Serializer.INSTANCE;
    }

    @Override
    public RecipeType<?> getType() {
        return Type.INSTANCE;
    }

    public static class Type implements RecipeType<ElectricFurnaceMk3Recipe> {
        public static final Type INSTANCE = new Type();
        public static final String ID = "electric_furnace_mk3";
    }

    public static class Serializer implements RecipeSerializer<ElectricFurnaceMk3Recipe> {
        public static final Serializer INSTANCE = new Serializer();
        public static final String ID = "electric_furnace_mk3";

        public static final MapCodec<ElectricFurnaceMk3Recipe> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
                Ingredient.DISALLOW_EMPTY_CODEC.listOf().fieldOf("ingredients").forGetter(r -> r.items),
                Codec.INT.listOf().optionalFieldOf("counts", List.of()).forGetter(r -> r.counts),
                ItemStack.VALIDATED_CODEC.fieldOf("output").forGetter(r -> r.output)
        ).apply(instance, ElectricFurnaceMk3Recipe::new));

        public static final PacketCodec<RegistryByteBuf, ElectricFurnaceMk3Recipe> PACKET_CODEC =
                PacketCodec.ofStatic(Serializer::write, Serializer::read);

        private static void write(RegistryByteBuf buf, ElectricFurnaceMk3Recipe recipe) {
            buf.writeInt(recipe.items.size());
            for (Ingredient ingredient : recipe.items) {
                Ingredient.PACKET_CODEC.encode(buf, ingredient);
            }
            buf.writeInt(recipe.counts.size());
            for (int count : recipe.counts) {
                buf.writeInt(count);
            }
            ItemStack.PACKET_CODEC.encode(buf, recipe.output);
        }

        private static ElectricFurnaceMk3Recipe read(RegistryByteBuf buf) {
            int size = buf.readInt();
            List<Ingredient> items = new ArrayList<>(size);
            for (int i = 0; i < size; i++) {
                items.add(Ingredient.PACKET_CODEC.decode(buf));
            }
            int countSize = buf.readInt();
            List<Integer> counts = new ArrayList<>(countSize);
            for (int i = 0; i < countSize; i++) {
                counts.add(buf.readInt());
            }
            ItemStack output = ItemStack.PACKET_CODEC.decode(buf);
            return new ElectricFurnaceMk3Recipe(items, counts, output);
        }

        @Override
        public MapCodec<ElectricFurnaceMk3Recipe> codec() {
            return CODEC;
        }

        @Override
        public PacketCodec<RegistryByteBuf, ElectricFurnaceMk3Recipe> packetCodec() {
            return PACKET_CODEC;
        }
    }
}
