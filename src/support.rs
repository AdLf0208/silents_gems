//! The lamp rule's game glue: a queued neighbour write, applied after the level's tick.
//!
//! Upstream's `GemLampBlock` switches its own block to the one its state table names, on place,
//! on a neighbour change and on a scheduled tick (`block/GemLampBlock.java:44-66`). A `BlockPart`
//! is the scoped way to hear the neighbour change, but that hook's host cannot write the level,
//! so this module keeps the positions it must revisit and applies them at
//! `Hooks::level_tick_post`, where the level can be written — the
//! same one-tick shape More Red and Glassential use.
//!
//! The queue holds positions only: at the tick the current block id is parsed back to
//! (gem, state) with [`crate::runtime::lamp_of`], so a position whose block changed in between
//! (broken, replaced by a player) is simply dropped. A write made here reports `block_changed`
//! like any other; that queues the position once more, and the next tick finds the target equal
//! to the current state and writes nothing, so the rule settles in one pass.

use std::collections::{BTreeMap, BTreeSet};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Mutex, MutexGuard, OnceLock};

use mod_api::{
    self, BlockChangedEvent, BlockFace, BlockPart, BlockUpdateFlags, CanSurviveEvent, Compound,
    HostSide, HostTransaction, Identifier, InteractionResult, ItemPart, ItemPlace, ItemResource,
    ItemStack, LevelHost, LevelRef, LevelTicksHost, LivingRef, NeighborChangedEvent,
    OnItemUseFirstEvent, Registrar, ServerHost, SpawnReason, StateForPlacementEvent, Tag, Text,
    UseItemOnEvent, UseOnEvent, UseWithoutItemEvent,
};

use crate::runtime;

/// The lamp's block part, attached to every one of the 84 lamp blocks.
///
/// The hook fires only for the blocks the part is attached to, which is what keeps a neighbour
/// update of an unrelated block from reaching this port at all.
pub struct Lamp;

#[mod_api::horizon_part]
impl BlockPart for Lamp {
    /// `GemLampBlock.neighborChanged`: remember the lamp for this tick's write pass.
    fn neighbor_changed(&self, _level: &mut dyn LevelTicksHost, event: &mut NeighborChangedEvent) {
        enqueue(
            event.dimension.key().id(),
            [event.pos.x, event.pos.y, event.pos.z],
        );
    }
}

/// How many positions one level may keep queued. A `/fill` of lamp blocks enqueues one entry per
/// block, and the pass below drains them all; the cap only bounds a pathological edit.
const MAX_QUEUED: usize = 8192;

/// The positions a lamp rule still owes, per dimension.
#[derive(Default)]
struct Queue {
    by_level: BTreeMap<&'static str, BTreeSet<[i32; 3]>>,
}

fn locked() -> MutexGuard<'static, Queue> {
    static QUEUE: OnceLock<Mutex<Queue>> = OnceLock::new();
    QUEUE
        .get_or_init(|| Mutex::new(Queue::default()))
        .lock()
        .expect("the lamp queue lock is never held across a panic")
}

fn enqueue(dimension: &'static str, pos: [i32; 3]) {
    let mut queue = locked();
    let waiting = queue.by_level.entry(dimension).or_default();
    if waiting.len() < MAX_QUEUED {
        waiting.insert(pos);
    }
}

fn take(dimension: &str) -> Vec<[i32; 3]> {
    locked()
        .by_level
        .remove(dimension)
        .map(|waiting| waiting.into_iter().collect())
        .unwrap_or_default()
}

