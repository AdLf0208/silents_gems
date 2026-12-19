#!/usr/bin/env python3
"""Generate the Silent's Gems silver/chaos material line into `data/` and `assets/`.

Upstream registers the silver/chaos metals beside the gems
(`setup/GemsBlocks.java:27-78`, `setup/GemsItems.java:27-35`): the four ores
(`silver_ore`, `deepslate_silver_ore`, `chaos_ore`, `deepslate_chaos_ore`), the
two storage blocks (`silver_block`, `chaos_essence_block`), the teleporter
anchor (`TeleporterAnchorBlock`, the shared teleporter block entity but a PASS
click) and the seven items (`raw_silver`, `silver_ingot`, `silver_nugget`,
`silver_rod`, `chaos_essence`, `reinforced_silver_rod`, `reinforced_gold_rod`).
The ores drop their material (`OreBlockSG`: raw silver x1, chaos essence 1-3),
the blocks and the anchor drop themselves
(`GemsLootTableProvider:80-85`), and the material unblocks the gem teleporter
recipe, the anchor's and the linker's (`GemsRecipeProvider:121-149,271-277`).

This generator reads the mod's own generated resources and validates them
rather than trusting them: every blockstate/model/item definition/loot/recipe
it carries is read from `src/generated/resources` first, and a missing or
drifted file stops it. Textures are the upstream MIT PNGs (and the animated
ore's `.mcmeta`).

The 26.3 adaptations are the port's own, matching the earlier slices: the
declarations copy a vanilla template (iron ore/diamond ore for the ores - the
templates whose ore experience is upstream's 0 and 3-7 - iron_block for the
metal blocks, beacon for the anchor with the port's own `facing`/`triggered`
states), the worldgen files are flattened to the pin's feature bundle shape and
the ore states written as 26.3 strings, and the loot tables use the subset the
pin reads (`set_count` for chaos's 1-3; no silk touch/fortune).

    tools/gen_silver.py                 # write the files
    tools/gen_silver.py --check         # exit 1 if a file differs from what would be written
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
    "ruby", "carnelian", "topaz", "citrine", "heliodor", "moldavite", "peridot",
    "turquoise", "kyanite", "sapphire", "iolite", "alexandrite", "ammolite",
    "rose_quartz", "black_diamond", "white_diamond", "garnet", "aquamarine",
    "tanzanite", "opal", "pearl",
]

# (id, template, hardness, explosion resistance, sound block, drop, count)
# `GemsBlocks.getSilverOre` = OreBlockSG(raw silver, xp 0); `getChaosOre` =
# OreBlockSG(chaos essence, xp 3-7). The templates' own ore experience is 0
# (iron ore) and 3-7 (diamond ore), so the xp is upstream's (the gem ores use
# the lapis template and record the difference).
ORES = [
    ("silver_ore", "minecraft:iron_ore", 3.0, 3.0, "minecraft:stone", "silentgems:raw_silver", None),
    ("deepslate_silver_ore", "minecraft:deepslate_iron_ore", 4.5, 3.0, "minecraft:deepslate", "silentgems:raw_silver", None),
    ("chaos_ore", "minecraft:diamond_ore", 5.0, 3.0, "minecraft:stone", "silentgems:chaos_essence", (1.0, 3.0)),
    ("deepslate_chaos_ore", "minecraft:deepslate_diamond_ore", 6.0, 3.0, "minecraft:deepslate", "silentgems:chaos_essence", (1.0, 3.0)),
]

# `GemsBlocks.SILVER_BLOCK` / `CHAOS_ESSENCE_BLOCK`: strength(4, 30), metal sound.
STORAGE = ["silver_block", "chaos_essence_block"]

# The plain crafting items (`registerCraftingItem`), with the closest vanilla
# template for each.
MATERIAL_ITEMS = [
    ("raw_silver", "minecraft:raw_iron"),
    ("silver_ingot", "minecraft:iron_ingot"),
    ("silver_nugget", "minecraft:iron_nugget"),
    ("silver_rod", "minecraft:stick"),
    ("chaos_essence", "minecraft:diamond"),
    ("reinforced_silver_rod", "minecraft:stick"),
    ("reinforced_gold_rod", "minecraft:stick"),
]

ANCHOR = "teleporter_anchor"
LINKER = "teleporter_linker"

# The recipes this slice carries: upstream's generated file -> the result it
# must have. The silver/chaos metals, the two reinforced rods, the smelting
# pair, and the three recipes the material unblocks.
RECIPES = {
    "silver_block": "silentgems:silver_ingot",
    "silver_ingot_from_block": "silentgems:silver_block",
    "silver_nugget": "silentgems:silver_nugget",
    "silver_ingot_from_nugget": "silentgems:silver_ingot",
    "silver_rod": "silentgems:silver_rod",
    "chaos_essence_block": "silentgems:chaos_essence",
    "chaos_essence_from_block": "silentgems:chaos_essence_block",
    "reinforced_silver_rod": "silentgems:reinforced_silver_rod",
    "reinforced_gold_rod": "silentgems:reinforced_gold_rod",
    "smelting/silver_ingot": "silentgems:silver_ingot",
    "blasting/silver_ingot": "silentgems:silver_ingot",
    "teleporter_anchor": "silentgems:teleporter_anchor",
    "teleporter_linker": "silentgems:teleporter_linker",
}

# The anchor's states (`AbstractTeleporterBlock.createBlockStateDefinition`).
STATE_PROPERTIES = {
    "facing": {"type": "enum", "values": ["north", "east", "south", "west"]},
    "triggered": {"type": "boolean"},
}
DEFAULT_STATE = {"facing": "north", "triggered": "false"}
Y_ROTATION = {"north": None, "east": 90, "south": 180, "west": 270}

# The worldgen features this slice carries (upstream `WorldGenGenerator`).
WORLDGEN = ["silver_ore", "chaos_ore"]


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


def checked_block(ident: str) -> dict:
    """Read and validate one upstream block's generated assets and loot."""
    state = read_json(GENERATED / f"assets/silentgems/blockstates/{ident}.json")
    model = read_json(GENERATED / f"assets/silentgems/models/block/{ident}.json")
    item = read_json(GENERATED / f"assets/silentgems/items/{ident}.json")
    loot = read_json(GENERATED / f"data/silentgems/loot_table/blocks/{ident}.json")
    if model.get("parent") != "minecraft:block/cube_all":
        raise SystemExit(f"{ident} model: parent {model.get('parent')!r}")
    if (model.get("textures") or {}).get("all") != f"silentgems:block/{ident}":
        raise SystemExit(f"{ident} model: textures {model.get('textures')!r}")
    if item.get("model") != {"type": "minecraft:model", "model": f"silentgems:block/{ident}"}:
        raise SystemExit(f"{ident} item definition: {item!r}")
    entries = (loot.get("pools") or [{}])[0].get("entries") or [{}]
    if f'"silentgems:{ident}"' not in json.dumps(entries):
        raise SystemExit(f"{ident} loot: no self reference in {loot!r}")
    return {"state": state, "model": model, "item": item}


