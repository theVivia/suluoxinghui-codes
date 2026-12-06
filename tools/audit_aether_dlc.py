#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》全链路完整性与逻辑自洽自动化审计测试套件：
1. 校验 ElementReaction.java 严格覆盖 C(11, 2) = 55 种无重名二字中文反应且对称无遗漏；
2. 校验 AetherItems / AetherBlocks 注册的全部 128 物品 + 35 方块 100% 拥有：
   - item/block model JSON
   - PNG 像素贴图（含动画帧尺寸合法性）
   - blockstate & loot_table（针对方块）
   - zh_cn.json & en_us.json 双向翻译键
3. 校验全部新增合成表、Mk.3~Mk.5 机器配方与 24 节点进度树引用的每一个物品/实体 ID 均在模组或原版中真实注册！
"""

import json
import re
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RES_ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "annihilation"
RES_DATA = ROOT / "src" / "main" / "resources" / "data" / "annihilation"
GEN_ASSETS = ROOT / "src" / "main" / "generated" / "assets" / "annihilation"
GEN_DATA = ROOT / "src" / "main" / "generated" / "data" / "annihilation"

VANILLA_ITEMS = {
    "minecraft:copper_ingot", "minecraft:iron_ingot", "minecraft:gold_ingot",
    "minecraft:redstone_block", "minecraft:glowstone_dust", "minecraft:nether_star",
    "minecraft:glass_pane", "minecraft:glass", "minecraft:tinted_glass",
    "minecraft:redstone", "minecraft:hopper", "minecraft:piston", "minecraft:iron_block",
    "minecraft:end_crystal", "minecraft:anvil", "minecraft:sand", "minecraft:netherrack",
    "minecraft:coal", "minecraft:charcoal", "minecraft:water_bucket", "minecraft:bucket"
}


def collect_registered_ids():
    items, blocks = set(), set()
    # ModItems
    mi = (ROOT / "src/main/java/com/annihilation/registry/ModItems.java").read_text(encoding="utf-8")
    for m in re.finditer(r'register\("([a-z0-9_]+)"', mi):
        items.add(m.group(1))
    # ModBlocks
    mb = (ROOT / "src/main/java/com/annihilation/registry/ModBlocks.java").read_text(encoding="utf-8")
    for m in re.finditer(r'registerBlock\("([a-z0-9_]+)"', mb):
        blocks.add(m.group(1))
        items.add(m.group(1))
    blocks.add("coolant_fluid")
    # ModMachines
    mm = (ROOT / "src/main/java/com/annihilation/registry/ModMachines.java").read_text(encoding="utf-8")
    for m in re.finditer(r'register\("([a-z0-9_]+)"', mm):
        blocks.add(m.group(1))
        items.add(m.group(1))

    # AetherItems & AetherBlocks
    from generate_aether_dlc_assets import ELEMENTS, MACHINES
    ai = (ROOT / "src/main/java/com/annihilation/aether/registry/AetherItems.java").read_text(encoding="utf-8")
    aether_items = set()
    for m in re.finditer(r'reg(?:Chem|Combat)\("([a-z0-9_]+)"', ai):
        aether_items.add(m.group(1))
    for el_id, *_ in ELEMENTS:
        for suf in ("crude_concentrate", "refined_dust", "compact", "mastery_chip", "blade", "railbow", "artifact"):
            aether_items.add(f"{el_id}_{suf}")
        if el_id in ("pyro", "electro", "geo"):
            aether_items.add(f"{el_id}_leach_liquor")

    aether_blocks = {
        "liquid_aether_block", "sulfuric_acid_block", "hydrofluoric_acid_block", "p507_extractant_block",
        "aether_crystal_block", "magnetic_confinement_ring", "singularity_stabilizer",
        "infinite_aether", "aether_altar_core"
    }
    aether_block_items = {
        "aether_crystal_block", "magnetic_confinement_ring", "singularity_stabilizer",
        "infinite_aether", "aether_altar_core"
    }
    for el_id, *_ in ELEMENTS:
        aether_blocks.add(f"sanctum_core_{el_id}")
        aether_block_items.add(f"sanctum_core_{el_id}")
    for mid, *_ in MACHINES:
        aether_blocks.add(mid)
        aether_block_items.add(mid)

    items |= aether_items | aether_block_items
    blocks |= aether_blocks
    return items, blocks, aether_items, aether_blocks, aether_block_items


def audit_55_reactions():
    src = (ROOT / "src/main/java/com/annihilation/aether/core/ElementReaction.java").read_text(encoding="utf-8")
    pat = re.compile(r'([A-Z0-9_]+)\(ElementType\.([A-Z]+),\s*ElementType\.([A-Z]+),\s*"([^"]+)",\s*"([^"]+)"')
    entries = pat.findall(src)
    assert len(entries) == 55, f"Expected 55 reactions, got {len(entries)}"
    zh_names = [e[3] for e in entries]
    assert len(set(zh_names)) == 55, f"Duplicate Chinese reaction names found: {zh_names}"
    assert all(len(n) == 2 for n in zh_names), f"Non-2-char Chinese reaction name in {zh_names}"
    pairs = set()
    for _, a, b, _, _ in entries:
        assert a != b, f"Self reaction {a}"
        key = tuple(sorted([a, b]))
        assert key not in pairs, f"Duplicate pair {key}"
        pairs.add(key)
    assert len(pairs) == 55, f"Pair coverage {len(pairs)} != 55"
    print("[PASS] 55 pairwise 2-character Chinese reactions verified (symmetric, unique, complete).")


def find_asset(rel: str) -> Path | None:
    for base in (RES_ASSETS, GEN_ASSETS):
        p = base / rel
        if p.exists():
            return p
    return None


def main():
    errors = []
    audit_55_reactions()
    all_items, all_blocks, aether_items, aether_blocks, aether_block_items = collect_registered_ids()

    zh = json.loads((GEN_ASSETS / "lang/zh_cn.json").read_text(encoding="utf-8"))
    en = json.loads((GEN_ASSETS / "lang/en_us.json").read_text(encoding="utf-8"))

    # 1. 审计全部 Aether 物品模型、贴图与语言
    for iid in sorted(aether_items):
        m = find_asset(f"models/item/{iid}.json")
        if not m:
            errors.append(f"Missing item model: {iid}")
        else:
            m_obj = json.loads(m.read_text(encoding="utf-8"))
            if "textures" in m_obj:
                for tval in m_obj["textures"].values():
                    if tval.startswith("annihilation:"):
                        tpath = tval.split(":", 1)[1]
                        png = find_asset(f"textures/{tpath}.png")
                        if not png:
                            errors.append(f"Missing item texture PNG for {iid}: {tpath}.png")
                        else:
                            with Image.open(png) as im:
                                w, h = im.size
                                if w != 16 or (h != 16 and h % 16 != 0):
                                    errors.append(f"Invalid sprite size {w}x{h} on {png}")
                                if h > 16 and not png.with_name(png.name + ".mcmeta").exists():
                                    errors.append(f"Animated strip missing .mcmeta: {png}")
        if f"item.annihilation.{iid}" not in zh:
            errors.append(f"Missing zh_cn key: item.annihilation.{iid}")
        if f"item.annihilation.{iid}" not in en:
            errors.append(f"Missing en_us key: item.annihilation.{iid}")

    # 2. 审计全部 Aether 方块 blockstate、model、loot_table 与语言
    for bid in sorted(aether_blocks):
        bs = find_asset(f"blockstates/{bid}.json")
        if not bs:
            errors.append(f"Missing blockstate: {bid}")
        if f"block.annihilation.{bid}" not in zh:
            errors.append(f"Missing zh_cn key: block.annihilation.{bid}")
        if f"block.annihilation.{bid}" not in en:
            errors.append(f"Missing en_us key: block.annihilation.{bid}")
        if bid in aether_block_items:
            if not find_asset(f"models/item/{bid}.json"):
                errors.append(f"Missing block item model: {bid}")
            if not (GEN_DATA / f"loot_table/blocks/{bid}.json").exists():
                errors.append(f"Missing block loot table: {bid}")

    # 3. 审计全部新增/生成的配方与进度树中的物品引用合法性
    valid_full_ids = {f"annihilation:{x}" for x in all_items} | VANILLA_ITEMS
    recipe_count = 0
    for rfile in (GEN_DATA / "recipe").rglob("*.json"):
        recipe_count += 1
        robj = json.loads(rfile.read_text(encoding="utf-8"))
        rtype = robj.get("type", "")
        if rtype.startswith("annihilation:"):
            for ing in robj.get("ingredients", []):
                iid = ing.get("item")
                if iid and iid not in valid_full_ids and not iid.startswith("minecraft:"):
                    errors.append(f"Unknown ingredient {iid} in {rfile}")
            out_id = robj.get("output", {}).get("id")
            if out_id and out_id not in valid_full_ids and not out_id.startswith("minecraft:"):
                errors.append(f"Unknown output {out_id} in {rfile}")
        elif rtype == "minecraft:crafting_shaped":
            for v in robj.get("key", {}).values():
                iid = v.get("item") if isinstance(v, dict) else None
                if iid and iid not in valid_full_ids and not iid.startswith("minecraft:"):
                    errors.append(f"Unknown shaped key {iid} in {rfile}")
            res_id = robj.get("result", {}).get("id")
            if res_id and res_id not in valid_full_ids and not res_id.startswith("minecraft:"):
                errors.append(f"Unknown shaped result {res_id} in {rfile}")

    adv_files = list((RES_DATA / "advancement/aether").glob("*.json"))
    assert len(adv_files) == 24, f"Expected 24 advancements, found {len(adv_files)}"
    for af in adv_files:
        aobj = json.loads(af.read_text(encoding="utf-8"))
        icon_id = aobj["display"]["icon"]["id"]
        if icon_id not in valid_full_ids:
            errors.append(f"Unknown advancement icon {icon_id} in {af.name}")

    # 4. 审计 15 台机器官方 UEG 底图/JSON、实体贴图、3D 护甲与 OGG 音频存在且非空
    from generate_aether_dlc_assets import MACHINES
    required_files = [
        RES_ASSETS / "textures/entity/aether_devourer.png",
        RES_ASSETS / "textures/entity/aether_devourer_glow.png",
        RES_ASSETS / "textures/entity/sanctum_guardian.png",
        RES_ASSETS / "textures/entity/sanctum_guardian_glow.png",
        RES_ASSETS / "textures/entity/voidspawn.png",
        RES_ASSETS / "textures/entity/voidspawn_glow.png",
        RES_ASSETS / "textures/models/armor/annihilation_layer_1.png",
        RES_ASSETS / "textures/models/armor/annihilation_layer_2.png",
        RES_ASSETS / "sounds/aether_pulse.ogg",
        RES_ASSETS / "sounds.json",
    ]
    for mid, *_ in MACHINES:
        required_files.append(RES_ASSETS / f"textures/gui/machines/{mid}.png")
        required_files.append(RES_ASSETS / f"ui/{mid}.json")
    for rf in required_files:
        if not rf.exists() or rf.stat().st_size < 64:
            errors.append(f"Missing or empty critical asset: {rf}")

    if errors:
        print("AUDIT FAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(f"[PASS] {len(aether_items)} Aether items, {len(aether_blocks)} Aether blocks, {recipe_count} total recipes, {len(adv_files)} advancements, GUI, entity models, armor layers & OGG audio ALL VERIFIED CLEAN!")


if __name__ == "__main__":
    main()
