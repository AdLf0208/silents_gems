#!/usr/bin/env python3
"""Generate the Silent's Gems food items into `data/` and `assets/`.

Upstream registers eight foods (`setup/GemsItems.java:53-96`): the sugar
cookie, the cup of coffee, the iron potato, the potato on a stick and the four
stews (`uncooked_meaty_stew`, `meaty_stew`, `uncooked_fishy_stew`,
`fishy_stew`). Their nutrition/saturation is `GemsFoods`, three are always
edible, the effects are `GemsConsumables` (speed/haste for the cookie and the
coffee, absorption/resistance/strength for the iron potato) and
`usingConvertsTo` leaves a stick (potato on a stick) or a bowl (the stews)
behind. `GemsRecipeProvider.registerFoods():219-262` writes the crafting
recipes and the smelting/smoking/campfire cooking of the two cooked stews.

The 26.3 adaptations are the port's own, matching the earlier slices: a 26.3
content item is a declaration that copies a vanilla template and patches its
components (`minecraft:food`, `minecraft:consumable`, `minecraft:use_remainder`),
so the nutrition, the always-edible flag and the consume effects are the
template's food component overwritten with upstream's numbers.

This generator reads the mod's own generated resources and validates them
rather than trusting them: every carried model/item definition/recipe is read
from `src/generated/resources` first, and a missing or drifted file stops it.

    tools/gen_food.py                 # write the files
    tools/gen_food.py --check        # exit 1 if a file differs from what would be written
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

# (id, template, nutrition, saturation, always edible, effects, remainder)
# nutrition/saturation: GemsFoods; effects: GemsConsumables as
# (effect id, duration ticks, amplifier); remainder: GemsItems usingConvertsTo.
FOODS = [
    # The cookie template's own food is exactly 2/0.4; the effects are the
    # port's consumable patch (speed 600, haste 400).
    ("sugar_cookie", "minecraft:cookie", 2, 0.4, True,
     [("minecraft:speed", 600, 0), ("minecraft:haste", 400, 0)], None),
    # Coffee is a drink, not a food animation (Consumables.defaultDrink).
    ("cup_of_coffee", "minecraft:apple", 1, 0.2, True,
     [("minecraft:speed", 3600, 0), ("minecraft:haste", 1800, 0)], None),
    ("iron_potato", "minecraft:baked_potato", 9, 0.9, True,
     [("minecraft:absorption", 12000, 4), ("minecraft:resistance", 6000, 0),
      ("minecraft:strength", 6000, 1)], None),
    ("potato_on_a_stick", "minecraft:baked_potato", 6, 0.7, False, None,
     "minecraft:stick"),
    ("meaty_stew", "minecraft:mushroom_stew", 12, 1.6, False, None, "minecraft:bowl"),
    ("fishy_stew", "minecraft:mushroom_stew", 10, 1.2, False, None, "minecraft:bowl"),
    ("uncooked_meaty_stew", "minecraft:mushroom_stew", 4, 0.6, False, None, "minecraft:bowl"),
    ("uncooked_fishy_stew", "minecraft:mushroom_stew", 4, 0.5, False, None, "minecraft:bowl"),
]

# The English names the port expands per id (`en_us.json:51-79`).
NAMES = {
    "sugar_cookie": "Sugar Cookie",
    "cup_of_coffee": "Cup of Coffee",
    "iron_potato": "Iron Potato",
    "potato_on_a_stick": "Potato on a Stick",
    "meaty_stew": "Meaty Stew",
    "fishy_stew": "Fishy Stew",
    "uncooked_meaty_stew": "Uncooked Meaty Stew",
    "uncooked_fishy_stew": "Uncooked Fishy Stew",
}

# The carried recipes: upstream file -> the result it must have. The cooking
# entries are (path, cookingtime) because the 26.2 codec leaves the time to the
# serializer's default and the port writes it explicitly (vanilla's own).
RECIPES = {
    "sugar_cookie": ("silentgems:sugar_cookie", None),
    "potato_on_a_stick": ("silentgems:potato_on_a_stick", None),
    "iron_potato": ("silentgems:iron_potato", None),
    "uncooked_meaty_stew": ("silentgems:uncooked_meaty_stew", None),
    "uncooked_fishy_stew": ("silentgems:uncooked_fishy_stew", None),
    "smelting/meaty_stew": ("silentgems:meaty_stew", 200),
    "smoking/meaty_stew": ("silentgems:meaty_stew", 100),
    "campfire_cooking/meaty_stew": ("silentgems:meaty_stew", 600),
    "smelting/fishy_stew": ("silentgems:fishy_stew", 200),
    "smoking/fishy_stew": ("silentgems:fishy_stew", 100),
    "campfire_cooking/fishy_stew": ("silentgems:fishy_stew", 600),
}

# The item tags the recipes name (26.3 ships no `c:` tags, so the port
# supplies them, as it already does for `c:gems`), and the mod's own stew tags.
STEW_MEAT = ["minecraft:beef", "minecraft:chicken", "minecraft:mutton",
             "minecraft:porkchop", "minecraft:rabbit"]
STEW_FISH = ["minecraft:cod", "minecraft:salmon"]
CONVENTION_TAGS = {
    "data/c/tags/item/rods/wooden.json": ["minecraft:stick"],
    "data/c/tags/item/storage_blocks/iron.json": ["minecraft:iron_block"],
}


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
    """Read and validate one upstream food's generated assets."""
    model = read_json(GENERATED / f"assets/silentgems/models/item/{ident}.json")
    item = read_json(GENERATED / f"assets/silentgems/items/{ident}.json")
    if model.get("parent") != "minecraft:item/generated":
        raise SystemExit(f"{ident} item model: parent {model.get('parent')!r}")
    if (model.get("textures") or {}).get("layer0") != f"silentgems:item/{ident}":
        raise SystemExit(f"{ident} item model: textures {model.get('textures')!r}")
    if item.get("model") != {"type": "minecraft:model", "model": f"silentgems:item/{ident}"}:
        raise SystemExit(f"{ident} item definition: {item!r}")
    return {"model": model, "item": item}