def checked_item(ident: str) -> dict:
    """Read and validate one upstream plain item's generated assets."""
    model = read_json(GENERATED / f"assets/silentgems/models/item/{ident}.json")
    item = read_json(GENERATED / f"assets/silentgems/items/{ident}.json")
    if model.get("parent") != "minecraft:item/generated":
        raise SystemExit(f"{ident} item model: parent {model.get('parent')!r}")
    if (model.get("textures") or {}).get("layer0") != f"silentgems:item/{ident}":
        raise SystemExit(f"{ident} item model: textures {model.get('textures')!r}")
    if item.get("model") != {"type": "minecraft:model", "model": f"silentgems:item/{ident}"}:
        raise SystemExit(f"{ident} item definition: {item!r}")
    return {"model": model, "item": item}


def checked_recipe(name: str, want: str) -> dict:
    recipe = read_json(GENERATED / f"data/silentgems/recipe/{name}.json")
    result = recipe.get("result")
    got = result.get("id") if isinstance(result, dict) else result
    if got != want:
        raise SystemExit(f"recipe {name}: result {got!r}, expected {want!r}")
    out = dict(recipe)
    if isinstance(out.get("result"), dict) and "count" not in out["result"]:
        out["result"] = {**out["result"], "count": 1}
    if name.startswith("smelting/"):
        out["cookingtime"] = 200
    elif name.startswith("blasting/"):
        out["cookingtime"] = 100
    return out


