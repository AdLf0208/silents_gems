#!/usr/bin/env python3
"""Craft the Silent's Gems sparkling bone meal recipe in a real crafting table.

Called by `tools/e2e.sh` with the open game's control socket. Uses the
harness's crafting grid (`ctl screen`: grid slots 100-108 row-major, result
200) and asserts the recipe the jar and the 5.2.0 generated tree write
(`data/silentgems/recipe/sparkling_bone_meal.json`):

    one gem of `#silentgems:gems` + three `minecraft:bone_meal`
        -> 8 `silentgems:sparkling_bone_meal`   (shapeless)

1. ruby + three bone meal: the result is **8** sparkling bone meal, it reaches
   the inventory and every ingredient is consumed;
2. the wrong-ingredient control (a stick instead of the gem) leaves the
   result empty, so the `#silentgems:gems` ingredient is what matches.

The table is replaced before every case, so a failed/untaken result cannot
leak into the next grid. Exits 1 with the observed result on the first
mismatch.
"""
import json
import subprocess
import sys

# The first grid slot: the recipe is shapeless, the rest follow it.
SLOT = 100
# The result slot of a crafting menu at this pin.
RESULT = 200
# Where the crafted stack is put down (a hotbar slot of the player inventory).
INVENTORY = 9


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
        """The player-inventory slot holding `item` (never a grid slot)."""
        for slot in slots():
            if slot.get("item") == item and slot["slot"] < SLOT:
                return slot["slot"]
        raise SystemExit(f"missing ingredient {item} in the inventory")

    def result():
        stack = [s for s in slots() if s["slot"] == RESULT]
        if not stack or not stack[0].get("item"):
            return None
        return stack[0]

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
        run("command", f"tp @s {float(x) - 0.5} {y} {float(z) + 0.5}")
        wait(3)
        run("command", "clear @s")
        for item, count in items:
            run("give", item, str(count))
        wait(3)
        run("interact", x, y, z)
        wait(5)

    def put(slot, item):
        """One item of `item` from the inventory into grid `slot`."""
        source = find(item)
        run("click-slot", str(source))
        wait(1)
        run("click-slot", str(slot), "right")
        wait(1)
        run("click-slot", str(source))
        wait(1)

    def fill(items):
        slot = SLOT
        for item, count in items:
            for _ in range(count):
                put(slot, item)
                slot += 1

    failures = []

    def counts():
        return run("inventory")["counts"]

    def take():
        run("click-slot", str(RESULT))
        wait(4)
        run("click-slot", str(INVENTORY))
        wait(3)
        return counts()

    def craft(label, items, want_item, want_count):
        setup(items)
        fill(items)
        got = result()
        print(f"{label} ->", json.dumps(got))
        if not got or got.get("item") != want_item or got.get("count") != want_count:
            failures.append(f"{label}: expected {want_count} {want_item}, got {got}")
            return
        left = take()
        if left.get(want_item, 0) < want_count:
            failures.append(f"{label}: {want_item} reached the inventory as {left.get(want_item, 0)}")
        for item, _ in items:
            if left.get(item, 0) != 0:
                failures.append(f"{label}: {item} was not consumed ({left.get(item)})")

    def empty_control(label, items):
        setup(items)
        fill(items)
        got = result()
        print(f"{label} ->", json.dumps(got))
        if got is not None:
            failures.append(f"{label}: control crafted {got['item']}")

    craft(
        "ruby + 3 bone meal",
        [("silentgems:ruby", 1), ("minecraft:bone_meal", 3)],
        "silentgems:sparkling_bone_meal",
        8,
    )
    empty_control(
        "a stick instead of the gem",
        [("minecraft:stick", 1), ("minecraft:bone_meal", 3)],
    )

    run("close")
    wait(3)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "sparkling bone meal recipe PASS: a ruby + 3 bone meal crafts 8 sparkling "
        "bone meal and consumes every ingredient, and the stick control stays empty"
    )


if __name__ == "__main__":
    main()