def consumable(effects: list[tuple[str, int, int]], drink: bool) -> dict:
    """The `minecraft:consumable` patch: upstream's effects on the default food."""
    value: dict = {}
    if drink:
        value["animation"] = "drink"
        value["sound"] = "minecraft:entity.generic.drink"
    value["on_consume_effects"] = [
        {
            "type": "minecraft:apply_effects",
            "effects": [
                {"id": effect, "duration": duration, "amplifier": amplifier}
                for effect, duration, amplifier in effects
            ],
            "probability": 1.0,
        }
    ]
    return value


def declaration(food: tuple) -> dict:
    ident, template, nutrition, saturation, always, effects, remainder = food
    components: dict = {
        "minecraft:food": {
            "nutrition": nutrition,
            "saturation": saturation,
            "can_always_eat": always,
        },
    }
    if effects:
        components["minecraft:consumable"] = consumable(effects, drink=ident == "cup_of_coffee")
    if remainder:
        components["minecraft:use_remainder"] = {"id": remainder}
    value: dict = {"template": template, "components": components}
    if template == "minecraft:mushroom_stew":
        # The stew template stacks to one (its bowl); upstream's foods stack.
        value["max_stack_size"] = 64
    return value


def checked_recipe(name: str, want: str, cookingtime: int | None) -> dict:
    recipe = read_json(GENERATED / f"data/silentgems/recipe/{name}.json")
    result = recipe.get("result")
    got = result.get("id") if isinstance(result, dict) else result
    if got != want:
        raise SystemExit(f"recipe {name}: result {got!r}, expected {want!r}")
    out = dict(recipe)
    if isinstance(out.get("result"), dict) and "count" not in out["result"]:
        out["result"] = {**out["result"], "count": 1}
    if cookingtime is not None:
        out["cookingtime"] = cookingtime
    return out


def after_teleporters(entries: list[str], added: list[str]) -> list[str]:
    """Insert `added` right after the teleporter entries.

    The other generators anchor their own entries: the silver line before the
    first block, the glowroses after the last ore, the teleporters after the
    glowroses, the building blocks before the glass, glass before the lamps
    and the lamps at the end. Anchoring the food on the teleporter group
    leaves every one of those rules a fixed point
    (`... teleporters, food, building, glass, lamps`).
    """
    mine = set(added)
    kept = [entry for entry in entries if entry not in mine]
    index = max(
        (i for i, entry in enumerate(kept) if "teleporter" in entry),
        default=len(kept) - 1,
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

    # ----------------------------------------------------------- the items
    for food in FOODS:
        ident = food[0]
        source = checked_item(ident)
        out[Path(f"data/silentgems/horizon/item/{ident}.json")] = text(declaration(food)).encode()
        out[Path(f"assets/silentgems/models/item/{ident}.json")] = text(source["model"]).encode()
        out[Path(f"assets/silentgems/items/{ident}.json")] = text(source["item"]).encode()
        out[Path(f"assets/silentgems/textures/item/{ident}.png")] = read_bytes(
            RESOURCES / f"assets/silentgems/textures/item/{ident}.png"
        )
        added_items.append(f"silentgems:{ident}")
        added_lang[f"item.silentgems.{ident}"] = NAMES[ident]

    # --------------------------------------------------------- the recipes
    for name, (want, cookingtime) in RECIPES.items():
        out[Path(f"data/silentgems/recipe/{name}.json")] = text(
            checked_recipe(name, want, cookingtime)
        ).encode()

    # ------------------------------------------------------------- the tags
    out[Path("data/silentgems/tags/item/stew_meat.json")] = text({"values": STEW_MEAT}).encode()
    out[Path("data/silentgems/tags/item/stew_fish.json")] = text({"values": STEW_FISH}).encode()
    for path, values in CONVENTION_TAGS.items():
        target = PORT / path
        if target.is_file():
            current = json.loads(target.read_text())["values"]
            values = current + [value for value in values if value not in current]
        out[Path(path)] = text({"values": values}).encode()

    # ------------------------------------------------------ the tab and lang
    out[Path("data/silentgems/horizon/creative_tab/tab.json")] = text(
        {**tab, "items": after_teleporters(tab["items"], added_items)}
    ).encode()
    out[Path("assets/silentgems/lang/en_us.json")] = text(
        {key: added_lang.get(key, lang[key]) for key in after_teleporters(list(lang), list(added_lang))}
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
    print(f"wrote {written} file(s); {len(owned)} owned by the food slice")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