def checked_anchor() -> dict:
    """The anchor's upstream assets: blockstate, model (frame + silver), item, loot."""
    state = read_json(GENERATED / f"assets/silentgems/blockstates/{ANCHOR}.json")
    if set(state.get("variants", {})) != {f"facing={facing}" for facing in Y_ROTATION}:
        raise SystemExit(f"{ANCHOR} blockstate: {state!r}")
    model = read_json(GENERATED / f"assets/silentgems/models/block/{ANCHOR}.json")
    if model.get("parent") != "silentgems:block/teleporter":
        raise SystemExit(f"{ANCHOR} model: parent {model.get('parent')!r}")
    textures = model.get("textures") or {}
    if textures.get("frame") != "silentgems:block/teleporter_frame":
        raise SystemExit(f"{ANCHOR} model: frame {textures.get('frame')!r}")
    if textures.get("gem") != "silentgems:block/silver_block":
        raise SystemExit(f"{ANCHOR} model: gem {textures.get('gem')!r}")
    item = read_json(GENERATED / f"assets/silentgems/items/{ANCHOR}.json")
    if item.get("model") != {"type": "minecraft:model", "model": f"silentgems:block/{ANCHOR}"}:
        raise SystemExit(f"{ANCHOR} item definition: {item!r}")
    loot = read_json(GENERATED / f"data/silentgems/loot_table/blocks/{ANCHOR}.json")
    entries = (loot.get("pools") or [{}])[0].get("entries") or [{}]
    if entries[0].get("name") != f"silentgems:{ANCHOR}":
        raise SystemExit(f"{ANCHOR} loot: {loot!r}")
    return {"state": state, "model": model, "item": item}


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


def ore_loot(ore: str, drop: str, count: tuple[float, float] | None) -> dict:
    entry: dict = {"type": "minecraft:item", "name": drop}
    if count is not None:
        # Upstream's set_count uniform(1, 3); the pin reads this function but
        # not the fortune bonus beside it.
        entry["functions"] = [
            {
                "function": "minecraft:set_count",
                "count": {"type": "minecraft:uniform", "min": count[0], "max": count[1]},
            }
        ]
    return {
        "type": "minecraft:block",
        "pools": [{"entries": [entry], "rolls": 1}],
        "random_sequence": f"silentgems:blocks/{ore}",
    }


def anchor_declaration() -> dict:
    return {
        "template": "minecraft:beacon",
        "properties": {
            "hardness": 5.0,
            "explosion_resistance": 3.0,
            "requires_tool": True,
            "sounds": "minecraft:stone",
            "light": 0,
        },
        "state_properties": json.loads(json.dumps(STATE_PROPERTIES)),
        "default_state": dict(DEFAULT_STATE),
        "item": True,
    }


def anchor_blockstate() -> dict:
    variants = {}
    for facing, rotation in Y_ROTATION.items():
        for triggered in ("false", "true"):
            variant: dict = {"model": f"silentgems:block/{ANCHOR}"}
            if rotation is not None:
                variant["y"] = rotation
            variants[f"facing={facing},triggered={triggered}"] = variant
    return {"variants": variants}


def anchor_model() -> dict:
    translucent = lambda sprite: {"force_translucent": True, "sprite": sprite}
    silver = "silentgems:block/silver_block"
    return {
        "parent": "silentgems:block/cube_overlay",
        "textures": {
            "down": silver, "up": silver, "north": silver,
            "south": silver, "east": silver, "west": silver,
            "down_overlay": translucent("silentgems:block/teleporter_frame"),
            "up_overlay": translucent("silentgems:block/teleporter_frame"),
            "north_overlay": translucent("silentgems:block/teleporter_frame_side"),
            "south_overlay": translucent("silentgems:block/teleporter_frame_side"),
            "east_overlay": translucent("silentgems:block/teleporter_frame_side"),
            "west_overlay": translucent("silentgems:block/teleporter_frame_side"),
            "particle": silver,
        },
    }


