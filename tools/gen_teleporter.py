#!/usr/bin/env python3
"""Generate the Silent's Gems teleporter slice into `data/` and `assets/`.

Upstream registers two teleporter blocks per gem on one shared block entity
(`setup/Gems.java:537-551`, `GemsBlockEntityTypes`): `silentgems:<gem>_teleporter`
and `silentgems:<gem>_redstone_teleporter`, plus the `teleporter_linker` item
(`GemsItems:37-40`). Each carries `strength(5)` and the metal sound, the
horizontal `facing` and a `triggered` guard, and its block entity stores the
linked `DimPos` under `Destination` (`TeleporterBlockEntity`). This generator
reads the mod's own generated resources and validates them rather than trusting
them:

- blockstates: only the four `facing` variants (the port writes all eight
  `facing` x `triggered` ones, because it declares both properties);
- block models: `silentgems:block/teleporter` over `silentgems:block/cube_overlay`
  with a `frame` and the gem's own `<gem>_block` texture;
- item models and item definitions: the block model, and `item/generated` for the
  linker;
- loot (`GemsLootTableProvider:75-79`): `dropSelf` for every teleporter;
- the redstone variant's recipe (`GemsRecipeProvider:132-134`): shapeless
  teleporter + `#c:dusts/redstone`. The plain teleporter's recipe needs
  `silentgems:chaos_essence_block`, the anchor's needs silver and chaos, and the
  linker's `chronic_essence` + silver rod: that material line is deferred, so
  those recipes are not carried (recorded in notes.md);
- textures: the upstream MIT frame and linker PNGs;
- names (`en_us.json:16-26,77`), expanded per id because a content block resolves
  a per-id key.

The 26.3 adaptations are the port's own: 1.21's `render_type: cutout` becomes
`force_translucent` on the frame texture entries (the glass slice's measured
replacement), and the declaration gives the block its own `facing`/`triggered`
properties on the `minecraft:beacon` template (a full cube with a block entity,
so the port can own the block entity type).

    tools/gen_teleporter.py                 # write the files
    tools/gen_teleporter.py --check         # exit 1 if a file differs from what would be written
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

# `Gems.registerBlocks`: `.sound(SoundType.METAL).strength(5)`; `strength(n)` sets
# the hardness and the explosion resistance. No requiresCorrectToolForDrops (the
# gem teleporters mine by hand upstream), no light.
TELEPORTER_PROPERTIES = {
    "hardness": 5.0,
    "explosion_resistance": 5.0,
    "requires_tool": False,
    "sounds": "minecraft:iron_block",
    "light": 0,
}

# The horizontal facing and the redstone guard upstream declares on the block
# (`AbstractTeleporterBlock.createBlockStateDefinition`).
STATE_PROPERTIES = {
    "facing": {"type": "enum", "values": ["north", "east", "south", "west"]},
    "triggered": {"type": "boolean"},
}
DEFAULT_STATE = {"facing": "north", "triggered": "false"}

# The blockstate rotation of the model per facing, from the upstream blockstate.
Y_ROTATION = {"north": None, "east": 90, "south": 180, "west": 270}

LINKER = "teleporter_linker"


def text(value: object) -> str:
    return json.dumps(value, indent=2) + "\n"


def read_json(path: Path) -> dict:
    if not path.is_file():
        raise SystemExit(f"missing upstream source: {path}")
    return json.loads(path.read_text())


def block_id(gem: str, redstone: bool) -> str:
    return f"{gem}{'_redstone' if redstone else ''}_teleporter"


def checked_source(gem: str, redstone: bool) -> dict:
    """Read and validate the upstream generated files of one teleporter."""
    ident = block_id(gem, redstone)
    state = read_json(GENERATED / f"assets/silentgems/blockstates/{ident}.json")
    model = read_json(GENERATED / f"assets/silentgems/models/block/{ident}.json")
    item = read_json(GENERATED / f"assets/silentgems/items/{ident}.json")
    loot = read_json(GENERATED / f"data/silentgems/loot_table/blocks/{ident}.json")
    if set(state.get("variants", {})) != {
        f"facing={facing}" for facing in Y_ROTATION
    }:
        raise SystemExit(f"{ident} blockstate: {state!r}")
    if model.get("parent") != "silentgems:block/teleporter":
        raise SystemExit(f"{ident} model: parent {model.get('parent')!r}")
    textures = model.get("textures") or {}
    frame = "redstone_teleporter_frame" if redstone else "teleporter_frame"
    if textures.get("frame") != f"silentgems:block/{frame}":
        raise SystemExit(f"{ident} model: frame {textures.get('frame')!r}")
    if textures.get("gem") != f"silentgems:block/{gem}_block":
        raise SystemExit(f"{ident} model: gem {textures.get('gem')!r}")
    if item.get("model") != {
        "type": "minecraft:model",
        "model": f"silentgems:block/{ident}",
    }:
        raise SystemExit(f"{ident} item definition: {item!r}")
    entries = (loot.get("pools") or [{}])[0].get("entries") or [{}]
    if entries[0].get("name") != f"silentgems:{ident}":
        raise SystemExit(f"{ident} loot: {loot!r}")
    recipe = None
    if redstone:
        recipe = read_json(GENERATED / f"data/silentgems/recipe/{ident}.json")
        if recipe.get("type") != "minecraft:crafting_shapeless":
            raise SystemExit(f"{ident} recipe: type {recipe.get('type')!r}")
        if recipe.get("ingredients") != [
            f"silentgems:{gem}_teleporter",
            "#c:dusts/redstone",
        ]:
            raise SystemExit(f"{ident} recipe: ingredients {recipe.get('ingredients')!r}")
        if recipe.get("result") != {"id": f"silentgems:{ident}"}:
            raise SystemExit(f"{ident} recipe: result {recipe.get('result')!r}")
    return {"state": state, "model": model, "item": item, "recipe": recipe}


def checked_linker() -> dict:
    item = read_json(GENERATED / f"assets/silentgems/items/{LINKER}.json")
    model = read_json(GENERATED / f"assets/silentgems/models/item/{LINKER}.json")
    if item.get("model") != {
        "type": "minecraft:model",
        "model": f"silentgems:item/{LINKER}",
    }:
        raise SystemExit(f"{LINKER} item definition: {item!r}")
    if model.get("parent") != "minecraft:item/generated" or (
        model.get("textures") or {}
    ).get("layer0") != f"silentgems:item/{LINKER}":
        raise SystemExit(f"{LINKER} item model: {model!r}")
    texture = RESOURCES / f"assets/silentgems/textures/item/{LINKER}.png"
    if not texture.is_file():
        raise SystemExit(f"missing upstream texture: {texture}")
    return {"item": item, "model": model, "texture": texture}


def teleporter_declaration() -> dict:
    return {
        "template": "minecraft:beacon",
        "properties": dict(TELEPORTER_PROPERTIES),
        "state_properties": json.loads(json.dumps(STATE_PROPERTIES)),
        "default_state": dict(DEFAULT_STATE),
        "item": True,
    }


def linker_declaration() -> dict:
    # `TeleporterLinker` is a plain Item with `stacksTo(1)`; the template is a
    # plain item with no behaviour of its own.
    return {"template": "minecraft:diamond", "max_stack_size": 1}


def teleporter_blockstate(ident: str) -> dict:
    variants = {}
    for facing, rotation in Y_ROTATION.items():
        for triggered in ("false", "true"):
            variant: dict = {"model": f"silentgems:block/{ident}"}
            if rotation is not None:
                variant["y"] = rotation
            variants[f"facing={facing},triggered={triggered}"] = variant
    return {"variants": variants}


def teleporter_model(gem: str, redstone: bool) -> dict:
    frame = "redstone_teleporter_frame" if redstone else "teleporter_frame"
    gem_texture = f"silentgems:block/{gem}_block"
    translucent = lambda sprite: {"force_translucent": True, "sprite": sprite}
    return {
        "parent": "silentgems:block/cube_overlay",
        "textures": {
            "down": gem_texture,
            "up": gem_texture,
            "north": gem_texture,
            "south": gem_texture,
            "east": gem_texture,
            "west": gem_texture,
            "down_overlay": translucent(f"silentgems:block/{frame}"),
            "up_overlay": translucent(f"silentgems:block/{frame}"),
            "north_overlay": translucent("silentgems:block/teleporter_frame_side"),
            "south_overlay": translucent("silentgems:block/teleporter_frame_side"),
            "east_overlay": translucent("silentgems:block/teleporter_frame_side"),
            "west_overlay": translucent("silentgems:block/teleporter_frame_side"),
            "particle": gem_texture,
        },
    }


def after_glowroses(entries: list[str], added: list[str]) -> list[str]:
    """Insert `added` after the last glowrose entry.

    `gen_lamps.py` appends its lamp entries at the end and `gen_glowrose.py`
    inserts its own right after the ores, so sitting before the lamps keeps
    both generators' `--check` reproductions byte-identical.
    """
    last = max((i for i, e in enumerate(entries) if "_glowrose" in e), default=len(entries) - 1)
    return entries[: last + 1] + added + entries[last + 1 :]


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


def redstone_recipe(ident: str, gem: str) -> dict:
    return {
        "type": "minecraft:crafting_shapeless",
        "category": "building",
        "ingredients": [f"silentgems:{gem}_teleporter", "#c:dusts/redstone"],
        "result": {"count": 1, "id": f"silentgems:{ident}"},
    }


def checked_cube_overlay() -> bytes:
    path = RESOURCES / "assets/silentgems/models/block/cube_overlay.json"
    data = read_json(path)
    if data.get("parent") != "block/block" or not data.get("elements"):
        raise SystemExit(f"cube_overlay: {data!r}")
    return text(data).encode()


def files() -> dict[Path, bytes]:
    """Every file this slice owns, by path relative to the port."""
    out: dict[Path, bytes] = {}
    tab_path = PORT / "data/silentgems/horizon/creative_tab/tab.json"
    tab = json.loads(tab_path.read_text())
    lang_path = PORT / "assets/silentgems/lang/en_us.json"
    lang = json.loads(lang_path.read_text())
    owned = [i for i in tab["items"] if "_teleporter" not in i and not i.endswith("teleporter_linker")]
    own_lang_keys = {
        f"block.silentgems.{block_id(gem, redstone)}"
        for gem, _ in GEMS
        for redstone in (False, True)
    } | {f"item.silentgems.{LINKER}"}
    owned_lang = {k: v for k, v in lang.items() if k not in own_lang_keys}
    added_items: list[str] = []
    added_lang: dict[str, str] = {}
    out[Path("assets/silentgems/models/block/cube_overlay.json")] = checked_cube_overlay()
    for gem, title in GEMS:
        for redstone in (False, True):
            ident = block_id(gem, redstone)
            source = checked_source(gem, redstone)
            out[Path(f"data/silentgems/horizon/block/{ident}.json")] = text(
                teleporter_declaration()
            ).encode()
            out[Path(f"assets/silentgems/blockstates/{ident}.json")] = text(
                teleporter_blockstate(ident)
            ).encode()
            out[Path(f"assets/silentgems/models/block/{ident}.json")] = text(
                teleporter_model(gem, redstone)
            ).encode()
            out[Path(f"assets/silentgems/items/{ident}.json")] = text(
                source["item"]
            ).encode()
            out[Path(f"data/silentgems/loot_table/blocks/{ident}.json")] = text(
                plain_loot(f"silentgems:{ident}")
            ).encode()
            if redstone:
                out[Path(f"data/silentgems/recipe/{ident}.json")] = text(
                    redstone_recipe(ident, gem)
                ).encode()
            added_items.append(f"silentgems:{ident}")
            added_lang[f"block.silentgems.{ident}"] = (
                f"{title} Redstone Teleporter" if redstone else f"{title} Teleporter"
            )
    linker = checked_linker()
    out[Path(f"data/silentgems/horizon/item/{LINKER}.json")] = text(
        linker_declaration()
    ).encode()
    out[Path(f"assets/silentgems/items/{LINKER}.json")] = text(linker["item"]).encode()
    out[Path(f"assets/silentgems/models/item/{LINKER}.json")] = text(
        linker["model"]
    ).encode()
    out[Path(f"assets/silentgems/textures/item/{LINKER}.png")] = linker[
        "texture"
    ].read_bytes()
    added_items.append(f"silentgems:{LINKER}")
    added_lang[f"item.silentgems.{LINKER}"] = "Teleporter Linker"
    for texture in (
        "teleporter_frame.png",
        "teleporter_frame_side.png",
        "redstone_teleporter_frame.png",
    ):
        source = RESOURCES / f"assets/silentgems/textures/block/{texture}"
        if not source.is_file():
            raise SystemExit(f"missing upstream texture: {source}")
        out[Path(f"assets/silentgems/textures/block/{texture}")] = source.read_bytes()
    out[Path("data/silentgems/horizon/creative_tab/tab.json")] = text(
        {**tab, "items": after_glowroses(owned, added_items)}
    ).encode()
    ordered_lang: dict[str, str] = {}
    for key in after_glowroses(list(owned_lang), list(added_lang)):
        ordered_lang[key] = added_lang.get(key, owned_lang.get(key))
    out[Path("assets/silentgems/lang/en_us.json")] = text(ordered_lang).encode()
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
    print(f"wrote {written} file(s); {len(owned)} owned by the teleporter slice")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