/// Attach [`Lamp`] to every lamp block the package declares, and the pot
/// parts to every glowrose and potted glowrose.
pub fn declare(r: &mut dyn Registrar) {
    for id in runtime::lamp_block_ids() {
        let block = r.block_key(&id);
        r.block_part(block, Lamp);
    }
    for gem in runtime::GEMS {
        let item = r.item_key(&runtime::GlowroseForm::Plant.block_id(gem.name));
        r.item_part(item, GlowrosePotItem);
        let plant = r.block_key(&runtime::GlowroseForm::Plant.block_id(gem.name));
        r.block_part(plant, GlowroseSoil);
        let potted = r.block_key(&runtime::GlowroseForm::Potted.block_id(gem.name));
        r.block_part(potted, PottedGlowrose);
    }
    // The teleporter family: one declared block entity type over the 42 blocks
    // and the anchor (upstream's `silentgems:teleporter`), a block part for the
    // click, the linker and the redstone sweep, and the linker item part.
    let teleporters = runtime::teleporter_block_ids();
    let mut blocks: Vec<&str> = teleporters.iter().map(String::as_str).collect();
    blocks.push(runtime::TELEPORTER_ANCHOR);
    let _ = r.block_entity_type("teleporter").blocks(&blocks).build();
    for id in &teleporters {
        let block = r.block_key(id);
        r.block_part(block, TeleporterPart);
    }
    let anchor = r.block_key(runtime::TELEPORTER_ANCHOR);
    r.block_part(anchor, TeleporterPart);
    // The sparkling bone meal's scatter.
    let bone_meal = r.item_key(runtime::SPARKLING_BONE_MEAL);
    r.item_part(bone_meal, SparklingBoneMeal);
    // The two pet summoners: one item part each, spawning their pet on a click.
    for summoner in runtime::Summoner::ALL {
        let item = r.item_key(summoner.item_id());
        r.item_part(item, PetSummoner(summoner));
    }
}

/// A block was committed in the world: a lamp that was placed (or written) is due a check.
///
/// This is the `onPlace` half of upstream's rule. It runs for every block change in the level, so
/// it rejects anything whose new block id is not one of the 84 before it touches the queue.
pub fn on_block_changed(level: &dyn LevelHost, event: &mut BlockChangedEvent) {
    let Some(id) = level.state_block(event.new) else {
        return;
    };
    if runtime::lamp_of(id).is_none() {
        return;
    }
    if event.old == event.new {
        return;
    }
    enqueue(
        event.dimension.key().id(),
        [event.pos.x, event.pos.y, event.pos.z],
    );
}

/// Apply the queued lamps for the level that just ticked.
///
/// A lamp takes the state its own table names for the signal it reads now
/// (`runtime::LampState::with_power`); a lamp already in that state is left untouched, which is
/// what makes the pass idempotent and the reported `block_changed` harmless.
pub fn on_level_tick_post(host: &mut dyn ServerHost, level: LevelRef) {
    if !level.in_place(&*host) {
        return;
    }
    let Some(dimension) = level.dimension().id(&*host) else {
        return;
    };
    let waiting = take(dimension.as_str());
    if waiting.is_empty() {
        return;
    }
    for pos in waiting {
        let Some(block) = level.block(&*host, pos) else {
            continue;
        };
        let id = block.id(&*host);
        let Some((gem, current)) = runtime::lamp_of(&id) else {
            if matches!(
                runtime::teleporter_of(&id),
                Some((_, runtime::TeleporterKind::Redstone))
            ) {
                sweep_redstone_teleporter(host, level, pos);
            }
            continue;
        };
        let powered = level.best_neighbor_signal(&*host, pos).unwrap_or(0) > 0;
        let target = current.with_power(powered);
        if target == current {
            continue;
        }
        let Some(state) = host.block_state_id(&target.block_name(gem.name)) else {
            continue;
        };
        // `UPDATE_CLIENTS`, as upstream's `world.setBlock(pos, newState, UPDATE_CLIENTS)`:
        // the state change reaches the client without a neighbour broadcast that would queue
        // every lamp beside it again.
        let _ = level.set_block(host, pos, state, BlockUpdateFlags::CLIENTS);
    }
}

