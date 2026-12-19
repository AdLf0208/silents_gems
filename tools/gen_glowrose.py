#!/usr/bin/env python3
"""Generate the Silent's Gems glowrose slice into `data/` and `assets/`.

Upstream registers one `GlowroseBlock` per gem (`setup/Gems.java:518-522`), a
`FlowerBlock` with `strength(0)`, `noCollision()`, the grass sound and a
`GLOWING` 8 s stew effect, whose light is `GemsConfig.COMMON.glowroseNormalLight`
(default **10**); each has one `PottedGlowroseBlock` (`:527-533`), a
`FlowerPotBlock` registered **without an item** whose light is
`glowrosePottedLight` (default **15**). Its data is the mod's own generated
resources, which this generator reads and validates rather than trusting:

- blockstates and block models: the cross/flower-pot-cross cutout pair
  (`GemsBlockModelGenerator.createPlantCutoutWithDefaultItem`);
- item model and item definition: `item/generated` over the block sprite;
- loot (`GemsLootTableProvider:73-74`): `dropSelf` for the plant,
  `dropPottedContents` (pot + plant) for the potted form;
- recipe (`GemsRecipeProvider:151-171`): shapeless one glowrose of
  `#silentgems:glowroses/<gem>` -> one dye;
- the `<gem>_glowrose` block and item tags, aggregated into
  `silentgems:glowroses` and added to `minecraft:flowers`;
- texture: the upstream MIT PNG;
- names (`en_us.json:10,13`): `%s Glowrose` / `Potted %s Glowrose`, expanded
  per id because a content block resolves a per-id key.

The 26.3 adaptations are the port's own: Silent Lib's model parents become the
vanilla `block/cross` and `block/flower_pot_cross`, the potted declaration
copies `minecraft:flower_pot` (its empty-pot link is air, so it never steals a
vanilla plant's pot interaction), and the pot interaction itself is the port's
native part (`src/support.rs`).

    tools/gen_glowrose.py                 # write the files
    tools/gen_glowrose.py --check         # exit 1 if a file differs from what would be written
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

# `Gems.registerBlocks`: strength(0), SoundType.GRASS, noCollision() for the
# plant; the potted form strength(0). The lights are the config defaults
# (`GemsConfig.java:23-30`): glowrose.normalLight 10, glowrose.pottedLight 15.
# No `sounds` field: the pin's `sounds` names a *block* whose sounds are used
# (`sounds minecraft:grass is not a block`, measured run 49988337339), and the
# poppy template already has the grass sound upstream sets (the flower pot's
# stone sound is the potted form's default).
PLANT_PROPERTIES = {
    "hardness": 0.0,
    "requires_tool": False,
    "light": 10,
}
POTTED_PROPERTIES = {
    "hardness": 0.0,
    "requires_tool": False,
    "light": 15,
}


def text(value: object) -> str:
    return json.dumps(value, indent=2) + "\n"


def read_json(path: Path) -> dict:
    if not path.is_file():
        raise SystemExit(f"missing upstream source: {path}")
    return json.loads(path.read_text())


def checked_source(gem: str) -> dict:
    """Read and validate the upstream generated files of one gem's glowrose."""
    plant, potted = f"{gem}_glowrose", f"potted_{gem}_glowrose"
    block = read_json(GENERATED / f"assets/silentgems/blockstates/{plant}.json")
    pot_block = read_json(GENERATED / f"assets/silentgems/blockstates/{potted}.json")
    model = read_json(GENERATED / f"assets/silentgems/models/block/{plant}.json")
    pot_model = read_json(GENERATED / f"assets/silentgems/models/block/{potted}.json")
    item_model = read_json(GENERATED / f"assets/silentgems/models/item/{plant}.json")
    item = read_json(GENERATED / f"assets/silentgems/items/{plant}.json")
    loot = read_json(GENERATED / f"data/silentgems/loot_table/blocks/{plant}.json")
    pot_loot = read_json(GENERATED / f"data/silentgems/loot_table/blocks/{potted}.json")
    recipe = read_json(
        GENERATED / f"data/silentgems/recipe/{dye_of(gem)}_dye_from_{plant}.json"
    )
    # 26.3's recipe codec wants the explicit count the port's other recipes carry.
    recipe["result"] = {"count": 1, **recipe["result"]}
    tag = read_json(GENERATED / f"data/silentgems/tags/block/glowroses/{gem}.json")
    item_tag = read_json(GENERATED / f"data/silentgems/tags/item/glowroses/{gem}.json")

    if block.get("variants") != {"": {"model": f"silentgems:block/{plant}"}}:
        raise SystemExit(f"{plant} blockstate: {block!r}")
    if pot_block.get("variants") != {"": {"model": f"silentgems:block/{potted}"}}:
        raise SystemExit(f"{potted} blockstate: {pot_block!r}")
    if model.get("parent") != "silentlib:block/cross_cutout":
        raise SystemExit(f"{plant} model: parent {model.get('parent')!r}")
    if (model.get("textures") or {}).get("cross") != f"silentgems:block/{plant}":
        raise SystemExit(f"{plant} model: texture {model.get('textures')!r}")
    if pot_model.get("parent") != "silentlib:block/flower_pot_cross_cutout":
        raise SystemExit(f"{potted} model: parent {pot_model.get('parent')!r}")
    if (pot_model.get("textures") or {}).get("plant") != f"silentgems:block/{plant}":
        raise SystemExit(f"{potted} model: texture {pot_model.get('textures')!r}")
    if item_model.get("parent") != "minecraft:item/generated" or (
        item_model.get("textures") or {}
    ).get("layer0") != f"silentgems:block/{plant}":
        raise SystemExit(f"{plant} item model: {item_model!r}")
    if item.get("model") != {"type": "minecraft:model", "model": f"silentgems:item/{plant}"}:
        raise SystemExit(f"{plant} item definition: {item!r}")
    plant_entry = (loot.get("pools") or [{}])[0].get("entries") or [{}]
    if plant_entry[0].get("name") != f"silentgems:{plant}":
        raise SystemExit(f"{plant} loot: {loot!r}")
    pot_entries = [p.get("entries", [{}])[0].get("name") for p in pot_loot.get("pools") or []]
    if pot_entries != ["minecraft:flower_pot", f"silentgems:{plant}"]:
        raise SystemExit(f"{potted} loot: {pot_entries!r}")
    if recipe.get("type") != "minecraft:crafting_shapeless":
        raise SystemExit(f"{plant} recipe: type {recipe.get('type')!r}")
    if recipe.get("ingredients") != [f"#silentgems:glowroses/{gem}"]:
        raise SystemExit(f"{plant} recipe: ingredients {recipe.get('ingredients')!r}")
    if tag.get("values") != [f"silentgems:{plant}"] or item_tag.get("values") != [
        f"silentgems:{plant}"
    ]:
        raise SystemExit(f"{plant} tags: {tag!r} / {item_tag!r}")
    texture = RESOURCES / f"assets/silentgems/textures/block/{plant}.png"
    if not texture.is_file():
        raise SystemExit(f"missing upstream texture: {texture}")
    return {
        "plant": plant,
        "potted": potted,
        "block": block,
        "pot_block": pot_block,
        "model": model,
        "pot_model": pot_model,
        "item_model": item_model,
        "item": item,
        "loot": loot,
        "pot_loot": pot_loot,
        "recipe": recipe,
        "texture": texture,
    }


