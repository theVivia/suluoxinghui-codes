#!/usr/bin/env python3
"""
Generate textures, blockstates, models, loot tables, recipes, block tags, and zh_cn/en_us lang
for the 2 v5.5 Dimensional Gate Controllers:
- wasteland_gate_controller (E2 Thundervein Gate -> annihilation:wasteland_remnant)
- aether_realm_gate_controller (E4 Starheart/Aether Gate -> annihilation:aether_realm)
"""
from __future__ import annotations
import json
import pathlib
from PIL import Image, ImageDraw

REPO = pathlib.Path(__file__).resolve().parents[1]
RES = REPO / "src/main/resources"
GEN = REPO / "src/main/generated"


def write_json(path: pathlib.Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def draw_gate_texture(path: pathlib.Path, core_rgb: tuple[int, int, int], ring_rgb: tuple[int, int, int]) -> None:
    im = Image.new("RGBA", (16, 16), (14, 21, 30, 255))
    d = ImageDraw.Draw(im)
    # Dark-titanium chamfered armored frame
    d.rectangle((0, 0, 15, 15), outline=(42, 62, 82, 255))
    d.rectangle((1, 1, 14, 14), outline=(22, 34, 48, 255))
    # Corner rivets
    for cx, cy in ((2, 2), (13, 2), (2, 13), (13, 13)):
        d.point((cx, cy), fill=(*ring_rgb, 255))
    # Inner vortex portal core
    d.rectangle((3, 3, 12, 12), fill=(8, 12, 20, 255), outline=(*ring_rgb, 255))
    d.rectangle((5, 5, 10, 10), fill=(*core_rgb, 255))
    d.rectangle((6, 6, 9, 9), fill=(min(255, core_rgb[0] + 75), min(255, core_rgb[1] + 75), min(255, core_rgb[2] + 75), 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def main() -> None:
    gates = [
        (
            "wasteland_gate_controller",
            "旧世焦土折跃门",
            "Wasteland Remnant Gate",
            "E2 折跃门 · 右键往返「主世界 ⇄ 核废土旧世」",
            (245, 156, 46),
            (255, 208, 92),
            {
                "type": "minecraft:crafting_shaped",
                "category": "misc",
                "pattern": ["PFP", "GCG", "PFP"],
                "key": {
                    "P": {"item": "annihilation:thundervein_alloy_plate"},
                    "F": {"item": "annihilation:fluorite_dust"},
                    "G": {"item": "annihilation:thundervein_alloy_gear"},
                    "C": {"item": "annihilation:thundervein_alloy_casing"},
                },
                "result": {"id": "annihilation:wasteland_gate_controller", "count": 1},
            },
        ),
        (
            "aether_realm_gate_controller",
            "以太彼岸相位门",
            "Aether Realm Phase Gate",
            "E4 折跃门 · 右键往返「主世界 ⇄ 能量界·以太彼岸」",
            (142, 92, 255),
            (48, 218, 255),
            {
                "type": "minecraft:crafting_shaped",
                "category": "misc",
                "pattern": ["PAP", "ECE", "PAP"],
                "key": {
                    "P": {"item": "annihilation:starheart_alloy_plate"},
                    "A": {"item": "annihilation:aether_ingot"},
                    "E": {"item": "annihilation:etched_phase_wafer"},
                    "C": {"item": "annihilation:starheart_alloy_casing"},
                },
                "result": {"id": "annihilation:aether_realm_gate_controller", "count": 1},
            },
        ),
        (
            "monument_restoration_beacon",
            "UEG 遗迹重构信标",
            "UEG Monument Restoration Beacon",
            "防坏档应急重构 · 放于原遗迹 180 格内并带齐跨维物料激活",
            (46, 224, 255),
            (255, 214, 72),
            {
                "type": "minecraft:crafting_shaped",
                "category": "misc",
                "pattern": ["SAS", "ECE", "PAP"],
                "key": {
                    "S": {"item": "annihilation:singularity_stabilizer"},
                    "A": {"item": "annihilation:aether_ingot"},
                    "E": {"item": "annihilation:etched_phase_wafer"},
                    "C": {"item": "annihilation:starheart_alloy_casing"},
                    "P": {"item": "annihilation:phase_engine_scrap"},
                },
                "result": {"id": "annihilation:monument_restoration_beacon", "count": 1},
            },
        ),
    ]

    zh_path = GEN / "assets/annihilation/lang/zh_cn.json"
    en_path = GEN / "assets/annihilation/lang/en_us.json"
    zh = json.loads(zh_path.read_text(encoding="utf-8"))
    en = json.loads(en_path.read_text(encoding="utf-8"))

    pickaxe_path = GEN / "data/minecraft/tags/block/mineable/pickaxe.json"
    pickaxe = json.loads(pickaxe_path.read_text(encoding="utf-8"))

    for gid, name_zh, name_en, tip_zh, core_c, ring_c, recipe in gates:
        draw_gate_texture(RES / f"assets/annihilation/textures/block/{gid}.png", core_c, ring_c)
        write_json(
            RES / f"assets/annihilation/blockstates/{gid}.json",
            {"variants": {"": {"model": f"annihilation:block/{gid}"}}},
        )
        write_json(
            RES / f"assets/annihilation/models/block/{gid}.json",
            {"parent": "minecraft:block/cube_all", "textures": {"all": f"annihilation:block/{gid}"}},
        )
        write_json(
            RES / f"assets/annihilation/models/item/{gid}.json",
            {"parent": f"annihilation:block/{gid}"},
        )
        write_json(
            RES / f"data/annihilation/loot_table/blocks/{gid}.json",
            {
                "type": "minecraft:block",
                "pools": [
                    {
                        "rolls": 1,
                        "entries": [{"type": "minecraft:item", "name": f"annihilation:{gid}"}],
                        "conditions": [{"condition": "minecraft:survives_explosion"}],
                    }
                ],
            },
        )
        write_json(RES / f"data/annihilation/recipe/{gid}.json", recipe)

        full_id = f"annihilation:{gid}"
        if full_id not in pickaxe.setdefault("values", []):
            pickaxe["values"].append(full_id)

        zh[f"block.annihilation.{gid}"] = name_zh
        zh[f"tooltip.annihilation.{gid}"] = tip_zh
        en[f"block.annihilation.{gid}"] = name_en

    # Add biome & dimension lang entries
    zh["biome.annihilation.irradiated_wasteland"] = "核废土旧世荒原"
    zh["biome.annihilation.aether_expanse"] = "能量界·以太星海"
    en["biome.annihilation.irradiated_wasteland"] = "Irradiated Wasteland"
    en["biome.annihilation.aether_expanse"] = "Aether Expanse"

    write_json(pickaxe_path, pickaxe)
    write_json(zh_path, zh)
    write_json(en_path, en)
    print("Generated 2 dimensional gate controllers (textures, models, loot, recipes, tags, lang).")


if __name__ == "__main__":
    main()
