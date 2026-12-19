#!/usr/bin/env python3
"""Generate the Silent's Gems gem building-block slice into `data/` and `assets/`.

Upstream registers six variants per gem (`setup/Gems.java:446-512`): `bricks`,
`tiles`, `small_bricks`, `polished_stone` (id `polished_<gem>`), `smooth_stone`
(`smooth_<gem>`) and `chiseled_stone` (`chiseled_<gem>`), each a `GemBlock` with
`strength(2f, 8f)` and no `requiresCorrectToolForDrops` (stone sound by default),
plus a block item. Their data is the mod's own generated resources, which this
generator reads and validates rather than trusting:

- recipe (`GemsRecipeProvider:42-95`): shaped `###/#o#/###`, `#` the variant's
  vanilla block, `o` = `#c:gems/<gem>`, result 12;
- loot (`GemsLootTableProvider:61-66`): `dropSelf` under `survives_explosion`;
- model (`GemsBlockModelGenerator.createModelsForGem`): a plain `cube_all`;
- blockstate: the single default variant;
- texture: the upstream MIT PNG;
- name (`en_us.json:4,9,17,19,21,25`): the shared templates, expanded per id
  because a content block resolves a per-id key.

26.3 ships no `c:` tags, so the recipes match the port's own `c:gems/<gem>`
item tags (slice 1) - the recipe is exercised by the e2e crafting.

    tools/gen_building.py                 # write the files
    tools/gen_building.py --check         # exit 1 if a file differs from what would be written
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

GEMS = [
    ("ruby", "Ruby"),
    ("carnelian", "Carnelian"),
    ("topaz", "Topaz"),
    ("citrine", "Citrine"),
    ("heliodor", "Heliodor"),
    ("moldavite", "Moldavite"),
    ("peridot", "Peridot"),
    ("turquoise", "Turquoise"),
    ("kyanite", "Kyanite"),
    ("sapphire", "Sapphire"),
    ("iolite", "Iolite"),
    ("alexandrite", "Alexandrite"),
    ("ammolite", "Ammolite"),
    ("rose_quartz", "Rose Quartz"),
    ("black_diamond", "Black Diamond"),
    ("white_diamond", "White Diamond"),
    ("garnet", "Garnet"),
    ("aquamarine", "Aquamarine"),
    ("tanzanite", "Tanzanite"),
    ("opal", "Opal"),
    ("pearl", "Pearl"),
]

# (template, base block, name template) - the six registrations of Gems.java.
FAMILIES = [
    ("{gem}_bricks", "minecraft:stone_bricks", "%s Bricks"),
    ("{gem}_tiles", "minecraft:deepslate_tiles", "%s Tiles"),
    ("{gem}_small_bricks", "minecraft:bricks", "%s Small Bricks"),
    ("polished_{gem}", "minecraft:polished_diorite", "Polished %s Stone"),
    ("smooth_{gem}", "minecraft:smooth_stone", "Smooth %s Stone"),
    ("chiseled_{gem}", "minecraft:chiseled_stone_bricks", "Chiseled %s Stone"),
]

# `Gems.java`: .strength(2f, 8f), no requiresCorrectToolForDrops, default sound.
BLOCK_PROPERTIES = {
    "hardness": 2.0,
    "explosion_resistance": 8.0,
    "requires_tool": False,
    "sounds": "minecraft:stone",
}


def text(value: object) -> str:
    return json.dumps(value, indent=2) + "\n"


def read_json(path: Path) -> dict:
    if not path.is_file():
        raise SystemExit(f"missing upstream source: {path}")
    return json.loads(path.read_text())


def checked_source(block: str, gem: str, base: str) -> tuple[dict, dict, dict, dict]:
    """Read and validate the four generated files of one building block."""
    recipe = read_json(GENERATED / f"data/silentgems/recipe/{block}.json")
    loot = read_json(GENERATED / f"data/silentgems/loot_table/blocks/{block}.json")
    model = read_json(GENERATED / f"assets/silentgems/models/block/{block}.json")
    state = read_json(GENERATED / f"assets/silentgems/blockstates/{block}.json")

    if recipe.get("type") != "minecraft:crafting_shaped":
        raise SystemExit(f"{block} recipe: type {recipe.get('type')!r}")
    if recipe.get("pattern") != ["###", "#o#", "###"]:
        raise SystemExit(f"{block} recipe: pattern {recipe.get('pattern')!r}")
    if recipe.get("key") != {"#": base, "o": f"#c:gems/{gem}"}:
        raise SystemExit(f"{block} recipe: key {recipe.get('key')!r}")
    if recipe.get("result") != {"count": 12, "id": f"silentgems:{block}"}:
        raise SystemExit(f"{block} recipe: result {recipe.get('result')!r}")

    pools = loot.get("pools") or []
    if len(pools) != 1 or (pools[0].get("entries") or [{}])[0].get("name") != f"silentgems:{block}":
        raise SystemExit(f"{block} loot: {loot!r}")
    conditions = pools[0].get("conditions") or []
    if [c.get("condition") for c in conditions] != ["minecraft:survives_explosion"]:
        raise SystemExit(f"{block} loot conditions: {conditions!r}")

    if model.get("parent") != "minecraft:block/cube_all":
        raise SystemExit(f"{block} model: parent {model.get('parent')!r}")
    if (model.get("textures") or {}).get("all") != f"silentgems:block/{block}":
        raise SystemExit(f"{block} model: texture {model.get('textures')!r}")

    if state.get("variants") != {"": {"model": f"silentgems:block/{block}"}}:
        raise SystemExit(f"{block} blockstate: {state!r}")
    if not (RESOURCES / f"assets/silentgems/textures/block/{block}.png").is_file():
        raise SystemExit(f"missing upstream texture: {block}.png")
    return recipe, loot, model, state


def block_declaration() -> dict:
    return {
        "template": "minecraft:stone",
        "properties": BLOCK_PROPERTIES,
        "item": True,
    }


def loot_table(block: str) -> dict:
    # 26.3's loot loader reads one `condition`, not 1.21's `conditions` array.
    return {
        "type": "minecraft:block",
        "pools": [
            {
                "condition": {"type": "minecraft:survives_explosion"},
                "entries": [{"type": "minecraft:item", "name": f"silentgems:{block}"}],
                "rolls": 1,
            }
        ],
        "random_sequence": f"silentgems:blocks/{block}",
    }


def owned_ids() -> list[str]:
    return [tpl.format(gem=gem) for gem, _title in GEMS for tpl, _base, _name in FAMILIES]


def before_glass(entries: list[str], added: list[str]) -> list[str]:
    """Insert `added` between the non-glass entries and the glass.

    The canonical order is ... building, glass, lamps: `gen_glass.py` inserts
    its entries before the first lamp and `gen_lamps.py` appends its lamps, so
    inserting before the first glass keeps all three generators' `--check`
    runs valid after each other. A key is matched by its last path segment.
    """
    def kind(entry: str) -> str:
        key = entry.rsplit(".", 1)[-1].removeprefix("silentgems:")
        if key.endswith("_glass"):
            return "glass"
        if "_lamp" in key:
            return "lamp"
        return "other"

    for index, entry in enumerate(entries):
        if kind(entry) == "glass":
            return entries[:index] + added + entries[index:]
    for index, entry in enumerate(entries):
        if kind(entry) == "lamp":
            return entries[:index] + added + entries[index:]
    return entries + added


def files() -> dict[Path, bytes]:
    """Every file this slice owns, by path relative to the port."""
    out: dict[Path, bytes] = {}
    tab_path = PORT / "data/silentgems/horizon/creative_tab/tab.json"
    tab = json.loads(tab_path.read_text())
    owned = set(owned_ids())
    tab_items = [i for i in tab["items"] if i.removeprefix("silentgems:") not in owned]
    lang_path = PORT / "assets/silentgems/lang/en_us.json"
    lang = json.loads(lang_path.read_text())
    lang = {k: v for k, v in lang.items() if k.rsplit(".", 1)[-1] not in owned}
    building_items: list[str] = []
    building_lang: dict[str, str] = {}
    for gem, title in GEMS:
        for template, base, name in FAMILIES:
            block = template.format(gem=gem)
            recipe, _loot, model, state = checked_source(block, gem, base)
            out[Path(f"data/silentgems/horizon/block/{block}.json")] = text(
                block_declaration()
            ).encode()
            out[Path(f"assets/silentgems/blockstates/{block}.json")] = text(state).encode()
            out[Path(f"assets/silentgems/models/block/{block}.json")] = text(model).encode()
            out[Path(f"assets/silentgems/items/{block}.json")] = text(
                {"model": {"type": "minecraft:model", "model": f"silentgems:block/{block}"}}
            ).encode()
            out[Path(f"data/silentgems/loot_table/blocks/{block}.json")] = text(
                loot_table(block)
            ).encode()
            out[Path(f"data/silentgems/recipe/{block}.json")] = text(
                # The generated recipe is already 26.3's string-tag shape.
                recipe
            ).encode()
            out[Path(f"assets/silentgems/textures/block/{block}.png")] = (
                RESOURCES / f"assets/silentgems/textures/block/{block}.png"
            ).read_bytes()
            building_items.append(f"silentgems:{block}")
            building_lang[f"block.silentgems.{block}"] = name % title
    out[Path("data/silentgems/horizon/creative_tab/tab.json")] = text(
        {**tab, "items": before_glass(tab_items, building_items)}
    ).encode()
    lang_keys = before_glass(list(lang), list(building_lang))
    out[Path("assets/silentgems/lang/en_us.json")] = text(
        {key: building_lang.get(key, lang.get(key)) for key in lang_keys}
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
    print(f"wrote {written} file(s); {len(owned)} owned by the building-block slice")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
