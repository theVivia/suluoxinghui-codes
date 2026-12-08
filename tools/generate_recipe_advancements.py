#!/usr/bin/env python3
"""
Generate Minecraft 1.21.1 vanilla Recipe Book unlock advancements
(`data/annihilation/advancement/recipes/**/*.json`) for ALL crafting, smelting,
blasting, and stonecutting recipes in the mod.

Without these advancement files, Minecraft's vanilla crafting table / furnace /
stonecutter Recipe Book NEVER unlocks modded recipes even when the player has
every required material in their inventory.

Anti-spoiler design:
- If a recipe uses any `annihilation:*` ingredient(s), unlock when the player
  obtains ANY of those mod-specific ingredients (so picking up vanilla redstone,
  coal, or sticks does not prematurely spoil E2-E6 recipes).
- If a recipe uses only vanilla ingredients (e.g. forging_hammer, file, pliers,
  iron_plate_hammering, copper_plate_hammering), unlock on its primary non-stick
  vanilla ingredient(s).
- Always also include `has_the_recipe` so `/recipe give` works cleanly.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEN_RECIPE_DIR = ROOT / "src/main/generated/data/annihilation/recipe"
RES_RECIPE_DIR = ROOT / "src/main/resources/data/annihilation/recipe"
OUT_ADV_DIR = ROOT / "src/main/resources/data/annihilation/advancement/recipes"

VANILLA_RECIPE_TYPES = {
    "minecraft:crafting_shaped",
    "minecraft:crafting_shapeless",
    "minecraft:smelting",
    "minecraft:blasting",
    "minecraft:smoking",
    "minecraft:campfire_cooking",
    "minecraft:stonecutting",
    "minecraft:smithing_transform",
}

GENERIC_FILLER = {
    "minecraft:stick",
    "minecraft:cobblestone",
    "minecraft:stone",
    "minecraft:glass",
    "minecraft:glass_pane",
    "minecraft:redstone",
    "minecraft:coal",
    "minecraft:charcoal",
}


def extract_ingredients(obj: dict) -> list[tuple[str, str]]:
    """Return deduplicated list of ('item'|'tag', id) found in recipe ingredients."""
    found: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()

    def add_ing(ing) -> None:
        if isinstance(ing, list):
            for sub in ing:
                add_ing(sub)
        elif isinstance(ing, dict):
            if "item" in ing and isinstance(ing["item"], str):
                pair = ("item", ing["item"])
                if pair not in seen:
                    seen.add(pair)
                    found.append(pair)
            elif "tag" in ing and isinstance(ing["tag"], str):
                pair = ("tag", ing["tag"])
                if pair not in seen:
                    seen.add(pair)
                    found.append(pair)

    if "key" in obj and isinstance(obj["key"], dict):
        for v in obj["key"].values():
            add_ing(v)
    if "ingredients" in obj:
        add_ing(obj["ingredients"])
    if "ingredient" in obj:
        add_ing(obj["ingredient"])
    for k in ("template", "base", "addition"):
        if k in obj:
            add_ing(obj[k])
    return found


def pick_trigger_ingredients(
    recipe_type: str, ingredients: list[tuple[str, str]]
) -> list[tuple[str, str]]:
    if not ingredients:
        return []
    # Stonecutting decor recipes are unlocked by their base material
    if recipe_type == "minecraft:stonecutting":
        return ingredients
    mod_ings = [p for p in ingredients if p[1].startswith("annihilation:")]
    if mod_ings:
        return mod_ings
    non_filler = [p for p in ingredients if p[1] not in GENERIC_FILLER]
    if non_filler:
        return non_filler
    return ingredients


def build_advancement(recipe_id: str, triggers: list[tuple[str, str]]) -> dict:
    criteria: dict = {
        "has_the_recipe": {
            "trigger": "minecraft:recipe_unlocked",
            "conditions": {"recipe": recipe_id},
        }
    }
    req_group = ["has_the_recipe"]
    for idx, (kind, val) in enumerate(triggers):
        cname = f"has_mat_{idx}"
        if kind == "item":
            cond_item = {"items": val}
        else:
            cond_item = {"items": f"#{val}"}
        criteria[cname] = {
            "trigger": "minecraft:inventory_changed",
            "conditions": {"items": [cond_item]},
        }
        req_group.append(cname)
    return {
        "parent": "minecraft:recipes/root",
        "criteria": criteria,
        "requirements": [req_group],
        "rewards": {"recipes": [recipe_id]},
    }


def main() -> None:
    if OUT_ADV_DIR.exists():
        for old in OUT_ADV_DIR.rglob("*.json"):
            old.unlink()
    OUT_ADV_DIR.mkdir(parents=True, exist_ok=True)

    # Collect all recipes (resources overrides generated if ever duplicated, though audit forbids shadowing)
    recipes: dict[str, Path] = {}
    for root in (GEN_RECIPE_DIR, RES_RECIPE_DIR):
        if not root.exists():
            continue
        for p in sorted(root.rglob("*.json")):
            rel = p.relative_to(root).with_suffix("").as_posix()
            recipes[rel] = p

    written = 0
    skipped_machine = 0
    by_type: dict[str, int] = {}

    for rel, path in sorted(recipes.items()):
        data = json.loads(path.read_text(encoding="utf-8"))
        rtype = data.get("type", "")
        if rtype not in VANILLA_RECIPE_TYPES:
            skipped_machine += 1
            continue
        ings = extract_ingredients(data)
        triggers = pick_trigger_ingredients(rtype, ings)
        if not triggers:
            continue
        recipe_id = f"annihilation:{rel}"
        adv = build_advancement(recipe_id, triggers)
        out_path = OUT_ADV_DIR / f"{rel}.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(adv, indent=2) + "\n", encoding="utf-8")
        written += 1
        by_type[rtype] = by_type.get(rtype, 0) + 1

    print(f"[OK] Generated {written} recipe-book unlock advancements (skipped {skipped_machine} custom machine recipes)")
    for k, v in sorted(by_type.items()):
        print(f"  - {k}: {v}")


if __name__ == "__main__":
    main()