/// Upstream's `GemRedstoneTeleporterBlock.neighborChanged`: on the rising edge of a
/// signal (at the block or above it) sweep every entity in `AABB(pos).inflate(5)` to the
/// stored destination and set `triggered`; on the falling edge clear it.
fn sweep_redstone_teleporter(host: &mut dyn ServerHost, level: LevelRef, pos: [i32; 3]) {
    let Some(state) = level.block_state(&*host, pos) else {
        return;
    };
    let Some(state_string) = host.block_state_string(state) else {
        return;
    };
    let triggered = state_string.contains("triggered=true");
    let above = [pos[0], pos[1] + 1, pos[2]];
    let powered = level.best_neighbor_signal(&*host, pos).unwrap_or(0) > 0
        || level.best_neighbor_signal(&*host, above).unwrap_or(0) > 0;
    match runtime::redstone_edge(powered, triggered) {
        runtime::RedstoneEdge::Rising => {
            let destination = host
                .block_entity(level, pos)
                .and_then(|entity| entity.data(&*host))
                .and_then(|data| destination_from(&data));
            if let Some(destination) = destination {
                let (min, max) = runtime::teleport_box(pos);
                if let Some(entities) = level.entities_in(&*host, min, max) {
                    let here = level.dimension().id(&*host);
                    let target = [
                        f64::from(destination.pos[0]) + 0.5,
                        f64::from(destination.pos[1]),
                        f64::from(destination.pos[2]) + 0.5,
                    ];
                    for entity in entities {
                        if here.as_deref() == Some(destination.dimension.as_str()) {
                            entity.teleport_to(host, target, None);
                        } else {
                            entity.teleport_to_level(host, &destination.dimension, target, None);
                        }
                    }
                }
            }
            write_triggered(host, level, pos, &state_string, true);
        }
        runtime::RedstoneEdge::Falling => {
            write_triggered(host, level, pos, &state_string, false);
        }
        runtime::RedstoneEdge::Hold => {}
    }
}

/// Set the `triggered` property on the block at `pos`, keeping the other properties.
fn write_triggered(
    host: &mut dyn ServerHost,
    level: LevelRef,
    pos: [i32; 3],
    state_string: &str,
    triggered: bool,
) {
    let Some(target) = runtime::with_triggered(state_string, triggered) else {
        return;
    };
    let Some(state) = host.block_state_id(&target) else {
        return;
    };
    let _ = level.set_block(host, pos, state, BlockUpdateFlags::CLIENTS);
}

/// The `Destination` compound the teleporter block entity stores (upstream's
/// `TeleporterBlockEntity.DESTINATION_TAG` around a `DimPos` codec).
fn destination_compound(destination: &runtime::Destination) -> Compound {
    let mut nbt = Compound::new();
    nbt.insert(
        "Destination".into(),
        Tag::String(destination.key().as_str().into()),
    );
    nbt
}

/// Read [`destination_compound`] back; `None` when the tag is absent or malformed.
fn destination_from(data: &Compound) -> Option<runtime::Destination> {
    match data.get(&"Destination".into()) {
        Some(Tag::String(key)) => runtime::Destination::parse(&key.to_string_lossy()),
        _ => None,
    }
}

/// The teleporter's block/block-entity part: the click teleport and the redstone sweep.
pub struct TeleporterPart;

#[mod_api::horizon_part]
impl BlockPart for TeleporterPart {
    /// `AbstractTeleporterBlock.useWithoutItem`: a click teleports the player to the
    /// stored destination; without one the click is still consumed (upstream's silent
    /// SUCCESS).
    fn use_without_item(
        &self,
        host: &mut dyn ServerHost,
        event: &mut UseWithoutItemEvent<'_>,
    ) -> Option<InteractionResult> {
        let pos = event.click.pos;
        let dimension = event.click.dimension.key().id();
        let level = host.level(dimension)?;
        let block = level.block(&*host, pos)?;
        runtime::teleporter_of(&block.id(&*host))?;
        let destination = host
            .block_entity(level, pos)
            .and_then(|entity| entity.data(&*host))
            .and_then(|data| destination_from(&data));
        if let Some(destination) = destination {
            let target = [
                f64::from(destination.pos[0]) + 0.5,
                f64::from(destination.pos[1]),
                f64::from(destination.pos[2]) + 0.5,
            ];
            let traveler = host.player(event.click.player)?.entity();
            if destination.dimension == dimension {
                traveler.teleport_to(host, target, None);
            } else {
                traveler.teleport_to_level(host, &destination.dimension, target, None);
            }
        }
        Some(InteractionResult::Success)
    }

