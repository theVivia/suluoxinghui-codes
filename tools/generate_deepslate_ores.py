#!/usr/bin/env python3
"""
Generate complete Deepslate Ore variants (11 ores) for Annihilation x Aether Era:
1. Extract real MC 1.21.1 deepslate.png & stone.png from minecraft-merged JAR.
2. Composite mineral veins from each stone *_ore.png onto real deepslate.png -> deepslate_*_ore.png.
3. Generate blockstates, block models, item models, Fortune/Silk-Touch loot tables,
   block tags (mineable/pickaxe + needs_stone/iron/diamond_tool), crusher & smelting/blasting recipes,
   and missing coal_dust / quartz_dust crusher recipes.
4. Update all 11 worldgen/configured_feature/*_ore.json so deepslate_ore_replaceables spawns deepslate_*_ore.
5. Add concise zh_cn & en_us translations.
"""
from __future__ import annotations
import io
import json
import pathlib
import zipfile
from PIL import Image

REPO = pathlib.Path(__file__).resolve().parents[1]
RES = REPO / "src/main/resources"
GEN = REPO / "src/main/generated"
MC_JAR = pathlib.Path(
    r"E:\GradleHome\caches\fabric-loom\minecraftMaven\net\minecraft\minecraft-merged"
    r"\1.21.1-net.fabricmc.yarn.1_21_1.1.21.1+build.3-v2"
    r"\minecraft-merged-1.21.1-net.fabricmc.yarn.1_21_1.1.21.1+build.3-v2.jar"
)

# (metal_id, zh_name, en_name, dust_id, ingot_or_item_id, min_crusher_mk, tool_tag)
ORES = [
    ("tin", "锡", "Tin", "annihilation:tin_dust", "annihilation:tin_ingot", 1, "needs_stone_tool"),
    ("silver", "银", "Silver", "annihilation:silver_dust", "annihilation:silver_ingot", 2, "needs_iron_tool"),
    ("aluminium", "铝", "Aluminium", "annihilation:aluminium_dust", "annihilation:aluminium_ingot", 2, "needs_iron_tool"),
    ("lead", "铅", "Lead", "annihilation:lead_dust", "annihilation:lead_ingot", 2, "needs_iron_tool"),
    ("nickel", "镍", "Nickel", "annihilation:nickel_dust", "annihilation:nickel_ingot", 2, "needs_iron_tool"),
    ("cobalt", "钴", "Cobalt", "annihilation:cobalt_dust", "annihilation:cobalt_ingot", 3, "needs_diamond_tool"),
    ("chromium", "铬", "Chromium", "annihilation:chromium_dust", "annihilation:chromium_ingot", 3, "needs_diamond_tool"),
    ("tungsten", "钨", "Tungsten", "annihilation:tungsten_dust", "annihilation:tungsten_ingot", 3, "needs_diamond_tool"),
    ("uranium", "铀", "Uranium", "annihilation:uranium_dust", None, 2, "needs_iron_tool"),
    ("fluorite", "萤石", "Fluorite", "annihilation:fluorite_dust", None, 2, "needs_iron_tool"),
    ("lithium", "锂", "Lithium", "annihilation:lithium_dust", "annihilation:lithium_ingot", 2, "needs_iron_tool"),
]


def load_mc_tex(name: str) -> Image.Image:
    with zipfile.ZipFile(MC_JAR, "r") as zf:
        data = zf.read(f"assets/minecraft/textures/block/{name}.png")
    return Image.open(io.BytesIO(data)).convert("RGBA")


