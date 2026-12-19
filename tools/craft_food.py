#!/usr/bin/env python3
"""Craft the Silent's Gems food recipes in a real crafting table.

Called by `tools/e2e.sh` with the open game's control socket. Uses the
harness's crafting grid (`ctl screen`: slots 100-108 row-major, result 200)
and asserts the recipes upstream datagen writes
(`GemsRecipeProvider.registerFoods():219-262`):

1. sugar cookie, shaped ` S / /// / S ` (2 sugar + 3 wheat) -> **8**;
2. uncooked meaty stew, shapeless (bowl + `#silentgems:stew_meat` + potato +
   carrot) -> 1 (the stew_meat tag is matched through beef);
3. potato on a stick, shaped ` p / /  ` (baked potato + `#c:rods/wooden`)->
   1 (the wooden-rod tag is matched through a stick);
4. iron potato, shaped `/#/ / #p# / /#/ ` (4 `#c:gems` + 4
   `#c:storage_blocks/iron` + one potato) -> 1;
5. two wrong-ingredient controls (a stick instead of the sugar; a stick
   instead of the carrot) leave the result empty.

The table is replaced before every case, so a failed/untaken result cannot
leak into the next grid. Exits 1 with the observed result on the first
mismatch.
"""
import json
import subprocess
import sys


def main():
    sock, ctl, x, y, z = sys.argv[1:6]

    def run(*args):
        out = subprocess.run([ctl, "--socket", sock, *args], text=True, capture_output=True)
        try:
            return json.loads(out.stdout)
        except json.JSONDecodeError:
            raise SystemExit(f"ctl {' '.join(args)}: {out.stdout}{out.stderr}")

    def wait(ticks=4):
        run("wait", str(ticks))

    def slots():
        screen = run("screen")
        if "slots" not in screen:
            raise SystemExit(f"no menu is open: {screen}")
        return screen["slots"]

    def find(item):
        for slot in slots():
            if slot.get("item") == item:
                return slot["slot"]
        raise SystemExit(f"missing ingredient {item} in the inventory")

    def result():
        stack = [s for s in slots() if s["slot"] == 200]
        if not stack or not stack[0].get("item"):
            return None
        return stack[0]

    def place(item, targets):
        slot = find(item)
        run("click-slot", str(slot))
        wait(1)
        for target in targets:
            run("click-slot", str(target), "right")
            wait(1)
        run("click-slot", str(slot))
        wait(2)

    def setup(items):
        try:
            run("close")
        except SystemExit:
            pass
        wait(5)
        # Replace the table so its block entity, and therefore the crafting
        # grid, is fresh for this case.
        run("setblock", x, y, z, "minecraft:air")
        run("setblock", x, y, z, "minecraft:crafting_table")
        wait(2)
        print("debug tp:", run("command", f"tp @s {float(x) - 0.5} {y} {float(z) + 0.5}"))
        wait(3)
        run("command", "clear @s")
        for item, count in items:
            run("give", item, str(count))
        wait(3)
        run("interact", x, y, z)
        wait(5)

    failures = []

    def counts():
        return run("inventory")["counts"]

    def take():
        run("click-slot", "200")
        wait(4)
        run("click-slot", "9")
        wait(3)
        return counts()

    def craft(label, items, placements, want_item, want_count, consumed):
        setup(items)
        for item, targets in placements:
            place(item, targets)
        got = result()
        print(f"{label} ->", json.dumps(got))
        if not got or got.get("item") != want_item or got.get("count") != want_count:
            failures.append(f"{label}: expected {want_count} {want_item}, got {got}")
            return
        left = take()
        if left.get(want_item, 0) < want_count:
            failures.append(
                f"{label}: {want_item} reached the inventory as {left.get(want_item, 0)}"
            )
        for item in consumed:
            if left.get(item, 0) != 0:
                failures.append(f"{label}: {item} was not consumed ({left.get(item)})")

    def empty_control(label, items, placements):
        setup(items)
        for item, targets in placements:
            place(item, targets)
        got = result()
        print(f"{label} ->", json.dumps(got))
        if got is not None:
            failures.append(f"{label}: control crafted {got['item']}")

    # 1. sugar cookie: " S " / "///" / " S " -> 8 (2 sugar, 3 wheat).
    craft(
        "sugar cookie",
        [("minecraft:sugar", 2), ("minecraft:wheat", 3)],
        [
            ("minecraft:sugar", [101, 107]),
            ("minecraft:wheat", [103, 104, 105]),
        ],
        "silentgems:sugar_cookie",
        8,
        ["minecraft:sugar", "minecraft:wheat"],
    )

    # 2. uncooked meaty stew, shapeless: bowl + #stew_meat + potato + carrot.
    craft(
        "uncooked meaty stew",
        [
            ("minecraft:bowl", 1),
            ("minecraft:beef", 1),
            ("minecraft:potato", 1),
            ("minecraft:carrot", 1),
        ],
        [
            ("minecraft:bowl", [100]),
            ("minecraft:beef", [101]),
            ("minecraft:potato", [102]),
            ("minecraft:carrot", [103]),
        ],
        "silentgems:uncooked_meaty_stew",
        1,
        ["minecraft:bowl", "minecraft:beef", "minecraft:potato", "minecraft:carrot"],
    )

    # 3. potato on a stick: " p" / "/ " -> 1 (baked potato + #c:rods/wooden).
    craft(
        "potato on a stick",
        [("minecraft:baked_potato", 1), ("minecraft:stick", 1)],
        [
            ("minecraft:baked_potato", [101]),
            ("minecraft:stick", [103]),
        ],
        "silentgems:potato_on_a_stick",
        1,
        ["minecraft:baked_potato", "minecraft:stick"],
    )

    # 4. iron potato: "/#/" / "#p#" / "/#/" -> 1 (4 #c:gems, 4 iron blocks, potato).
    craft(
        "iron potato",
        [
            ("silentgems:ruby", 4),
            ("minecraft:iron_block", 4),
            ("minecraft:potato", 1),
        ],
        [
            ("silentgems:ruby", [100, 102, 106, 108]),
            ("minecraft:iron_block", [101, 103, 105, 107]),
            ("minecraft:potato", [104]),
        ],
        "silentgems:iron_potato",
        1,
        ["silentgems:ruby", "minecraft:iron_block", "minecraft:potato"],
    )

    # 5. controls: the cookie shape with a stick instead of the sugar, and the
    #    stew's ingredients with a stick instead of the carrot, craft nothing.
    empty_control(
        "cookie with a stick",
        [("minecraft:stick", 2), ("minecraft:wheat", 3)],
        [
            ("minecraft:stick", [101, 107]),
            ("minecraft:wheat", [103, 104, 105]),
        ],
    )
    empty_control(
        "stew with a stick",
        [
            ("minecraft:bowl", 1),
            ("minecraft:beef", 1),
            ("minecraft:potato", 1),
            ("minecraft:stick", 1),
        ],
        [
            ("minecraft:bowl", [100]),
            ("minecraft:beef", [101]),
            ("minecraft:potato", [102]),
            ("minecraft:stick", [103]),
        ],
    )

    run("close")
    wait(3)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "food recipe PASS: the cookie crafts 8, the stew and the two potato foods "
        "craft 1 each, the ingredients are consumed, and both wrong-ingredient "
        "controls stay empty"
    )


if __name__ == "__main__":
    main()
