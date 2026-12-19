#!/usr/bin/env python3
"""Craft the Silent's Gems building-block recipes in a real crafting table.

Called by `tools/e2e.sh` with the open game's control socket. Uses the
harness's crafting grid (`ctl screen`: slots 100-108 row-major, result 200) and
asserts the recipes the mod's generated resources write
(`GemsRecipeProvider:42-95`, `data/silentgems/recipe/<block>.json`):

    ###
    #o#     # = the variant's vanilla block (8), o = #c:gems/<gem> (1)
    ###     -> 12 of the variant

One recipe per variant family is crafted (each family has a different `#`
block), the result stack reaches the inventory and every ingredient is
consumed; two wrong-ingredient controls (a stick in the centre, glowstone
instead of the base block) must leave the result empty.

The table is replaced before every case, so a failed/untaken result cannot
leak into the next grid. Exits 1 with the observed result on the first
mismatch.
"""
import json
import subprocess
import sys

# The 3x3 grid, row-major: the shaped recipe's #/o positions.
RING = [100, 101, 102, 103, 105, 106, 107, 108]
CENTRE = 104

# (label, gem item, base block, result id)
RECIPES = [
    ("ruby bricks", "silentgems:ruby", "minecraft:stone_bricks", "silentgems:ruby_bricks"),
    ("opal tiles", "silentgems:opal", "minecraft:deepslate_tiles", "silentgems:opal_tiles"),
    ("topaz small bricks", "silentgems:topaz", "minecraft:bricks", "silentgems:topaz_small_bricks"),
    ("polished sapphire", "silentgems:sapphire", "minecraft:polished_diorite", "silentgems:polished_sapphire"),
    ("smooth peridot", "silentgems:peridot", "minecraft:smooth_stone", "silentgems:smooth_peridot"),
    ("chiseled garnet", "silentgems:garnet", "minecraft:chiseled_stone_bricks", "silentgems:chiseled_garnet"),
]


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

    for label, gem, base, want in RECIPES:
        craft(
            label,
            [(base, 8), (gem, 1)],
            [(base, RING), (gem, [CENTRE])],
            want,
            12,
            [base, gem],
        )

    empty_control(
        "8 stone bricks + 1 stick",
        [("minecraft:stone_bricks", 8), ("minecraft:stick", 1)],
        [("minecraft:stone_bricks", RING), ("minecraft:stick", [CENTRE])],
    )

    empty_control(
        "8 glowstone + 1 ruby",
        [("minecraft:glowstone", 8), ("silentgems:ruby", 1)],
        [("minecraft:glowstone", RING), ("silentgems:ruby", [CENTRE])],
    )

    run("close")
    wait(3)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "building recipe PASS: one 8+1 shaped recipe per variant family crafts "
        "12 and consumes the ingredients, and both wrong-ingredient controls stay empty"
    )


if __name__ == "__main__":
    main()
