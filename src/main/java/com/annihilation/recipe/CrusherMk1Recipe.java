package com.annihilation.recipe;

import com.mojang.serialization.DataResult;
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

import java.util.Collections;
import java.util.List;

public class CrusherMk1Recipe implements Recipe<MachineRecipeInput>, MachineRecipeView {

    private final ItemStack output;

    private final List<Ingredient> repiceItems;

    public CrusherMk1Recipe(List<Ingredient> repiceItems, ItemStack output) {
        this.output = output;
        this.repiceItems = repiceItems;
    }

    public ItemStack output() {
        return output;
    }

    @Override
    public DefaultedList<Ingredient> getIngredients() {
        DefaultedList<Ingredient> list = DefaultedList.ofSize(repiceItems.size(), Ingredient.EMPTY);
        for (int i = 0; i < repiceItems.size(); i++) {
            list.set(i, repiceItems.get(i));
        }
        return list;
    }

    @Override
    public List<Integer> counts() {
        return Collections.nCopies(repiceItems.size(), 1);
    }

    @Override
    public boolean matches(MachineRecipeInput input, World world) {
        if (world.isClient()) {
            return false;
        }
        return !repiceItems.isEmpty() && repiceItems.get(0).test(input.getStackInSlot(0));
    }

    @Override
    public ItemStack craft(MachineRecipeInput input, RegistryWrapper.WrapperLookup lookup) {
        return this.output.copy();
    }

    @Override
    public boolean fits(int width, int height) {
        return true;
    }

    @Override
    public ItemStack getResult(RegistryWrapper.WrapperLookup registriesLookup) {
        return this.output;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return Serializer.INSTANCE;
    }

    @Override
    public RecipeType<?> getType() {
        return Type.INSTANCE;
    }

    public static class Type implements RecipeType<CrusherMk1Recipe> {

        public static final Type INSTANCE = new Type();

        public static final String ID = "crusher_mk1";
    }

    public static class Serializer implements RecipeSerializer<CrusherMk1Recipe> {

        public static final Serializer INSTANCE = new Serializer();

        public static final String ID = "crusher_mk1";

        public static final MapCodec<CrusherMk1Recipe> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
                (Ingredient.DISALLOW_EMPTY_CODEC.listOf().fieldOf("ingredients")).flatXmap(ingredients -> {
                    Ingredient[] ingredients1 = (Ingredient[]) ingredients.stream().filter(ingredient -> !ingredient.isEmpty()).toArray(Ingredient[]::new);
                    if (ingredients1.length == 0) {
                        return DataResult.error(() -> "No ingredient");
                    }
                    if (ingredients1.length > 9) {
                        return DataResult.error(() -> "Too many ingredients");
                    }
                    return DataResult.success(DefaultedList.copyOf(Ingredient.EMPTY, ingredients1));
                }, DataResult::success).forGetter(recipe -> recipe.getIngredients()),
                (ItemStack.VALIDATED_CODEC.fieldOf("output")).forGetter(recipe -> recipe.output)).apply(instance, CrusherMk1Recipe::new));
        public static final PacketCodec<RegistryByteBuf, CrusherMk1Recipe> PACKET_CODEC = PacketCodec.ofStatic(
                Serializer::write, Serializer::read);

        private static CrusherMk1Recipe read(RegistryByteBuf registryByteBuf) {
            DefaultedList<Ingredient> inputs = DefaultedList.ofSize(registryByteBuf.readInt(), Ingredient.EMPTY);
            for (int i = 0; i < inputs.size(); i++) {
                inputs.set(i, Ingredient.PACKET_CODEC.decode(registryByteBuf));
            }
            ItemStack output = ItemStack.PACKET_CODEC.decode(registryByteBuf);
            return new CrusherMk1Recipe(inputs, output);
        }

        private static void write(RegistryByteBuf registryByteBuf, CrusherMk1Recipe crusherMk1Recipe) {
            registryByteBuf.writeInt(crusherMk1Recipe.getIngredients().size());
            for (Ingredient ingredient : crusherMk1Recipe.getIngredients()) {
                Ingredient.PACKET_CODEC.encode(registryByteBuf, ingredient);
            }
            ItemStack.PACKET_CODEC.encode(registryByteBuf, crusherMk1Recipe.getResult(null));
        }

        @Override
        public MapCodec<CrusherMk1Recipe> codec() {
            return CODEC;
        }

        @Override
        public PacketCodec<RegistryByteBuf, CrusherMk1Recipe> packetCodec() {
            return PACKET_CODEC;
        }
    }
}
