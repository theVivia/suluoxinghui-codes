package com.annihilation.Block.Machines;

public enum PipeType {
    ITEM("item"),
    LIQUID("liquid"),
    GAS("gas"),
    ENERGY("energy"),
    FLUID("fluid"),
    ITEM_CONDUCTIVE("item_conductive"),
    LIQUID_CONDUCTIVE("liquid_conductive"),
    GAS_CONDUCTIVE("gas_conductive"),
    FLUID_CONDUCTIVE("fluid_conductive");

    private final String id;

    PipeType(String id) {
        this.id = id;
    }

    public String id() {
        return id;
    }

    public boolean isConductive() {
        return this == ITEM_CONDUCTIVE || this == LIQUID_CONDUCTIVE
                || this == GAS_CONDUCTIVE || this == FLUID_CONDUCTIVE;
    }

    public boolean onlyHighTier() {
        return isConductive() || this == FLUID;
    }

    public boolean transfersItems() {
        return this == ITEM || this == ITEM_CONDUCTIVE;
    }

    public boolean transfersFluids() {
        return this == LIQUID || this == GAS || this == FLUID
                || this == LIQUID_CONDUCTIVE || this == GAS_CONDUCTIVE || this == FLUID_CONDUCTIVE;
    }

    public boolean transfersEnergy() {
        return this == ENERGY || isConductive();
    }

    public boolean compatibleWith(PipeType other) {
        if (this == other) return true;
        if (this.transfersItems() && other.transfersItems()) return true;
        if (this.transfersFluids() && other.transfersFluids()) return true;
        return this.transfersEnergy() && other.transfersEnergy();
    }
}
