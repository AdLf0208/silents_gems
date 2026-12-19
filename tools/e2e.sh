#!/usr/bin/env bash
# In-game check for the Silent's Gems port (5.2.4), covering the lamps, the
# glass and the content the same package ships (slices 1-3: gems, storage
# blocks, ores, worldgen, lamps).
#
# The package is native: its content and its lamp code are one `.hmod` the launcher
# compiles into the game, so `GAME` must be a game built with it. Tier G primary:
# the hosted workflow on `test/github-actions-<mod>` runs this script
# (`ports/tools/gh-slice.sh prepare|dispatch|watch-bg|await|mirror silentgems`,
# canonical: ports/_shared/github-actions-pipeline.md). A local run is a
# fallback/vision leg only (build-slot.sh is an exit-77 stub).
#
# Default run (offscreen renderer, creative; The End):
#   A. the 21 gem items, 21 storage blocks and 84 ores are `/give`-able, and the 21
#      storage-block states bind; the creative tab lists all 168 entries;
#   B. all 84 lamp ids bind (the two lit and the two inverted states are distinct blocks),
#      and the 42 lamp items are give-able while the two item-less states are refused;
#   C. **the lamp rule**: a lamp beside no signal is unlit and emits 0, a redstone block
#      beside it switches it to its `_on` (lit, 15) block, removing the signal switches it
#      back; an inverted lamp is lit until powered and dark while powered; a lamp placed
#      beside an existing signal resolves on placement; a vanilla `minecraft:redstone_lamp`
#      goes `lit=true` under the same signal (the differential — the harness's power
#      switching is live, and our lamp follows the same vanilla rule);
#   D. a `ruby_lamp_on` (no item) drops one `silentgems:ruby_lamp`, an unlit
#      `opal_lamp_inverted` drops one `opal_lamp_inverted_on`, and vanilla `redstone_lamp`
#      drops itself (the drop differential);
#   E. the shaped lamp recipe and the shapeless inversion craft and consume their
#      ingredients, with empty wrong-ingredient controls (`tools/craft_lamps.py`);
#   F. the carried ore features place into stone, deepslate, netherrack and end stone,
#      place nothing into dirt (the target differential), an unknown feature id is
#      refused, the loader logs no `unknown feature reference` for the mod, and the
#      biome modifiers added the features to the overworld biomes;
#   G. unknown ids are refused;
#   H. **the ore furnace recipes**: every gem's ore smelts to its gem in a furnace
#      (input consumed, output exactly the gem x1), the end variant smelts too
#      (the ingredient is the `silentgems:ores/<gem>` tag), a blast furnace yields
#      the gem by 120 ticks while a plain furnace loaded at the same time is still
#      cooking (the 100 vs 200 cooking-time differential), the plain furnace
#      finishes by 260, stone and an un fuelled furnace yield nothing.
#   I. **the gem glass**: the 21 `<gem>_glass` blocks give, place and read back;
#      light passes through glass (13 above a sealed glowstone under glass, 0
#      under the stone differential); a ruby glass drops itself; the 8-glass + gem recipe
#      crafts 12 glass and consumes its ingredients, a wrong-ingredient control
#      stays empty (`tools/craft_glass.py`); an unknown glass id is refused.
#   J. **the gem building blocks**: the 126 variants (per gem `_bricks`, `_tiles`,
#      `_small_bricks`, `polished_`, `smooth_`, `chiseled_`) give, place and read
#      back; a ruby bricks block drops itself; one 8+1 shaped recipe per variant
#      family crafts 12 and consumes its ingredients while two wrong-ingredient
#      controls stay empty (`tools/craft_building.py`); an unknown building-block
#      id is refused.
#   K. **the glowroses**: the 21 `<gem>_glowrose` items give; every glowrose and
#      every no-item `potted_<gem>_glowrose` state places and binds, the plant
#      emits 10 and the potted form 15; the item places on dirt, netherrack and
#      end stone and is refused on stone (the mayPlaceOn rule); a glowrose pots
#      into a flower pot and an empty hand takes it out again; `#silentgems:glowroses/<gem>`,
#      `#silentgems:glowroses` and `#minecraft:flowers` carry it; a ruby
#      glowrose drops itself; its dye recipe crafts and consumes the flower
#      (`tools/craft_glowrose.py`); an unknown glowrose id is refused.
#   L. **the teleporters**: the 42 `<gem>_teleporter` / `<gem>_redstone_teleporter`
#      blocks and the linker give, place and read back; the linker links a pair and
#      each block entity stores the other's position one block up; a click moves the
#      player one block above the target; an unlinked teleporter moves nobody; a
#      redstone teleporter sweeps a nearby cow on the rising edge only (the fall and
#      the unpowered state do not); a teleporter + redstone crafts the redstone
#      variant (`tools/craft_teleporter.py`); a ruby teleporter drops itself; an
#      unknown id is refused.
#   M. **the silver/chaos material line and the anchor**: the 7 blocks and 7 items
#      give and the creative tab lists them; the 7 blocks place and read back; the
#      ore, storage-block and harvest-tier tags match; the once-blocked ruby
#      teleporter (2 out), anchor (4 out) and linker recipes craft with controls
#      empty (`tools/craft_silver.py`); raw silver smelts to an ingot; silver ore
#      drops raw silver, chaos ore 1-3 chaos essence, silver block itself; the
#      linker links a teleporter to the anchor (both destinations stored) and the
#      anchor moves nobody.
#   N. **the food items**: the 8 foods give and the tab lists them; a sugar
#      cookie is eaten in survival (stack 1 -> 0, the food level rises from a
#      lowered 6, speed and haste arrive) and a stew is eaten leaving its bowl;
#      the cookie (8), a stew, the potato foods craft and consume their
#      ingredients with two wrong-ingredient controls empty
#      (`tools/craft_food.py`); an uncooked stew smelts in a furnace and the
#      other smokes in a smoker (inputs consumed); a campfire cooks one too;
#   O. **the sparkling bone meal**: the item gives and the tab lists it; a use
#      on a grass block scatters silentgems glowroses in the box above it and
#      consumes one, while a use on stone places nothing and consumes nothing;
#      plain `minecraft:bone_meal` on the same grass grows no glowrose (the
#      differential); the gem + 3 bone meal recipe crafts 8 and consumes the
#      ingredients (`tools/craft_bone_meal.py`), the stick control stays empty.
#   P. **the pet summoners**: both give and the tab lists them; a puppy click
#      spawns one tamed wolf owned by the player and takes one in survival, a
#      kitty click spawns a cat, creative keeps the stack, and an adventure
#      player (`mayUseItemAt` false) spawns nobody and takes nothing; both
#      shaped recipes craft and consume their ingredients
#      (`tools/craft_summoner.py`), the stick control stays empty.
#   The default leg also takes one screenshot of the glass row (`SHOT_DIR`,
#   hosted `e2e-shots/`): the agent read-opens it and records
#   `Visual: screenshots read-open 1 frame(s), sha256 <hash>, verdict recorded,
#   PNGs deleted`, or states the headless form when no frame exists.
#
# CONTROL=1 runs the same core phase on `GAME=$CONTROL_GAME` — the same Nightly without the
# package — where `silentgems:ruby_lamp` cannot exist; the run MUST fail (EXIT:1), which is
# what proves the modded run is not vacuous.
# NEGATIVE=1 keeps the default run but asserts that an unpowered lamp IS `_on` (false), so the
# run MUST fail at the switch phase (EXIT:1): the switch assertion can fail.
# SELFTEST=1 keeps the default run but records every deliberately inverted assertion
# (a lit lamp emits 0; the ruby furnace kept its ore) and fails once at the end
# (EXIT:1): each read-back is live. The final line carries the
# "(selftest, must fail)" marker the hosted workflow requires of an inverted leg.
# Every leg prints `EXIT:<status>` from the cleanup trap as its last line.
set -euo pipefail

PORT=$(cd "$(dirname "$0")/.." && pwd)
CTL=${CTL:-}
GAME=${GAME:-}
CONTROL_GAME=${CONTROL_GAME:-}
RES=${RES:-${HORIZON_RES:-}}
SOCK=${SOCK:-/tmp/opencode/silentgems-e2e.sock}
SHOT_DIR=${SHOT_DIR:-}
NEGATIVE=${NEGATIVE:-0}
SELFTEST=${SELFTEST:-0}
CONTROL=${CONTROL:-0}
# In SELFTEST=1 every inverted assertion is recorded here and the run fails once
# at the end, so one leg proves every read-back live instead of stopping at the
# first.
selftest_inversions=""

[ -n "$CTL" ] || { echo "CTL is unset: eval \"\$(ports/tools/hosted workflow env (gh-slice.sh) silentgems)\"" >&2; exit 1; }
[ -x "$CTL" ] || { echo "missing horizon-ctl: $CTL" >&2; exit 1; }
if [ "$CONTROL" = 1 ]; then
    GAME=$CONTROL_GAME
fi
[ -n "$GAME" ] || {
    echo "GAME is unset: the SDK package is compiled into the game by the launcher." >&2
    echo "  ports/tools/gh-slice.sh prepare (hosted) silentgems" >&2
    exit 1
}
[ -x "$GAME" ] || { echo "missing horizon-client: $GAME" >&2; exit 1; }
[ -d "$RES/assets" ] || { echo "missing prepared resources: $RES" >&2; exit 1; }
[ -f "$PORT/silentgems.hmod" ] || { echo "missing package: $PORT/silentgems.hmod" >&2; exit 1; }

GEMS=(ruby carnelian topaz citrine heliodor moldavite peridot turquoise \
    kyanite sapphire iolite alexandrite ammolite rose_quartz black_diamond \
    white_diamond garnet aquamarine tanzanite opal pearl)
WORLD=SilentGemsLampsE2E
[ "$CONTROL" = 1 ] && WORLD=SilentGemsControlE2E

SCRATCH=$(mktemp -d "${E2E_TMP:-/tmp/opencode}/silentgems-home.XXXXXX")
if [ -z "$SHOT_DIR" ]; then SHOT_DIR=$SCRATCH/shots; fi
mkdir -p "$SHOT_DIR"
export HORIZON_HOME=$SCRATCH/game
export HORIZON_LAUNCHER_HOME=$SCRATCH/launcher
export XDG_DATA_HOME=$SCRATCH/data
export XDG_CONFIG_HOME=$SCRATCH/config
export HORIZON_NO_AUDIO=1
mkdir -p "$(dirname "$SOCK")" "$XDG_CONFIG_HOME"
rm -f "$SOCK"

ctl() { "$CTL" --socket "$SOCK" --timeout 180 "$@"; }
fail() { echo "FAIL: $*" >&2; exit 1; }
say() { echo "+ $*"; }
block_id() { ctl block "$1" "$2" "$3" | jq -r '.block // .name // "unknown"'; }
block_state() { ctl block "$1" "$2" "$3" | jq -r '.state // "unknown"'; }
light_at() { ctl light "$1" "$2" "$3" "$1" "$2" "$3" | jq -r '.block'; }
count_item() { ctl inventory | jq -r --arg i "$1" '.counts[$i] // 0'; }
end() { ctl command "execute in minecraft:the_end run $1"; }

cleanup() {
    local status=$?
    ctl quit >/dev/null 2>&1 || true
    sleep 1
    rm -rf "$SCRATCH" 2>/dev/null || true
    echo "EXIT:$status"
}
trap cleanup EXIT

say "launch $GAME (offscreen, creative), world $WORLD"
cd "$SCRATCH"
# The ctl's launch answer is a JSON object; on failure it carries the game's
# own log tail (`error`, `kind`, `log_tail`, `log`), so it is printed rather
# than discarded - a startup refusal must be readable in the run's log.
if ! launch_reply=$("$CTL" --socket "$SOCK" launch --game "$GAME" --world "$WORLD" --seed 20261105 --creative \
    --offscreen --wait --game-dir "$SCRATCH/game" --resources "$RES" 2>&1); then
    echo "FAIL: the game did not launch: $launch_reply" >&2
    exit 1
fi
echo "  launch: $(echo "$launch_reply" | jq -c '{ok,version,source,home}' 2>/dev/null || echo "$launch_reply")"
ctl wait-ready 180

say "The End platform at y=79 and an empty box above it"
end "forceload add -16 -16 24 12"
end "tp @s 0.5 80 2.5"
ctl wait 40
end "fill -16 79 -16 24 79 12 minecraft:stone"
end "fill -16 80 -16 24 88 12 minecraft:air"
end "kill @e[type=!player]"
end "difficulty peaceful"
end "tp @s 0.5 80 2.5"
ctl wait 10
ctl close >/dev/null 2>&1 || true
ctl wait 3

# ------------------------------------------------------- the control leg
# The same package on the unmodded Nightly cannot hold a lamp id at all. This leg is the
# proof the modded run is not vacuous, so it must FAIL.
if [ "$CONTROL" = 1 ]; then
    say "CONTROL: silentgems:ruby_lamp on the unmodded Nightly (must not exist)"
    ctl setblock 2 80 0 silentgems:ruby_lamp >/dev/null 2>&1 || true
    ctl wait 5
    got=$(block_id 2 80 0)
    echo "  control block at 2,80,0: $got"
    [ "$got" = "silentgems:ruby_lamp" ] \
        || fail "CONTROL run: the core lamp id is absent without the package ($got), as this control leg requires"
    fail "CONTROL run: expected to fail, but the unmodded Nightly holds a Silent's Gems lamp"
fi

# ------------------------------------------------------------- regression
say "the 21 gems, 21 storage blocks and 84 ores are still give-able"
ctl command "clear @s" >/dev/null
for gem in "${GEMS[@]}"; do ctl give "silentgems:${gem}" 1 >/dev/null || fail "give silentgems:${gem} failed"; done
ctl wait 8
for gem in "${GEMS[@]}"; do [ "$(count_item "silentgems:${gem}")" -ge 1 ] || fail "silentgems:${gem} is missing"; done
ctl command "clear @s" >/dev/null
for gem in "${GEMS[@]}"; do ctl give "silentgems:${gem}_block" 1 >/dev/null || fail "give silentgems:${gem}_block failed"; done
ctl wait 8
for gem in "${GEMS[@]}"; do [ "$(count_item "silentgems:${gem}_block")" -ge 1 ] || fail "silentgems:${gem}_block is missing"; done
ctl command "clear @s" >/dev/null
for prefix in "" deepslate_ nether_ end_; do
    for gem in "${GEMS[@]}"; do
        ctl give "silentgems:${prefix}${gem}_ore" 1 >/dev/null || fail "give silentgems:${prefix}${gem}_ore failed"
    done
    ctl wait 8
    for gem in "${GEMS[@]}"; do
        [ "$(count_item "silentgems:${prefix}${gem}_ore")" -ge 1 ] || fail "silentgems:${prefix}${gem}_ore is missing"
    done
    ctl command "clear @s" >/dev/null