def composite_deepslate_ore(stone_ore: Image.Image, stone_ref: Image.Image, deepslate_ref: Image.Image) -> Image.Image:
    """Extract mineral vein pixels from stone_ore and composite cleanly onto real deepslate."""
    w, h = stone_ore.size
    ds = deepslate_ref.resize((w, h), Image.NEAREST)
    st = stone_ref.resize((w, h), Image.NEAREST)
    out = ds.copy()
    opx = stone_ore.load()
    spx = st.load()
    dpx = ds.load()
    rpx = out.load()

    # Estimate stone gray baseline in the stone ore texture
    for y in range(h):
        for x in range(w):
            r, g, b, a = opx[x, y]
            if a == 0:
                continue
            sr, sg, sb, _ = spx[x, y]
            sat = max(r, g, b) - min(r, g, b)
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            diff_stone = abs(r - sr) + abs(g - sg) + abs(b - sb)
            # Mineral vein heuristics: colorful saturation OR bright/dark distinct metallic speck compared to stone
            is_vein = (sat >= 16) or (diff_stone >= 55) or (lum >= 168) or (lum <= 62 and diff_stone >= 30)
            if is_vein:
                # Slightly deepen ambient shadow around deepslate veins for authentic MC 1.21 look
                rpx[x, y] = (r, g, b, 255)
            else:
                # Preserve deepslate texture, lightly tinting if there's subtle metallic edge shading
                dr, dg, db, da = dpx[x, y]
                if diff_stone >= 32:
                    # Subtle dark crevice edge around ore clusters
                    rpx[x, y] = (max(0, dr - 14), max(0, dg - 14), max(0, db - 12), da)
                else:
                    rpx[x, y] = (dr, dg, db, da)
    return out