    /// Queue the block for the tick's redstone pass (the pass decides by id).
    fn neighbor_changed(&self, _level: &mut dyn LevelTicksHost, event: &mut NeighborChangedEvent) {
        enqueue(
            event.dimension.key().id(),
            [event.pos.x, event.pos.y, event.pos.z],
        );
    }

    /// `AbstractTeleporterBlock.getStateForPlacement`: the horizontal facing of the placer.
    fn state_for_placement(
        &self,
        level: &dyn LevelHost,
        event: &mut StateForPlacementEvent<'_>,
    ) -> Option<Option<mod_api::BlockState>> {
        let id = level.state_block(event.state)?;
        runtime::teleporter_like(id).then_some(())?;
        let target = format!(
            "{id}[facing={}]",
            runtime::facing_for_yaw(event.context.yaw)
        );
        Some(level.block_state_id(&target))
    }

    /// `TeleporterLinker.useOn`: the first click stores a teleporter, the second links
    /// both ends one block up. The click is answered only for the linker; every other
    /// held item is the pin's own click.
    fn use_item_on(
        &self,
        host: &mut dyn ServerHost,
        event: &mut UseItemOnEvent<'_>,
    ) -> Option<InteractionResult> {
        let stack = event.click.stack?;
        if stack.item().id(&*host) != LINKER {
            return None;
        }
        let pos = event.click.pos;
        let dimension = event.click.dimension.key().id();
        let level = host.level(dimension)?;
        let clicked = level.block(&*host, pos)?.id(&*host);
        runtime::teleporter_like(&clicked).then_some(())?;
        let player = host.player(event.click.player)?;
        let here = runtime::Destination::new(dimension, pos);
        let stored = pending_links().remove(&event.click.player);
        match stored {
            None => {
                pending_links().insert(event.click.player, here);
                let _ = player.tell(host, Text::literal("Teleporter position stored!"));
            }
            Some(stored) => {
                // Upstream links each end to the other's position one block up
                // (`clickedDimPos.offset(Direction.UP, 1)`), so a traveler lands on
                // top of the target instead of inside it.
                let here_above = runtime::Destination::above(dimension, pos);
                let stored_above = runtime::Destination::above(&stored.dimension, stored.pos);
                let linked = link(host, &stored, &here_above) && link(host, &here, &stored_above);
                let line = if linked {
                    "Teleporters linked!"
                } else {
                    "Could not link the teleporters"
                };
                let _ = player.tell(host, Text::literal(line));
            }
        }
        Some(InteractionResult::Success)
    }
}

/// The linker's pending first click, per player.
///
/// Upstream stores it on the item stack (`GemsDataComponents.LINKED_POS`); the pin's
/// click hooks hand the stack read-only and have no held-stack write, so the port keeps it
/// here for the session (recorded deviation).
fn pending_links() -> MutexGuard<'static, BTreeMap<u128, runtime::Destination>> {
    static PENDING: OnceLock<Mutex<BTreeMap<u128, runtime::Destination>>> = OnceLock::new();
    PENDING
        .get_or_init(|| Mutex::new(BTreeMap::new()))
        .lock()
        .expect("the linker map lock is never held across a panic")
}

/// The linker item's id (`GemsItems.TELEPORTER_LINKER`).
const LINKER: &str = "silentgems:teleporter_linker";

