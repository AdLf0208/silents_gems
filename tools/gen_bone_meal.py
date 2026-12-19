#!/usr/bin/env python3
"""Generate the Silent's Gems sparkling bone meal into `data/` and `assets/`.

Upstream registers one item (`setup/GemsItems.java:42-43`): the sparkling bone
meal, whose `useOn` (`item/SparklingBoneMealItem.java:14-58`) scatters glowroses
on a grass block. Its model, item definition, texture and the shapeless recipe
(one gem of `#silentgems:gems` + three bone meal -> 8) are the mod's own
generated resources (`en_us.json:70` names it "Sparkling Bone Meal"; the `.desc`
tooltip line is code and is not carried).

The recipe's ingredient is upstream's own `silentgems:gems` item tag, whose
values are the per-gem `#c:gems/<gem>` tags. The earlier slices carried the
`c:gems/<gem>` tags but not this aggregate, so the recipe matched nothing and
never crafted (measured hosted run 50371448574: `expected 8
silentgems:sparkling_bone_meal, got None`). This generator writes the tag too.

This generator reads the mod's own generated resources and validates them
rather than trusting them: the model, item definition and recipe are read from
`src/generated/resources` first, and a missing or drifted file stops it.

    tools/gen_bone_meal.py           # write the files
    tools/gen_bone_meal.py --check  # exit 1 if a file differs from what would be written
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PORT = Path(__file__).resolve().parents[1]
UPSTREAM = PORT.parent / "_shared" / "upstream" / "silentgems"
GENERATED = UPSTREAM / "src/generated/resources"
RESOURCES = UPSTREAM / "src/main/resources"

IDENT = "sparkling_bone_meal"
NAME = "Sparkling Bone Meal"
# Upstream's `registerSimpleModel` item has default properties: a plain item
# that stacks to 64, so the vanilla bone meal is the template.
TEMPLATE = "minecraft:bone_meal"


def text(value: object) -> str:
    return json.dumps(value, indent=2) + "\n"


def read_json(path: Path) -> dict:
    if not path.is_file():
        raise SystemExit(f"missing upstream source: {path}")
    return json.loads(path.read_text())


def read_bytes(path: Path) -> bytes:
    if not path.is_file():
        raise SystemExit(f"missing upstream asset: {path}")
    return path.read_bytes()


def checked_item() -> dict:
    """Read and validate the upstream item's generated assets."""
    model = read_json(GENERATED / f"assets/silentgems/models/item/{IDENT}.json")
    item = read_json(GENERATED / f"assets/silentgems/items/{IDENT}.json")
    if model.get("parent") != "minecraft:item/generated":
        raise SystemExit(f"{IDENT} item model: parent {model.get('parent')!r}")
    if (model.get("textures") or {}).get("layer0") != f"silentgems:item/{IDENT}":
        raise SystemExit(f"{IDENT} item model: textures {model.get('textures')!r}")
    if item.get("model") != {"type": "minecraft:model", "model": f"silentgems:item/{IDENT}"}:
        raise SystemExit(f"{IDENT} item definition: {item!r}")
    return {"model": model, "item": item}


def checked_recipe() -> dict:
    """Read the recipe and validate the shape and result this slice claims."""
    recipe = read_json(GENERATED / f"data/silentgems/recipe/{IDENT}.json")
    if recipe.get("type") != "minecraft:crafting_shapeless":
        raise SystemExit(f"recipe {IDENT}: type {recipe.get('type')!r}")
    if recipe.get("ingredients") != [
        "#silentgems:gems",
        "minecraft:bone_meal",
        "minecraft:bone_meal",
        "minecraft:bone_meal",
    ]:
        raise SystemExit(f"recipe {IDENT}: ingredients {recipe.get('ingredients')!r}")
    if recipe.get("result") != {"count": 8, "id": f"silentgems:{IDENT}"}:
        raise SystemExit(f"recipe {IDENT}: result {recipe.get('result')!r}")
    return recipe