def write_json(path: pathlib.Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    stone_ref = load_mc_tex("stone")
    deepslate_ref = load_mc_tex("deepslate")

    # Load existing tags from generated/
    tags_root = GEN / "data/minecraft/tags/block"
    pickaxe_path = tags_root / "mineable/pickaxe.json"
    pickaxe_data = json.loads(pickaxe_path.read_text(encoding="utf-8"))
    pickaxe_vals = list(pickaxe_data.get("values", []))

    tool_tags = {}
    for tname in ("needs_stone_tool", "needs_iron_tool", "needs_diamond_tool"):
        tp = tags_root / f"{tname}.json"
        tool_tags[tname] = (tp, json.loads(tp.read_text(encoding="utf-8")))

    # Load lang files (generated/ is the active lang root)
    zh_path = GEN / "assets/annihilation/lang/zh_cn.json"
    en_path = GEN / "assets/annihilation/lang/en_us.json"
    zh = json.loads(zh_path.read_text(encoding="utf-8"))
    en = json.loads(en_path.read_text(encoding="utf-8"))

    for metal, zh_name, en_name, dust_id, ingot_id, min_mk, default_tool_tag in ORES:
        stone_id = f"{metal}_ore"
        ds_id = f"deepslate_{metal}_ore"
        full_ds = f"annihilation:{ds_id}"

        # 1. Texture
        stone_tex_path = RES / f"assets/annihilation/textures/block/{stone_id}.png"
        if not stone_tex_path.exists():
            raise FileNotFoundError(f"Missing stone ore texture: {stone_tex_path}")
        stone_img = Image.open(stone_tex_path).convert("RGBA")
        ds_img = composite_deepslate_ore(stone_img, stone_ref, deepslate_ref)
        ds_tex_path = RES / f"assets/annihilation/textures/block/{ds_id}.png"
        ds_img.save(ds_tex_path)

        # 2. Blockstate, block model, item model
        write_json(
            RES / f"assets/annihilation/blockstates/{ds_id}.json",
            {"variants": {"": {"model": f"annihilation:block/{ds_id}"}}},
        )
        write_json(
            RES / f"assets/annihilation/models/block/{ds_id}.json",
            {"parent": "minecraft:block/cube_all", "textures": {"all": f"annihilation:block/{ds_id}"}},
        )
        write_json(
            RES / f"assets/annihilation/models/item/{ds_id}.json",
            {"parent": f"annihilation:block/{ds_id}"},
        )

        # 3. Loot table (mirror stone ore's loot table, swapping block ID for Silk Touch)
        stone_lt_path = GEN / f"data/annihilation/loot_table/blocks/{stone_id}.json"
        if stone_lt_path.exists():
            lt_text = stone_lt_path.read_text(encoding="utf-8").replace(
                f"annihilation:{stone_id}", full_ds
            )
            dst_lt = RES / f"data/annihilation/loot_table/blocks/{ds_id}.json"
            dst_lt.parent.mkdir(parents=True, exist_ok=True)
            dst_lt.write_text(lt_text, encoding="utf-8")

        # 4. Tags (match stone ore's exact tool tier if present)
        if full_ds not in pickaxe_vals:
            pickaxe_vals.append(full_ds)
        matched_tier = None
        for tname, (_, tdata) in tool_tags.items():
            if f"annihilation:{stone_id}" in tdata.get("values", []):
                matched_tier = tname
                break
        tier = matched_tier or default_tool_tag
        tvals = tool_tags[tier][1].setdefault("values", [])
        if full_ds not in tvals:
            tvals.append(full_ds)

        # 5. Crusher recipes (all tiers from min_mk..5 -> 2x dust)
        for mk in range(min_mk, 6):
            write_json(
                RES / f"data/annihilation/recipe/crusher_mk{mk}/{ds_id}.json",
                {
                    "type": f"annihilation:crusher_mk{mk}",
                    "ingredients": [{"item": full_ds}],
                    "output": {"id": dust_id, "count": 2},
                },
            )

        # 6. Smelting + blasting recipes (for metallic ores with ingots)
        if ingot_id:
            write_json(
                RES / f"data/annihilation/recipe/{ds_id}_smelting.json",
                {
                    "type": "minecraft:smelting",
                    "category": "misc",
                    "ingredient": {"item": full_ds},
                    "result": {"id": ingot_id, "count": 1},
                    "experience": 0.7,
                    "cookingtime": 200,
                },
            )
            write_json(
                RES / f"data/annihilation/recipe/{ds_id}_blasting.json",
                {
                    "type": "minecraft:blasting",
                    "category": "misc",
                    "ingredient": {"item": full_ds},
                    "result": {"id": ingot_id, "count": 1},
                    "experience": 0.7,
                    "cookingtime": 100,
                },
            )

        # 7. Worldgen configured_feature update
        wf_path = RES / f"data/annihilation/worldgen/configured_feature/{stone_id}.json"
        if wf_path.exists():
            wf = json.loads(wf_path.read_text(encoding="utf-8"))
            targets = wf.get("config", {}).get("targets", [])
            has_ds_target = False
            for t in targets:
                pred = t.get("target", {})
                if pred.get("tag") == "minecraft:deepslate_ore_replaceables":
                    t["state"] = {"Name": full_ds}
                    has_ds_target = True
            if not has_ds_target:
                targets.append(
                    {
                        "target": {
                            "predicate_type": "minecraft:tag_match",
                            "tag": "minecraft:deepslate_ore_replaceables",
                        },
                        "state": {"Name": full_ds},
                    }
                )
            write_json(wf_path, wf)

        # 8. Translations
        zh[f"block.annihilation.{ds_id}"] = f"深层{zh_name}矿石"
        en[f"block.annihilation.{ds_id}"] = f"Deepslate {en_name} Ore"

    # Also add missing coal_dust & quartz_dust crusher recipes across Mk.1~Mk.5!
    for mk in range(1, 6):
        write_json(
            RES / f"data/annihilation/recipe/crusher_mk{mk}/coal_to_dust.json",
            {
                "type": f"annihilation:crusher_mk{mk}",
                "ingredients": [{"item": "minecraft:coal"}],
                "output": {"id": "annihilation:coal_dust", "count": 1},
            },
        )
        write_json(
            RES / f"data/annihilation/recipe/crusher_mk{mk}/quartz_to_dust.json",
            {
                "type": f"annihilation:crusher_mk{mk}",
                "ingredients": [{"item": "minecraft:quartz"}],
                "output": {"id": "annihilation:quartz_dust", "count": 1},
            },
        )

    # Save updated tags & lang
    pickaxe_data["values"] = pickaxe_vals
    write_json(pickaxe_path, pickaxe_data)
    for _, (tp, tdata) in tool_tags.items():
        write_json(tp, tdata)
    write_json(zh_path, zh)
    write_json(en_path, en)

    print(f"Generated 11 deepslate ore variants + coal/quartz crusher recipes + updated worldgen & tags.")


if __name__ == "__main__":
    main()
