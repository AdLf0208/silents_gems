#!/usr/bin/env python3
"""Craft the Silent's Gems gem-glass recipes in a real crafting table.

Called by `tools/e2e.sh` with the open game's control socket. Uses the
harness's crafting grid (`ctl screen`: slots 100-108 row-major, result 200)
and asserts the recipe the pack jar writes for every gem
(`GemsRecipeProvider:96-103`, `data/silentgems/recipe/<gem>_glass.json`):

    ###
    #o#     # = #c:glass_blocks/colorless (8), o = #c:gems/<gem> (1)
    ###     -> 12 <gem>_glass

1. ruby: eight glass and one ruby make **12** `silentgems:ruby_glass`, the
   stack reaches the inventory and all nine ingredients are consumed;
2. opal: a second gem makes its own glass, so the recipe matches
   `#c:gems/<gem>` rather than one hand-written id;
3. the wrong-ingredient control (eight glass and one stick) leaves the
   result empty.

The table is replaced before every case, so a failed/untaken result cannot
leak into the next grid. Exits 1 with the observed result on the first
mismatch.
"""
import json
import subprocess
import sys

# The 3x3 grid, row-major: the shaped glass recipe's #/o positions.
RING = [100, 101, 102, 103, 105, 106, 107, 108]
CENTRE = 104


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
        "ruby glass",
        [("minecraft:glass", 8), ("silentgems:ruby", 1)],
        [
            ("minecraft:glass", RING),
            ("silentgems:ruby", [CENTRE]),
        ],
        "silentgems:ruby_glass",
        12,
        ["minecraft:glass", "silentgems:ruby"],
    )

    craft(
        "opal glass",
        [("minecraft:glass", 8), ("silentgems:opal", 1)],
        [
            ("minecraft:glass", RING),
            ("silentgems:opal", [CENTRE]),
        ],
        "silentgems:opal_glass",
        12,
        ["silentgems:opal"],
    )

    empty_control(
        "8 glass + 1 stick",
        [("minecraft:glass", 8), ("minecraft:stick", 1)],
        [
            ("minecraft:glass", RING),
            ("minecraft:stick", [CENTRE]),
        ],
    )

    run("close")
    wait(3)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "glass recipe PASS: 8 glass + 1 gem crafts 12 gem glass and consumes the "
        "ingredients for two gems, and the wrong-ingredient control stays empty"
    )


if __name__ == "__main__":
    main()
