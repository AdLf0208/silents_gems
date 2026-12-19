#!/usr/bin/env python3
"""Craft the Silent's Gems glowrose-to-dye recipes in a real crafting table.

Called by `tools/e2e.sh` with the open game's control socket. Uses the
harness's crafting grid (`ctl screen`: slots 100-108 row-major, result 200)
and asserts the recipe the pack jar writes for every gem
(`GemsRecipeProvider:151-171`, `data/silentgems/recipe/<dye>_from_<gem>_glowrose.json`):

    one glowrose of `#silentgems:glowroses/<gem>` -> one dye

1. ruby: one ruby glowrose makes **1** `minecraft:red_dye`, the stack reaches
   the inventory and the glowrose is consumed;
2. opal: a second gem makes its own dye (`minecraft:white_dye`), so the
   recipe matches `#silentgems:glowroses/<gem>` rather than one id;
3. the wrong-ingredient control (a stick) leaves the result empty.

The table is replaced before every case, so a failed/untaken result cannot
leak into the next grid. Exits 1 with the observed result on the first
mismatch.
"""
import json
import subprocess
import sys

# Any one grid slot: the recipe is shapeless.
SLOT = 100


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

    def craft(label, item, want_item, want_count):
        setup([(item, 1)])
        slot = find(item)
        run("click-slot", str(slot))
        wait(1)
        run("click-slot", str(SLOT), "right")
        wait(1)
        run("click-slot", str(slot))
        wait(2)
        got = result()
        print(f"{label} ->", json.dumps(got))
        if not got or got.get("item") != want_item or got.get("count") != want_count:
            failures.append(f"{label}: expected {want_count} {want_item}, got {got}")
            return
        left = take()
        if left.get(want_item, 0) < want_count:
            failures.append(f"{label}: {want_item} reached the inventory as {left.get(want_item, 0)}")
        if left.get(item, 0) != 0:
            failures.append(f"{label}: {item} was not consumed ({left.get(item)})")

    def empty_control(label, item):
        setup([(item, 1)])
        slot = find(item)
        run("click-slot", str(slot))
        wait(1)
        run("click-slot", str(SLOT), "right")
        wait(1)
        run("click-slot", str(slot))
        wait(2)
        got = result()
        print(f"{label} ->", json.dumps(got))
        if got is not None:
            failures.append(f"{label}: control crafted {got['item']}")

    craft("ruby glowrose", "silentgems:ruby_glowrose", "minecraft:red_dye", 1)
    craft("opal glowrose", "silentgems:opal_glowrose", "minecraft:white_dye", 1)
    empty_control("one stick", "minecraft:stick")

    run("close")
    wait(3)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "glowrose recipe PASS: a ruby glowrose crafts its red dye and an opal one "
        "its white dye, both consumed, and the wrong-ingredient control stays empty"
    )


if __name__ == "__main__":
    main()