def worldgen(out: dict[Path, bytes]) -> None:
    """The overworld silver/chaos features, flattened to the pin's bundle shape."""
    for stem in WORLDGEN:
        configured = read_json(GENERATED / f"data/silentgems/worldgen/configured_feature/overworld/{stem}.json")
        placed = read_json(GENERATED / f"data/silentgems/worldgen/placed_feature/overworld/{stem}.json")
        if configured.get("type") != "minecraft:ore":
            raise SystemExit(f"{stem} configured feature: type {configured.get('type')!r}")
        spec = dict(configured)
        config = spec.pop("config", None)
        if not isinstance(config, dict) or not config.get("targets"):
            raise SystemExit(f"{stem} configured feature: no targets ({config!r})")
        spec.update(config)
        for target in spec["targets"]:
            state = target.get("state")
            if isinstance(state, dict) and "Name" in state:
                target["state"] = state["Name"]
        if placed.get("feature") != f"silentgems:overworld/{stem}":
            raise SystemExit(f"{stem} placed feature: {placed.get('feature')!r}")
        out[Path(f"data/silentgems/worldgen/feature/overworld/{stem}.json")] = text(spec).encode()
        out[Path(f"data/silentgems/worldgen/placed_feature/overworld/{stem}.json")] = text(placed).encode()
    # The biome modifier already lists the gem ores: add the two after the last
    # ore entry (idempotent - they are removed first).
    path = PORT / "data/silentgems/neoforge/biome_modifier/overworld_features.json"
    modifier = json.loads(path.read_text())
    mine = [f"silentgems:overworld/{stem}" for stem in WORLDGEN]
    kept = [f for f in modifier["features"] if f not in mine]
    last = max((i for i, f in enumerate(kept) if f.endswith("_ore")), default=len(kept) - 1)
    modifier["features"] = kept[: last + 1] + mine + kept[last + 1 :]
    out[Path("data/silentgems/neoforge/biome_modifier/overworld_features.json")] = text(modifier).encode()


def append_tag(path: Path, values: list[str]) -> list[str]:
    """The current tag's values plus `values` (each once), read from the port."""
    current = json.loads(path.read_text())["values"]
    for value in values:
        if value not in current:
            current.append(value)
    return current


def before_blocks(entries: list[str], added: list[str], is_block) -> list[str]:
    """Insert `added` after the gems, before the first block entry.

    The tab and lang order is gem items, gem blocks, ores, glowroses,
    teleporters, building, glass, lamps. Anchoring on the first `_block`
    entry keeps every other generator's marker (`_ore`, `_glowrose`, `_lamp`,
    glass, building) untouched, so their `--check` runs stay byte-identical.
    """
    mine = set(added)
    kept = [entry for entry in entries if entry not in mine]
    index = next((i for i, entry in enumerate(kept) if is_block(entry)), len(kept))
    return kept[:index] + added + kept[index:]