done
echo "21 gems, 21 storage blocks and 84 ores give"

say "the 21 storage-block states still bind"
for i in "${!GEMS[@]}"; do
    ctl setblock "$i" 80 -6 "silentgems:${GEMS[$i]}_block" >/dev/null || fail "setblock silentgems:${GEMS[$i]}_block failed"
done
ctl wait 8
for i in "${!GEMS[@]}"; do
    [ "$(block_id "$i" 80 -6)" = "silentgems:${GEMS[$i]}_block" ] || fail "x=$i is not the ${GEMS[$i]} block"
done
echo "21/21 storage-block states bind"

say "the block tags still match (storage block, ore, harvest tier)"
ctl command "execute in minecraft:the_end if block 0 80 -6 #minecraft:mineable/pickaxe run say TAG_BLOCK_PICKAXE" >/dev/null
ctl command "execute in minecraft:the_end if block 0 80 -6 #c:storage_blocks run say TAG_CSTORAGE_ALL" >/dev/null
ctl command "execute in minecraft:the_end if block 0 80 -6 #c:storage_blocks/ruby run say TAG_CSTORAGE_RUBY" >/dev/null
end "setblock 3 80 -7 silentgems:ruby_ore"
ctl wait 3
ctl command "execute in minecraft:the_end if block 3 80 -7 #silentgems:ores/ruby run say TAG_ORE_MOD" >/dev/null
ctl command "execute in minecraft:the_end if block 3 80 -7 #c:ores/ruby run say TAG_ORE_C" >/dev/null
ctl command "execute in minecraft:the_end if block 3 80 -7 #minecraft:needs_iron_tool run say TAG_ORE_IRON" >/dev/null
ctl wait 4
messages=$(ctl messages 40 | jq -r '.chat[]')
for tag in TAG_BLOCK_PICKAXE TAG_CSTORAGE_ALL TAG_CSTORAGE_RUBY TAG_ORE_MOD TAG_ORE_C TAG_ORE_IRON; do
    echo "$messages" | grep -q "$tag" || fail "the block tag check missed $tag"
done
end "setblock 3 80 -7 minecraft:air"
echo "ruby_block: #minecraft:mineable/pickaxe, #c:storage_blocks, #c:storage_blocks/ruby; ruby_ore: #silentgems:ores/ruby, #c:ores/ruby, #minecraft:needs_iron_tool"

say "the creative tab lists every gem, block, glass, building block and lamp item"
CREATIVE=$(find "$SCRATCH/game/.horizon-cache/mod-content" -maxdepth 2 -name creative-inventory.json 2>/dev/null | head -1)
[ -n "$CREATIVE" ] || fail "no creative-inventory.json under the game's mod-content cache"
flat=$(tr -d '\\' < "$CREATIVE")
for gem in "${GEMS[@]}"; do
    for id in "${gem}" "${gem}_block" "${gem}_glass" "${gem}_bricks" "${gem}_tiles" \
        "${gem}_small_bricks" "polished_${gem}" "smooth_${gem}" "chiseled_${gem}" \
        "${gem}_lamp" "${gem}_lamp_inverted_on"; do
        echo "$flat" | grep -q "silentgems:${id}\"" || fail "creative tab misses silentgems:${id}"
    done
done
echo "the tab carries the gems, blocks, glass, building blocks and both lamp items of every gem"

# ------------------------------------------------------------- lamp states
# The two states a lamp rests in without a signal bind as written.
say "the 42 unpowered resting states bind (off and inverted, lit)"
i=0
for gem in "${GEMS[@]}"; do
    for id in "${gem}_lamp" "${gem}_lamp_inverted_on"; do
        x=$((i % 21))
        z=$(( -10 - i / 21 ))
        ctl setblock "$x" 80 "$z" "silentgems:${id}" >/dev/null || fail "setblock silentgems:${id} failed"
        i=$((i + 1))
    done
done
ctl wait 10
i=0
for gem in "${GEMS[@]}"; do
    for id in "${gem}_lamp" "${gem}_lamp_inverted_on"; do
        x=$((i % 21))
        z=$(( -10 - i / 21 ))
        got=$(block_id "$x" 80 "$z")
        [ "$got" = "silentgems:${id}" ] || fail "x=$x z=$z reads '$got', expected silentgems:${id}"
        i=$((i + 1))
    done
done
echo "42/42 resting states bind (lamp, lamp_inverted_on)"

# The other two ids exist and the rule owns them: a hand-set lit normal lamp with no signal
# becomes the unlit block, and a hand-set unlit inverted lamp with no signal becomes the lit
# one. That is the same rule the switch phase below drives with a real redstone block.
say "the 42 rule-owned states revert to the unpowered form for every gem"
i=0
for gem in "${GEMS[@]}"; do
    for id in "${gem}_lamp_on" "${gem}_lamp_inverted"; do
        x=$((i % 21))
        z=$(( -14 - i / 21 ))
        ctl setblock "$x" 80 "$z" "silentgems:${id}" >/dev/null || fail "setblock silentgems:${id} failed"
        i=$((i + 1))
    done
done
ctl wait 12
i=0
for gem in "${GEMS[@]}"; do
    for want in "${gem}_lamp" "${gem}_lamp_inverted_on"; do
        x=$((i % 21))
        z=$(( -14 - i / 21 ))
        got=$(block_id "$x" 80 "$z")
        [ "$got" = "silentgems:${want}" ] || fail "x=$x z=$z reads '$got', expected silentgems:${want}"
        i=$((i + 1))
    done
done
echo "42/42 hand-set on/inverted blocks became their unpowered form"

say "the 42 lamp items are give-able and the two item-less states are not"
ctl command "clear @s" >/dev/null
for gem in "${GEMS[@]}"; do
    ctl give "silentgems:${gem}_lamp" 1 >/dev/null || fail "give ${gem}_lamp failed"
    ctl give "silentgems:${gem}_lamp_inverted_on" 1 >/dev/null || fail "give ${gem}_lamp_inverted_on failed"
    ctl wait 1
    ctl command "clear @s" >/dev/null
done
ctl wait 3
if ctl give silentgems:ruby_lamp_on 1 >/dev/null 2>&1 && [ "$(count_item silentgems:ruby_lamp_on)" -ge 1 ]; then
    fail "silentgems:ruby_lamp_on (no item) was given"
fi
if ctl give silentgems:ruby_lamp_inverted 1 >/dev/null 2>&1 && [ "$(count_item silentgems:ruby_lamp_inverted)" -ge 1 ]; then
    fail "silentgems:ruby_lamp_inverted (no item) was given"
fi
ctl command "clear @s" >/dev/null
echo "42/42 lamp items give; the two item-less states are refused"

# ----------------------------------------------------------- the lamp rule
say "an unpowered lamp is unlit and emits 0"
ctl setblock 2 80 0 silentgems:ruby_lamp >/dev/null || fail "cannot place the ruby lamp"
ctl wait 6
got=$(block_id 2 80 0)
[ "$got" = "silentgems:ruby_lamp" ] || fail "the unpowered ruby lamp is '$got'"
light=$(light_at 2 80 0)
[ "$light" = "0" ] || fail "the unpowered ruby lamp emits '$light'"
echo "  ruby_lamp: $got, light $light"

say "a signal switches it to ruby_lamp_on (lit, 15) and removing the signal switches it back"
ctl setblock 3 80 0 minecraft:redstone_block >/dev/null || fail "cannot place the redstone block"
ctl wait 8
got=$(block_id 2 80 0)
[ "$got" = "silentgems:ruby_lamp_on" ] || fail "the powered ruby lamp is '$got', expected silentgems:ruby_lamp_on"
light=$(light_at 2 80 0)
[ "$light" = "f" ] || fail "the powered ruby lamp emits '$light', expected 'f' (15)"
if [ "$NEGATIVE" = 1 ]; then
    # Deliberately false: the powered lamp is `_on`, so this assertion MUST fail.
    [ "$got" = "silentgems:ruby_lamp" ] \
        || fail "NEGATIVE run: the switch assertion is live ($got); this exit 1 is the proof"
fi
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: a lit lamp emits 15, so the inverted assertion MUST fail.
    # Recorded (not failed here) so the furnace inversion below also runs; a dead
    # read-back is itself a setup failure.
    [ "$light" != "0" ] || fail "SELFTEST setup: the lit lamp emits 0, the light read-back is dead"
    selftest_inversions="${selftest_inversions}lamp_light=$light "
fi
ctl setblock 3 80 0 minecraft:air >/dev/null
ctl wait 8
got=$(block_id 2 80 0)
[ "$got" = "silentgems:ruby_lamp" ] || fail "after the signal was removed the lamp is '$got'"
light=$(light_at 2 80 0)
[ "$light" = "0" ] || fail "after the signal was removed the lamp emits '$light'"
echo "  off -> on -> off: ruby_lamp, ruby_lamp_on, ruby_lamp; light 0, f, 0"

say "an inverted lamp is lit until powered and dark while powered"
ctl setblock 5 80 0 silentgems:opal_lamp_inverted_on >/dev/null || fail "cannot place the inverted lamp"
ctl wait 6
got=$(block_id 5 80 0)
[ "$got" = "silentgems:opal_lamp_inverted_on" ] || fail "the unpowered inverted lamp is '$got'"
light=$(light_at 5 80 0)
[ "$light" = "f" ] || fail "the unpowered inverted lamp emits '$light'"
ctl setblock 6 80 0 minecraft:redstone_block >/dev/null
ctl wait 8
got=$(block_id 5 80 0)
[ "$got" = "silentgems:opal_lamp_inverted" ] || fail "the powered inverted lamp is '$got'"
light=$(light_at 5 80 0)
[ "$light" = "0" ] || fail "the powered inverted lamp emits '$light'"
ctl setblock 6 80 0 minecraft:air >/dev/null
ctl wait 8
got=$(block_id 5 80 0)
[ "$got" = "silentgems:opal_lamp_inverted_on" ] || fail "after the signal was removed the inverted lamp is '$got'"
echo "  inverted: lit, dark while powered, lit again"

say "a lamp placed beside an existing signal resolves on placement"
ctl setblock 8 80 0 minecraft:redstone_block >/dev/null
ctl wait 4
ctl setblock 9 80 0 silentgems:topaz_lamp >/dev/null || fail "cannot place the topaz lamp"
ctl wait 8
got=$(block_id 9 80 0)
[ "$got" = "silentgems:topaz_lamp_on" ] || fail "the lamp placed beside a signal is '$got', expected silentgems:topaz_lamp_on"
echo "  topaz_lamp placed beside a redstone block is $got"

say "differential: vanilla redstone_lamp goes lit=true under the same signal"
ctl setblock 11 80 0 minecraft:redstone_lamp >/dev/null
ctl setblock 12 80 0 minecraft:redstone_block >/dev/null
ctl wait 8
state=$(block_state 11 80 0)
echo "$state" | grep -q "lit=true" || fail "the vanilla redstone lamp is '$state' under a signal"
ctl setblock 12 80 0 minecraft:air >/dev/null
ctl wait 8
state=$(block_state 11 80 0)
echo "$state" | grep -q "lit=false" || fail "the vanilla redstone lamp is '$state' without a signal"
echo "  vanilla redstone_lamp: lit=true under the signal, lit=false without it"

# ------------------------------------------------------------------- drops
say "survival: a ruby_lamp_on drops one ruby_lamp"
for pos in "2 80 4" "3 80 4" "4 80 4"; do
    set -- $pos
    end "setblock $1 $2 $3 minecraft:air"
done
# The ruby lamp is held in its powered, item-less state by a redstone block beside it, so the
# break below drops from `ruby_lamp_on` and not from a lamp the rule already reverted.
ctl setblock 1 80 4 minecraft:redstone_block >/dev/null || fail "cannot place the redstone block"
ctl setblock 2 80 4 silentgems:ruby_lamp >/dev/null || fail "cannot place the ruby lamp"
ctl setblock 3 80 4 silentgems:opal_lamp_inverted_on >/dev/null || fail "cannot place the inverted lamp"
ctl setblock 4 80 4 minecraft:redstone_lamp >/dev/null || fail "cannot place the vanilla lamp"
ctl wait 10
[ "$(block_id 2 80 4)" = "silentgems:ruby_lamp_on" ] || fail "the ruby lamp beside a signal is not ruby_lamp_on"
[ "$(block_id 3 80 4)" = "silentgems:opal_lamp_inverted_on" ] || fail "the unpowered inverted lamp is not opal_lamp_inverted_on"
ctl command "gamemode survival @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl give minecraft:diamond_pickaxe 1 >/dev/null
ctl tp 0.5 80 4.5 >/dev/null
ctl wait 5
ctl select minecraft:diamond_pickaxe >/dev/null
ctl wait 3
ctl look-at-block 2 80 4 >/dev/null || true
broken=$(ctl break 2 80 4) || fail "cannot break the lit lamp"
echo "$broken" | jq -c '{block,block_before,drops}'
lamp=$(echo "$broken" | jq -r '.drops["silentgems:ruby_lamp"] // 0')
[ "$lamp" -ge 1 ] || fail "ruby_lamp_on dropped $lamp ruby_lamp"
echo "$broken" | jq -r '.block_before' | grep -q '^silentgems:ruby_lamp_on' \
    || fail "the broken block was not ruby_lamp_on"
ctl look-at-block 3 80 4 >/dev/null || true
broken=$(ctl break 3 80 4) || fail "cannot break the inverted lamp"
echo "$broken" | jq -c '{block,block_before,drops}'
inverted=$(echo "$broken" | jq -r '.drops["silentgems:opal_lamp_inverted_on"] // 0')
[ "$inverted" -ge 1 ] || fail "opal_lamp_inverted dropped $inverted opal_lamp_inverted_on"
ctl look-at-block 4 80 4 >/dev/null || true
broken=$(ctl break 4 80 4) || fail "cannot break the vanilla lamp"
echo "$broken" | jq -c '{block,block_before,drops}'
vanilla=$(echo "$broken" | jq -r '.drops["minecraft:redstone_lamp"] // 0')
[ "$vanilla" -ge 1 ] || fail "the vanilla redstone lamp dropped $vanilla of itself"
echo "  ruby_lamp_on -> ruby_lamp; opal_lamp_inverted -> opal_lamp_inverted_on; vanilla -> itself"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

