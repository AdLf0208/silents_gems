#!/usr/bin/env python3
"""Generate the Silent's Gems gem-glass slice into `data/` and `assets/`.

Upstream registers one `GemGlassBlock` per gem (`setup/Gems.java:493-506`): a
`StainedGlassBlock` (white dye) with `strength(1, 5)`, the glass sound, no
occlusion, no `requiresCorrectToolForDrops`, and a beacon colour of its gem.
Its data is the mod's own generated resources, which this generator reads and
validates rather than trusting:

- recipe (`GemsRecipeProvider:96-103`): shaped `###/#o#/###`, `#` =
  `#c:glass_blocks/colorless`, `o` = `#c:gems/<gem>`, result 12 glass;
- loot (`GemsLootTableProvider:68`): `dropSelf` under `survives_explosion`;
- model (`GemsBlockModelGenerator:55`): a `cube_all` with the gem glass sprite
  forced translucent (26.3's replacement for 1.21's `render_type`);
- blockstate: the single default variant;
- texture: the upstream MIT PNG;
- name (`en_us.json:11`): `block.silentgems.gem_glass = %s Glass`, expanded per
  id because a content block resolves a per-id key.

26.3 ships no `c:` tags, so the port supplies `c:glass_blocks/colorless`
(`minecraft:glass`, as `ports/cloudglass` does) - the recipe's own ingredient
tag is then exercised by the e2e crafting.

    tools/gen_glass.py                 # write the files
    tools/gen_glass.py --check         # exit 1 if a file differs from what would be written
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

# `Gems.registerBlocks`: .strength(1f, 5f).sound(SoundType.GLASS).noOcclusion()
# and no requiresCorrectToolForDrops. The glass template supplies the
# transparency, the non-conductor/suffocating/view-blocking rules and the
# empty-solid render; the loot table always drops the block.
BLOCK_PROPERTIES = {
    "hardness": 1.0,
    "explosion_resistance": 5.0,
    "requires_tool": False,
    "sounds": "minecraft:glass",
}


def text(value: object) -> str:
    return json.dumps(value, indent=2) + "\n"


def read_json(path: Path) -> dict:
    if not path.is_file():
        raise SystemExit(f"missing upstream source: {path}")
    return json.loads(path.read_text())


def checked_source(gem: str) -> tuple[dict, dict, dict, dict]:
    """Read and validate the four generated files of one gem's glass."""
    recipe = read_json(GENERATED / f"data/silentgems/recipe/{gem}_glass.json")
    loot = read_json(GENERATED / f"data/silentgems/loot_table/blocks/{gem}_glass.json")
    model = read_json(GENERATED / f"assets/silentgems/models/block/{gem}_glass.json")
    state = read_json(GENERATED / f"assets/silentgems/blockstates/{gem}_glass.json")

    if recipe.get("type") != "minecraft:crafting_shaped":
        raise SystemExit(f"{gem}_glass recipe: type {recipe.get('type')!r}")
    if recipe.get("pattern") != ["###", "#o#", "###"]:
        raise SystemExit(f"{gem}_glass recipe: pattern {recipe.get('pattern')!r}")
    if recipe.get("key") != {"#": "#c:glass_blocks/colorless", "o": f"#c:gems/{gem}"}:
        raise SystemExit(f"{gem}_glass recipe: key {recipe.get('key')!r}")
    if recipe.get("result") != {"count": 12, "id": f"silentgems:{gem}_glass"}:
        raise SystemExit(f"{gem}_glass recipe: result {recipe.get('result')!r}")

    pools = loot.get("pools") or []
    if len(pools) != 1 or (pools[0].get("entries") or [{}])[0].get("name") != f"silentgems:{gem}_glass":
        raise SystemExit(f"{gem}_glass loot: {loot!r}")
    conditions = pools[0].get("conditions") or []
    if [c.get("condition") for c in conditions] != ["minecraft:survives_explosion"]:
        raise SystemExit(f"{gem}_glass loot conditions: {conditions!r}")

    all_tex = (model.get("textures") or {}).get("all") or {}
    if model.get("parent") != "minecraft:block/cube_all":
        raise SystemExit(f"{gem}_glass model: parent {model.get('parent')!r}")
    if all_tex.get("sprite") != f"silentgems:block/{gem}_glass" or all_tex.get("force_translucent") is not True:
        raise SystemExit(f"{gem}_glass model: texture {all_tex!r}")

    if state.get("variants") != {"": {"model": f"silentgems:block/{gem}_glass"}}:
        raise SystemExit(f"{gem}_glass blockstate: {state!r}")
    return recipe, loot, model, state


