"""按注册表顺序重排 datagen 生成的语言文件。

用法（每次 runDatagen 之后执行）：
    python tools/sort_lang.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JAVA = ROOT / "src/main/java/com/annihilation/registry"
LANG = ROOT / "src/main/generated/assets/annihilation/lang"


def field_and_register_order(java_file, kind):
    text = (JAVA / java_file).read_text(encoding="utf-8")
    fields = re.findall(rf"public static final {kind} (\w+)", text)
    id_by_const = {}
    for m in re.finditer(r'register(?:Block)?\("([^"]+)",\s*(\w+)', text):
        id_by_const[m.group(2)] = m.group(1)
    ordered = []
    for const in fields:
        if const in id_by_const:
            ordered.append(id_by_const[const])
    return ordered


item_order = field_and_register_order("ModItems.java", "Item")
block_order = field_and_register_order("ModBlocks.java", "Block")
item_index = {v: i for i, v in enumerate(item_order)}
block_index = {v: i for i, v in enumerate(block_order)}


def sort_key(key):
    if key.startswith("item.annihilation."):
        return (0, item_index.get(key[len("item.annihilation."):], 10**6), key)
    if key.startswith("block.annihilation."):
        return (1, block_index.get(key[len("block.annihilation."):], 10**6), key)
    return (2, 0, key)


for name in ("en_us.json", "zh_cn.json"):
    path = LANG / name
    data = json.loads(path.read_text(encoding="utf-8"))
    ordered = {k: data[k] for k in sorted(data, key=sort_key)}
    path.write_text(json.dumps(ordered, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(name, len(ordered))