/// Write `to` as the destination of the teleporter at `from`; false when it is not loaded.
fn link(host: &mut dyn ServerHost, from: &runtime::Destination, to: &runtime::Destination) -> bool {
    let Some(level) = host.level(&from.dimension) else {
        return false;
    };
    let Some(entity) = host.block_entity(level, from.pos) else {
        return false;
    };
    entity.merge_data(host, destination_compound(to)).is_ok()
}

/// The glowrose item's part: a glowrose on an empty flower pot fills it.
///
/// Upstream links each potted block to its plant in the flower pot's static map
/// (`FlowerPotBlock.addPlant`, `Gems.java:533`). A 26.3 content declaration cannot
/// set that link (the potted block's link is its template's), so the port applies
/// the same rule from [`runtime::pot_action`] at the item's first say on the click.
pub struct GlowrosePotItem;

#[mod_api::horizon_part]
impl ItemPart for GlowrosePotItem {
    /// `IItemExtension.onItemUseFirst`: an answer ends the click before the pot's own
    /// `useItemOn`, so the pot is written and the item taken here, as vanilla does both.
    fn on_item_use_first(
        &self,
        host: &mut dyn ServerHost,
        event: &mut OnItemUseFirstEvent<'_>,
    ) -> Option<InteractionResult> {
        let (player, hand, pos) = (event.click.player, event.click.hand, event.click.pos);
        let held = event.stack.item().id(&*host);
        let dimension = event.click.dimension.key().id();
        let level = host.level(dimension)?;
        let clicked = level.block(&*host, pos)?.id(&*host);
        let runtime::PotAction::Pot(gem) = runtime::pot_action(&clicked, Some(&held))? else {
            return None;
        };
        let potted = host.block_state_id(&runtime::GlowroseForm::Potted.block_id(gem.name))?;
        let place = ItemPlace::PlayerHand { player, hand };
        let resource = ItemResource::of(event.stack);
        let taken = host
            .transaction(|host, tx| -> Result<u32, ()> {
                Ok(place.extract(host, tx, &resource, 1))
            })
            .unwrap_or(0);
        if taken == 0 {
            return None;
        }
        match level.set_block(
            host,
            pos,
            potted,
            BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS,
        ) {
            Ok(true) => Some(InteractionResult::Success),
            // The pot did not take the write: hand the taken item back.
            _ => {
                let _ = host.transaction(|host, tx| -> Result<u32, ()> {
                    Ok(place.insert(host, tx, &resource, 1))
                });
                None
            }
        }
    }
}

/// The glowrose plant's block part: upstream's widened `mayPlaceOn`.
///
/// `GlowroseBlock.mayPlaceOn` accepts the plant's usual soil plus the nether
/// base stones, nylium, nether quartz ore and end stones. The pin's rule for a
/// content block is its template's, so this part answers only for the extra
/// soils; everything else is vanilla's `TagBelow:minecraft:supports_vegetation`.
pub struct GlowroseSoil;

#[mod_api::horizon_part]
impl BlockPart for GlowroseSoil {
    /// `BlockState.canSurvive` on an authoritative server: true for an extra
    /// soil, no answer (the block's own rule) otherwise.
    fn can_survive(&self, level: &dyn LevelHost, event: &mut CanSurviveEvent) -> Option<bool> {
        let below = level.block_state([event.pos.x, event.pos.y - 1, event.pos.z])?;
        let id = level.state_block(below)?;
        runtime::glowrose_may_place_on(id).then_some(true)
    }
}