def checked_gems_tag() -> dict:
    """Upstream's `silentgems:gems` item tag, the recipe's ingredient.

    Its values are upstream's `#c:gems/<gem>` entries; every one of them must
    have a carried `c:gems/<gem>` tag file, or the recipe would still match
    nothing for that gem.
    """
    tag = read_json(GENERATED / "data/silentgems/tags/item/gems.json")
    values = tag.get("values") or []
    if not all(isinstance(value, str) and value.startswith("#c:gems/") for value in values):
        raise SystemExit(f"gems tag: values {values!r}")
    carried = {
        f"#c:gems/{path.stem}"
        for path in (PORT / "data/c/tags/item/gems").glob("*.json")
    }
    if set(values) != carried:
        raise SystemExit(
            f"gems tag: {sorted(set(values) ^ carried)} differ from the carried c:gems/<gem> tags"
        )
    return tag


# The food group's ids (`tools/gen_food.py`, slice 11). The bone meal anchors
# right after that group: the building and glass generators insert before the
# lamps and the food generator after the teleporters, so this position is a
# fixed point of every generator (`... food, bone meal, building, glass, lamps`).
FOODS = [
    "sugar_cookie",
    "cup_of_coffee",
    "iron_potato",
    "potato_on_a_stick",
    "meaty_stew",
    "fishy_stew",
    "uncooked_meaty_stew",
    "uncooked_fishy_stew",
]


def after_food(entries: list[str], added: list[str]) -> list[str]:
    """Insert `added` right after the last food entry (else before the lamps)."""
    mine = set(added)
    kept = [entry for entry in entries if entry not in mine]

    def key(entry: str) -> str:
        return entry.rsplit(".", 1)[-1].removeprefix("silentgems:")

    index = max((i for i, entry in enumerate(kept) if key(entry) in FOODS), default=None)
    if index is None:
        index = next((i for i, entry in enumerate(kept) if "_lamp" in entry), len(kept)) - 1
    return kept[: index + 1] + added + kept[index + 1 :]


def files() -> dict[Path, bytes]:
    """Every file this slice owns, by path relative to the port."""
    out: dict[Path, bytes] = {}
    tab_path = PORT / "data/silentgems/horizon/creative_tab/tab.json"
    tab = json.loads(tab_path.read_text())
    lang_path = PORT / "assets/silentgems/lang/en_us.json"
    lang = json.loads(lang_path.read_text())

    source = checked_item()
    out[Path(f"data/silentgems/horizon/item/{IDENT}.json")] = text(
        {"template": TEMPLATE}
    ).encode()
    out[Path(f"assets/silentgems/models/item/{IDENT}.json")] = text(source["model"]).encode()
    out[Path(f"assets/silentgems/items/{IDENT}.json")] = text(source["item"]).encode()
    out[Path(f"assets/silentgems/textures/item/{IDENT}.png")] = read_bytes(
        RESOURCES / f"assets/silentgems/textures/item/{IDENT}.png"
    )
    out[Path(f"data/silentgems/recipe/{IDENT}.json")] = text(checked_recipe()).encode()
    out[Path("data/silentgems/tags/item/gems.json")] = text(checked_gems_tag()).encode()

    added_items = [f"silentgems:{IDENT}"]
    added_lang = {f"item.silentgems.{IDENT}": NAME}
    out[Path("data/silentgems/horizon/creative_tab/tab.json")] = text(
        {**tab, "items": after_food(tab["items"], added_items)}
    ).encode()
    out[Path("assets/silentgems/lang/en_us.json")] = text(
        {
            key: added_lang[key] if key in added_lang else lang[key]
            for key in after_food(list(lang), list(added_lang))
        }
    ).encode()
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="do not write; fail on a difference")
    args = parser.parse_args()
    written = stale = 0
    owned = files()
    for path, body in sorted(owned.items()):
        target = PORT / path
        if target.is_file() and target.read_bytes() == body:
            continue
        if args.check:
            print(f"stale: {path}", file=sys.stderr)
            stale += 1
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
        written += 1
    if args.check:
        print(f"{stale} stale file(s)", file=sys.stderr)
        return 1 if stale else 0
    print(f"wrote {written} file(s); {len(owned)} owned by the bone meal slice")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