def block_declaration() -> dict:
    return {
        "template": "minecraft:glass",
        "properties": BLOCK_PROPERTIES,
        "item": True,
    }


def loot_table(gem: str) -> dict:
    # 26.3's loot loader reads one `condition`, not 1.21's `conditions` array.
    return {
        "type": "minecraft:block",
        "pools": [
            {
                "condition": {"type": "minecraft:survives_explosion"},
                "entries": [{"type": "minecraft:item", "name": f"silentgems:{gem}_glass"}],
                "rolls": 1,
            }
        ],
        "random_sequence": f"silentgems:blocks/{gem}_glass",
    }


def texture(gem: str) -> Path:
    source = RESOURCES / f"assets/silentgems/textures/block/{gem}_glass.png"
    if not source.is_file():
        raise SystemExit(f"missing upstream texture: {source}")
    return source


def before_lamps(entries: list[str], added: list[str]) -> list[str]:
    """Insert `added` between the non-lamp entries and the lamps.

    `gen_lamps.py` keeps every non-lamp entry in place and appends its lamps,
    so appending glass after them would make the two generators' `--check`
    runs invalidate each other. The canonical order is ... glass, lamps.
    """
    for index, entry in enumerate(entries):
        if "_lamp" in entry:
            return entries[:index] + added + entries[index:]
    return entries + added


def files() -> dict[Path, bytes]:
    """Every file this slice owns, by path relative to the port."""
    out: dict[Path, bytes] = {}
    tab_path = PORT / "data/silentgems/horizon/creative_tab/tab.json"
    tab = json.loads(tab_path.read_text())
    tab_items = [i for i in tab["items"] if not i.endswith("_glass")]
    glass_items: list[str] = []
    lang_path = PORT / "assets/silentgems/lang/en_us.json"
    lang = json.loads(lang_path.read_text())
    lang = {key: value for key, value in lang.items() if not key.endswith("_glass")}
    glass_lang: dict[str, str] = {}
    for gem, title in GEMS:
        block = f"{gem}_glass"
        recipe, _loot, model, state = checked_source(gem)
        out[Path(f"data/silentgems/horizon/block/{block}.json")] = text(
            block_declaration()
        ).encode()
        out[Path(f"assets/silentgems/blockstates/{block}.json")] = text(state).encode()
        out[Path(f"assets/silentgems/models/block/{block}.json")] = text(model).encode()
        out[Path(f"assets/silentgems/items/{block}.json")] = text(
            {"model": {"type": "minecraft:model", "model": f"silentgems:block/{block}"}}
        ).encode()
        out[Path(f"data/silentgems/loot_table/blocks/{block}.json")] = text(
            loot_table(gem)
        ).encode()
        out[Path(f"data/silentgems/recipe/{block}.json")] = text(
            # The generated recipe is already 26.3's string-tag shape.
            recipe
        ).encode()
        out[Path(f"assets/silentgems/textures/block/{block}.png")] = (
            texture(gem).read_bytes()
        )
        glass_items.append(f"silentgems:{block}")
        glass_lang[f"block.silentgems.{block}"] = f"{title} Glass"
    out[Path("data/silentgems/horizon/creative_tab/tab.json")] = text(
        {**tab, "items": before_lamps(tab_items, glass_items)}
    ).encode()
    lang_keys = before_lamps(list(lang), list(glass_lang))
    out[Path("assets/silentgems/lang/en_us.json")] = text(
        {key: glass_lang.get(key, lang.get(key)) for key in lang_keys}
    ).encode()
    out[Path("data/c/tags/item/glass_blocks/colorless.json")] = text(
        {"values": ["minecraft:glass"]}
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
    print(f"wrote {written} file(s); {len(owned)} owned by the glass slice")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
