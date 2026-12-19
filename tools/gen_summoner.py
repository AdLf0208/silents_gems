#!/usr/bin/env python3
"""Generate the Silent's Gems pet summoners into `data/` and `assets/`.

Upstream registers two items (`setup/GemsItems.java:46-51`): the kitty and the
puppy summoner, whose `useOn` (`item/PetSummonerItem.java:41-84`) spawns a
tamed cat or wolf. Their models, item definitions, textures and the two shaped
recipes are the mod's own generated resources (`en_us.json:73-76` names them
"Summon Kitty" / "Summon Puppy"; the `.desc` tooltip lines are code and are not
carried).

The recipes name `#c:strings` and `#c:leathers`, conventional tags NeoForge
provides at runtime and this pack has no NeoForge: the generator declares them
with their conventional vanilla contents (`minecraft:string`,
`minecraft:leather`), as `bhc` and `bibliocraft` do, or neither recipe would
match anything.

This generator reads the mod's own generated resources and validates them
rather than trusting them: every model, item definition and recipe is read from
`src/generated/resources` first, and a missing or drifted file stops it.

    tools/gen_summoner.py           # write the files
    tools/gen_summoner.py --check  # exit 1 if a file differs from what would be written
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

# (item id, English name, the pet it spawns) in upstream registration order.
SUMMONERS = [
    ("summon_kitty", "Summon Kitty"),
    ("summon_puppy", "Summon Puppy"),
]

# The conventional tags the two recipes name, with the vanilla contents
# NeoForge's common tags carry. NeoForge is absent here, so the port declares
# them; a tag another mod also declares merges.
CONVENTIONAL_TAGS = {
    "strings": ["minecraft:string"],
    "leathers": ["minecraft:leather"],
}

# The item upstream registers has default properties: a plain item that stacks
# to 64, with `isFoil` true (`PetSummonerItem.java:37-39`), which 26.3 expresses
# as the glint-override component.
TEMPLATE = "minecraft:diamond"
GLINT = "minecraft:enchantment_glint_override"

# The bone meal group (the previous slice, `tools/gen_bone_meal.py`). This
# generator anchors right after it: that generator inserts after the food group,
# so this position is a fixed point of both.
BONE_MEAL = "sparkling_bone_meal"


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


def checked_item(ident: str) -> dict:
    """Read and validate the upstream item's generated assets."""
    model = read_json(GENERATED / f"assets/silentgems/models/item/{ident}.json")
    item = read_json(GENERATED / f"assets/silentgems/items/{ident}.json")
    if model.get("parent") != "minecraft:item/generated":
        raise SystemExit(f"{ident} item model: parent {model.get('parent')!r}")
    if (model.get("textures") or {}).get("layer0") != f"silentgems:item/{ident}":
        raise SystemExit(f"{ident} item model: textures {model.get('textures')!r}")
    if item.get("model") != {"type": "minecraft:model", "model": f"silentgems:item/{ident}"}:
        raise SystemExit(f"{ident} item definition: {item!r}")
    return {"model": model, "item": item}


def checked_recipe(ident: str) -> dict:
    """Read the recipe and validate the shape this slice claims."""
    recipe = read_json(GENERATED / f"data/silentgems/recipe/{ident}.json")
    if recipe.get("type") != "minecraft:crafting_shaped":
        raise SystemExit(f"recipe {ident}: type {recipe.get('type')!r}")
    keys = recipe.get("key") or {}
    if "#silentgems:gems" not in keys.values() or "#silentgems:stew_fish" not in keys.values():
        raise SystemExit(f"recipe {ident}: key {keys!r}")
    named = [value for value in keys.values() if value in ("#c:strings", "#c:leathers")]
    if len(named) != 1:
        raise SystemExit(f"recipe {ident}: conventional tag {keys!r}")
    if recipe.get("result") != {"id": f"silentgems:{ident}"}:
        raise SystemExit(f"recipe {ident}: result {recipe.get('result')!r}")
    return recipe


def after_bone_meal(entries: list[str], added: list[str]) -> list[str]:
    """Insert `added` right after the last bone meal entry (else at the end)."""
    mine = set(added)
    kept = [entry for entry in entries if entry not in mine]
    index = next(
        (i for i, entry in enumerate(kept) if BONE_MEAL in entry),
        len(kept) - 1,
    )
    return kept[: index + 1] + added + kept[index + 1 :]


def files() -> dict[Path, bytes]:
    """Every file this slice owns, by path relative to the port."""
    out: dict[Path, bytes] = {}
    tab_path = PORT / "data/silentgems/horizon/creative_tab/tab.json"
    tab = json.loads(tab_path.read_text())
    lang_path = PORT / "assets/silentgems/lang/en_us.json"
    lang = json.loads(lang_path.read_text())
    added_items: list[str] = []
    added_lang: dict[str, str] = {}
    for ident, name in SUMMONERS:
        source = checked_item(ident)
        out[Path(f"data/silentgems/horizon/item/{ident}.json")] = text(
            {"template": TEMPLATE, "components": {GLINT: True}}
        ).encode()
        out[Path(f"assets/silentgems/models/item/{ident}.json")] = text(
            source["model"]
        ).encode()
        out[Path(f"assets/silentgems/items/{ident}.json")] = text(source["item"]).encode()
        out[Path(f"assets/silentgems/textures/item/{ident}.png")] = read_bytes(
            RESOURCES / f"assets/silentgems/textures/item/{ident}.png"
        )
        out[Path(f"data/silentgems/recipe/{ident}.json")] = text(checked_recipe(ident)).encode()
        added_items.append(f"silentgems:{ident}")
        added_lang[f"item.silentgems.{ident}"] = name
    for tag, values in CONVENTIONAL_TAGS.items():
        out[Path(f"data/c/tags/item/{tag}.json")] = text({"values": values}).encode()
    out[Path("data/silentgems/horizon/creative_tab/tab.json")] = text(
        {**tab, "items": after_bone_meal(tab["items"], added_items)}
    ).encode()
    out[Path("assets/silentgems/lang/en_us.json")] = text(
        {
            key: added_lang[key] if key in added_lang else lang[key]
            for key in after_bone_meal(list(lang), list(added_lang))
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
    print(f"wrote {written} file(s); {len(owned)} owned by the summoner slice")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