/// The potted glowrose's block part: an empty hand takes the plant out.
pub struct PottedGlowrose;
#[mod_api::horizon_part]
impl BlockPart for PottedGlowrose {
    /// `FlowerPotBlock.useWithoutItem`: the pot empties and the plant goes back to the
    /// player, as the pin's vanilla branch does for a linked potted block.
    fn use_without_item(
        &self,
        host: &mut dyn ServerHost,
        event: &mut UseWithoutItemEvent<'_>,
    ) -> Option<InteractionResult> {
        let state = host.block_state_string(event.state)?;
        let name = state.split('[').next().unwrap_or(&state);
        let (gem, _) = runtime::glowrose_of(name)?;
        let (player, hand, pos) = (event.click.player, event.click.hand, event.click.pos);
        let dimension = event.click.dimension.key().id();
        let level = host.level(dimension)?;
        let pot = host.block_state_id("minecraft:flower_pot")?;
        if !level
            .set_block(
                host,
                pos,
                pot,
                BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS,
            )
            .ok()?
        {
            return None;
        }
        let plant = runtime::GlowroseForm::Plant.block_id(gem.name);
        let item = host.item_key(&Identifier::parse(&plant).ok()?)?;
        let place = ItemPlace::PlayerHand { player, hand };
        let resource = ItemResource::of(&ItemStack::of(item));
        let _ = host.transaction(|host, tx| -> Result<u32, ()> {
            Ok(place.insert(host, tx, &resource, 1))
        });
        Some(InteractionResult::Success)
    }
}

/// The sparkling bone meal's item part: upstream's `useOn` scatter.
///
/// `SparklingBoneMealItem.useOn` (`item/SparklingBoneMealItem.java:14-58`) runs
/// only when the clicked block is a grass block; otherwise it passes with
/// nothing placed and nothing consumed. On grass it scatters glowroses above
/// the click (the rule in [`runtime::sparkle`]) and shrinks the stack by one,
/// even when no attempt found a spot.
pub struct SparklingBoneMeal;

#[mod_api::horizon_part]
impl ItemPart for SparklingBoneMeal {
    /// `SparklingBoneMealItem.useOn`: on grass, scatter and consume one.
    fn use_on(&self, host: HostSide<'_>, event: &mut UseOnEvent<'_>) -> Option<InteractionResult> {
        let HostSide::Server(host) = host else {
            // Upstream answers SUCCESS on the client for grass; this part
            // predicts nothing, so the server's answer is the only one.
            return None;
        };
        let player = host.player(event.player)?;
        let level = player.level(&*host)?;
        let clicked = level.block(&*host, event.pos)?.id(&*host);
        if clicked != runtime::GRASS_BLOCK {
            // Upstream's PASS: the click is not consumed and nothing is taken.
            return None;
        }
        let above = [event.pos[0], event.pos[1] + 1, event.pos[2]];
        let mut draws = runtime::Scatter::seeded(scatter_seed(event.pos, event.player));
        let placements = {
            let world = LevelSparkle {
                host: &*host,
                level,
            };
            runtime::sparkle(&mut draws, above, &world)
        };
        for (gem, pos) in placements {
            let id = runtime::GlowroseForm::Plant.block_id(gem.name);
            let Some(state) = host.block_state_id(&id) else {
                continue;
            };
            // Upstream's `setBlock(target, glowrose, 3)`: neighbours and clients.
            let _ = level.set_block(
                host,
                pos,
                state,
                BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS,
            );
        }
        let place = ItemPlace::PlayerHand {
            player: event.player,
            hand: event.hand,
        };
        let resource = ItemResource::of(event.stack);
        let _ = host.transaction(|host, tx| -> Result<u32, ()> {
            Ok(place.extract(host, tx, &resource, 1))
        });
        Some(InteractionResult::Consume)
    }
}

/// The pet summoner's item part: upstream's `PetSummonerItem.useOn`.
///
/// `PetSummonerItem.useOn` (`item/PetSummonerItem.java:41-84`) spawns the
/// summoner's cat or wolf in the block the click faces, names it from a named
/// stack, takes one from the stack unless the player is creative, makes it tame
/// with the player as its owner and heals it. A player who may not use the item
/// there (`mayUseItemAt`) gets upstream's PASS: nothing spawns, nothing is
/// taken.
pub struct PetSummoner(runtime::Summoner);

