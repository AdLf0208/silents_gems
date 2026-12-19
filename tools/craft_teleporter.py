#!/usr/bin/env python3
"""Craft the Silent's Gems teleporter recipes in a real crafting table.

Called by `tools/e2e.sh` with the open game's control socket. Uses the
harness's crafting grid (`ctl screen`: slots 100-108 row-major, result 200)
and asserts the recipe the pack jar writes for every gem
(`GemsRecipeProvider:132-134`, `data/silentgems/recipe/<gem>_redstone_teleporter.json`):

    <gem>_teleporter + #c:dusts/redstone -> <gem>_redstone_teleporter

1. ruby: one ruby teleporter and one redstone make one
   `silentgems:ruby_redstone_teleporter`, the stack reaches the inventory and
   both ingredients are consumed;
2. the wrong-ingredient control (a teleporter and a stick) leaves the result
   empty.

The plain `<gem>_teleporter` recipe needs `silentgems:chaos_essence_block`,
which the deferred material line does not register yet, so it is not carried
and not crafted here.

The table is replaced before every case, so a failed/untaken result cannot
leak into the next grid. Exits 1 with the observed result on the first
mismatch.
"""
import json
import subprocess
import sys

# The 3x3 grid, row-major: the shapeless pair's slots.
FIRST = 100
SECOND = 101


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

    craft(
        "ruby redstone teleporter",
        [("silentgems:ruby_teleporter", 1), ("minecraft:redstone", 1)],
        [
            ("silentgems:ruby_teleporter", [FIRST]),
            ("minecraft:redstone", [SECOND]),
        ],
        "silentgems:ruby_redstone_teleporter",
        1,
        ["silentgems:ruby_teleporter", "minecraft:redstone"],
    )

    empty_control(
        "teleporter + 1 stick",
        [("silentgems:ruby_teleporter", 1), ("minecraft:stick", 1)],
        [
            ("silentgems:ruby_teleporter", [FIRST]),
            ("minecraft:stick", [SECOND]),
        ],
    )

    run("close")
    wait(3)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "teleporter recipe PASS: a ruby teleporter + redstone crafts the redstone "
        "teleporter with both ingredients consumed, and the stick control stays empty"
    )


if __name__ == "__main__":
    main()