DYES = {
    "ruby": "red",
    "carnelian": "red",
    "topaz": "orange",
    "citrine": "yellow",
    "heliodor": "yellow",
    "moldavite": "lime",
    "peridot": "green",
    "turquoise": "cyan",
    "kyanite": "light_blue",
    "sapphire": "blue",
    "iolite": "purple",
    "alexandrite": "purple",
    "ammolite": "magenta",
    "rose_quartz": "pink",
    "black_diamond": "black",
    "white_diamond": "white",
    "garnet": "red",
    "aquamarine": "light_blue",
    "tanzanite": "purple",
    "opal": "white",
    "pearl": "white",
}


def dye_of(gem: str) -> str:
    return DYES[gem]


def plant_declaration() -> dict:
    return {
        "template": "minecraft:poppy",
        "properties": dict(PLANT_PROPERTIES),
        "item": True,
    }


def potted_declaration(gem: str) -> dict:
    # The empty-pot template: its link is air, so it never claims a vanilla
    # plant's pot interaction. The pot interaction is the port's native part
    # (`src/support.rs`), and pick-block for the potted form is the glowrose.
    return {
        "template": "minecraft:flower_pot",
        "properties": dict(POTTED_PROPERTIES),
        "item": False,
        "block_item": f"silentgems:{gem}_glowrose",
    }


def cross_model(gem: str) -> dict:
    return {
        "parent": "minecraft:block/cross",
        "textures": {"cross": f"silentgems:block/{gem}_glowrose"},
    }


def potted_model(gem: str) -> dict:
    return {
        "parent": "minecraft:block/flower_pot_cross",
        "textures": {"plant": f"silentgems:block/{gem}_glowrose"},
    }


def plain_loot(block: str) -> dict:
    return {
        "type": "minecraft:block",
        "pools": [
            {
                "condition": {"type": "minecraft:survives_explosion"},
                "entries": [{"type": "minecraft:item", "name": block}],
                "rolls": 1,
            }
        ],
        "random_sequence": f"silentgems:blocks/{block}",
    }