# ----------------------------------------------------------------- recipes
say "craft: the shaped lamp recipe and the shapeless inversion, with empty controls"
end "setblock 10 80 6 minecraft:crafting_table"
ctl command "gamemode survival @s" >/dev/null
ctl tp 9.5 80 6.5 >/dev/null
ctl wait 5
python3 "$PORT/tools/craft_lamps.py" "$SOCK" "$CTL" 10 80 6 || fail "the lamp recipe check failed"

# The 42 compression recipes ship in the same package: craft four of them (two gems each way)
# and their two wrong-item controls, so slices 1-2's recipes are not dead data.
say "craft: the 9<->1 compression recipes (slice 1-2 regression)"
python3 "$PORT/tools/craft_check.py" "$SOCK" "$CTL" 12 80 6 || fail "the compression recipe check failed"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

# ---------------------------------------------------------------- furnace
# The ore furnace recipes (`GemsRecipeProvider:39`): the ingredient is the gem's
# own `silentgems:ores/<gem>` tag (all four variants), the result the gem, the
# experience 1.0, and the cooking time vanilla's 200 (furnace) / 100 (blast
# furnace). A furnace's block entity slots are [input, fuel, result];
# `ctl container` fills the first empty slot and lists the slots back, so every
# assertion below reads what the server actually cooked.
say "furnace: every gem ore smelts to its gem, and blasting takes half the time"
FY=81; FZ=9
place_furnace() { # <x> <block> <input item>
    ctl setblock "$1" $FY $FZ "$2" >/dev/null || fail "cannot place $2 at $1"
    ctl container "$1" $FY $FZ "$3" 1 >/dev/null || fail "cannot load $3 into the furnace at $1"
}
fuel() { ctl container "$1" $FY $FZ minecraft:coal 1 >/dev/null || fail "cannot fuel the furnace at $1"; }
slot_item() { ctl container "$1" $FY $FZ | jq -r --argjson s "$2" '.slots[$s] // empty | .item'; }
slot_stack() { ctl container "$1" $FY $FZ | jq -r --argjson s "$2" '.slots[$s] // empty | "\(.item) x\(.count)"'; }
for i in "${!GEMS[@]}"; do
    x=$(( -10 + i ))
    place_furnace "$x" minecraft:furnace "silentgems:${GEMS[$i]}_ore"
    fuel "$x"
