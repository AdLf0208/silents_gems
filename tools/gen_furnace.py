#!/usr/bin/env python3
"""Generate the Silent's Gems ore furnace recipes into `data/`.

Upstream's `GemsRecipeProvider:39` calls `smeltingAndBlastingRecipes` once per gem
with the gem's own `silentgems:ores/<gem>` item tag (all four ore variants), the
gem item and 1.0 experience; the cooking times are vanilla's 200 ticks for a
furnace and 100 for a blast furnace. The 1.21.1 pack jar's generated files
(`data/silentgems/recipe/{smelting,blasting}/<gem>.json`) write them out in full
and the 26.2 checkout's generated resources are the source this generator reads;
both carry the same tag ingredient and gem result for every gem.

The generator refuses a missing or drifted upstream file, so a half slice cannot
be written silently.

    tools/gen_furnace.py                 # write the files
    tools/gen_furnace.py --check         # exit 1 if a file differs from what would be written
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PORT = Path(__file__).resolve().parents[1]
UPSTREAM = PORT.parent / "_shared" / "upstream" / "silentgems"
GENERATED = UPSTREAM / "src/generated/resources/data/silentgems/recipe"

GEMS = [
    "ruby", "carnelian", "topaz", "citrine", "heliodor", "moldavite", "peridot",
    "turquoise", "kyanite", "sapphire", "iolite", "alexandrite", "ammolite",
    "rose_quartz", "black_diamond", "white_diamond", "garnet", "aquamarine",
    "tanzanite", "opal", "pearl",
]

# (upstream/26.3 folder, recipe type, cooking time in ticks). The blast furnace
# cooks the same recipe in half the time (`AbstractCookingRecipe` subclasses).
KINDS = [
    ("smelting", "minecraft:smelting", 200),
    ("blasting", "minecraft:blasting", 100),
]


def read_source(kind: str, gem: str) -> dict:
    path = GENERATED / kind / f"{gem}.json"
    if not path.is_file():
        raise SystemExit(f"missing upstream recipe: {path}")
    return json.loads(path.read_text())


def recipe(kind: str, recipe_type: str, cookingtime: int, gem: str) -> bytes:
    source = read_source(kind, gem)
    if source.get("type") != recipe_type:
        raise SystemExit(f"{kind}/{gem}.json: type {source.get('type')!r} != {recipe_type!r}")
    if source.get("ingredient") != f"#silentgems:ores/{gem}":
        raise SystemExit(f"{kind}/{gem}.json: ingredient {source.get('ingredient')!r}")
    result = source.get("result") or {}
    if result.get("id") != f"silentgems:{gem}":
        raise SystemExit(f"{kind}/{gem}.json: result {result!r}")
    if source.get("experience") != 1.0:
        raise SystemExit(f"{kind}/{gem}.json: experience {source.get('experience')!r}")
    value = {
        "type": recipe_type,
        "category": "misc",
        "cookingtime": cookingtime,
        "experience": 1.0,
        "ingredient": f"#silentgems:ores/{gem}",
        "result": {"id": f"silentgems:{gem}", "count": 1},
    }
    return (json.dumps(value, indent=2) + "\n").encode()


def files() -> dict[Path, bytes]:
    """Every file this slice owns, by path relative to the port."""
    out: dict[Path, bytes] = {}
    for kind, recipe_type, cookingtime in KINDS:
        for gem in GEMS:
            out[Path(f"data/silentgems/recipe/{kind}/{gem}.json")] = recipe(
                kind, recipe_type, cookingtime, gem
            )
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
    print(f"wrote {written} file(s); {len(owned)} owned by the furnace slice")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