def potted_loot(gem: str) -> dict:
    potted = f"potted_{gem}_glowrose"
    pool = lambda item: {
        "condition": {"type": "minecraft:survives_explosion"},
        "entries": [{"type": "minecraft:item", "name": item}],
        "rolls": 1,
    }
    return {
        "type": "minecraft:block",
        "pools": [pool("minecraft:flower_pot"), pool(f"silentgems:{gem}_glowrose")],
        "random_sequence": f"silentgems:blocks/{potted}",
    }


def after_ores(entries: list[str], added: list[str], is_ore) -> list[str]:
    """Insert `added` after the last ore entry.

    The ore group belongs to `gen_content.py`, which is not re-run (it would
    rewrite the tab from scratch), and no later generator touches it, so this
    anchor is stable across `gen_glass.py`, `gen_building.py` and
    `gen_lamps.py`.
    """
    last = max((index for index, entry in enumerate(entries) if is_ore(entry)), default=-1)
    return entries[: last + 1] + added + entries[last + 1 :]


def files() -> dict[Path, bytes]:
    """Every file this slice owns, by path relative to the port."""
    out: dict[Path, bytes] = {}
    tab_path = PORT / "data/silentgems/horizon/creative_tab/tab.json"
    tab = json.loads(tab_path.read_text())
    tab_items = [i for i in tab["items"] if not i.endswith("_glowrose")]
    lang_path = PORT / "assets/silentgems/lang/en_us.json"
    lang = json.loads(lang_path.read_text())
    lang = {k: v for k, v in lang.items() if not k.endswith("_glowrose")}
    glow_items: list[str] = []
    glow_lang: dict[str, str] = {}
    for gem, title in GEMS:
        source = checked_source(gem)
        plant, potted = source["plant"], source["potted"]
        out[Path(f"data/silentgems/horizon/block/{plant}.json")] = text(
            plant_declaration()
        ).encode()
        out[Path(f"data/silentgems/horizon/block/{potted}.json")] = text(
            potted_declaration(gem)
        ).encode()
        out[Path(f"assets/silentgems/blockstates/{plant}.json")] = text(
            source["block"]
        ).encode()
        out[Path(f"assets/silentgems/blockstates/{potted}.json")] = text(
            source["pot_block"]
        ).encode()
        out[Path(f"assets/silentgems/models/block/{plant}.json")] = text(
            cross_model(gem)
        ).encode()
        out[Path(f"assets/silentgems/models/block/{potted}.json")] = text(
            potted_model(gem)
        ).encode()
        out[Path(f"assets/silentgems/models/item/{plant}.json")] = text(
            source["item_model"]
        ).encode()
        out[Path(f"assets/silentgems/items/{plant}.json")] = text(source["item"]).encode()
        out[Path(f"assets/silentgems/textures/block/{plant}.png")] = source[
            "texture"
        ].read_bytes()
        out[Path(f"data/silentgems/loot_table/blocks/{plant}.json")] = text(
            plain_loot(f"silentgems:{plant}")
        ).encode()
        out[Path(f"data/silentgems/loot_table/blocks/{potted}.json")] = text(
            potted_loot(gem)
        ).encode()
        out[Path(f"data/silentgems/recipe/{dye_of(gem)}_dye_from_{plant}.json")] = text(
            source["recipe"]
        ).encode()
        out[Path(f"data/silentgems/tags/block/glowroses/{gem}.json")] = text(
            {"values": [f"silentgems:{plant}"]}
        ).encode()
        out[Path(f"data/silentgems/tags/item/glowroses/{gem}.json")] = text(
            {"values": [f"silentgems:{plant}"]}
        ).encode()
        glow_items.append(f"silentgems:{plant}")
        glow_lang[f"block.silentgems.{plant}"] = f"{title} Glowrose"
        glow_lang[f"block.silentgems.{potted}"] = f"Potted {title} Glowrose"
    per_gem = [f"#silentgems:glowroses/{gem}" for gem, _ in GEMS]
    out[Path("data/silentgems/tags/block/glowroses.json")] = text({"values": per_gem}).encode()
    out[Path("data/silentgems/tags/item/glowroses.json")] = text({"values": per_gem}).encode()
    out[Path("data/minecraft/tags/block/flowers.json")] = text({"values": per_gem}).encode()
    out[Path("data/silentgems/horizon/creative_tab/tab.json")] = text(
        {
            **tab,
            "items": after_ores(tab_items, glow_items, lambda e: e.endswith("_ore")),
        }
    ).encode()
    lang_keys = after_ores(
        list(lang), list(glow_lang), lambda k: k.endswith("_ore")
    )
    out[Path("assets/silentgems/lang/en_us.json")] = text(
        {key: glow_lang.get(key, lang.get(key)) for key in lang_keys}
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
    print(f"wrote {written} file(s); {len(owned)} owned by the glowrose slice")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
