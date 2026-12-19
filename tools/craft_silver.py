#!/usr/bin/env python3
"""Craft the Silent's Gems silver/chaos recipes in a real crafting table.

Called by `tools/e2e.sh` with the open game's control socket. Uses the
harness's crafting grid (`ctl screen`: slots 100-108 row-major, result 200)
and asserts the recipes the mod's generated data writes
(`GemsRecipeProvider.registerMetals`, `:121-149`, `:271-277`):

1. ruby teleporter: `igi/gcg/ e ` (gold ingots, `#c:gems/ruby`,
   `silentgems:chaos_essence_block`, `#c:ender_pearls`) -> 2
   `silentgems:ruby_teleporter` - the recipe slice 9 recorded
   `blocked(chaos_essence_block)`;
2. teleporter anchor: the same shape with `#c:ingots/silver` -> 4 anchors;
3. teleporter linker: `#` chaos essence over `/` silver rod -> 1 linker;
4. silver block compression: 9 silver ingots -> 1 silver block;
5. chaos essence compression: 9 chaos essences -> 1 chaos essence block;
6. silver rod: 2 silver ingots -> 4 rods;
7. reinforced silver rod: silver ingot + iron ingot + chaos essence -> 2;
8. the wrong-ingredient controls: a stick in place of the chaos essence block
   (teleporter) and in place of the chaos essence (linker) leave the result empty.

Every case replaces the table first, so a failed/untaken result cannot leak
into the next grid. Exits 1 with the observed result on the first mismatch.
"""
import json
import subprocess
import sys

# The 3x3 grid, row-major.
GRID = [100, 101, 102, 103, 104, 105, 106, 107, 108]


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
            failures.append(f"{label}: {want_item} reached the inventory as {left.get(want_item, 0)}")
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

    craft(
        "ruby teleporter",
        [
            ("minecraft:gold_ingot", 2),
            ("silentgems:ruby", 3),
            ("silentgems:chaos_essence_block", 1),
            ("minecraft:ender_pearl", 1),
        ],
        [
            ("minecraft:gold_ingot", [100, 102]),
            ("silentgems:ruby", [101, 103, 105]),
            ("silentgems:chaos_essence_block", [104]),
            ("minecraft:ender_pearl", [107]),
        ],
        "silentgems:ruby_teleporter",
        2,
        ["minecraft:gold_ingot", "silentgems:ruby", "silentgems:chaos_essence_block", "minecraft:ender_pearl"],
    )

    craft(
        "teleporter anchor",
        [
            ("minecraft:gold_ingot", 2),
            ("silentgems:silver_ingot", 3),
            ("silentgems:chaos_essence_block", 1),
            ("minecraft:ender_pearl", 1),
        ],
        [
            ("minecraft:gold_ingot", [100, 102]),
            ("silentgems:silver_ingot", [101, 103, 105]),
            ("silentgems:chaos_essence_block", [104]),
            ("minecraft:ender_pearl", [107]),
        ],
        "silentgems:teleporter_anchor",
        4,
        ["minecraft:gold_ingot", "silentgems:silver_ingot", "silentgems:chaos_essence_block", "minecraft:ender_pearl"],
    )

    craft(
        "teleporter linker",
        [("silentgems:chaos_essence", 1), ("silentgems:silver_rod", 1)],
        [("silentgems:chaos_essence", [100]), ("silentgems:silver_rod", [103])],
        "silentgems:teleporter_linker",
        1,
        ["silentgems:chaos_essence", "silentgems:silver_rod"],
    )

    craft(
        "silver block",
        [("silentgems:silver_ingot", 9)],
        [("silentgems:silver_ingot", GRID)],
        "silentgems:silver_block",
        1,
        ["silentgems:silver_ingot"],
    )

    craft(
        "chaos essence block",
        [("silentgems:chaos_essence", 9)],
        [("silentgems:chaos_essence", GRID)],
        "silentgems:chaos_essence_block",
        1,
        ["silentgems:chaos_essence"],
    )

    craft(
        "silver rod",
        [("silentgems:silver_ingot", 2)],
        [("silentgems:silver_ingot", [100, 103])],
        "silentgems:silver_rod",
        4,
        ["silentgems:silver_ingot"],
    )

    craft(
        "reinforced silver rod",
        [
            ("silentgems:silver_ingot", 1),
            ("minecraft:iron_ingot", 1),
            ("silentgems:chaos_essence", 1),
        ],
        [
            ("silentgems:silver_ingot", [100]),
            ("minecraft:iron_ingot", [103]),
            ("silentgems:chaos_essence", [106]),
        ],
        "silentgems:reinforced_silver_rod",
        2,
        ["silentgems:silver_ingot", "minecraft:iron_ingot", "silentgems:chaos_essence"],
    )

    empty_control(
        "teleporter pattern + stick",
        [
            ("minecraft:gold_ingot", 2),
            ("silentgems:ruby", 3),
            ("minecraft:stick", 1),
            ("minecraft:ender_pearl", 1),
        ],
        [
            ("minecraft:gold_ingot", [100, 102]),
            ("silentgems:ruby", [101, 103, 105]),
            ("minecraft:stick", [104]),
            ("minecraft:ender_pearl", [107]),
        ],
    )

    empty_control(
        "linker pattern + stick",
        [("minecraft:stick", 1), ("silentgems:silver_rod", 1)],
        [("minecraft:stick", [100]), ("silentgems:silver_rod", [103])],
    )

    run("close")
    wait(3)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "silver recipe PASS: the ruby teleporter (2), anchor (4) and linker craft "
        "with their ingredients consumed, the silver/chaos compression and rod "
        "recipes craft, and the wrong-ingredient controls stay empty"
    )


if __name__ == "__main__":
    main()