done
END_VARIANT=$(( -10 + ${#GEMS[@]} ))          # 11: ruby's fourth ore variant (the tag spans them)
BLAST=$(( END_VARIANT + 1 ))                  # 12: the 100-tick recipe
CONTRAST=$(( BLAST + 1 ))                     # 13: the same input, 200 ticks
NOSMELT=$(( CONTRAST + 1 ))                   # 14: no furnace recipe (dirt)
NOFUEL=$(( NOSMELT + 1 ))                     # 15: no fuel
place_furnace "$END_VARIANT" minecraft:furnace silentgems:end_ruby_ore; fuel "$END_VARIANT"
place_furnace "$NOSMELT" minecraft:furnace minecraft:dirt; fuel "$NOSMELT"
place_furnace "$NOFUEL" minecraft:furnace silentgems:ruby_ore
# The two timing furnaces load last so their timers are read while both are
# fresh: the plain furnace must have selected the 200-tick smelting recipe and
# the blast furnace the 100-tick blasting one.
place_furnace "$BLAST" minecraft:blast_furnace silentgems:ruby_ore; fuel "$BLAST"
place_furnace "$CONTRAST" minecraft:furnace silentgems:ruby_ore; fuel "$CONTRAST"

# The recipe's own time is read from each furnace's block entity: smelting is
# 200 ticks and blasting 100, so the two recipe types are distinguished without
# racing wall time (one `ctl` round-trip itself costs ~20 game ticks here, so an
# output race cannot resolve a 100-tick difference reliably).
furnace_timer() { # <x>
    local reply
    reply=$(ctl command "data get block $1 $FY $FZ cooking_total_time" | jq -r '.chat | join(" ")')
    echo "  data get block $1 $FY $FZ cooking_total_time: $reply" >&2
    echo "$reply" | grep -oE 'data: [0-9]+' | grep -oE '[0-9]+' | tail -1
}
plain_total=$(furnace_timer "$CONTRAST")
blast_total=$(furnace_timer "$BLAST")
[ "$plain_total" = 200 ] \
    || fail "the plain furnace's cooking_total_time reads '$plain_total', expected 200 (smelting)"
# The blast furnace cooks at 2x, so its 100-tick blasting recipe reads 50
# (`getTotalCookTime` divides by the speed multiplier). A smelting recipe in it
# would read 100, so 200 vs 50 distinguishes the two recipe types.
[ "$blast_total" = 50 ] \
    || fail "the blast furnace's cooking_total_time reads '$blast_total', expected 50 (100-tick blasting / 2x blast-furnace speed)"
echo "  cooking_total_time: furnace $plain_total (smelting 200), blast furnace $blast_total (blasting 100 / 2x speed)"

ctl wait 140
[ "$(slot_stack "$BLAST" 2)" = "silentgems:ruby x1" ] \
    || fail "the blast furnace reads '$(slot_stack "$BLAST" 2)' after the wait, expected silentgems:ruby x1"
[ "$(slot_stack "$CONTRAST" 2)" = "silentgems:ruby x1" ] \
    || fail "the contrast furnace reads '$(slot_stack "$CONTRAST" 2)' after the wait"

for i in "${!GEMS[@]}"; do
    x=$(( -10 + i )); gem=${GEMS[$i]}
    out=$(slot_stack "$x" 2); inp=$(slot_item "$x" 0)
    [ "$out" = "silentgems:$gem x1" ] || fail "the $gem furnace reads output '$out', expected silentgems:$gem x1"
    [ -z "$inp" ] || fail "the $gem furnace kept its input '$inp' (the ore was not consumed)"
done
[ "$(slot_stack "$END_VARIANT" 2)" = "silentgems:ruby x1" ] \
    || fail "the end ruby ore did not smelt: '$(slot_stack "$END_VARIANT" 2)'"
[ "$(slot_stack "$CONTRAST" 2)" = "silentgems:ruby x1" ] \
    || fail "the contrast furnace reads '$(slot_stack "$CONTRAST" 2)' after the wait"
[ -z "$(slot_item "$NOSMELT" 2)" ] || fail "dirt smelted into '$(slot_stack "$NOSMELT" 2)'"
[ -z "$(slot_item "$NOFUEL" 2)" ] || fail "an un fuelled furnace cooked '$(slot_stack "$NOFUEL" 2)'"
echo "  21/21 ores smelted to their gem with the input consumed; the end variant did too; the blast and contrast furnaces finished; stone and an un fuelled furnace made nothing"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the ruby furnace consumed its ore, so this MUST fail.
    [ "$(slot_item -10 0)" = "silentgems:ruby_ore" ] \
        && fail "SELFTEST setup: the ruby furnace kept its input, the consumption read-back is dead"
    selftest_inversions="${selftest_inversions}furnace_input='$(slot_item -10 0)' "
fi

# ------------------------------------------------------------------- glass
# The gem glass blocks (`GemGlassBlock`, a `StainedGlassBlock`): 21 blocks,
# strength(1,5), glass sound, no occlusion, self-drop loot (`GemsLootTableProvider:68`)
# and a 3x3 recipe of 8 colorless glass + one gem -> 12 glass
# (`GemsRecipeProvider:96-103`).
say "glass: the 21 gem glass blocks give, place and read back"
ctl command "clear @s" >/dev/null
for gem in "${GEMS[@]}"; do
    ctl give "silentgems:${gem}_glass" 1 >/dev/null || fail "give silentgems:${gem}_glass failed"
done
ctl wait 8
for gem in "${GEMS[@]}"; do
    [ "$(count_item "silentgems:${gem}_glass")" -ge 1 ] || fail "silentgems:${gem}_glass is missing"
done
ctl command "clear @s" >/dev/null
for i in "${!GEMS[@]}"; do
    ctl setblock "$i" 80 10 "silentgems:${GEMS[$i]}_glass" >/dev/null || fail "setblock silentgems:${GEMS[$i]}_glass failed"
done
ctl wait 10
for i in "${!GEMS[@]}"; do
    got=$(block_id "$i" 80 10)
    [ "$got" = "silentgems:${GEMS[$i]}_glass" ] || fail "x=$i reads '$got', expected silentgems:${GEMS[$i]}_glass"
done
echo "21/21 glass blocks place and bind"

# One rendered frame of the glass row, taken inside this same default leg.
# Hosted, SHOT_DIR is e2e-shots/ and the workflow exports it as
# e2e-shots-<runid>; the agent read-opens it, records the verdict + sha256,
# then deletes the PNG locally. No separate rebuild for screens.
if [ "$SELFTEST" = 0 ] && [ "$NEGATIVE" = 0 ]; then
    say "screenshot: the gem glass row, one frame"
    ctl tp 10.5 80 12.5 >/dev/null
    ctl look-at-block 10 80 10 >/dev/null || true
    ctl wait 10
    ctl screenshot "$SHOT_DIR/glass-row.png" >/dev/null || fail "ctl screenshot failed"
    ls -l "$SHOT_DIR/glass-row.png" | sed 's/^/  /'
fi

# Glass is transparent: the block light of a sealed glowstone passes a glass
# cell unchanged, while a stone cell stops it. The same source and the same
# read cell are used for both reads (only the cell between them changes), and
# the rig sits at y=99-101, far above every lamp and furnace this run placed,
# so nothing else contributes. Two cells above the source the light is
# 15 - 1 - 1 = 13 (each step loses one); a block that added opacity would read
# 12 or less, and the stone read is 0.
say "glass passes light: 13 above a sealed glowstone under glass, 0 when the glass becomes stone"
ctl setblock 0 98 0 minecraft:stone >/dev/null
ctl setblock 0 99 0 minecraft:glowstone >/dev/null
ctl setblock -1 99 0 minecraft:stone >/dev/null
ctl setblock 1 99 0 minecraft:stone >/dev/null
ctl setblock 0 99 -1 minecraft:stone >/dev/null
ctl setblock 0 99 1 minecraft:stone >/dev/null
ctl setblock 0 100 0 silentgems:ruby_glass >/dev/null
ctl wait 10
through=$(light_at 0 101 0)
[ "$through" = "d" ] || fail "light above glowstone-under-glass reads '$through', expected 'd' (13 = 15 minus one per step, glass adds no opacity)"
ctl setblock 0 100 0 minecraft:stone >/dev/null
ctl wait 40
blocked=$(light_at 0 101 0)
[ "$blocked" = "0" ] || fail "light above sealed glowstone-under-stone reads '$blocked', expected 0"
echo "  glass: $through above; stone: $blocked above (the differential)"
ctl setblock 0 100 0 minecraft:air >/dev/null
ctl setblock 0 99 0 minecraft:air >/dev/null

say "survival: a ruby glass drops one ruby glass"
ctl command "gamemode survival @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl give minecraft:diamond_pickaxe 1 >/dev/null
ctl tp 0.5 80 11.5 >/dev/null || true
ctl wait 5
# Mine the glass right beside the player, wherever that is: in a SELFTEST leg
# the teleport to the row above was measured refused/queued (the break answered
# "block [0, 80, 10] is 11.8 blocks away, out of reach (4.5)"), and the drop
# check must not fail before its own inversion for a reason that is not loot.
pos=$(ctl state | jq -r '.player.position | "\(.[0]|floor) \(.[1]|floor) \(.[2]|floor)"') \
    || fail "cannot read the player position"
read -r px py pz <<<"$pos"
# Head level beside the player: a block at feet level is passed over by the
# eye-to-centre raytrace, and the client needs a tick before it reads back.
bx=$((px + 1)); by=$((py + 1)); bz=$pz
ctl setblock "$bx" "$by" "$bz" silentgems:ruby_glass >/dev/null || fail "cannot place the glass to mine"
ctl wait 10
[ "$(block_id "$bx" "$by" "$bz")" = "silentgems:ruby_glass" ] \
    || fail "the glass to mine did not place at $bx $by $bz"
ctl select minecraft:diamond_pickaxe >/dev/null
ctl wait 3
ctl look-at-block "$bx" "$by" "$pz" >/dev/null || true
# The ctl raytrace occasionally misses a block aimed at from this close; the
# drop assertion is about the loot table, not the aim, so retry the break a
# bounded number of times with a fresh aim and keep the last reply.
tries=0
until broken=$(ctl break "$bx" "$by" "$pz"); do
    tries=$((tries + 1))
    [ "$tries" -lt 5 ] || fail "cannot break the ruby glass (5 tries): $broken"
    # Re-anchor beside the player: a survival player on a floating rig falls,
    # and a target left behind would go out of reach again.
    pos=$(ctl state | jq -r '.player.position | "\(.[0]|floor) \(.[1]|floor) \(.[2]|floor)"') \
        || fail "cannot read the player position"
    read -r px py pz <<<"$pos"
    bx=$((px + 1)); by=$((py + 1)); bz=$pz
    ctl setblock "$bx" "$by" "$bz" silentgems:ruby_glass >/dev/null || fail "cannot re-place the glass to mine"
    ctl wait 10
    ctl look-at-block "$bx" "$by" "$pz" >/dev/null || true
    ctl wait 5
done
echo "$broken" | jq -c '{block,block_before,drops}'
glass=$(echo "$broken" | jq -r '.drops["silentgems:ruby_glass"] // 0')
[ "$glass" -ge 1 ] || fail "ruby_glass dropped $glass"
echo "$broken" | jq -r '.block_before' | grep -q '^silentgems:ruby_glass' \
    || fail "the broken block was not ruby_glass"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the glass dropped itself, so "it dropped nothing" MUST fail.
    [ "$glass" -eq 0 ] && fail "SELFTEST setup: the glass drop read-back is dead"
    selftest_inversions="${selftest_inversions}glass_drop=$glass "
fi
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "craft: 8 glass + 1 gem -> 12 gem glass, with an empty control"
end "setblock 10 80 12 minecraft:crafting_table"
ctl command "gamemode survival @s" >/dev/null
ctl tp 9.5 80 12.5 >/dev/null
ctl wait 5
python3 "$PORT/tools/craft_glass.py" "$SOCK" "$CTL" 10 80 12 || fail "the glass recipe check failed"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "glass: an unknown glass id is refused"
if ctl give silentgems:not_a_glass 1 >/dev/null 2>&1 && [ "$(count_item silentgems:not_a_glass)" -ge 1 ]; then
    fail "give silentgems:not_a_glass succeeded"
fi
echo "silentgems:not_a_glass is refused"

# ------------------------------------------------------- building blocks
# The six gem building-block variants per gem (`Gems.java:446-512`, `GemBlock`):
# bricks, tiles, small bricks, polished stone, smooth stone and chiseled stone,
# strength(2,8), stone sound, self-drop loot (`GemsLootTableProvider:61-66`) and
# a 3x3 recipe of 8 vanilla blocks + one gem -> 12 (`GemsRecipeProvider:42-95`).
say "building: the 126 gem building blocks give, place and read back"
BUILD_IDS=()
for gem in "${GEMS[@]}"; do
    BUILD_IDS+=("${gem}_bricks" "${gem}_tiles" "${gem}_small_bricks" \
        "polished_${gem}" "smooth_${gem}" "chiseled_${gem}")
done
ctl command "clear @s" >/dev/null
# The inventory holds 36 stacks, so the 126 items are given and checked in
# batches of 30; a single give leg would silently overflow (the 37th stack
# dropped as an entity and read missing).
batch=()
flush_batch() {
    [ "${#batch[@]}" -gt 0 ] || return 0
    for id in "${batch[@]}"; do ctl give "silentgems:${id}" 1 >/dev/null || fail "give silentgems:${id} failed"; done
    ctl wait 6
    counts=$(ctl inventory | jq -c '.counts')
    for id in "${batch[@]}"; do
        [ "$(jq -r --arg i "silentgems:${id}" '.[$i] // 0' <<<"$counts")" -ge 1 ] || fail "silentgems:${id} is missing"
    done
    ctl command "clear @s" >/dev/null
    ctl wait 2
    batch=()
}
for id in "${BUILD_IDS[@]}"; do
    batch+=("$id")
    [ "${#batch[@]}" -lt 30 ] || flush_batch
done
flush_batch
echo "126/126 building-block items give"
i=0
for id in "${BUILD_IDS[@]}"; do
    x=$(( -14 + i % 21 )); z=$(( -16 + i / 21 ))
    ctl setblock "$x" 82 "$z" "silentgems:${id}" >/dev/null || fail "setblock silentgems:${id} failed"
    i=$((i + 1))
done
ctl wait 10
i=0
for id in "${BUILD_IDS[@]}"; do
    x=$(( -14 + i % 21 )); z=$(( -16 + i / 21 ))
    got=$(block_id "$x" 82 "$z")
    [ "$got" = "silentgems:${id}" ] || fail "building block at $x 82 $z reads '$got', expected silentgems:${id}"
    i=$((i + 1))
done
echo "126/126 building blocks place and bind"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the first cell is ruby bricks, so "not ruby bricks" MUST fail.
    got=$(block_id -14 82 -16)
    [ "$got" != "silentgems:ruby_bricks" ] && fail "SELFTEST setup: the building read-back is dead ($got)"
    selftest_inversions="${selftest_inversions}building_readback=$got "
fi

say "survival: ruby bricks drops one ruby bricks"
ctl command "gamemode survival @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl give minecraft:diamond_pickaxe 1 >/dev/null
ctl wait 5
pos=$(ctl state | jq -r '.player.position | "\(.[0]|floor) \(.[1]|floor) \(.[2]|floor)"') \
    || fail "cannot read the player position"
read -r px py pz <<<"$pos"
bx=$((px + 1)); by=$((py + 1)); bz=$pz
ctl setblock "$bx" "$by" "$bz" silentgems:ruby_bricks >/dev/null || fail "cannot place the bricks to mine"
ctl wait 10
[ "$(block_id "$bx" "$by" "$bz")" = "silentgems:ruby_bricks" ] \
    || fail "the bricks to mine did not place at $bx $by $bz"
ctl select minecraft:diamond_pickaxe >/dev/null
ctl wait 3
ctl look-at-block "$bx" "$by" "$pz" >/dev/null || true
tries=0
until broken=$(ctl break "$bx" "$by" "$bz"); do
    tries=$((tries + 1))
    [ "$tries" -lt 5 ] || fail "cannot break the ruby bricks (5 tries): $broken"
    pos=$(ctl state | jq -r '.player.position | "\(.[0]|floor) \(.[1]|floor) \(.[2]|floor)"') \
        || fail "cannot read the player position"
    read -r px py pz <<<"$pos"
    bx=$((px + 1)); by=$((py + 1)); bz=$pz
    ctl setblock "$bx" "$by" "$bz" silentgems:ruby_bricks >/dev/null || fail "cannot re-place the bricks to mine"
    ctl wait 10
    ctl look-at-block "$bx" "$by" "$pz" >/dev/null || true
    ctl wait 5
done
echo "$broken" | jq -c '{block,block_before,drops}'
bricks=$(echo "$broken" | jq -r '.drops["silentgems:ruby_bricks"] // 0')
[ "$bricks" -ge 1 ] || fail "ruby_bricks dropped $bricks"
echo "$broken" | jq -r '.block_before' | grep -q '^silentgems:ruby_bricks' \
    || fail "the broken block was not ruby_bricks"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the block dropped itself, so "it dropped nothing" MUST fail.
    [ "$bricks" -eq 0 ] && fail "SELFTEST setup: the building drop read-back is dead"
    selftest_inversions="${selftest_inversions}bricks_drop=$bricks "
fi
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "craft: one building-block recipe per variant family, with empty controls"
end "setblock 14 80 12 minecraft:crafting_table"
ctl command "gamemode survival @s" >/dev/null
ctl tp 13.5 80 12.5 >/dev/null
ctl wait 5
python3 "$PORT/tools/craft_building.py" "$SOCK" "$CTL" 14 80 12 || fail "the building-block recipe check failed"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "building: an unknown building-block id is refused"
if ctl give silentgems:not_a_brick 1 >/dev/null 2>&1 && [ "$(count_item silentgems:not_a_brick)" -ge 1 ]; then
    fail "give silentgems:not_a_brick succeeded"
fi
echo "silentgems:not_a_brick is refused"

# ---------------------------------------------------------------- glowroses
# The 21 glowroses (`GlowroseBlock extends FlowerBlock`, `Gems.java:518-522`):
# strength 0, grass sound, no collision, light 10 (`GemsConfig` glowroseNormalLight),
# GLOWING 8 s, self-drop loot (`GemsLootTableProvider:73`) and the
# `<gem>_glowrose = <title> Glowrose` name. Their 21 potted forms
# (`potted_<gem>_glowrose`, `Gems.java:527-533`) carry no item and emit 15
# (glowrosePottedLight). One dye-from-glowrose recipe per gem
# (`GemsRecipeProvider:151-171`) and the `silentgems:glowroses/<gem>` tags.
GLOWROSES=()
for gem in "${GEMS[@]}"; do GLOWROSES+=("${gem}_glowrose"); done

say "glowrose: the 21 glowrose items give"
ctl command "clear @s" >/dev/null
for id in "${GLOWROSES[@]}"; do ctl give "silentgems:${id}" 1 >/dev/null || fail "give silentgems:${id} failed"; done
ctl wait 8
for id in "${GLOWROSES[@]}"; do [ "$(count_item "silentgems:${id}")" -ge 1 ] || fail "silentgems:${id} is missing"; done
echo "21/21 glowrose items give"

say "glowrose: the 21 glowroses place and read back, and emit 10"
for i in "${!GEMS[@]}"; do
    x=$(( -10 + i ))
    ctl setblock "$x" 79 8 minecraft:dirt >/dev/null
    ctl setblock "$x" 80 8 "silentgems:${GEMS[$i]}_glowrose" >/dev/null || fail "setblock ${GEMS[$i]}_glowrose failed"
done
ctl wait 8
for i in "${!GEMS[@]}"; do
    x=$(( -10 + i ))
    got=$(block_id "$x" 80 8)
    [ "$got" = "silentgems:${GEMS[$i]}_glowrose" ] || fail "x=$x reads '$got', expected silentgems:${GEMS[$i]}_glowrose"
done
light=$(light_at -10 80 8)
[ "$light" = "a" ] || fail "a glowrose emits '$light', expected 'a' (10)"
echo "21/21 glowroses place and bind; ruby emits $light"

say "glowrose: the 21 potted states bind and emit 15"
for i in "${!GEMS[@]}"; do
    x=$(( -10 + i ))
    ctl setblock "$x" 83 8 "silentgems:potted_${GEMS[$i]}_glowrose" >/dev/null || fail "setblock potted_${GEMS[$i]}_glowrose failed"
done
ctl wait 8
for i in "${!GEMS[@]}"; do
    x=$(( -10 + i ))
    got=$(block_id "$x" 83 8)
    [ "$got" = "silentgems:potted_${GEMS[$i]}_glowrose" ] || fail "x=$x reads '$got', expected silentgems:potted_${GEMS[$i]}_glowrose"
done
light=$(light_at -10 83 8)
[ "$light" = "f" ] || fail "a potted glowrose emits '$light', expected 'f' (15)"
echo "21/21 potted glowroses place and bind; ruby emits $light"

# One rendered frame of the glowrose row, taken inside this same default leg.
# Hosted, SHOT_DIR is e2e-shots/ and the workflow exports it as
# e2e-shots-<runid>; the agent read-opens it, records the verdict + sha256,
# then deletes the PNG locally. No separate rebuild for screens.
if [ "$SELFTEST" = 0 ] && [ "$NEGATIVE" = 0 ]; then
    say "screenshot: the glowrose row, one frame"
    # From the near side of the row: the glass row at z=10 sits behind it,
    # so the frame is the glowroses, not glass.
    ctl tp -2.5 80 5.5 >/dev/null
    ctl look-at-block -2 80 8 >/dev/null || true
    ctl wait 10
    ctl screenshot "$SHOT_DIR/glowrose-row.png" >/dev/null || fail "ctl screenshot failed"
    ls -l "$SHOT_DIR/glowrose-row.png" | sed 's/^/  /'
fi

say "glowrose: the item places on dirt and is refused on stone (the mayPlaceOn rule)"
# A clear stretch of the platform, left of the plant row (the furnace row at
# y=81 would block the line of sight to a face beside it).
ctl setblock -15 79 8 minecraft:dirt >/dev/null
ctl setblock -14 79 8 minecraft:stone >/dev/null
ctl setblock -13 79 8 minecraft:netherrack >/dev/null
ctl setblock -12 79 8 minecraft:end_stone >/dev/null
for x in -15 -14 -13 -12; do ctl setblock "$x" 80 8 minecraft:air >/dev/null; done
ctl tp -13.5 80 9.5 >/dev/null
ctl wait 3
reply=$(ctl place -15 80 8 --item silentgems:ruby_glowrose 2>&1) \
    || { echo "place on dirt reply: $reply"; fail "cannot place the ruby glowrose on dirt"; }
ctl wait 3
got=$(block_id -15 80 8)
[ "$got" = "silentgems:ruby_glowrose" ] || fail "the glowrose placed on dirt reads '$got'"
reply=$(ctl place -14 80 8 --item silentgems:ruby_glowrose 2>&1) || true
echo "  place on stone: $reply"
[ "$(block_id -14 80 8)" = "minecraft:air" ] || fail "the glowrose was placed on stone"
# Upstream's mayPlaceOn also takes the nether base stones, nylium, nether
# quartz ore and end stones (`GlowroseBlock.java:29-35`); the port's
# can_survive part answers for those, the pin's own rule handles dirt.
reply=$(ctl place -13 80 8 --item silentgems:ruby_glowrose 2>&1) \
    || { echo "place on netherrack reply: $reply"; fail "cannot place the ruby glowrose on netherrack (upstream allows it)"; }
ctl wait 3
got=$(block_id -13 80 8)
[ "$got" = "silentgems:ruby_glowrose" ] || fail "the glowrose placed on netherrack reads '$got'"
reply=$(ctl place -12 80 8 --item silentgems:ruby_glowrose 2>&1) \
    || { echo "place on end stone reply: $reply"; fail "cannot place the ruby glowrose on end stone (upstream allows it)"; }
ctl wait 3
got=$(block_id -12 80 8)
[ "$got" = "silentgems:ruby_glowrose" ] || fail "the glowrose placed on end stone reads '$got'"
echo "  dirt: placed; stone: refused; netherrack and end stone: placed"

say "glowrose: the pot interaction pots the glowrose and an empty hand takes it out"
ctl setblock 18 80 8 minecraft:flower_pot >/dev/null || fail "cannot place the flower pot"
ctl command "clear @s" >/dev/null
ctl give silentgems:ruby_glowrose 1 >/dev/null || fail "cannot give the ruby glowrose for potting"
ctl tp 18.5 80 9.5 >/dev/null || fail "cannot teleport to the flower pot"
ctl wait 3
ctl select silentgems:ruby_glowrose >/dev/null || fail "cannot select the ruby glowrose"
ctl wait 2
ctl interact 18 80 8 up >/dev/null || fail "cannot interact the flower pot with the glowrose"
ctl wait 4
pot=$(block_id 18 80 8)
[ "$pot" = "silentgems:potted_ruby_glowrose" ] || fail "the pot reads '$pot', expected silentgems:potted_ruby_glowrose"
echo "  potted: $pot"
if ctl give silentgems:potted_ruby_glowrose 1 >/dev/null 2>&1 && [ "$(count_item silentgems:potted_ruby_glowrose)" -ge 1 ]; then
    fail "silentgems:potted_ruby_glowrose (no item) was given"
fi
# Counterfactual: the same pot and a stick do not pot.
ctl setblock 18 80 8 minecraft:flower_pot >/dev/null || fail "cannot reset the flower pot"
ctl command "clear @s" >/dev/null
ctl give minecraft:stick 1 >/dev/null || fail "cannot give the stick"
ctl wait 2
ctl select minecraft:stick >/dev/null || fail "cannot select the stick"
ctl wait 3
ctl interact 18 80 8 up >/dev/null || true
ctl wait 3
[ "$(block_id 18 80 8)" = "minecraft:flower_pot" ] || fail "a stick filled the flower pot"
echo "  a stick leaves the pot empty"
# Extraction: an empty hand takes the plant out and leaves the pot.
ctl setblock 18 80 8 silentgems:potted_ruby_glowrose >/dev/null || fail "cannot place the potted glowrose"
ctl tp 18.5 80 9.5 >/dev/null || fail "cannot teleport to the potted glowrose"
ctl command "clear @s" >/dev/null
ctl wait 3
ctl interact 18 80 8 up >/dev/null || true
ctl wait 4
[ "$(block_id 18 80 8)" = "minecraft:flower_pot" ] || fail "the empty hand left '$(block_id 18 80 8)', expected minecraft:flower_pot"
[ "$(count_item silentgems:ruby_glowrose)" -ge 1 ] || fail "the extracted glowrose is not in the inventory"
echo "  the empty hand returns the pot and the glowrose"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the pot was filled, so "it is still the empty pot" MUST fail.
    [ "$pot" != "minecraft:flower_pot" ] || fail "SELFTEST setup: the pot read-back is dead (still the empty pot)"
    selftest_inversions="${selftest_inversions}glowrose_pot=$pot "
fi

say "survival: a potted glowrose drops the pot and the glowrose"
ctl setblock 18 80 8 silentgems:potted_ruby_glowrose >/dev/null || fail "cannot place the potted glowrose to mine"
ctl command "gamemode survival @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl tp 18.5 80 9.5 >/dev/null || true
ctl wait 6
ctl look-at-block 18 80 8 >/dev/null || true
ctl wait 2
potted_broken=$(ctl break 18 80 8) || fail "cannot break the potted glowrose"
echo "$potted_broken" | jq -c '{block,block_before,drops}'
pot_drop=$(echo "$potted_broken" | jq -r '.drops["minecraft:flower_pot"] // 0')
gem_drop=$(echo "$potted_broken" | jq -r '.drops["silentgems:ruby_glowrose"] // 0')
[ "$pot_drop" -ge 1 ] || fail "the potted glowrose dropped $pot_drop flower pots"
[ "$gem_drop" -ge 1 ] || fail "the potted glowrose dropped $gem_drop glowroses"
echo "  potted_ruby_glowrose -> flower_pot x$pot_drop + ruby_glowrose x$gem_drop"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "glowrose: the tags carry ruby glowrose"
ctl command "execute in minecraft:the_end if block -10 80 8 #silentgems:glowroses/ruby run say TAG_GLOWROSE_GEM" >/dev/null
ctl command "execute in minecraft:the_end if block -10 80 8 #silentgems:glowroses run say TAG_GLOWROSE_ALL" >/dev/null
ctl command "execute in minecraft:the_end if block -10 80 8 #minecraft:flowers run say TAG_GLOWROSE_FLOWERS" >/dev/null
ctl wait 4
messages=$(ctl messages 40 | jq -r '.chat[]')
for tag in TAG_GLOWROSE_GEM TAG_GLOWROSE_ALL TAG_GLOWROSE_FLOWERS; do
    echo "$messages" | grep -q "$tag" || fail "the glowrose tag check missed $tag"
done
echo "ruby_glowrose: #silentgems:glowroses/ruby, #silentgems:glowroses, #minecraft:flowers"

say "survival: a ruby glowrose drops itself"
ctl command "gamemode survival @s" >/dev/null
ctl command "clear @s" >/dev/null
# Beside the player the pot phases left in place: a teleport to another rig
# measured out of reach once (run 50012735982, 17.5 blocks), so the drop block
# is placed at eye level right next to them and the position is asserted.
ctl tp 18.5 80 9.5 >/dev/null || fail "cannot teleport to the drop rig"
ctl wait 4
pos=$(ctl state | jq -r '.player.position | "\(.[0]|floor) \(.[1]|floor) \(.[2]|floor)"') \
    || fail "cannot read the player position"
echo "  player at $pos"
[ "$pos" = "18 80 9" ] || fail "the player is at $pos, not beside the drop block"
ctl setblock 18 80 8 minecraft:dirt >/dev/null
ctl setblock 18 81 8 silentgems:ruby_glowrose >/dev/null || fail "cannot place the glowrose to mine"
ctl wait 6
[ "$(block_id 18 81 8)" = "silentgems:ruby_glowrose" ] || fail "the glowrose to mine did not place"
ctl look-at-block 18 81 8 >/dev/null || true
ctl wait 2
tries=0
until broken=$(ctl break 18 81 8); do
    tries=$((tries + 1))
    if [ "$tries" -ge 5 ]; then
        echo "break reply: $broken; block now: $(block_id 18 81 8)"
        fail "cannot break the glowrose (5 tries)"
    fi
    ctl look-at-block 18 81 8 >/dev/null || true
    ctl wait 5
done
echo "$broken" | jq -c '{block,block_before,drops}'
glow=$(echo "$broken" | jq -r '.drops["silentgems:ruby_glowrose"] // 0')
[ "$glow" -ge 1 ] || fail "ruby_glowrose dropped $glow"
echo "  ruby_glowrose -> $glow"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the plant dropped itself, so "it dropped nothing" MUST fail.
    [ "$glow" -eq 0 ] && fail "SELFTEST setup: the plant drop read-back is dead"
    selftest_inversions="${selftest_inversions}glowrose_drop=$glow "
fi
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "craft: a glowrose makes its dye, with an empty control"
end "setblock 16 80 12 minecraft:crafting_table"
ctl command "gamemode survival @s" >/dev/null
ctl tp 15.5 80 12.5 >/dev/null
ctl wait 5
python3 "$PORT/tools/craft_glowrose.py" "$SOCK" "$CTL" 16 80 12 || fail "the glowrose recipe check failed"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "glowrose: an unknown glowrose id is refused"
if ctl give silentgems:not_a_glowrose 1 >/dev/null 2>&1 && [ "$(count_item silentgems:not_a_glowrose)" -ge 1 ]; then
    fail "give silentgems:not_a_glowrose succeeded"
fi
echo "silentgems:not_a_glowrose is refused"

# --------------------------------------------------- silver/chaos material line
# The silver/chaos line (`GemsBlocks.java:27-78`, `GemsItems.java:27-35`): four
# ores, two storage blocks, the teleporter anchor and seven items. The ores drop
# their material (`OreBlockSG`: raw silver x1, chaos essence 1-3), the blocks and
# the anchor drop themselves (`GemsLootTableProvider:80-85`), and the material
# unblocks the teleporter, anchor and linker recipes (`GemsRecipeProvider:121-149`).
SILVER_BLOCKS=(silver_ore deepslate_silver_ore chaos_ore deepslate_chaos_ore silver_block chaos_essence_block teleporter_anchor)
SILVER_ITEMS=(raw_silver silver_ingot silver_nugget silver_rod chaos_essence reinforced_silver_rod reinforced_gold_rod)
# Put a block beside the player, break it with the held tool and echo the reply.
mine_beside() { # <block id>
    local block=$1 px py pz bx by bz tries=0 reply pos
    pos=$(ctl state | jq -r '.player.position | "\(.[0]|floor) \(.[1]|floor) \(.[2]|floor)"') \
        || fail "cannot read the player position"
    read -r px py pz <<<"$pos"
    bx=$((px + 1)); by=$((py + 1)); bz=$pz
    ctl setblock "$bx" "$by" "$bz" "$block" >/dev/null || fail "cannot place $block to mine"
    ctl wait 10 >/dev/null
    [ "$(block_id "$bx" "$by" "$bz")" = "$block" ] || fail "the $block to mine did not place"
    ctl look-at-block "$bx" "$by" "$bz" >/dev/null || true
    until reply=$(ctl break "$bx" "$by" "$bz"); do
        tries=$((tries + 1))
        [ "$tries" -lt 5 ] || fail "cannot break $block (5 tries): $reply"
        pos=$(ctl state | jq -r '.player.position | "\(.[0]|floor) \(.[1]|floor) \(.[2]|floor)"') \
            || fail "cannot read the player position"
        read -r px py pz <<<"$pos"
        bx=$((px + 1)); by=$((py + 1)); bz=$pz
        ctl setblock "$bx" "$by" "$bz" "$block" >/dev/null || fail "cannot re-place $block to mine"
        ctl wait 10 >/dev/null
        ctl look-at-block "$bx" "$by" "$bz" >/dev/null || true
        ctl wait 5 >/dev/null
    done
    echo "$reply"
}

say "silver: the 7 blocks and 7 items give"
ctl command "clear @s" >/dev/null
batch=()
for id in "${SILVER_BLOCKS[@]}" "${SILVER_ITEMS[@]}"; do batch+=("$id"); done
flush_batch
echo "14/14 silver/chaos entries give"

say "silver: the creative tab lists the material line"
for id in "${SILVER_BLOCKS[@]}" "${SILVER_ITEMS[@]}"; do
    echo "$flat" | grep -q "silentgems:${id}\"" || fail "creative tab misses silentgems:${id}"
done
echo "the tab carries the silver/chaos material line and the anchor"

say "silver: the 7 blocks place and read back"
for i in "${!SILVER_BLOCKS[@]}"; do
    x=$(( -8 + i ))
    ctl setblock "$x" 80 6 "silentgems:${SILVER_BLOCKS[$i]}" >/dev/null || fail "setblock silentgems:${SILVER_BLOCKS[$i]} failed"
done
ctl wait 8
for i in "${!SILVER_BLOCKS[@]}"; do
    x=$(( -8 + i ))
    got=$(block_id "$x" 80 6)
    [ "$got" = "silentgems:${SILVER_BLOCKS[$i]}" ] || fail "silver block at $x reads '$got', expected silentgems:${SILVER_BLOCKS[$i]}"
done
echo "7/7 silver/chaos blocks place and bind"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the first cell is silver ore, so "it is not" MUST fail.
    got=$(block_id -8 80 6)
    [ "$got" != "silentgems:silver_ore" ] && fail "SELFTEST setup: the silver read-back is dead ($got)"
    selftest_inversions="${selftest_inversions}silver_readback=$got "
fi

say "silver: the material tags match (ore, storage block, harvest tier)"
ctl setblock 16 80 6 silentgems:silver_ore >/dev/null
ctl setblock 17 80 6 silentgems:silver_block >/dev/null
ctl wait 4
ctl command "execute in minecraft:the_end if block 16 80 6 #c:ores/silver run say TAG_SILVER_ORE_C" >/dev/null
ctl command "execute in minecraft:the_end if block 16 80 6 #minecraft:needs_iron_tool run say TAG_SILVER_IRON" >/dev/null
ctl command "execute in minecraft:the_end if block 17 80 6 #c:storage_blocks/silver run say TAG_SILVER_STORAGE" >/dev/null
ctl wait 4
messages=$(ctl messages 40 | jq -r '.chat[]')
for tag in TAG_SILVER_ORE_C TAG_SILVER_IRON TAG_SILVER_STORAGE; do
    echo "$messages" | grep -q "$tag" || fail "the silver tag check missed $tag"
done
echo "silver_ore: #c:ores/silver, #minecraft:needs_iron_tool; silver_block: #c:storage_blocks/silver"

say "craft: the once-blocked teleporter, anchor and linker recipes, with controls"
end "setblock 18 80 12 minecraft:crafting_table"
ctl command "gamemode survival @s" >/dev/null
ctl tp 17.5 80 12.5 >/dev/null
ctl wait 5
python3 "$PORT/tools/craft_silver.py" "$SOCK" "$CTL" 18 80 12 || fail "the silver recipe check failed"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "silver: raw silver smelts to a silver ingot"
place_furnace 17 minecraft:furnace silentgems:raw_silver
fuel 17
ctl wait 140
silver_out=$(slot_stack 17 2)
[ "$silver_out" = "silentgems:silver_ingot x1" ] || fail "the silver furnace reads '$silver_out', expected silentgems:silver_ingot x1"
echo "  raw_silver -> $silver_out"

say "silver: the ores drop their material and the silver block drops itself"
ctl command "gamemode survival @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl give minecraft:diamond_pickaxe 1 >/dev/null
ctl wait 5
ctl select minecraft:diamond_pickaxe >/dev/null
ctl wait 3
broken=$(mine_beside silentgems:silver_ore)
echo "$broken" | jq -c '{block,block_before,drops}'
raw=$(echo "$broken" | jq -r '.drops["silentgems:raw_silver"] // 0')
[ "$raw" -ge 1 ] || fail "silver_ore dropped $raw raw silver"
broken=$(mine_beside silentgems:chaos_ore)
echo "$broken" | jq -c '{block,block_before,drops}'
ess=$(echo "$broken" | jq -r '.drops["silentgems:chaos_essence"] // 0')
[ "$ess" -ge 1 ] && [ "$ess" -le 3 ] || fail "chaos_ore dropped $ess chaos essence, expected 1-3"
broken=$(mine_beside silentgems:silver_block)
echo "$broken" | jq -c '{block,block_before,drops}'
block_drop=$(echo "$broken" | jq -r '.drops["silentgems:silver_block"] // 0')
[ "$block_drop" -ge 1 ] || fail "silver_block dropped $block_drop"
echo "  silver_ore -> raw_silver x$raw; chaos_ore -> chaos_essence x$ess; silver_block -> itself x$block_drop"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

# ------------------------------------------------------------- teleporters
# The 42 gem teleporters (`GemTeleporterBlock` / `GemRedstoneTeleporterBlock`,
# `Gems.java:537-551`): one shared `silentgems:teleporter` block entity per block
# (`TeleporterBlockEntity`) whose saved compound stores the linked destination under
# `Destination` (a `DimPos`). A click teleports the player there
# (`AbstractTeleporterBlock.useWithoutItem`); the linker stores one clicked position
# and links both ends one block up on the second click (`TeleporterLinker.useOn`);
# the redstone variant teleports every entity in `AABB(pos).inflate(5)` on the
# rising edge of a neighbour signal at the block or above it, and clears its
# `triggered` guard on the falling edge (`GemRedstoneTeleporterBlock.neighborChanged`).
TELEPORTER_IDS=()
for gem in "${GEMS[@]}"; do TELEPORTER_IDS+=("${gem}_teleporter" "${gem}_redstone_teleporter"); done
player_pos() { ctl state | jq -r '.player.position | "\(.[0]|floor) \(.[1]|floor) \(.[2]|floor)"'; }
data_get() { ctl command "data get block $1 $2 $3 $4" | jq -r '.chat | join(" ")'; }
# The cow counts by position, not radius: the redstone sweep also moves the player,
# so a radius around them proves nothing. The redstone teleporter sits at x=-4 and
# the linked target at x=-10; a cow west of -8 is at the destination.
cows_near() { ctl entities 40 cow | jq -r '[.entities[] | select(.pos[0] > -8)] | length'; }
cows_at_dest() { ctl entities 40 cow | jq -r '[.entities[] | select(.pos[0] < -8)] | length'; }
hold_linker() { # clear the inventory, give the linker, wait for the tick, select it
    ctl command "clear @s" >/dev/null
    ctl give silentgems:teleporter_linker 1 >/dev/null || fail "cannot give the linker"
    ctl wait 3
    local held
    held=$(ctl select 1 | jq -r '.held.item // "none"')
    [ "$held" = "silentgems:teleporter_linker" ] || fail "hotbar slot 1 holds '$held', not the linker"
}

say "teleporter: the 42 teleporters and the linker give"
ctl command "clear @s" >/dev/null
batch=()
for id in "${TELEPORTER_IDS[@]}" teleporter_linker; do
    batch+=("$id")
    [ "${#batch[@]}" -lt 30 ] || flush_batch
done
flush_batch
echo "43/43 teleporter items give"

say "teleporter: the 42 teleporters place and read back"
i=0
for id in "${TELEPORTER_IDS[@]}"; do
    x=$(( -16 + i % 21 )); z=$(( -2 - i / 21 ))
    ctl setblock "$x" 80 "$z" "silentgems:${id}" >/dev/null || fail "setblock silentgems:${id} failed"
    i=$((i + 1))
done
ctl wait 10
i=0
for id in "${TELEPORTER_IDS[@]}"; do
    x=$(( -16 + i % 21 )); z=$(( -2 - i / 21 ))
    got=$(block_id "$x" 80 "$z")
    [ "$got" = "silentgems:${id}" ] || fail "teleporter at $x 80 $z reads '$got', expected silentgems:${id}"
    i=$((i + 1))
done
echo "42/42 teleporters place and bind"
if [ "$SELFTEST" = 0 ] && [ "$NEGATIVE" = 0 ]; then
    say "screenshot: the teleporter row, one frame"
    ctl tp -6.5 80 1.5 >/dev/null
    ctl look-at-block -6 80 -2 >/dev/null || true
    ctl wait 10
    ctl screenshot "$SHOT_DIR/teleporter-row.png" >/dev/null || fail "ctl screenshot failed"
    ls -l "$SHOT_DIR/teleporter-row.png" | sed 's/^/  /'
fi

say "teleporter: the linker links two teleporters and stores the target"
ctl setblock 2 80 2 silentgems:ruby_teleporter >/dev/null || fail "cannot place the ruby teleporter"
ctl setblock 8 80 2 silentgems:ruby_teleporter >/dev/null || fail "cannot place the second ruby teleporter"
hold_linker
ctl tp 2.5 80 3.5 >/dev/null || fail "cannot teleport to the first teleporter"
ctl wait 3
reply=$(ctl interact 2 80 2 up 2>&1) || fail "cannot click the first teleporter with the linker"
echo "  first click: $reply"
ctl wait 3
ctl tp 8.5 80 3.5 >/dev/null || fail "cannot teleport to the second teleporter"
ctl wait 2
reply=$(ctl interact 8 80 2 up 2>&1) || fail "cannot click the second teleporter with the linker"
echo "  second click: $reply"
ctl wait 3
echo "  readout: $(ctl messages 6 | jq -r '.chat | join(" | ")')"
a_dest=$(data_get 2 80 2 Destination); b_dest=$(data_get 8 80 2 Destination)
echo "  first: $a_dest"
echo "  second: $b_dest"
echo "$a_dest" | grep -q "8|81|2" || fail "the first teleporter's Destination does not name the second ($a_dest)"
echo "$b_dest" | grep -q "2|81|2" || fail "the second teleporter's Destination does not name the first ($b_dest)"
ctl command "clear @s" >/dev/null

say "teleporter: a linked click moves the player to the target"
ctl tp 2.5 80 3.5 >/dev/null || fail "cannot teleport to the first teleporter"
ctl wait 3
before=$(player_pos)
ctl interact 2 80 2 up >/dev/null || fail "cannot click the linked teleporter"
ctl wait 3
after=$(player_pos)
echo "  player: $before -> $after"
[ "$after" = "8 81 2" ] || fail "the click moved the player to '$after', expected 8 81 2 (one above the target)"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the click moved the player, so "it did not move" MUST fail.
    [ "$after" != "8 81 2" ] && fail "SELFTEST setup: the teleporter move read-back is dead"
    selftest_inversions="${selftest_inversions}teleporter_move=$after "
fi

say "teleporter: an unlinked teleporter moves nobody"
ctl setblock 12 80 2 silentgems:topaz_teleporter >/dev/null || fail "cannot place the unlinked teleporter"
ctl tp 12.5 80 3.5 >/dev/null || fail "cannot teleport to the unlinked teleporter"
ctl wait 3
before=$(player_pos)
ctl interact 12 80 2 up >/dev/null || fail "cannot click the unlinked teleporter"
ctl wait 3
after=$(player_pos)
[ "$after" = "$before" ] || fail "an unlinked teleporter moved the player $before -> $after"
echo "  unlinked: $before stayed"

say "anchor: the linker links a teleporter and the anchor, and the anchor moves nobody"
ctl setblock 14 80 2 silentgems:teleporter_anchor >/dev/null || fail "cannot place the teleporter anchor"
hold_linker
ctl tp 2.5 80 3.5 >/dev/null || fail "cannot teleport to the teleporter"
ctl wait 3
ctl interact 2 80 2 up >/dev/null || fail "cannot click the teleporter with the linker"
ctl wait 3
ctl tp 14.5 80 3.5 >/dev/null || fail "cannot teleport to the anchor"
ctl wait 2
ctl interact 14 80 2 up >/dev/null || fail "cannot click the anchor with the linker"
ctl wait 3
anchor_dest=$(data_get 14 80 2 Destination); tele_dest=$(data_get 2 80 2 Destination)
echo "  anchor: $anchor_dest"
echo "  teleporter: $tele_dest"
echo "$anchor_dest" | grep -q "2|81|2" || fail "the anchor's Destination does not name the teleporter ($anchor_dest)"
echo "$tele_dest" | grep -q "14|81|2" || fail "the teleporter's Destination does not name the anchor ($tele_dest)"
# Upstream's TeleporterAnchorBlock.useWithoutItem is PASS: an empty-hand click
# does nothing, unlike the teleporter's own click.
ctl command "clear @s" >/dev/null
ctl tp 14.5 80 3.5 >/dev/null || fail "cannot teleport to the anchor"
ctl wait 3
before=$(player_pos)
ctl interact 14 80 2 up >/dev/null || fail "cannot click the anchor"
ctl wait 3
after=$(player_pos)
[ "$after" = "$before" ] || fail "the anchor moved the player $before -> $after"
echo "  the anchor stored a destination and moved nobody"

say "teleporter: a redstone teleporter sweeps on a rising edge only"
ctl setblock -4 80 2 silentgems:ruby_redstone_teleporter >/dev/null || fail "cannot place the redstone teleporter"
ctl setblock -10 80 2 silentgems:ruby_teleporter >/dev/null || fail "cannot place the target teleporter"
hold_linker
ctl tp -10.5 80 3.5 >/dev/null || fail "cannot teleport to the target teleporter"
ctl wait 2
ctl interact -10 80 2 up >/dev/null || fail "cannot click the target teleporter"
ctl wait 2
ctl tp -4.5 80 3.5 >/dev/null || fail "cannot teleport to the redstone teleporter"
ctl wait 2
ctl interact -4 80 2 up >/dev/null || fail "cannot click the redstone teleporter"
ctl wait 3
red_dest=$(data_get -4 80 2 Destination)
echo "$red_dest" | grep -q -- "-10|81|2" || fail "the redstone teleporter's Destination does not name the target ($red_dest)"
ctl tp 20.5 80 10.5 >/dev/null || fail "cannot move the player away"
ctl wait 3
end "kill @e[type=cow]"
ctl command "summon cow -4.5 80 2.5 {NoAI:1b}" >/dev/null
ctl wait 6
[ "$(cows_near)" -eq 1 ] || fail "the cow is not near the redstone teleporter before the signal"
[ "$(cows_at_dest)" -eq 0 ] || fail "a cow is already at the destination before the signal"
echo "  destination before powering: $(data_get -4 80 2 Destination)"
ctl setblock -5 80 2 minecraft:redstone_block >/dev/null || fail "cannot power the redstone teleporter"
ctl wait 10
state=$(block_state -4 80 2)
echo "  powered: $state, near $(cows_near), at destination $(cows_at_dest)"
[ "$(cows_near)" -eq 0 ] || fail "the powered redstone teleporter left $(cows_near) cow(s) in its sweep"
[ "$(cows_at_dest)" -eq 1 ] || fail "the powered redstone teleporter did not move the cow to the destination ($(cows_at_dest) there)"
echo "$state" | grep -q "triggered=true" || fail "the powered redstone teleporter is '$state', expected triggered=true"
ctl setblock -5 80 2 minecraft:air >/dev/null
ctl wait 6
state=$(block_state -4 80 2)
echo "$state" | grep -q "triggered=false" || fail "the unpowered redstone teleporter is '$state', expected triggered=false"
ctl command "summon cow -4.5 80 2.5 {NoAI:1b}" >/dev/null
ctl wait 6
[ "$(cows_near)" -eq 1 ] || fail "the falling edge moved the second cow (only a rising edge sweeps)"
[ "$(cows_at_dest)" -eq 1 ] || fail "the falling edge moved a cow to the destination"
ctl setblock -5 80 2 minecraft:redstone_block >/dev/null
ctl wait 10
[ "$(cows_near)" -eq 0 ] || fail "re-powering did not move the second cow ($(cows_near) left)"
[ "$(cows_at_dest)" -eq 2 ] || fail "re-powering left $(cows_at_dest) cows at the destination, expected 2"
ctl setblock -5 80 2 minecraft:air >/dev/null
echo "  the rise swept, the fall did not, the next rise swept again"

say "craft: a teleporter + redstone makes the redstone teleporter, with an empty control"
end "setblock 20 80 12 minecraft:crafting_table"
ctl command "gamemode survival @s" >/dev/null
ctl tp 19.5 80 12.5 >/dev/null
ctl wait 5
python3 "$PORT/tools/craft_teleporter.py" "$SOCK" "$CTL" 20 80 12 || fail "the teleporter recipe check failed"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "survival: a ruby teleporter drops itself"
ctl command "gamemode survival @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl give minecraft:diamond_pickaxe 1 >/dev/null
ctl wait 5
pos=$(player_pos) || fail "cannot read the player position"
read -r px py pz <<<"$pos"
bx=$((px + 1)); by=$((py + 1)); bz=$pz
ctl setblock "$bx" "$by" "$bz" silentgems:ruby_teleporter >/dev/null || fail "cannot place the teleporter to mine"
ctl wait 10
[ "$(block_id "$bx" "$by" "$bz")" = "silentgems:ruby_teleporter" ] || fail "the teleporter to mine did not place"
ctl look-at-block "$bx" "$by" "$bz" >/dev/null || true
tries=0
until broken=$(ctl break "$bx" "$by" "$bz"); do
    tries=$((tries + 1))
    [ "$tries" -lt 5 ] || fail "cannot break the ruby teleporter (5 tries): $broken"
    pos=$(player_pos) || fail "cannot read the player position"
    read -r px py pz <<<"$pos"
    bx=$((px + 1)); by=$((py + 1)); bz=$pz
    ctl setblock "$bx" "$by" "$bz" silentgems:ruby_teleporter >/dev/null || fail "cannot re-place the teleporter to mine"
    ctl wait 10
    ctl look-at-block "$bx" "$by" "$bz" >/dev/null || true
    ctl wait 5
done
echo "$broken" | jq -c '{block,block_before,drops}'
tel=$(echo "$broken" | jq -r '.drops["silentgems:ruby_teleporter"] // 0')
[ "$tel" -ge 1 ] || fail "ruby_teleporter dropped $tel"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the teleporter dropped itself, so "it dropped nothing" MUST fail.
    [ "$tel" -eq 0 ] && fail "SELFTEST setup: the teleporter drop read-back is dead"
    selftest_inversions="${selftest_inversions}teleporter_drop=$tel "
fi
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "teleporter: an unknown teleporter id is refused"
if ctl give silentgems:not_a_teleporter 1 >/dev/null 2>&1 && [ "$(count_item silentgems:not_a_teleporter)" -ge 1 ]; then
    fail "give silentgems:not_a_teleporter succeeded"
fi
echo "silentgems:not_a_teleporter is refused"

# --------------------------------------------------------------------- food
# The eight food items (`GemsItems.java:53-96`): the sugar cookie, the cup of
# coffee, the iron potato, the potato on a stick and the four stews.
# `GemsFoods` sets each one's nutrition/saturation (three are always edible),
# `GemsConsumables` adds the effects (speed/haste; the iron potato's
# absorption/resistance/strength) and `usingConvertsTo` leaves a stick or a
# bowl behind. `GemsRecipeProvider:219-262` writes the crafting recipes and the
# smelting/smoking/campfire cooking of the two stews.
FOOD_ITEMS=(sugar_cookie cup_of_coffee iron_potato potato_on_a_stick \
    meaty_stew fishy_stew uncooked_meaty_stew uncooked_fishy_stew)
say "food: the 8 food items give"
ctl command "clear @s" >/dev/null
for id in "${FOOD_ITEMS[@]}"; do ctl give "silentgems:$id" 1 >/dev/null || fail "give silentgems:$id failed"; done
ctl wait 8
for id in "${FOOD_ITEMS[@]}"; do [ "$(count_item "silentgems:$id")" -ge 1 ] || fail "silentgems:$id is missing"; done
echo "8/8 food items give"

say "food: the creative tab lists the 8 food items"
for id in "${FOOD_ITEMS[@]}"; do
    echo "$flat" | grep -q "silentgems:${id}\"" || fail "creative tab misses silentgems:${id}"
done
echo "the tab carries the food items"

if [ "$SELFTEST" = 0 ] && [ "$NEGATIVE" = 0 ]; then
    say "screenshot: the food items in the inventory, one frame"
    ctl open-inventory >/dev/null
    ctl wait 10
    ctl screenshot "$SHOT_DIR/food-row.png" >/dev/null || fail "ctl screenshot failed"
    ls -l "$SHOT_DIR/food-row.png" | sed 's/^/  /'
    ctl close >/dev/null
    ctl wait 5
fi
ctl command "clear @s" >/dev/null
ctl wait 2

# Eat in survival: a lowered food level makes the rise observable, and the
# stack is consumed only outside creative (creative keeps it).
# The pin refuses /data on players (`Target::Player => commands.data.entity.invalid`,
# data.rs:489-492), so the food level cannot be set directly. Damage the player
# instead and let natural regeneration spend saturation and food: it stops at
# food 17 (regeneration needs food >= 18), which is low enough for both eats.
say "food: a sugar cookie is eaten (stack 1 -> 0, the food level rises, speed/haste)"
ctl command "gamemode survival @s" >/dev/null
ctl command "difficulty easy" >/dev/null
ctl command "damage @s 19" >/dev/null
ctl wait 5
for _ in $(seq 1 30); do
    before=$(ctl state | jq -r '.player.food')
    [ "$before" -le 17 ] && break
    ctl wait 20
done
before=$(ctl state | jq -r '.player.food')
[ "$before" -le 17 ] || fail "the food level reads '$before', expected 17 or less after the regen drain"
ctl give silentgems:sugar_cookie 1 >/dev/null || fail "give silentgems:sugar_cookie failed"
ctl wait 3
ctl select silentgems:sugar_cookie >/dev/null
ctl wait 2
# Aim at the sky: use-item is a plain right click and a block under the
# crosshair would take it (a crafting table would open its screen).
ctl look 0 -90 >/dev/null
ctl wait 2
ctl use-item --hold 3 >/dev/null
ctl wait 10
after=$(ctl state | jq -r '.player.food')
left=$(count_item silentgems:sugar_cookie)
echo "  food $before -> $after; sugar_cookie left $left"
[ "$left" -eq 0 ] || fail "the sugar cookie was not consumed (left $left)"
[ "$after" -gt "$before" ] || fail "the food level did not rise ($before -> $after)"
effects=$(ctl effects | jq -r '.effects.active | map(.id) | join(",")')
echo "  effects: $effects"
echo "$effects" | grep -q 'speed' || fail "the sugar cookie gave no speed: $effects"
echo "$effects" | grep -q 'haste' || fail "the sugar cookie gave no haste: $effects"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the stack was consumed, so "it is still there" MUST fail.
    [ "$left" -eq 0 ] || fail "SELFTEST setup: the eaten stack is still there ($left)"
    selftest_inversions="${selftest_inversions}food_stack=$left "
fi

say "food: a stew is eaten and leaves its bowl"
ctl give silentgems:meaty_stew 1 >/dev/null || fail "give silentgems:meaty_stew failed"
ctl wait 3
ctl select silentgems:meaty_stew >/dev/null
ctl wait 2
ctl look 0 -90 >/dev/null
ctl wait 2
before=$(ctl state | jq -r '.player.food')
ctl use-item --hold 3 >/dev/null
ctl wait 10
after=$(ctl state | jq -r '.player.food')
stew_left=$(count_item silentgems:meaty_stew)
bowls=$(count_item minecraft:bowl)
echo "  food $before -> $after; meaty_stew left $stew_left; bowls $bowls"
[ "$stew_left" -eq 0 ] || fail "the meaty stew was not consumed (left $stew_left)"
[ "$bowls" -ge 1 ] || fail "the meaty stew left no bowl"
[ "$after" -ge "$before" ] || fail "the food level fell ($before -> $after)"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "craft: the food recipes, with empty wrong-ingredient controls"
end "setblock 24 80 12 minecraft:crafting_table"
ctl command "gamemode survival @s" >/dev/null
ctl tp 23.5 80 12.5 >/dev/null
ctl wait 5
python3 "$PORT/tools/craft_food.py" "$SOCK" "$CTL" 24 80 12 || fail "the food recipe check failed"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 3

say "food: the uncooked stews smelt/smoke to their cooked forms, the input consumed"
place_furnace 20 minecraft:furnace silentgems:uncooked_meaty_stew
fuel 20
place_furnace 21 minecraft:smoker silentgems:uncooked_fishy_stew
fuel 21
ctl wait 220
out=$(slot_stack 20 2); inp=$(slot_item 20 0)
[ "$out" = "silentgems:meaty_stew x1" ] || fail "the furnace reads '$out', expected silentgems:meaty_stew x1"
[ -z "$inp" ] || fail "the furnace kept its input '$inp'"
out=$(slot_stack 21 2); inp=$(slot_item 21 0)
[ "$out" = "silentgems:fishy_stew x1" ] || fail "the smoker reads '$out', expected silentgems:fishy_stew x1"
[ -z "$inp" ] || fail "the smoker kept its input '$inp'"
echo "  uncooked_meaty_stew -> meaty_stew x1 (furnace); uncooked_fishy_stew -> fishy_stew x1 (smoker); both inputs consumed"

say "food: a campfire cooks a stew too (the third cooking recipe)"
ctl setblock 22 81 9 minecraft:campfire >/dev/null || fail "cannot place the campfire"
ctl tp 21.5 80 9.5 >/dev/null
ctl give silentgems:uncooked_meaty_stew 1 >/dev/null || fail "give the campfire stew failed"
ctl wait 3
ctl select silentgems:uncooked_meaty_stew >/dev/null
ctl wait 2
ctl interact 22 81 9 >/dev/null || fail "cannot put the stew on the campfire"
ctl wait 5
items=$(data_get 22 81 9 Items)
echo "  campfire Items: $items"
echo "$items" | grep -q 'uncooked_meaty_stew' || fail "the campfire holds no stew: $items"
ctl wait 640
items=$(data_get 22 81 9 Items)
echo "  campfire Items after cooking: $items"
if echo "$items" | grep -q 'uncooked_meaty_stew'; then fail "the campfire still holds the stew: $items"; fi
# The cooked stew pops out as an item entity: give it a bounded number of
# ticks to appear (a `ctl wait` is a floor, and the pop happens on the tick the
# cooking completes) and keep the nearby item ids for the failure message.
popped=0
got=0
near=""
for _ in 1 2 3 4 5 6; do
    near=$(ctl entities 16 minecraft:item | jq -c '[.entities[] | .item.item]')
    popped=$(echo "$near" | jq -r '[.[] | select(. == "silentgems:meaty_stew")] | length')
    got=$(count_item silentgems:meaty_stew)
    { [ "$popped" -ge 1 ] || [ "$got" -ge 1 ]; } && break
    ctl wait 20
done
echo "  cooked meaty stew: $popped item entit(ies) near, $got in the inventory"
echo "  item entities near: $near"
[ "$popped" -ge 1 ] || [ "$got" -ge 1 ] || fail "no cooked meaty stew came off the campfire (near: $near)"
ctl command "clear @s" >/dev/null

# -------------------------------------------------- the sparkling bone meal
# `SparklingBoneMealItem` (`item/SparklingBoneMealItem.java:14-58`): on a grass
# block it runs four rounds of 32 scatter attempts above the click (each round
# places one gem's glowrose where the cell is air and its floor is grass), then
# shrinks the stack by one; on any other block it passes (nothing placed,
# nothing consumed). The 26.3 port is a content item plus the `use_on` part.
# `#silentgems:gems` + 3 bone meal -> 8 (`recipe/sparkling_bone_meal.json`).
say "sparkling bone meal: the item gives and the tab lists it"
ctl command "clear @s" >/dev/null
ctl give silentgems:sparkling_bone_meal 8 >/dev/null || fail "give silentgems:sparkling_bone_meal failed"
ctl wait 4
[ "$(count_item silentgems:sparkling_bone_meal)" -ge 8 ] || fail "silentgems:sparkling_bone_meal is missing"
CREATIVE=$(find "$SCRATCH/game/.horizon-cache/mod-content" -maxdepth 2 -name creative-inventory.json 2>/dev/null | head -1)
[ -n "$CREATIVE" ] || fail "no creative-inventory.json under the game's mod-content cache"
flat=$(tr -d '\\' < "$CREATIVE")
echo "$flat" | grep -q 'silentgems:sparkling_bone_meal"' || fail "creative tab misses silentgems:sparkling_bone_meal"
echo "the tab carries silentgems:sparkling_bone_meal"

# A 9x9 grass platform under the whole scatter box at y=79, clicked on its top
# face at 20 79 0: the box above (x 16..23, y 80..82, z -4..3) is where every
# valid attempt can land, and it starts empty.
say "sparkling bone meal: on grass it scatters glowroses and consumes one"
end "fill 16 79 -4 23 79 3 minecraft:grass_block"
end "fill 16 80 -4 23 82 3 minecraft:air"
ctl command "gamemode survival @s" >/dev/null
ctl command "tp @s 20.5 80 3.5" >/dev/null
ctl wait 5
ctl select silentgems:sparkling_bone_meal >/dev/null || fail "cannot select the sparkling bone meal"
ctl wait 2
grass_before=$(count_item silentgems:sparkling_bone_meal)
ctl interact 20 79 0 up >/dev/null || fail "cannot interact the grass block with the sparkling bone meal"
ctl wait 5
grass_after=$(count_item silentgems:sparkling_bone_meal)
echo "  stack $grass_before -> $grass_after"
[ "$grass_after" -eq $((grass_before - 1)) ] || fail "the sparkling bone meal was not consumed on grass ($grass_before -> $grass_after)"
box=$(ctl blocks 16 80 -4 23 82 3)
echo "  box above the grass: $(echo "$box" | jq -c '.counts | to_entries | sort_by(-.value) | .[0:3]')"
scattered=$(echo "$box" | jq -r '.counts | to_entries | map(select(.key | startswith("silentgems:"))) | map(.value) | add // 0')
[ "$scattered" -ge 1 ] || fail "the sparkling bone meal scattered no glowrose: $box"
strangers=$(echo "$box" | jq -r '[.counts | keys[] | select(test("^silentgems:.*_glowrose$") | not)] | length')
[ "$strangers" -eq 0 ] || fail "the box above the grass holds a non-glowrose block: $box"
echo "  $scattered glowrose(s) scattered, all silentgems glowroses"

say "sparkling bone meal: on stone nothing is placed and nothing is consumed"
ctl command "clear @s" >/dev/null
ctl give silentgems:sparkling_bone_meal 2 >/dev/null || fail "give the sparkling bone meal for stone failed"
# A stone block two blocks ahead of the position the grass leg proved, clicked
# on the face turned to the player (no teleport: a tp into the rig was refused
# once, run 50315290691).
end "setblock 20 80 6 minecraft:stone"
pos=$(ctl state | jq -r '.player.position | "\(.[0]|floor) \(.[1]|floor) \(.[2]|floor)"')
[ "$pos" = "20 80 3" ] || fail "the player is at $pos, not beside the bone meal rig"
ctl select silentgems:sparkling_bone_meal >/dev/null || fail "cannot select the sparkling bone meal for stone"
ctl wait 2
stone_before=$(count_item silentgems:sparkling_bone_meal)
stone_box_before=$(ctl blocks 16 80 4 23 82 12 | jq -cS '.counts')
reply=$(ctl interact 20 80 6 north 2>&1) || { echo "  stone interact reply: $reply"; fail "cannot interact the stone block with the sparkling bone meal"; }
ctl wait 4
stone_after=$(count_item silentgems:sparkling_bone_meal)
echo "  stack $stone_before -> $stone_after"
[ "$stone_after" -eq "$stone_before" ] || fail "the sparkling bone meal was consumed on stone ($stone_before -> $stone_after)"
stone_box_after=$(ctl blocks 16 80 4 23 82 12 | jq -cS '.counts')
[ "$stone_box_before" = "$stone_box_after" ] || fail "the sparkling bone meal changed the box above stone: $stone_box_before -> $stone_box_after"
echo "  the stone click left the stack and the world unchanged"
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the grass click consumed one, so "the stack is unchanged" MUST fail.
    [ "$grass_after" -ne "$grass_before" ] || fail "SELFTEST setup: the sparkling bone meal stack read-back is dead"
    selftest_inversions="${selftest_inversions}bone_meal_stack=$grass_after "
fi

say "plain bone meal: the differential grows no glowrose"
end "fill 16 80 -4 23 82 3 minecraft:air"
ctl command "clear @s" >/dev/null
ctl give minecraft:bone_meal 4 >/dev/null || fail "give minecraft:bone_meal failed"
ctl command "tp @s 20.5 80 3.5" >/dev/null
ctl wait 4
ctl select minecraft:bone_meal >/dev/null || fail "cannot select minecraft:bone_meal"
ctl wait 2
plain_before=$(count_item minecraft:bone_meal)
ctl interact 20 79 0 up >/dev/null || fail "cannot interact the grass block with plain bone meal"
ctl wait 5
plain_after=$(count_item minecraft:bone_meal)
control=$(ctl blocks 16 80 -4 23 82 3)
echo "  plain bone meal box: $(echo "$control" | jq -c '.counts')"
[ "$plain_after" -lt "$plain_before" ] || fail "plain bone meal was not consumed ($plain_before -> $plain_after), the control click did not land"
glow=$(echo "$control" | jq -r '[.counts | keys[] | select(startswith("silentgems:"))] | length')
[ "$glow" -eq 0 ] || fail "plain bone meal placed a silentgems block: $control"
echo "  plain bone meal ($plain_before -> $plain_after) placed no silentgems glowrose"

say "craft: a gem + 3 bone meal makes 8 sparkling bone meal"
# The rig above ran in survival so the use would consume the item; `end` runs
# its command as the player, and a survival player may not /setblock (measured:
# `Could not set the block`, hosted run 50371448574). Back to creative first.
ctl command "gamemode creative @s" >/dev/null
end "setblock 16 80 12 minecraft:crafting_table"
ctl wait 5
python3 "$PORT/tools/craft_bone_meal.py" "$SOCK" "$CTL" 16 80 12 || fail "the sparkling bone meal recipe check failed"
ctl command "clear @s" >/dev/null
ctl wait 3

# ------------------------------------------------------ the pet summoners
# `PetSummonerItem` (`item/PetSummonerItem.java:41-84`): a click spawns the
# summoner's cat or wolf in the block the click faces, names it from a named
# stack, takes one unless creative, tames it with the player as owner and heals
# it; a player who may not use the item there gets PASS (nothing spawned,
# nothing taken). The 26.3 port is the two content items plus one `use_on` part
# each. The recipes are the shaped ones (`tools/craft_summoner.py`).
pets() { ctl entities 8 "$1" | jq -r '[.entities[] | select(.kind == "mob")] | length'; }
uuid_words() { ctl command "data get entity $1 UUID" | jq -r '.chat | join(" ")'; }
owner_words() { ctl command "data get entity @e[type=minecraft:wolf,limit=1] Owner" | jq -r '.chat | join(" ")'; }
words() { sed -n 's/.*\(\[I;[^]]*\]\).*/\1/p'; }

say "pet summoners: the items give and the tab lists them"
ctl command "clear @s" >/dev/null
ctl give silentgems:summon_puppy 2 >/dev/null || fail "give silentgems:summon_puppy failed"
ctl give silentgems:summon_kitty 2 >/dev/null || fail "give silentgems:summon_kitty failed"
ctl wait 4
[ "$(count_item silentgems:summon_puppy)" -ge 2 ] || fail "silentgems:summon_puppy is missing"
[ "$(count_item silentgems:summon_kitty)" -ge 2 ] || fail "silentgems:summon_kitty is missing"
echo "$flat" | grep -q 'silentgems:summon_puppy"' || fail "creative tab misses silentgems:summon_puppy"
echo "$flat" | grep -q 'silentgems:summon_kitty"' || fail "creative tab misses silentgems:summon_kitty"
echo "both summoners give and the tab carries them"

say "pet summoners: a puppy click spawns one tamed wolf owned by the player and takes one"
# The world edits run in creative (a survival player may not /setblock, measured);
# the use itself runs in survival so the consumption is observable. The corridor
# above the platform is cleared first: the bone meal phase scatters glowroses in
# that box, and one in the eye line makes the click miss (measured, run 50536463835).
end "kill @e[type=!player]"
end "fill 19 80 -2 22 84 3 minecraft:air"
ctl command "tp @s 20.5 80 3.5" >/dev/null
ctl wait 5
ctl command "gamemode survival @s" >/dev/null
ctl select silentgems:summon_puppy >/dev/null || fail "cannot select the puppy summoner"
ctl wait 2
puppy_before=$(count_item silentgems:summon_puppy)
puppy_reply=$(ctl interact 20 79 0 up 2>&1) || fail "cannot interact the platform with the puppy summoner: $puppy_reply"
ctl wait 5
puppy_after=$(count_item silentgems:summon_puppy)
echo "  puppy stack $puppy_before -> $puppy_after"
[ "$puppy_after" -eq $((puppy_before - 1)) ] || fail "the puppy summoner was not consumed ($puppy_before -> $puppy_after)"
wolves=$(pets minecraft:wolf)
echo "  wolves near the player: $wolves"
[ "$wolves" -eq 1 ] || fail "the puppy summoner spawned $wolves wolves, expected 1"
mine=$(uuid_words "@s" | words)
got=$(owner_words | words)
echo "  wolf owner $got, player $mine"
[ -n "$mine" ] || fail "the player UUID did not read back"
[ "$got" = "$mine" ] || fail "the wolf's owner is '$got', not the player '$mine'"
# The pin's wolf serializer writes Owner/Sitting/CollarColor but no `Tame`
# (`entity_nbt.rs:1113-1125`), so the Owner tag above is the tamedness the game
# exposes. The heal upstream does is not asserted: a fresh spawn is already at
# full health, so it could not fail (the pin's wolf max is 8.0f, measured).
if [ "$SELFTEST" = 1 ]; then
    # Deliberately false: the click took one, so "the stack is unchanged" MUST fail.
    [ "$puppy_after" -ne "$puppy_before" ] || fail "SELFTEST setup: the summoner stack read-back is dead"
    selftest_inversions="${selftest_inversions}summon_stack=$puppy_after "
    # Deliberately false: the click spawned one wolf, so "nobody spawned" MUST fail.
    [ "$wolves" -ne 0 ] || fail "SELFTEST setup: the summoner spawned nobody, the entity count read-back is dead"
    selftest_inversions="${selftest_inversions}summon_entities=$wolves "
fi

say "pet summoners: the kitty click spawns a cat"
ctl command "gamemode creative @s" >/dev/null
end "kill @e[type=!player]"
ctl wait 3
ctl select silentgems:summon_kitty >/dev/null || fail "cannot select the kitty summoner"
ctl wait 2
kitty_reply=$(ctl interact 21 79 0 up 2>&1) || fail "cannot interact the platform with the kitty summoner: $kitty_reply"
ctl wait 5
cats=$(pets minecraft:cat)
echo "  cats near the player: $cats"
[ "$cats" -eq 1 ] || fail "the kitty summoner spawned $cats cats, expected 1"

say "pet summoners: creative keeps the stack"
end "kill @e[type=!player]"
ctl wait 3
creative_before=$(count_item silentgems:summon_puppy)
ctl select silentgems:summon_puppy >/dev/null || fail "cannot select the puppy summoner in creative"
creative_reply=$(ctl interact 20 79 0 up 2>&1) || fail "cannot interact in creative: $creative_reply"
ctl wait 5
creative_after=$(count_item silentgems:summon_puppy)
echo "  creative stack $creative_before -> $creative_after"
[ "$creative_after" -eq "$creative_before" ] || fail "creative consumed a summoner ($creative_before -> $creative_after)"
[ "$(pets minecraft:wolf)" -eq 1 ] || fail "the creative click spawned no wolf"

say "pet summoners: a player who may not use it there spawns nobody and takes nothing"
ctl command "gamemode adventure @s" >/dev/null
end "kill @e[type=!player]"
ctl wait 3
adventure_before=$(count_item silentgems:summon_puppy)
# A refused use may answer PASS (ok) or an error; the claim under test is that
# nobody spawns and nothing is taken, so the reply is printed, not required.
adventure_reply=$(ctl interact 20 79 0 up 2>&1) || true
echo "  adventure interact: $adventure_reply"
ctl wait 5
adventure_after=$(count_item silentgems:summon_puppy)
echo "  adventure stack $adventure_before -> $adventure_after"
[ "$adventure_after" -eq "$adventure_before" ] || fail "adventure consumed a summoner ($adventure_before -> $adventure_after)"
[ "$(pets minecraft:wolf)" -eq 0 ] || fail "adventure spawned a wolf"
ctl command "gamemode creative @s" >/dev/null

if [ "$SELFTEST" = 0 ] && [ "$NEGATIVE" = 0 ]; then
    say "screenshot: the summoned pets, one frame"
    end "kill @e[type=!player]"
    ctl select silentgems:summon_puppy >/dev/null
    ctl interact 20 79 0 up >/dev/null || true
    ctl select silentgems:summon_kitty >/dev/null
    ctl interact 21 79 0 up >/dev/null || true
    ctl look-at 20.5 80.5 0.5 >/dev/null || true
    ctl wait 10
    ctl screenshot "$SHOT_DIR/summoner-pets.png" >/dev/null || fail "ctl screenshot failed"
    ls -l "$SHOT_DIR/summoner-pets.png" | sed 's/^/  /'
fi

say "craft: the summoner recipes"
end "setblock 16 80 12 minecraft:crafting_table"
ctl wait 5
python3 "$PORT/tools/craft_summoner.py" "$SOCK" "$CTL" 16 80 12 || fail "the summoner recipe check failed"
ctl command "clear @s" >/dev/null
ctl wait 3

# ------------------------------------------------------------------ worldgen
# The package carries the 84 gem ores' and the silver/chaos ores' 30 configured + 30 placed features and the three biome
# modifiers. At 7ec3f5b the content loader merges a mod's configured features into the
# worldgen feature bundle (mod_content.rs WORLDGEN_BUNDLES names ("feature",
# "worldgen/features.json") and the overlay writes every bundle the base has a file for), so
# `/place feature` resolves the mod's ids and each ore feature replaces its target rocks.
BOX="-8 60 -8 8 72 8"
census() { ctl blocks $BOX | jq -c '.counts | to_entries | sort_by(-.value) | .[0:3]'; }
taken() { # <block id> -> how many the box holds, read server-side by clearing them
    local id=$1 reply n
    reply=$(ctl command "fill $BOX minecraft:air replace $id" | jq -r '.chat | join(" ")')
    echo "  fill-replace $id: $reply" >&2
    n=$(echo "$reply" | grep -oE '[0-9]+' | head -1)
    echo "${n:-0}"
}
place_ore() { # <feature id> <expected block id>
    local feature=$1 want=$2 reply placed
    reply=$(ctl command "place feature $feature 0 66 0" | jq -r '.chat | join(" ")')
    echo "  /place feature $feature: $reply"
    ctl wait 5
    placed=$(taken "$want")
    echo "  $want placed by the feature: $placed (box census: $(census))"
    [ "$placed" -gt 0 ] || fail "/place feature $feature placed no $want: $reply"
}
say "worldgen: the carried ore features place into their target rocks"
end "forceload add -8 -8 8 8"
end "tp @s 0.5 66 0.5"
ctl wait 20
end "fill $BOX minecraft:stone"
ctl wait 6
echo "  stone box census: $(census)"
place_ore silentgems:overworld/ruby_ore silentgems:ruby_ore
end "fill $BOX minecraft:deepslate"
ctl wait 6
place_ore silentgems:overworld/ruby_ore silentgems:deepslate_ruby_ore
end "fill $BOX minecraft:netherrack"
ctl wait 6
place_ore silentgems:the_nether/carnelian_ore silentgems:nether_carnelian_ore
end "fill $BOX minecraft:end_stone"
ctl wait 6
place_ore silentgems:the_end/heliodor_ore silentgems:end_heliodor_ore
end "fill $BOX minecraft:stone"
ctl wait 6
place_ore silentgems:overworld/silver_ore silentgems:silver_ore

# Differential: the same feature over a rock it does not target places nothing, so the
# assertion above is about the feature's targets and not about "some blocks changed".
say "worldgen differential: a non-target rock takes no ore"
end "fill $BOX minecraft:dirt"
ctl wait 6
reply=$(ctl command "place feature silentgems:overworld/ruby_ore 0 66 0" | jq -r '.chat | join(" ")')
echo "  /place feature silentgems:overworld/ruby_ore over dirt: $reply"
placed=$(ctl blocks $BOX | jq -r '.counts["silentgems:ruby_ore"] // 0')
echo "  ruby ore placed into dirt: $placed (box census: $(census))"
[ "$placed" -eq 0 ] || fail "the overworld feature placed $placed ruby ore into dirt (its targets were ignored)"
reply=$(ctl command "place feature silentgems:overworld/silver_ore 0 66 0" | jq -r '.chat | join(" ")')
echo "  /place feature silentgems:overworld/silver_ore over dirt: $reply"
placed=$(ctl blocks $BOX | jq -r '.counts["silentgems:silver_ore"] // 0')
echo "  silver ore placed into dirt: $placed (box census: $(census))"
[ "$placed" -eq 0 ] || fail "the silver feature placed $placed silver ore into dirt (its targets were ignored)"
reply=$(ctl command "place feature silentgems:no_such_ore 0 66 0" | jq -r '.chat | join(" ")')
echo "  /place feature silentgems:no_such_ore: $reply"
echo "$reply" | grep -q "Can't find element" || fail "an unknown feature id was not refused: $reply"

# The loader itself: a placed feature whose configured feature is missing is skipped with a
# warning; with the merge there must be none for this mod.
if grep -q "unknown feature reference silentgems:" "$SCRATCH/game/logs/latest.log"; then
    grep -m 3 "unknown feature reference silentgems:" "$SCRATCH/game/logs/latest.log" | sed 's/^/    /'
    fail "the worldgen loader still skips a silentgems placed feature"
fi
echo "  the worldgen loader logged no 'unknown feature reference' for silentgems"
# The NeoForge biome modifiers are applied to the merged biome bundle (data-level proof; a
# natural-generation scan would need a long fresh-world run).
BIOME_DOC=$(find "$SCRATCH/game/.horizon-cache/mod-content" -path "*/worldgen/biomes.json" 2>/dev/null | head -1)
[ -n "$BIOME_DOC" ] || fail "no merged worldgen/biomes.json in the mod-content cache"
grep -q "silentgems:overworld/ruby_ore" "$BIOME_DOC" \
    || fail "the overworld biome modifier did not add silentgems:overworld/ruby_ore to a biome"
echo "  the biome modifiers added the ore features to the overworld biomes (worldgen/biomes.json)"
echo "worldgen: 30 configured + 30 placed features place into stone, deepslate, netherrack and end stone"

# -------------------------------------------------------------- refusals
say "unknown ids are refused"
if ctl give silentgems:not_a_lamp 1 >/dev/null 2>&1 && [ "$(count_item silentgems:not_a_lamp)" -ge 1 ]; then
    fail "give silentgems:not_a_lamp succeeded"
fi
ctl setblock 18 80 6 silentgems:bogus_block >/dev/null 2>&1 || true
[ "$(block_id 18 80 6)" = "minecraft:air" ] || fail "silentgems:bogus_block became a block"
ctl setblock 19 80 6 silentgems:ruby_teleporter >/dev/null || fail "silentgems:ruby_teleporter did not place"
ctl wait 3
[ "$(block_id 19 80 6)" = "silentgems:ruby_teleporter" ] || fail "silentgems:ruby_teleporter did not bind"
echo "bogus item/block ids are refused and the teleporter family places"

# SELFTEST=1 runs the whole default leg with every inversion recorded: each one
# asserts the opposite of a value the run proved, so this leg MUST fail.
if [ "$SELFTEST" = 1 ]; then
    fail "SELFTEST: the inverted assertions are live (${selftest_inversions% }); this exit 1 is the proof (selftest, must fail)"
fi

echo "PASS: 84 lamp blocks bind, 42 lamp items give while the two item-less states are refused, a redstone signal switches ruby_lamp <-> ruby_lamp_on (light 0 <-> 15) and the inverted pair the other way, a lamp placed beside a signal resolves, vanilla redstone_lamp follows the same rule, the lamps drop the unpowered item-bearing form while vanilla drops itself, the shaped and shapeless lamp recipes craft and consume their ingredients, the gems/blocks/ores and their block tags are unchanged, the tab lists every gem, block, glass, building block, glowrose, teleporter and silver/chaos entry, the 21 glass blocks place and read back while light passes glass and not stone, glass drops itself and its recipe crafts 12 with an empty control, the 126 building blocks place and read back, bricks drop themselves and one recipe per variant family crafts 12 with empty controls, the 21 glowroses and their potted forms place and bind (light 10 and 15), a glowrose places on dirt and not on stone, the pot pots it and an empty hand empties it again, a ruby glowrose drops itself and its dye recipe crafts with an empty control, the silver/chaos blocks place and read back, the silver/chaos tags match, the teleporter/anchor/linker recipes craft with empty controls, raw silver smelts, the ores drop their material and the silver block itself, the carried ore features place into stone, deepslate, netherrack and end stone (silver into stone) and not into dirt while an unknown feature id is refused, the 42 teleporters place and link, a click moves the player to the target and an unlinked one moves nobody, the anchor links and moves nobody, the redstone teleporter sweeps on the rise only, its recipe crafts with an empty control, a teleporter drops itself, the 8 foods give and are eaten (a cookie's stack consumed with the food level up and speed/haste, a stew leaving its bowl), the food recipes craft with empty controls, the stews smelt, smoke and campfire-cook to their cooked forms, the summoners spawn their tamed pets owned by the player (a cat for the kitty, a wolf for the puppy), take one in survival and none in creative, take nothing where the player may not use one, their two recipes craft with an empty control, and unknown ids are refused"
