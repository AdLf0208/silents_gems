//! Silent's Gems for Horizon — the one `impl Hooks` at the crate root.
//!
//! Ported from Silent's Gems 5.2.0 (`SilentChaos512/SilentGems`, MIT), migrated from the retired
//! `.hnmod` container to the flat SDK package (`api = "0.2"`). The package carries the gems and
//! their storage blocks, the ores with their generation, the lamps, the glass, the building-block
//! variants, the glowroses, the teleporters, the silver/chaos line, the foods, the sparkling bone
//! meal and the pet summoners. Everything except the lamp state rule, the pot interaction, the
//! bone meal's scatter and the summoners' spawn is content in `data/` and `assets/`; those rules
//! live in [`runtime`] (tested by `cargo test` alone) with their game glue in [`support`].
//!
//! | Moment | Where | What it does |
//! |---|---|---|
//! | `register` | this module | attaches the lamp part to the 84 lamp blocks, the pot part to the 21 glowrose items and the potted part to the 21 potted blocks, declares the `silentgems:teleporter` block entity type over the 42 teleporters and the anchor, attaches their part and the linker's, the bone meal part and the two summoner parts |
//! | `neighbor_changed` | [`support::Lamp`] / [`support::TeleporterPart`] Part | queues a lamp or redstone teleporter whose neighbour changed |
//! | `block_changed` | this module | queues a lamp that was placed or written |
//! | `level_tick_post` | this module | writes each queued lamp's state for the signal it reads, and sweeps a redstone teleporter on a signal edge |
//! | `use_without_item` | [`support::TeleporterPart`] Part | an empty-hand click teleports the player to the linked destination |
//! | `state_for_placement` | [`support::TeleporterPart`] Part | a placed teleporter faces the placer |
//! | `use_item_on` | [`support::TeleporterPart`] Part | the linker stores one teleporter and links both ends |
//! | `on_item_use_first` | [`support::GlowrosePotItem`] Part | a glowrose on an empty flower pot fills it |
//! | `use_without_item` | [`support::PottedGlowrose`] Part | an empty hand empties the pot again |
//! | `use_on` | [`support::SparklingBoneMeal`] Part | the sparkling bone meal scatters glowroses on grass and consumes one |
//! | `use_on` | [`support::PetSummoner`] Part | a summoner spawns its tamed cat or wolf, owned by the player, and takes one unless creative |

pub mod runtime;
pub mod support;

use mod_api::{
    self, BlockChangedEvent, Hooks, HostSide, LevelHost, LevelTickPostEvent, Registrar,
    RegistrationContext,
};

/// The SDK's one `Default` session instance; the queue lives behind the lock in [`support`],
/// because the `BlockPart` is constructed at registration and outlives this value.
#[derive(Default)]
struct Mod;

#[mod_api::horizon_mod]
impl Hooks for Mod {
    /// Attach the lamp part to every lamp block the package declares.
    fn register(&self, r: &mut dyn Registrar, _: &RegistrationContext) {
        support::declare(r);
    }

    /// A block was committed: a lamp that was placed (or written) is due a check.
    fn block_changed(&self, level: &dyn LevelHost, event: &mut BlockChangedEvent) {
        support::on_block_changed(level, event);
    }

    /// After a level's tick pass, in the level that just ticked: apply the queued lamp states.
    fn level_tick_post(&self, host: HostSide<'_>, event: &mut LevelTickPostEvent) {
        let HostSide::Server(host) = host else {
            return;
        };
        support::on_level_tick_post(host, event.level);
    }
}