#[mod_api::horizon_part]
impl ItemPart for PetSummoner {
    /// `PetSummonerItem.useOn`: spawn, name, take one, tame, own, heal.
    fn use_on(&self, host: HostSide<'_>, event: &mut UseOnEvent<'_>) -> Option<InteractionResult> {
        let HostSide::Server(host) = host else {
            // Upstream answers SUCCESS on the client; this part predicts
            // nothing, so the server's answer is the only one.
            return None;
        };
        let player = host.player(event.player)?;
        let level = player.level(&*host)?;
        let face = block_face(event.face)?;
        let target = [
            event.pos[0] + event.face[0],
            event.pos[1] + event.face[1],
            event.pos[2] + event.face[2],
        ];
        if !player.may_use_item_at(&*host, target, face, event.stack)? {
            // Upstream's PASS: the click is not consumed and nothing is taken.
            return None;
        }
        let pos = runtime::summon_pos(event.pos, event.face);
        let pet = level.spawn_mob(&mut *host, self.0.pet_kind(), pos, SpawnReason::MobSummoned)?;
        if let Some(name) = event.stack.display_name(&*host) {
            let _ = pet.set_custom_name(&mut *host, Some(name));
        }
        if !player.has_infinite_materials(&*host).unwrap_or(false) {
            let place = ItemPlace::PlayerHand {
                player: event.player,
                hand: event.hand,
            };
            let resource = ItemResource::of(event.stack);
            let _ = host.transaction(|host, tx| -> Result<u32, ()> {
                Ok(place.extract(host, tx, &resource, 1))
            });
        }
        let living = LivingRef::new(pet);
        let _ = living.set_tamed(&mut *host, true);
        let mut owner = Compound::new();
        owner.insert(
            "Owner".into(),
            Tag::IntArray(runtime::owner_tag(event.player).to_vec()),
        );
        let _ = pet.merge_nbt(&mut *host, owner);
        if let Some(max) = living.max_health(&*host) {
            let _ = living.set_health(&mut *host, max);
        }
        Some(InteractionResult::Success)
    }
}

/// The click's face normal as the game's [`BlockFace`].
fn block_face(face: [i32; 3]) -> Option<BlockFace> {
    match face {
        [0, -1, 0] => Some(BlockFace::Down),
        [0, 1, 0] => Some(BlockFace::Up),
        [0, 0, -1] => Some(BlockFace::North),
        [0, 0, 1] => Some(BlockFace::South),
        [-1, 0, 0] => Some(BlockFace::West),
        [1, 0, 0] => Some(BlockFace::East),
        _ => None,
    }
}

/// One scatter's view of the level: the block id at each position.
struct LevelSparkle<'a> {
    host: &'a dyn ServerHost,
    level: LevelRef,
}

impl runtime::SparkleWorld for LevelSparkle<'_> {
    fn is_air(&self, pos: [i32; 3]) -> bool {
        self.level
            .block(self.host, pos)
            .is_some_and(|block| runtime::air_block(&block.id(self.host)))
    }

    fn is_grass(&self, pos: [i32; 3]) -> bool {
        self.level
            .block(self.host, pos)
            .is_some_and(|block| block.id(self.host) == runtime::GRASS_BLOCK)
    }
}

/// The seed for one scatter: the click position, the player and a session
/// counter, so two clicks on the same block scatter differently (upstream draws
/// from one global `RandomSource`; the pin exposes no random source to a mod).
fn scatter_seed(pos: [i32; 3], player: u128) -> u64 {
    static CLICKS: AtomicU64 = AtomicU64::new(0);
    let click = CLICKS.fetch_add(1, Ordering::Relaxed);
    let mut seed = click.wrapping_mul(0x9E37_79B9_7F4A_7C15);
    seed ^= (u64::from(pos[0] as u32) << 32) | u64::from(pos[2] as u32);
    seed ^= u64::from(pos[1] as u32).rotate_left(17);
    seed ^ (player as u64).rotate_left(43)
}