def files() -> dict[Path, bytes]:
    """Every file this slice owns, by path relative to the port."""
    out: dict[Path, bytes] = {}
    tab_path = PORT / "data/silentgems/horizon/creative_tab/tab.json"
    tab = json.loads(tab_path.read_text())
    lang_path = PORT / "assets/silentgems/lang/en_us.json"
    lang = json.loads(lang_path.read_text())

    added_items: list[str] = []
    added_lang: dict[str, str] = {}
    mine_block_tag: list[str] = []
    iron_ores: list[str] = []
    diamond_ores: list[str] = []

    # ------------------------------------------------------------ the ores
    for ident, template, hardness, resistance, sounds, drop, count in ORES:
        source = checked_block(ident)
        loot = read_json(GENERATED / f"data/silentgems/loot_table/blocks/{ident}.json")
        children = ((loot.get("pools") or [{}])[0].get("entries") or [{}])[0].get("children") or []
        if not any(child.get("name") == drop for child in children):
            raise SystemExit(f"{ident} loot: no {drop} in {children!r}")
        out[Path(f"data/silentgems/horizon/block/{ident}.json")] = text(
            {
                "template": template,
                "properties": {
                    "hardness": hardness,
                    "explosion_resistance": resistance,
                    "requires_tool": True,
                    "sounds": sounds,
                },
                "item": True,
            }
        ).encode()
        out[Path(f"assets/silentgems/blockstates/{ident}.json")] = text(source["state"]).encode()
        out[Path(f"assets/silentgems/models/block/{ident}.json")] = text(source["model"]).encode()
        out[Path(f"assets/silentgems/items/{ident}.json")] = text(source["item"]).encode()
        out[Path(f"data/silentgems/loot_table/blocks/{ident}.json")] = text(ore_loot(ident, drop, count)).encode()
        out[Path(f"assets/silentgems/textures/block/{ident}.png")] = read_bytes(
            RESOURCES / f"assets/silentgems/textures/block/{ident}.png"
        )
        meta = RESOURCES / f"assets/silentgems/textures/block/{ident}.png.mcmeta"
        if meta.is_file():
            out[Path(f"assets/silentgems/textures/block/{ident}.png.mcmeta")] = meta.read_bytes()
        added_items.append(f"silentgems:{ident}")
        added_lang[f"block.silentgems.{ident}"] = {
            "silver_ore": "Silver Ore",
            "deepslate_silver_ore": "Deepslate Silver Ore",
            "chaos_ore": "Chaos Ore",
            "deepslate_chaos_ore": "Deepslate Chaos Ore",
        }[ident]
        mine_block_tag.append(f"silentgems:{ident}")
        if "silver" in ident:
            iron_ores.append(f"silentgems:{ident}")
        else:
            diamond_ores.append(f"silentgems:{ident}")

    # ------------------------------------------------- the storage blocks
    storage_lang = {"silver_block": "Block of Silver", "chaos_essence_block": "Block of Chaos Essence"}
    for ident in STORAGE:
        source = checked_block(ident)
        out[Path(f"data/silentgems/horizon/block/{ident}.json")] = text(
            {
                "template": "minecraft:iron_block",
                "properties": {
                    "hardness": 4.0,
                    "explosion_resistance": 30.0,
                    "requires_tool": False,
                    "sounds": "minecraft:iron_block",
                },
                "item": True,
            }
        ).encode()
        out[Path(f"assets/silentgems/blockstates/{ident}.json")] = text(source["state"]).encode()
        out[Path(f"assets/silentgems/models/block/{ident}.json")] = text(source["model"]).encode()
        out[Path(f"assets/silentgems/items/{ident}.json")] = text(source["item"]).encode()
        out[Path(f"data/silentgems/loot_table/blocks/{ident}.json")] = text(plain_loot(f"silentgems:{ident}")).encode()
        out[Path(f"assets/silentgems/textures/block/{ident}.png")] = read_bytes(
            RESOURCES / f"assets/silentgems/textures/block/{ident}.png"
        )
        added_items.append(f"silentgems:{ident}")
        added_lang[f"block.silentgems.{ident}"] = storage_lang[ident]
        mine_block_tag.append(f"silentgems:{ident}")

    # -------------------------------------------------------- the anchor
    anchor = checked_anchor()
    out[Path(f"data/silentgems/horizon/block/{ANCHOR}.json")] = text(anchor_declaration()).encode()
    out[Path(f"assets/silentgems/blockstates/{ANCHOR}.json")] = text(anchor_blockstate()).encode()
    out[Path(f"assets/silentgems/models/block/{ANCHOR}.json")] = text(anchor_model()).encode()
    out[Path(f"assets/silentgems/items/{ANCHOR}.json")] = text(anchor["item"]).encode()
    out[Path(f"data/silentgems/loot_table/blocks/{ANCHOR}.json")] = text(plain_loot(f"silentgems:{ANCHOR}")).encode()
    added_items.append(f"silentgems:{ANCHOR}")
    added_lang[f"block.silentgems.{ANCHOR}"] = "Teleporter Anchor"
    mine_block_tag.append(f"silentgems:{ANCHOR}")

    # ---------------------------------------------------------- the items
    item_lang = {
        "raw_silver": "Raw Silver",
        "silver_ingot": "Silver Ingot",
        "silver_nugget": "Silver Nugget",
        "silver_rod": "Silver Rod",
        "chaos_essence": "Chaos Essence",
        "reinforced_silver_rod": "Reinforced Silver Rod",
        "reinforced_gold_rod": "Reinforced Gold Rod",
    }
    for ident, template in MATERIAL_ITEMS:
        source = checked_item(ident)
        out[Path(f"data/silentgems/horizon/item/{ident}.json")] = text({"template": template}).encode()
        out[Path(f"assets/silentgems/models/item/{ident}.json")] = text(source["model"]).encode()
        out[Path(f"assets/silentgems/items/{ident}.json")] = text(source["item"]).encode()
        out[Path(f"assets/silentgems/textures/item/{ident}.png")] = read_bytes(
            RESOURCES / f"assets/silentgems/textures/item/{ident}.png"
        )
        added_items.append(f"silentgems:{ident}")
        added_lang[f"item.silentgems.{ident}"] = item_lang[ident]

    # --------------------------------------------------------- the recipes
    for name, want in RECIPES.items():
        out[Path(f"data/silentgems/recipe/{name}.json")] = text(checked_recipe(name, want)).encode()
    for gem in GEMS:
        out[Path(f"data/silentgems/recipe/{gem}_teleporter.json")] = text(
            checked_recipe(f"{gem}_teleporter", f"silentgems:{gem}_teleporter")
        ).encode()

    # ------------------------------------------------------------- the tags
    block_ores = {
        "silver": ["silver_ore", "deepslate_silver_ore"],
        "chaos": ["chaos_ore", "deepslate_chaos_ore"],
    }
    for material, ids in block_ores.items():
        values = [f"silentgems:{i}" for i in ids]
        out[Path(f"data/c/tags/block/ores/{material}.json")] = text({"values": values}).encode()
        out[Path(f"data/c/tags/item/ores/{material}.json")] = text({"values": values}).encode()
    out[Path("data/c/tags/block/storage_blocks/silver.json")] = text({"values": ["silentgems:silver_block"]}).encode()
    out[Path("data/c/tags/item/storage_blocks/silver.json")] = text({"values": ["silentgems:silver_block"]}).encode()
    out[Path("data/c/tags/block/storage_blocks/chaos.json")] = text({"values": ["silentgems:chaos_essence_block"]}).encode()
    out[Path("data/c/tags/item/storage_blocks/chaos.json")] = text({"values": ["silentgems:chaos_essence_block"]}).encode()
    item_tags = {
        "ingots/silver": ["silentgems:silver_ingot"],
        "nuggets/silver": ["silentgems:silver_nugget"],
        "rods/silver": ["silentgems:silver_rod"],
        # The teleporter/anchor/linker recipes' vanilla-ingredient tags: 26.3
        # ships no `c:` tags, so the port supplies them as it does `c:gems`.
        "ingots/gold": ["minecraft:gold_ingot"],
        "ingots/iron": ["minecraft:iron_ingot"],
        "ender_pearls": ["minecraft:ender_pearl"],
    }
    for tag, values in item_tags.items():
        out[Path(f"data/c/tags/item/{tag}.json")] = text({"values": values}).encode()

    # The aggregates the earlier slices opened gain the new members.
    out[Path("data/c/tags/block/ores.json")] = text(
        {"values": append_tag(PORT / "data/c/tags/block/ores.json", ["#c:ores/silver", "#c:ores/chaos"])}
    ).encode()
    out[Path("data/c/tags/item/ores.json")] = text(
        {"values": append_tag(PORT / "data/c/tags/item/ores.json", ["#c:ores/silver", "#c:ores/chaos"])}
    ).encode()
    out[Path("data/c/tags/block/storage_blocks.json")] = text(
        {"values": append_tag(PORT / "data/c/tags/block/storage_blocks.json", ["silentgems:silver_block", "silentgems:chaos_essence_block"])}
    ).encode()
    out[Path("data/c/tags/item/storage_blocks.json")] = text(
        {"values": append_tag(PORT / "data/c/tags/item/storage_blocks.json", ["silentgems:silver_block", "silentgems:chaos_essence_block"])}
    ).encode()
    out[Path("data/minecraft/tags/block/mineable/pickaxe.json")] = text(
        {"values": append_tag(PORT / "data/minecraft/tags/block/mineable/pickaxe.json", mine_block_tag)}
    ).encode()
    out[Path("data/minecraft/tags/block/needs_iron_tool.json")] = text(
        {"values": append_tag(PORT / "data/minecraft/tags/block/needs_iron_tool.json", iron_ores)}
    ).encode()
    out[Path("data/minecraft/tags/block/needs_diamond_tool.json")] = text(
        {"values": append_tag(PORT / "data/minecraft/tags/block/needs_diamond_tool.json", diamond_ores)}
    ).encode()

    # ---------------------------------------------------------- the worldgen
    worldgen(out)

    # ------------------------------------------------------ the tab and lang
    out[Path("data/silentgems/horizon/creative_tab/tab.json")] = text(
        {**tab, "items": before_blocks(tab["items"], added_items, lambda e: e.endswith("_block"))}
    ).encode()
    kept_lang = [key for key in lang if key not in added_lang]
    lang_keys = before_blocks(kept_lang, list(added_lang), lambda k: k.endswith("_block"))
    out[Path("assets/silentgems/lang/en_us.json")] = text(
        {key: added_lang.get(key, lang.get(key)) for key in lang_keys}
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
    print(f"wrote {written} file(s); {len(owned)} owned by the silver/chaos slice")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
