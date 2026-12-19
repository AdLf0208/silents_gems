//! Silent's Gems — the pure registry and the lamp rule.
//!
//! Ported from Silent's Gems 5.2.0 (`SilentChaos512/SilentGems`, MIT): the 21 gems are
//! `setup/Gems.java:38-165`, the four lamp states are `block/GemLampBlock.java:14-42` and the
//! lamp ids are `Gems.registerLamp` (`:563-576`). This module holds no game type, so the whole
//! rule set runs under `cargo test` without staging the game.
//!
//! Everything else in the package is content: `data/` declares the blocks, loot, recipes and
//! tags, `assets/` carries the models and textures. The one behaviour is the lamp: a redstone
//! signal switches a lamp to the state its own state table names.

/// The upstream `net.minecraft.world.item.Rarity` of a gem item.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rarity {
    /// No colour in the name.
    Common,
    /// Yellow name.
    Uncommon,
    /// Aqua name.
    Rare,
    /// Light purple name.
    Epic,
}

/// One Silent's Gems gem and the values its declarations use.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Gem {
    /// The serialized name used in item, block and tag ids.
    pub name: &'static str,
    /// The English display name from `gem.silentgems.<name>`.
    pub title: &'static str,
    /// The RGB value from the upstream `Gems` enum constant.
    pub color: u32,
    /// The item rarity upstream passes to `Item.Properties.rarity`.
    pub rarity: Rarity,
}

/// How many gems a storage block is made from (`compressionRecipes`).
pub const GEMS_PER_BLOCK: u32 = 9;

/// The 21 gems, in upstream enum order.
pub const GEMS: &[Gem] = &[
    Gem {
        name: "ruby",
        title: "Ruby",
        color: 0xE6_1D_1D,
        rarity: Rarity::Common,
    },
    Gem {
        name: "carnelian",
        title: "Carnelian",
        color: 0xE0_4D_1D,
        rarity: Rarity::Uncommon,
    },
    Gem {
        name: "topaz",
        title: "Topaz",
        color: 0xE6_71_1D,
        rarity: Rarity::Common,
    },
    Gem {
        name: "citrine",
        title: "Citrine",
        color: 0xC7_8B_03,
        rarity: Rarity::Uncommon,
    },
    Gem {
        name: "heliodor",
        title: "Heliodor",
        color: 0xE6_C5_1D,
        rarity: Rarity::Common,
    },
    Gem {
        name: "moldavite",
        title: "Moldavite",
        color: 0xA6_D9_23,
        rarity: Rarity::Uncommon,
    },
    Gem {
        name: "peridot",
        title: "Peridot",
        color: 0x29_DB_18,
        rarity: Rarity::Common,
    },
    Gem {
        name: "turquoise",
        title: "Turquoise",
        color: 0x3D_F4_BD,
        rarity: Rarity::Rare,
    },
    Gem {
        name: "kyanite",
        title: "Kyanite",
        color: 0x41_C4_F3,
        rarity: Rarity::Rare,
    },
    Gem {
        name: "sapphire",
        title: "Sapphire",
        color: 0x1D_60_E5,
        rarity: Rarity::Common,
    },
    Gem {
        name: "iolite",
        title: "Iolite",
        color: 0x75_43_F5,
        rarity: Rarity::Uncommon,
    },
    Gem {
        name: "alexandrite",
        title: "Alexandrite",
        color: 0xAB_37_E5,
        rarity: Rarity::Uncommon,
    },
    Gem {
        name: "ammolite",
        title: "Ammolite",
        color: 0xDB_2B_FF,
        rarity: Rarity::Rare,
    },
    Gem {
        name: "rose_quartz",
        title: "Rose Quartz",
        color: 0xFF_4E_AB,
        rarity: Rarity::Rare,
    },
    Gem {
        name: "black_diamond",
        title: "Black Diamond",
        color: 0x5F_52_4C,
        rarity: Rarity::Epic,
    },
    Gem {
        name: "white_diamond",
        title: "White Diamond",
        color: 0xD5_C1_D2,
        rarity: Rarity::Epic,
    },
    Gem {
        name: "garnet",
        title: "Garnet",
        color: 0x97_00_00,
        rarity: Rarity::Uncommon,
    },
    Gem {
        name: "aquamarine",
        title: "Aquamarine",
        color: 0x6E_E9_F4,
        rarity: Rarity::Uncommon,
    },
    Gem {
        name: "tanzanite",
        title: "Tanzanite",
        color: 0x3D_00_B9,
        rarity: Rarity::Uncommon,
    },
    Gem {
        name: "opal",
        title: "Opal",
        color: 0xDD_FF_E4,
        rarity: Rarity::Rare,
    },
    Gem {
        name: "pearl",
        title: "Pearl",
        color: 0xD3_CB_BF,
        rarity: Rarity::Rare,
    },
];

impl Gem {
    /// The gem with this serialized name, if it is a Silent's Gems gem.
    #[must_use]
    pub fn from_name(name: &str) -> Option<&'static Gem> {
        GEMS.iter().find(|gem| gem.name == name)
    }

    /// The gem's 0-based position in the upstream enum.
    #[must_use]
    pub fn index(self) -> Option<usize> {
        GEMS.iter().position(|gem| *gem == self)
    }

    /// The gem item id, `silentgems:<name>`.
    #[must_use]
    pub fn item_id(self) -> String {
        format!("silentgems:{}", self.name)
    }

    /// The storage block id, `silentgems:<name>_block`.
    #[must_use]
    pub fn block_id(self) -> String {
        format!("silentgems:{}_block", self.name)
    }

    /// The convention item tag the recipes use, `c:gems/<name>`.
    #[must_use]
    pub fn gem_tag(self) -> String {
        format!("c:gems/{}", self.name)
    }

    /// The convention storage-block tag, `c:storage_blocks/<name>`.
    #[must_use]
    pub fn storage_block_tag(self) -> String {
        format!("c:storage_blocks/{}", self.name)
    }

    /// How many gem items one storage block compresses.
    #[must_use]
    pub fn gems_per_block(self) -> u32 {
        GEMS_PER_BLOCK
    }
}

/// The four states of one gem lamp (`GemLampBlock.State`).
///
/// Upstream registers a block per state and names it
/// `<gem>_lamp` + `_inverted` when inverted + `_on` when lit, so a lamp that changes state
/// changes its block id, not a block state. Only the two states a player can place have an item
/// (`State.hasItem` is `lit == inverted`): `Off` and `InvertedOn`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum LampState {
    /// Unlit, not inverted: the block an unpowered lamp is placed as.
    Off,
    /// Lit by power, not inverted: no item.
    On,
    /// Lit while unpowered, inverted: the block an inverted lamp is placed as.
    InvertedOn,
    /// Inverted and powered, so unlit: no item.
    InvertedOff,
}

impl LampState {
    /// Every state, in the order upstream declares the enum.
    pub const ALL: [Self; 4] = [Self::Off, Self::On, Self::InvertedOn, Self::InvertedOff];

    /// Whether the lamp emits light (`State.lit`).
    #[must_use]
    pub const fn is_lit(self) -> bool {
        matches!(self, Self::On | Self::InvertedOn)
    }

    /// Whether the lamp is lit while unpowered (`State.inverted`).
    #[must_use]
    pub const fn is_inverted(self) -> bool {
        matches!(self, Self::InvertedOn | Self::InvertedOff)
    }

    /// Whether the state is the one a player can hold (`State.hasItem`).
    #[must_use]
    pub const fn has_item(self) -> bool {
        self.is_lit() == self.is_inverted()
    }

    /// The light level upstream gives the state's block (`state.lit() ? 15 : 0`).
    #[must_use]
    pub const fn light(self) -> u8 {
        if self.is_lit() { 15 } else { 0 }
    }

    /// The state this lamp takes when its neighbour signal is `powered` (`State.withPower`).
    #[must_use]
    pub const fn with_power(self, powered: bool) -> Self {
        if self.is_inverted() {
            if powered {
                Self::InvertedOff
            } else {
                Self::InvertedOn
            }
        } else if powered {
            Self::On
        } else {
            Self::Off
        }
    }

    /// The block id of this state for `gem`, `silentgems:<gem>_lamp[_inverted][_on]`.
    #[must_use]
    pub fn block_name(self, gem: &str) -> String {
        let mut name = format!("silentgems:{gem}_lamp");
        if self.is_inverted() {
            name.push_str("_inverted");
        }
        if self.is_lit() {
            name.push_str("_on");
        }
        name
    }

    /// The item id of this state, or `None` for a state upstream registers without an item.
    #[must_use]
    pub fn item_name(self, gem: &str) -> Option<String> {
        self.has_item().then(|| self.block_name(gem))
    }

    /// The block this state drops: upstream always drops the unpowered form
    /// (`GemsLootTableProvider:69-72`), which is the item-bearing one.
    #[must_use]
    pub fn drop_name(self, gem: &str) -> String {
        self.with_power(false).block_name(gem)
    }
}

/// The gem and state a lamp block id names, or `None` for any other block.
///
/// This is the rule the server half asks on a neighbour change and a block change: a state that
/// does not parse is not this mod's lamp and is left alone.
#[must_use]
pub fn lamp_of(block_id: &str) -> Option<(&'static Gem, LampState)> {
    let name = block_id.strip_prefix("silentgems:")?;
    GEMS.iter().find_map(|gem| {
        let state = match name.strip_prefix(gem.name)? {
            "_lamp" => LampState::Off,
            "_lamp_on" => LampState::On,
            "_lamp_inverted" => LampState::InvertedOff,
            "_lamp_inverted_on" => LampState::InvertedOn,
            _ => return None,
        };
        Some((gem, state))
    })
}

/// The two forms of one gem's glowrose, as upstream registers them.
///
/// `GlowroseBlock` (`setup/Gems.java:518-522`) is the plant with an item;
/// `PottedGlowroseBlock` (`:527-533`) is its no-item form inside a flower pot.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum GlowroseForm {
    /// `silentgems:<gem>_glowrose`, the plant.
    Plant,
    /// `silentgems:potted_<gem>_glowrose`, the potted plant.
    Potted,
}

impl GlowroseForm {
    /// Every form, the order upstream declares them.
    pub const ALL: [Self; 2] = [Self::Plant, Self::Potted];

    /// The block id of this form for `gem`.
    #[must_use]
    pub fn block_id(self, gem: &str) -> String {
        match self {
            Self::Plant => format!("silentgems:{gem}_glowrose"),
            Self::Potted => format!("silentgems:potted_{gem}_glowrose"),
        }
    }

    /// Whether the form is registered with an item: only the plant is.
    #[must_use]
    pub const fn has_item(self) -> bool {
        matches!(self, Self::Plant)
    }

    /// The light the block emits: the config defaults
    /// (`GemsConfig.java:23-30`) 10 for the plant, 15 for the potted form.
    #[must_use]
    pub const fn light(self) -> u8 {
        match self {
            Self::Plant => 10,
            Self::Potted => 15,
        }
    }
}

/// The gem and form a glowrose block id names, or `None` for any other block.
#[must_use]
pub fn glowrose_of(block_id: &str) -> Option<(&'static Gem, GlowroseForm)> {
    let name = block_id.strip_prefix("silentgems:")?;
    GEMS.iter().find_map(|gem| {
        let (potted, rest) = match name.strip_prefix("potted_") {
            Some(rest) => (true, rest),
            None => (false, name),
        };
        let gem_part = rest.strip_prefix(gem.name)?.strip_suffix("_glowrose")?;
        if !gem_part.is_empty() {
            return None;
        }
        Some((
            gem,
            if potted {
                GlowroseForm::Potted
            } else {
                GlowroseForm::Plant
            },
        ))
    })
}

/// What clicking a block with an item does at the flower pot, as the pin's
/// `FlowerPotBlock.useItemOn`/`useWithoutItem` pair would.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PotAction {
    /// Put the glowrose into the empty pot.
    Pot(&'static Gem),
    /// Take the potted glowrose out with an empty hand.
    Unpot(&'static Gem),
}

/// The pot action of a click on `clicked` holding `held` (`None`: an empty hand).
///
/// Upstream links each potted block to its plant in the flower pot's static map
/// (`FlowerPotBlock.addPlant`, `Gems.java:533`). The 26.3 content declaration
/// cannot set that link, so the port's native part applies this rule instead:
/// a glowrose item on the empty pot fills it, an empty hand on our potted block
/// empties it. Every other click is the pin's own.
#[must_use]
pub fn pot_action(clicked: &str, held: Option<&str>) -> Option<PotAction> {
    match held {
        Some(held) => {
            if clicked != "minecraft:flower_pot" {
                return None;
            }
            let (gem, form) = glowrose_of(held)?;
            (form == GlowroseForm::Plant).then_some(PotAction::Pot(gem))
        }
        None => {
            let (gem, form) = glowrose_of(clicked)?;
            (form == GlowroseForm::Potted).then_some(PotAction::Unpot(gem))
        }
    }
}

/// The blocks a glowrose may stand on besides the ones vanilla's plant rule
/// allows (`GlowroseBlock.mayPlaceOn`): the members of
/// `#minecraft:base_stone_nether`, `#minecraft:nylium`, `minecraft:nether_quartz_ore`
/// and `#c:end_stones` at this pin.
///
/// Dirt-like soil is deliberately absent: there the vanilla rule
/// (`TagBelow:minecraft:supports_vegetation`) decides, and the port's
/// `can_survive` part answers nothing.
pub const GLOWROSE_EXTRA_SOIL: &[&str] = &[
    "minecraft:netherrack",
    "minecraft:basalt",
    "minecraft:blackstone",
    "minecraft:nether_quartz_ore",
    "minecraft:crimson_nylium",
    "minecraft:warped_nylium",
    "minecraft:end_stone",
];

/// Whether a glowrose may stand on `block_id` where vanilla's plant rule would
/// refuse it (upstream's extra `mayPlaceOn` tags).
#[must_use]
pub fn glowrose_may_place_on(block_id: &str) -> bool {
    GLOWROSE_EXTRA_SOIL.contains(&block_id)
}

/// Every lamp block id, in gem order and `LampState::ALL` order: 84 in all.
#[must_use]
pub fn lamp_block_ids() -> Vec<String> {
    let mut ids = Vec::with_capacity(GEMS.len() * LampState::ALL.len());
    for gem in GEMS {
        for state in LampState::ALL {
            ids.push(state.block_name(gem.name));
        }
    }
    ids
}

/// The two teleporter variants upstream registers per gem
/// (`GemTeleporterBlock` / `GemRedstoneTeleporterBlock`, `Gems.java:537-551`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum TeleporterKind {
    /// `silentgems:<gem>_teleporter`: links and teleports on a click.
    Plain,
    /// `silentgems:<gem>_redstone_teleporter`: also sweeps nearby entities on a signal edge.
    Redstone,
}

impl TeleporterKind {
    /// Every kind, in the order upstream registers them.
    pub const ALL: [Self; 2] = [Self::Plain, Self::Redstone];

    /// The block id of this variant for `gem`.
    #[must_use]
    pub fn block_id(self, gem: &str) -> String {
        match self {
            Self::Plain => format!("silentgems:{gem}_teleporter"),
            Self::Redstone => format!("silentgems:{gem}_redstone_teleporter"),
        }
    }
}

/// The gem and kind a teleporter block id names, or `None` for any other block.
#[must_use]
pub fn teleporter_of(block_id: &str) -> Option<(&'static Gem, TeleporterKind)> {
    let name = block_id.strip_prefix("silentgems:")?;
    GEMS.iter().find_map(|gem| {
        let rest = name.strip_prefix(gem.name)?;
        let kind = match rest {
            "_redstone_teleporter" => TeleporterKind::Redstone,
            "_teleporter" => TeleporterKind::Plain,
            _ => return None,
        };
        Some((gem, kind))
    })
}

/// The teleporter anchor's block id (`GemsBlocks.TELEPORTER_ANCHOR`): the
/// destination block that shares the teleporter block entity but never
/// teleports a clicking player (`TeleporterAnchorBlock.useWithoutItem` PASS).
pub const TELEPORTER_ANCHOR: &str = "silentgems:teleporter_anchor";

/// Whether the teleporter linker accepts `block_id` as one end of a link:
/// the 42 gem teleporters and the anchor (`TeleporterLinker.useOn` takes any
/// `AbstractTeleporterBlock`).
#[must_use]
pub fn teleporter_like(block_id: &str) -> bool {
    teleporter_of(block_id).is_some() || block_id == TELEPORTER_ANCHOR
}

/// Every teleporter block id, in gem order and `TeleporterKind::ALL` order: 42 in all.
#[must_use]
pub fn teleporter_block_ids() -> Vec<String> {
    let mut ids = Vec::with_capacity(GEMS.len() * TeleporterKind::ALL.len());
    for gem in GEMS {
        for kind in TeleporterKind::ALL {
            ids.push(kind.block_id(gem.name));
        }
    }
    ids
}

/// A stored teleport destination: upstream's `DimPos` in the block entity's
/// `Destination` tag (`TeleporterBlockEntity.DESTINATION_TAG`).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Destination {
    /// The dimension id, e.g. `minecraft:the_end`.
    pub dimension: String,
    /// The target block position.
    pub pos: [i32; 3],
}

impl Destination {
    /// A destination in `dimension` at `pos`.
    #[must_use]
    pub fn new(dimension: &str, pos: [i32; 3]) -> Self {
        Self {
            dimension: dimension.to_owned(),
            pos,
        }
    }

    /// The string the block entity stores under `Destination`.
    #[must_use]
    pub fn key(&self) -> String {
        format!(
            "{}|{}|{}|{}",
            self.dimension, self.pos[0], self.pos[1], self.pos[2]
        )
    }

    /// Parse [`Destination::key`]'s string; `None` for a malformed one.
    #[must_use]
    pub fn parse(key: &str) -> Option<Self> {
        let mut parts = key.rsplitn(4, '|');
        let z = parts.next()?.parse().ok()?;
        let y = parts.next()?.parse().ok()?;
        let x = parts.next()?.parse().ok()?;
        let dimension = parts.next()?;
        if dimension.is_empty() {
            return None;
        }
        Some(Self {
            dimension: dimension.to_owned(),
            pos: [x, y, z],
        })
    }

    /// The destination the linker writes for a teleporter at `pos`: one block above it.
    #[must_use]
    pub fn above(dimension: &str, pos: [i32; 3]) -> Self {
        Self::new(dimension, [pos[0], pos[1] + 1, pos[2]])
    }
}

/// The radius of the redstone teleporter's entity sweep (`AABB(pos).inflate(5)`,
/// `GemRedstoneTeleporterBlock.tryTeleportNearbyEntities`).
pub const TELEPORTER_RADIUS: f64 = 5.0;

/// The box the redstone teleporter sweeps, as `(min, max)`.
#[must_use]
pub fn teleport_box(pos: [i32; 3]) -> ([f64; 3], [f64; 3]) {
    let r = TELEPORTER_RADIUS;
    let [x, y, z] = pos.map(f64::from);
    (
        [x - r, y - r, z - r],
        [x + 1.0 + r, y + 1.0 + r, z + 1.0 + r],
    )
}

/// What a redstone teleporter owes on a signal read.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum RedstoneEdge {
    /// Signal present, not yet triggered: sweep and mark.
    Rising,
    /// Signal gone, still marked: unmark.
    Falling,
    /// Nothing to do.
    Hold,
}

/// The edge of `powered` against the block's stored `triggered` guard.
#[must_use]
pub fn redstone_edge(powered: bool, triggered: bool) -> RedstoneEdge {
    match (powered, triggered) {
        (true, false) => RedstoneEdge::Rising,
        (false, true) => RedstoneEdge::Falling,
        _ => RedstoneEdge::Hold,
    }
}

/// The teleporter `facing` a placer yaw chooses: horizontal facing, as
/// `HorizontalDirectionalBlock.getStateForPlacement` (`getHorizontalDirection().getOpposite()`).
#[must_use]
pub fn facing_for_yaw(yaw: f32) -> &'static str {
    // `Direction.fromYRot` then `getOpposite`: quarter turns, 0 = looking south.
    const FACINGS: [&str; 4] = ["north", "east", "south", "west"];
    let quarter = (yaw / 90.0).round() as i64;
    FACINGS[quarter.rem_euclid(4) as usize]
}

/// `state` with its `triggered` property set, other properties kept (name order).
/// `None` when the state has no `triggered` property or is malformed.
#[must_use]
pub fn with_triggered(state: &str, triggered: bool) -> Option<String> {
    let (id, rest) = state.split_once('[')?;
    let rest = rest.strip_suffix(']')?;
    let mut properties: Vec<(String, String)> = rest
        .split(',')
        .filter(|entry| !entry.is_empty())
        .map(|entry| {
            let (name, value) = entry.split_once('=')?;
            Some((name.to_owned(), value.to_owned()))
        })
        .collect::<Option<_>>()?;
    let slot = properties
        .iter_mut()
        .find(|(name, _)| name == "triggered")?;
    slot.1 = triggered.to_string();
    properties.sort_by(|a, b| a.0.cmp(&b.0));
    let body: Vec<String> = properties
        .into_iter()
        .map(|(name, value)| format!("{name}={value}"))
        .collect();
    Some(format!("{id}[{}]", body.join(",")))
}

/// Every lamp item id, in gem order: the off and inverted-on states, 42 in all.
#[must_use]
pub fn lamp_item_ids() -> Vec<String> {
    let mut ids = Vec::with_capacity(GEMS.len() * 2);
    for gem in GEMS {
        for state in LampState::ALL {
            if let Some(id) = state.item_name(gem.name) {
                ids.push(id);
            }
        }
    }
    ids
}

/// The sparkling bone meal's item id (`GemsItems.SPARKLING_BONE_MEAL`,
/// `GemsItems.java:42-43`).
pub const SPARKLING_BONE_MEAL: &str = "silentgems:sparkling_bone_meal";

/// The block the sparkling bone meal acts on: `SparklingBoneMealItem.isGrass`
/// accepts any `GrassBlock`, which 26.3 has as `minecraft:grass_block` only.
pub const GRASS_BLOCK: &str = "minecraft:grass_block";

/// Upstream's scatter rounds per use (`SparklingBoneMealItem.java:37`).
pub const SPARKLE_ROUNDS: usize = 4;

/// Upstream's attempts per round (`SparklingBoneMealItem.java:44`).
pub const SPARKLE_TRIES: usize = 32;

/// One attempt's horizontal reach: `nextInt(-4, 4)`, origin inclusive, bound
/// exclusive (`SparklingBoneMealItem.java:45`).
pub const SPARKLE_HORIZONTAL: (i32, i32) = (-4, 4);

/// One attempt's vertical reach: `nextInt(-3, 3)` (`SparklingBoneMealItem.java:45`).
pub const SPARKLE_VERTICAL: (i32, i32) = (-3, 3);

/// The draws one scatter takes, in upstream's order: the `RandomSource` calls
/// of `SparklingBoneMealItem.useOn`.
///
/// A trait (rather than the concrete [`Scatter`]) so the rule's tests can hand
/// it exact scripted values and read back every bound it asked for.
pub trait Draws {
    /// `RandomSource.nextInt(origin, bound)`: `origin` inclusive, `bound` exclusive.
    fn range(&mut self, origin: i32, bound: i32) -> i32;

    /// `RandomSource.nextInt(bound)`: 0 inclusive, `bound` exclusive.
    fn below(&mut self, bound: u32) -> u32;
}

/// The deterministic draw source the glue uses: xorshift64*, seeded per click.
///
/// The pin exposes no random source to a mod, so the port brings its own; its
/// exact sequence is the port's, not Java's `RandomSource` (the distribution is
/// uniform enough for a scatter, and a test pins bounds and determinism).
#[derive(Clone, Debug)]
pub struct Scatter(u64);

impl Scatter {
    /// A source from `seed`; zero is replaced so the state never stays zero.
    #[must_use]
    pub fn seeded(seed: u64) -> Self {
        Self(seed | 1)
    }

    fn next_u64(&mut self) -> u64 {
        let mut x = self.0;
        x ^= x >> 12;
        x ^= x << 25;
        x ^= x >> 27;
        self.0 = x;
        x.wrapping_mul(0x2545_F491_4F6C_DD1D)
    }
}

impl Draws for Scatter {
    fn range(&mut self, origin: i32, bound: i32) -> i32 {
        let span = u64::from((bound - origin).max(0) as u32);
        if span == 0 {
            return origin;
        }
        origin + (self.next_u64() % span) as i32
    }

    fn below(&mut self, bound: u32) -> u32 {
        if bound == 0 {
            return 0;
        }
        (self.next_u64() % u64::from(bound)) as u32
    }
}

/// What one scatter reads from the level.
pub trait SparkleWorld {
    /// `BlockState.isAir()` at `pos` (air, cave air and void air).
    fn is_air(&self, pos: [i32; 3]) -> bool;

    /// The block at `pos` is a `GrassBlock` (`SparklingBoneMealItem.isGrass`).
    fn is_grass(&self, pos: [i32; 3]) -> bool;
}

/// The glowroses one sparkling-bone-meal use scatters above the clicked grass
/// block, as `(gem, position)` in the order upstream places them.
///
/// `above` is the block above the clicked one (upstream's `abovePos`). Each of
/// [`SPARKLE_ROUNDS`] rounds first picks a gem, then (only when `above` is air)
/// makes [`SPARKLE_TRIES`] attempts: a random offset within
/// [`SPARKLE_HORIZONTAL`] / [`SPARKLE_VERTICAL`] of `above` whose cell is air
/// and whose block below is grass gets that round's gem glowrose.
pub fn sparkle(
    draws: &mut impl Draws,
    above: [i32; 3],
    world: &impl SparkleWorld,
) -> Vec<(&'static Gem, [i32; 3])> {
    let mut placed = Vec::new();
    for _ in 0..SPARKLE_ROUNDS {
        let index = draws.below(GEMS.len() as u32) as usize;
        let Some(gem) = GEMS.get(index) else {
            continue;
        };
        if !world.is_air(above) {
            continue;
        }
        for _ in 0..SPARKLE_TRIES {
            let target = [
                above[0] + draws.range(SPARKLE_HORIZONTAL.0, SPARKLE_HORIZONTAL.1),
                above[1] + draws.range(SPARKLE_VERTICAL.0, SPARKLE_VERTICAL.1),
                above[2] + draws.range(SPARKLE_HORIZONTAL.0, SPARKLE_HORIZONTAL.1),
            ];
            if world.is_air(target) && world.is_grass([target[0], target[1] - 1, target[2]]) {
                placed.push((gem, target));
            }
        }
    }
    placed
}

/// The kitty summoner's item id (`GemsItems.SUMMON_KITTY`, `GemsItems.java:46-48`).
pub const SUMMON_KITTY: &str = "silentgems:summon_kitty";

/// The puppy summoner's item id (`GemsItems.SUMMON_PUPPY`, `GemsItems.java:49-51`).
pub const SUMMON_PUPPY: &str = "silentgems:summon_puppy";

/// One pet summoner and the vanilla pet it spawns (`PetSummonerItem`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Summoner {
    /// `PetSummonerItem.getCat`: a `minecraft:cat`.
    Kitty,
    /// `PetSummonerItem.getDog`: a `minecraft:wolf`.
    Puppy,
}

impl Summoner {
    /// Both, in upstream registration order (`GemsItems.java:46-51`).
    pub const ALL: [Self; 2] = [Self::Kitty, Self::Puppy];

    /// The item id upstream registers for this summoner.
    #[must_use]
    pub const fn item_id(self) -> &'static str {
        match self {
            Self::Kitty => SUMMON_KITTY,
            Self::Puppy => SUMMON_PUPPY,
        }
    }

    /// The vanilla pet kind this summoner spawns.
    #[must_use]
    pub const fn pet_kind(self) -> &'static str {
        match self {
            Self::Kitty => "minecraft:cat",
            Self::Puppy => "minecraft:wolf",
        }
    }

    /// The summoner an item id names, or `None` for any other item.
    #[must_use]
    pub fn from_item(item_id: &str) -> Option<Self> {
        Self::ALL
            .into_iter()
            .find(|summoner| summoner.item_id() == item_id)
    }
}

/// The position a summoner spawns at: the block the click faces, at its feet
/// corner (upstream's `pos.relative(facing)` handed to `Entity.snapTo(x, y, z)`,
/// which centres the bounding box on x/z and puts its feet at y).
#[must_use]
pub fn summon_pos(clicked: [i32; 3], face: [i32; 3]) -> [f64; 3] {
    [
        f64::from(clicked[0] + face[0]),
        f64::from(clicked[1] + face[1]),
        f64::from(clicked[2] + face[2]),
    ]
}

/// The `Owner` tag a tamed pet reads back: the player UUID's four big-endian
/// `i32` words (`UUIDUtil.uuidToIntArray`, as `lan/playerdata.rs::uuid_ints`
/// writes them and `save::uuid_from_tag` reads them).
#[must_use]
pub fn owner_tag(player: u128) -> [i32; 4] {
    [
        (player >> 96) as i32,
        (player >> 64) as i32,
        (player >> 32) as i32,
        player as i32,
    ]
}

/// Whether `block_id` is air as upstream's `BlockState.isAir` means it: the
/// plain air block and its cave and void variants.
#[must_use]
pub fn air_block(block_id: &str) -> bool {
    matches!(
        block_id,
        "minecraft:air" | "minecraft:cave_air" | "minecraft:void_air"
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The exact upstream English names, in `Gems.java` order.
    const NAMES: [&str; 21] = [
        "ruby",
        "carnelian",
        "topaz",
        "citrine",
        "heliodor",
        "moldavite",
        "peridot",
        "turquoise",
        "kyanite",
        "sapphire",
        "iolite",
        "alexandrite",
        "ammolite",
        "rose_quartz",
        "black_diamond",
        "white_diamond",
        "garnet",
        "aquamarine",
        "tanzanite",
        "opal",
        "pearl",
    ];

    /// The exact upstream RGB constants (`Gems.java:39-165`).
    const COLOURS: [(&str, u32); 21] = [
        ("ruby", 0xE6_1D_1D),
        ("carnelian", 0xE0_4D_1D),
        ("topaz", 0xE6_71_1D),
        ("citrine", 0xC7_8B_03),
        ("heliodor", 0xE6_C5_1D),
        ("moldavite", 0xA6_D9_23),
        ("peridot", 0x29_DB_18),
        ("turquoise", 0x3D_F4_BD),
        ("kyanite", 0x41_C4_F3),
        ("sapphire", 0x1D_60_E5),
        ("iolite", 0x75_43_F5),
        ("alexandrite", 0xAB_37_E5),
        ("ammolite", 0xDB_2B_FF),
        ("rose_quartz", 0xFF_4E_AB),
        ("black_diamond", 0x5F_52_4C),
        ("white_diamond", 0xD5_C1_D2),
        ("garnet", 0x97_00_00),
        ("aquamarine", 0x6E_E9_F4),
        ("tanzanite", 0x3D_00_B9),
        ("opal", 0xDD_FF_E4),
        ("pearl", 0xD3_CB_BF),
    ];

    #[test]
    fn registry_has_the_twenty_one_gems_in_upstream_order() {
        assert_eq!(GEMS.len(), 21);
        let names: Vec<&str> = GEMS.iter().map(|gem| gem.name).collect();
        assert_eq!(names, NAMES);
    }

    #[test]
    fn every_gem_has_a_unique_lowercase_name() {
        let mut names: Vec<&str> = GEMS.iter().map(|gem| gem.name).collect();
        names.sort_unstable();
        names.dedup();
        assert_eq!(names.len(), 21, "duplicate gem names");
        for gem in GEMS {
            assert_eq!(
                gem.name,
                gem.name.to_lowercase(),
                "{} is not lower case",
                gem.name
            );
        }
    }

    #[test]
    fn index_round_trips_every_gem() {
        assert_eq!(GEMS.len(), 21);
        for (position, gem) in GEMS.iter().enumerate() {
            assert_eq!(
                gem.index(),
                Some(position),
                "{} has the wrong index",
                gem.name
            );
        }
    }

    #[test]
    fn from_name_is_exact_and_rejects_unknown_names() {
        assert_eq!(Gem::from_name("ruby").map(|gem| gem.name), Some("ruby"));
        assert_eq!(
            Gem::from_name("black_diamond").map(|gem| gem.name),
            Some("black_diamond")
        );
        assert_eq!(Gem::from_name("Ruby"), None, "names are lower case");
        assert_eq!(Gem::from_name("ruby_block"), None);
        assert_eq!(Gem::from_name(""), None);
        assert_eq!(Gem::from_name("diamond"), None, "vanilla is not a gem");
    }

    #[test]
    fn colours_match_the_upstream_enum_constants() {
        for (name, color) in COLOURS {
            let gem = Gem::from_name(name).unwrap_or_else(|| panic!("{name} is registered"));
            assert_eq!(gem.color, color, "{name} has the wrong colour");
        }
        let mut colours: Vec<u32> = GEMS.iter().map(|gem| gem.color).collect();
        colours.sort_unstable();
        colours.dedup();
        assert_eq!(colours.len(), 21, "two gems share a colour");
        for gem in GEMS {
            assert!(gem.color <= 0xFF_FF_FF, "{} is not RGB", gem.name);
        }
    }

    #[test]
    fn rarities_match_the_upstream_enum() {
        let count = |rarity: Rarity| GEMS.iter().filter(|gem| gem.rarity == rarity).count();
        assert_eq!(count(Rarity::Common), 5);
        assert_eq!(count(Rarity::Uncommon), 8);
        assert_eq!(count(Rarity::Rare), 6);
        assert_eq!(count(Rarity::Epic), 2);
        let by = |name: &str| Gem::from_name(name).map(|gem| gem.rarity);
        assert_eq!(by("ruby"), Some(Rarity::Common));
        assert_eq!(by("garnet"), Some(Rarity::Uncommon));
        assert_eq!(by("opal"), Some(Rarity::Rare));
        assert_eq!(by("white_diamond"), Some(Rarity::Epic));
    }

    #[test]
    fn titles_match_the_upstream_lang_file() {
        assert_eq!(GEMS.len(), 21);
        for gem in GEMS {
            let key = format!("gem.silentgems.{}", gem.name);
            assert_eq!(
                gem.title,
                expected_title(gem.name),
                "{key} has the wrong English name"
            );
        }
    }

    /// The `gem.silentgems.*` values from `en_us.json`.
    fn expected_title(name: &str) -> &'static str {
        match name {
            "alexandrite" => "Alexandrite",
            "ammolite" => "Ammolite",
            "aquamarine" => "Aquamarine",
            "black_diamond" => "Black Diamond",
            "carnelian" => "Carnelian",
            "citrine" => "Citrine",
            "garnet" => "Garnet",
            "heliodor" => "Heliodor",
            "iolite" => "Iolite",
            "kyanite" => "Kyanite",
            "moldavite" => "Moldavite",
            "opal" => "Opal",
            "pearl" => "Pearl",
            "peridot" => "Peridot",
            "rose_quartz" => "Rose Quartz",
            "ruby" => "Ruby",
            "sapphire" => "Sapphire",
            "tanzanite" => "Tanzanite",
            "topaz" => "Topaz",
            "turquoise" => "Turquoise",
            "white_diamond" => "White Diamond",
            other => panic!("no expected title for {other}"),
        }
    }

    #[test]
    fn item_block_and_tag_ids_are_namespaced_by_gem() {
        let rose = Gem::from_name("rose_quartz").expect("rose_quartz is registered");
        assert_eq!(rose.item_id(), "silentgems:rose_quartz");
        assert_eq!(rose.block_id(), "silentgems:rose_quartz_block");
        assert_eq!(rose.gem_tag(), "c:gems/rose_quartz");
        assert_eq!(rose.storage_block_tag(), "c:storage_blocks/rose_quartz");
        let ruby = Gem::from_name("ruby").expect("ruby is registered");
        assert_eq!(ruby.item_id(), "silentgems:ruby");
        assert_eq!(ruby.block_id(), "silentgems:ruby_block");
        assert_eq!(ruby.gem_tag(), "c:gems/ruby");
        assert_eq!(ruby.storage_block_tag(), "c:storage_blocks/ruby");
    }

    #[test]
    fn every_gem_compresses_nine_to_one_storage_block() {
        assert_eq!(GEMS_PER_BLOCK, 9);
        assert_eq!(GEMS.len(), 21);
        for gem in GEMS {
            assert_eq!(gem.gems_per_block(), 9, "{} has the wrong ratio", gem.name);
        }
    }

    #[test]
    fn every_state_maps_its_ids_as_upstream_names_them() {
        assert_eq!(LampState::Off.block_name("ruby"), "silentgems:ruby_lamp");
        assert_eq!(LampState::On.block_name("ruby"), "silentgems:ruby_lamp_on");
        assert_eq!(
            LampState::InvertedOn.block_name("ruby"),
            "silentgems:ruby_lamp_inverted_on"
        );
        assert_eq!(
            LampState::InvertedOff.block_name("ruby"),
            "silentgems:ruby_lamp_inverted"
        );
        assert_eq!(
            LampState::InvertedOff.block_name("rose_quartz"),
            "silentgems:rose_quartz_lamp_inverted"
        );
    }

    #[test]
    fn only_the_two_placed_states_have_items() {
        let items: Vec<LampState> = LampState::ALL
            .into_iter()
            .filter(|state| state.has_item())
            .collect();
        assert_eq!(items, vec![LampState::Off, LampState::InvertedOn]);
        assert_eq!(
            LampState::Off.item_name("ruby").as_deref(),
            Some("silentgems:ruby_lamp")
        );
        assert_eq!(
            LampState::InvertedOn.item_name("ruby").as_deref(),
            Some("silentgems:ruby_lamp_inverted_on")
        );
        assert_eq!(LampState::On.item_name("ruby"), None);
        assert_eq!(LampState::InvertedOff.item_name("ruby"), None);
    }

    #[test]
    fn a_signal_switches_each_state_both_ways() {
        assert_eq!(LampState::Off.with_power(true), LampState::On);
        assert_eq!(LampState::On.with_power(false), LampState::Off);
        assert_eq!(LampState::On.with_power(true), LampState::On);
        assert_eq!(LampState::Off.with_power(false), LampState::Off);
        assert_eq!(
            LampState::InvertedOn.with_power(true),
            LampState::InvertedOff
        );
        assert_eq!(
            LampState::InvertedOff.with_power(false),
            LampState::InvertedOn
        );
        assert_eq!(
            LampState::InvertedOn.with_power(false),
            LampState::InvertedOn
        );
        assert_eq!(
            LampState::InvertedOff.with_power(true),
            LampState::InvertedOff
        );
    }

    #[test]
    fn the_lit_states_emit_fifteen_and_the_unlit_ones_none() {
        for state in LampState::ALL {
            let want = if state.is_lit() { 15 } else { 0 };
            assert_eq!(state.light(), want, "{state:?} has the wrong light");
        }
        assert!(LampState::On.is_lit() && LampState::InvertedOn.is_lit());
        assert!(!LampState::Off.is_lit() && !LampState::InvertedOff.is_lit());
    }

    #[test]
    fn every_lamp_state_drops_the_unpowered_item_bearing_form() {
        for gem in GEMS {
            for state in LampState::ALL {
                let dropped = state.drop_name(gem.name);
                let (dropped_gem, dropped_state) =
                    lamp_of(&dropped).unwrap_or_else(|| panic!("{dropped} does not parse"));
                assert_eq!(dropped_gem.name, gem.name);
                assert!(
                    dropped_state.has_item(),
                    "{dropped} is not the item-bearing form"
                );
                assert_eq!(
                    dropped_state.with_power(false),
                    dropped_state,
                    "{dropped} does not drop itself again"
                );
            }
            assert_eq!(
                LampState::On.drop_name(gem.name),
                LampState::Off.block_name(gem.name)
            );
            assert_eq!(
                LampState::InvertedOff.drop_name(gem.name),
                LampState::InvertedOn.block_name(gem.name)
            );
        }
    }

    #[test]
    fn the_package_declares_eighty_four_blocks_and_forty_two_items() {
        let blocks = lamp_block_ids();
        assert_eq!(blocks.len(), 84);
        let unique: std::collections::BTreeSet<&String> = blocks.iter().collect();
        assert_eq!(unique.len(), 84, "two lamp blocks share an id");
        assert!(blocks.contains(&"silentgems:ruby_lamp".to_owned()));
        assert!(blocks.contains(&"silentgems:pearl_lamp_inverted_on".to_owned()));
        let items = lamp_item_ids();
        assert_eq!(items.len(), 42);
        let unique: std::collections::BTreeSet<&String> = items.iter().collect();
        assert_eq!(unique.len(), 42, "two lamp items share an id");
        assert!(items.contains(&"silentgems:ruby_lamp".to_owned()));
        assert!(items.contains(&"silentgems:opal_lamp_inverted_on".to_owned()));
        assert!(!items.contains(&"silentgems:opal_lamp_on".to_owned()));
    }

    #[test]
    fn every_lamp_block_id_parses_back_to_its_gem_and_state() {
        for (index, gem) in GEMS.iter().enumerate() {
            for state in LampState::ALL {
                let id = state.block_name(gem.name);
                let (parsed_gem, parsed_state) =
                    lamp_of(&id).unwrap_or_else(|| panic!("{id} does not parse"));
                assert_eq!(parsed_gem.name, GEMS[index].name);
                assert_eq!(parsed_state, state, "{id} parsed to {parsed_state:?}");
            }
        }
        assert_eq!(lamp_of("silentgems:ruby_block"), None);
        assert_eq!(lamp_of("minecraft:redstone_lamp"), None);
        assert_eq!(lamp_of("silentgems:ruby_lamp_on_extra"), None);
        assert_eq!(lamp_of("ruby_lamp"), None, "the namespace is required");
        assert_eq!(lamp_of(""), None);
    }

    #[test]
    fn every_glowrose_form_maps_its_ids_as_upstream_names_them() {
        assert_eq!(
            GlowroseForm::Plant.block_id("ruby"),
            "silentgems:ruby_glowrose"
        );
        assert_eq!(
            GlowroseForm::Potted.block_id("ruby"),
            "silentgems:potted_ruby_glowrose"
        );
        assert_eq!(
            GlowroseForm::Plant.block_id("rose_quartz"),
            "silentgems:rose_quartz_glowrose"
        );
        assert_eq!(
            GlowroseForm::Potted.block_id("rose_quartz"),
            "silentgems:potted_rose_quartz_glowrose"
        );
    }

    #[test]
    fn only_the_plant_carries_an_item_and_the_lights_are_the_config_defaults() {
        assert!(GlowroseForm::Plant.has_item());
        assert!(!GlowroseForm::Potted.has_item());
        assert_eq!(GlowroseForm::Plant.light(), 10);
        assert_eq!(GlowroseForm::Potted.light(), 15);
    }

    #[test]
    fn every_glowrose_block_id_parses_back_to_its_gem_and_form() {
        for gem in GEMS {
            for form in GlowroseForm::ALL {
                let id = form.block_id(gem.name);
                let (parsed_gem, parsed_form) =
                    glowrose_of(&id).unwrap_or_else(|| panic!("{id} does not parse"));
                assert_eq!(parsed_gem.name, gem.name);
                assert_eq!(parsed_form, form, "{id} parsed to {parsed_form:?}");
            }
        }
        assert_eq!(
            glowrose_of("silentgems:ruby_glowrose").map(|(_, form)| form),
            Some(GlowroseForm::Plant)
        );
        assert_eq!(
            glowrose_of("silentgems:potted_ruby_glowrose").map(|(_, form)| form),
            Some(GlowroseForm::Potted)
        );
        assert_eq!(glowrose_of("silentgems:ruby"), None);
        assert_eq!(glowrose_of("silentgems:ruby_glowrose_extra"), None);
        assert_eq!(glowrose_of("silentgems:not_a_glowrose"), None);
        assert_eq!(glowrose_of("silentgems:potted_ruby_block"), None);
        assert_eq!(glowrose_of("minecraft:poppy"), None);
        assert_eq!(
            glowrose_of("ruby_glowrose"),
            None,
            "the namespace is required"
        );
        assert_eq!(glowrose_of(""), None);
    }

    #[test]
    fn a_glowrose_fills_an_empty_pot_and_an_empty_hand_empties_it() {
        let ruby = Gem::from_name("ruby").expect("ruby is registered");
        assert_eq!(
            pot_action("minecraft:flower_pot", Some("silentgems:ruby_glowrose")),
            Some(PotAction::Pot(ruby))
        );
        assert_eq!(
            pot_action("silentgems:potted_ruby_glowrose", None),
            Some(PotAction::Unpot(ruby))
        );
        // Only the empty pot takes a plant, and only a plant goes in.
        assert_eq!(
            pot_action(
                "silentgems:potted_ruby_glowrose",
                Some("silentgems:ruby_glowrose")
            ),
            None
        );
        assert_eq!(
            pot_action(
                "minecraft:flower_pot",
                Some("silentgems:potted_ruby_glowrose")
            ),
            None
        );
        assert_eq!(
            pot_action("minecraft:flower_pot", Some("minecraft:poppy")),
            None
        );
        assert_eq!(
            pot_action("minecraft:flower_pot", Some("silentgems:ruby")),
            None
        );
        assert_eq!(pot_action("minecraft:flower_pot", None), None);
        // A vanilla potted plant is not ours to empty, and a stone click is no pot.
        assert_eq!(pot_action("minecraft:potted_poppy", None), None);
        assert_eq!(
            pot_action("minecraft:stone", Some("silentgems:ruby_glowrose")),
            None
        );
        assert_eq!(pot_action("minecraft:stone", None), None);
    }

    #[test]
    fn a_glowrose_stands_on_the_extra_soil_tags() {
        for id in GLOWROSE_EXTRA_SOIL {
            assert!(
                glowrose_may_place_on(id),
                "{id} is a member of an upstream soil tag"
            );
        }
        assert_eq!(GLOWROSE_EXTRA_SOIL.len(), 7);
        // Dirt-like soil is vanilla's rule, not ours; stone is nobody's.
        for id in [
            "minecraft:dirt",
            "minecraft:grass_block",
            "minecraft:farmland",
            "minecraft:stone",
            "minecraft:air",
            "netherrack",
            "",
        ] {
            assert!(!glowrose_may_place_on(id), "{id} is not an extra soil");
        }
    }

    #[test]
    fn every_teleporter_kind_maps_its_ids_as_upstream_names_them() {
        assert_eq!(
            TeleporterKind::Plain.block_id("ruby"),
            "silentgems:ruby_teleporter"
        );
        assert_eq!(
            TeleporterKind::Redstone.block_id("ruby"),
            "silentgems:ruby_redstone_teleporter"
        );
        assert_eq!(
            TeleporterKind::Redstone.block_id("rose_quartz"),
            "silentgems:rose_quartz_redstone_teleporter"
        );
        let ids = teleporter_block_ids();
        assert_eq!(ids.len(), 42);
        let unique: std::collections::BTreeSet<&String> = ids.iter().collect();
        assert_eq!(unique.len(), 42, "two teleporters share an id");
        assert!(ids.contains(&"silentgems:ruby_teleporter".to_owned()));
        assert!(ids.contains(&"silentgems:pearl_redstone_teleporter".to_owned()));
    }

    #[test]
    fn every_teleporter_block_id_parses_back_to_its_gem_and_kind() {
        for gem in GEMS {
            for kind in TeleporterKind::ALL {
                let id = kind.block_id(gem.name);
                let (parsed_gem, parsed_kind) =
                    teleporter_of(&id).unwrap_or_else(|| panic!("{id} does not parse"));
                assert_eq!(parsed_gem.name, gem.name);
                assert_eq!(parsed_kind, kind, "{id} parsed to {parsed_kind:?}");
            }
        }
        assert_eq!(
            teleporter_of("silentgems:ruby_teleporter").map(|(_, kind)| kind),
            Some(TeleporterKind::Plain)
        );
        assert_eq!(
            teleporter_of("silentgems:ruby_redstone_teleporter").map(|(_, kind)| kind),
            Some(TeleporterKind::Redstone)
        );
        assert_eq!(teleporter_of("silentgems:ruby_lamp"), None);
        assert_eq!(teleporter_of("silentgems:not_a_teleporter"), None);
        assert_eq!(teleporter_of("silentgems:ruby_teleporter_extra"), None);
        assert_eq!(teleporter_of("silentgems:ruby_redstone"), None);
        assert_eq!(teleporter_of("minecraft:teleporter"), None);
        assert_eq!(
            teleporter_of("ruby_teleporter"),
            None,
            "the namespace is required"
        );
        assert_eq!(teleporter_of(""), None);
    }

    #[test]
    fn the_anchor_is_linkable_but_not_a_gem_teleporter() {
        assert_eq!(teleporter_of(TELEPORTER_ANCHOR), None);
        assert!(teleporter_like(TELEPORTER_ANCHOR));
        for gem in GEMS {
            for kind in TeleporterKind::ALL {
                assert!(teleporter_like(&kind.block_id(gem.name)));
            }
        }
        assert!(!teleporter_like("silentgems:ruby_lamp"));
        assert!(!teleporter_like("silentgems:not_a_teleporter"));
        assert!(!teleporter_like("silver_teleporter_anchor"));
    }

    #[test]
    fn a_destination_round_trips_through_its_key() {
        let dest = Destination::new("minecraft:the_nether", [10, 64, -20]);
        assert_eq!(dest.key(), "minecraft:the_nether|10|64|-20");
        assert_eq!(Destination::parse(&dest.key()), Some(dest));
        let end = Destination::new("minecraft:the_end", [0, 0, 0]);
        assert_eq!(Destination::parse(&end.key()), Some(end));
        assert_eq!(Destination::parse(""), None);
        assert_eq!(Destination::parse("minecraft:the_end|1|2"), None);
        assert_eq!(Destination::parse("minecraft:the_end|1|2|x"), None);
        assert_eq!(Destination::parse("|1|2|3"), None);
    }

    #[test]
    fn the_linker_targets_one_above_the_clicked_teleporter() {
        let above = Destination::above("minecraft:the_end", [8, 80, 2]);
        assert_eq!(above, Destination::new("minecraft:the_end", [8, 81, 2]));
        assert_eq!(above.key(), "minecraft:the_end|8|81|2");
    }

    #[test]
    fn the_teleport_box_is_the_block_inflated_by_five() {
        assert_eq!(TELEPORTER_RADIUS, 5.0);
        assert_eq!(
            teleport_box([0, 80, 0]),
            ([-5.0, 75.0, -5.0], [6.0, 86.0, 6.0])
        );
        assert_eq!(
            teleport_box([-3, 64, 7]),
            ([-8.0, 59.0, 2.0], [3.0, 70.0, 13.0])
        );
    }

    #[test]
    fn a_signal_rises_once_and_falls_once() {
        assert_eq!(redstone_edge(true, false), RedstoneEdge::Rising);
        assert_eq!(redstone_edge(true, true), RedstoneEdge::Hold);
        assert_eq!(redstone_edge(false, true), RedstoneEdge::Falling);
        assert_eq!(redstone_edge(false, false), RedstoneEdge::Hold);
    }

    #[test]
    fn the_facing_follows_the_placer_yaw() {
        // `Direction.fromYRot(yaw).getOpposite()`: 0 looks south so the block faces north.
        assert_eq!(facing_for_yaw(0.0), "north");
        assert_eq!(facing_for_yaw(90.0), "east");
        assert_eq!(facing_for_yaw(180.0), "south");
        assert_eq!(facing_for_yaw(270.0), "west");
        assert_eq!(facing_for_yaw(359.0), "north");
        assert_eq!(facing_for_yaw(-90.0), "west");
        assert_eq!(facing_for_yaw(450.0), "east");
    }

    #[test]
    fn a_state_string_can_set_its_triggered_property() {
        assert_eq!(
            with_triggered(
                "silentgems:ruby_redstone_teleporter[facing=north,triggered=false]",
                true
            )
            .as_deref(),
            Some("silentgems:ruby_redstone_teleporter[facing=north,triggered=true]")
        );
        assert_eq!(
            with_triggered(
                "silentgems:ruby_redstone_teleporter[triggered=true,facing=east]",
                false
            )
            .as_deref(),
            Some("silentgems:ruby_redstone_teleporter[facing=east,triggered=false]")
        );
        assert_eq!(with_triggered("minecraft:stone", true), None);
        assert_eq!(
            with_triggered("silentgems:ruby_redstone_teleporter[facing=north]", true),
            None,
            "only an existing triggered property is rewritten"
        );
        assert_eq!(with_triggered("", true), None);
    }

    /// A scripted [`Draws`]: hands out the queued values in order and records
    /// every `(origin, bound)` it was asked for.
    struct Script {
        values: std::collections::VecDeque<i32>,
        asked: Vec<(i32, i32)>,
    }

    impl Script {
        fn new(values: &[i32]) -> Self {
            Self {
                values: values.iter().copied().collect(),
                asked: Vec::new(),
            }
        }

        /// The offsets of one full round: `tries` copies of `offset`.
        fn round(values: &mut Vec<i32>, gem: i32, offset: [i32; 3], tries: usize) {
            values.push(gem);
            for _ in 0..tries {
                values.extend(offset);
            }
        }
    }

    impl Draws for Script {
        fn range(&mut self, origin: i32, bound: i32) -> i32 {
            self.asked.push((origin, bound));
            self.values.pop_front().unwrap_or(origin)
        }

        fn below(&mut self, bound: u32) -> u32 {
            self.asked.push((0, bound as i32));
            self.values.pop_front().unwrap_or(0).max(0) as u32
        }
    }

    /// An open world: every cell air, every floor grass, except the named ones.
    #[derive(Default)]
    struct Open {
        solid: Vec<[i32; 3]>,
        barren: Vec<[i32; 3]>,
    }

    impl SparkleWorld for Open {
        fn is_air(&self, pos: [i32; 3]) -> bool {
            !self.solid.contains(&pos)
        }

        fn is_grass(&self, pos: [i32; 3]) -> bool {
            !self.barren.contains(&pos)
        }
    }

    #[test]
    fn one_use_is_four_rounds_of_32_attempts_with_upstreams_bounds() {
        let above = [10, 64, -3];
        let mut values = Vec::new();
        for gem in 0..4 {
            Script::round(&mut values, gem, [0, 0, 0], SPARKLE_TRIES);
        }
        let mut script = Script::new(&values);
        let placed = sparkle(&mut script, above, &Open::default());
        assert_eq!(placed.len(), SPARKLE_ROUNDS * SPARKLE_TRIES);
        // Each round places its own gem's glowrose.
        for (i, (gem, pos)) in placed.iter().enumerate() {
            assert_eq!(gem.name, GEMS[i / SPARKLE_TRIES].name);
            assert_eq!(*pos, above, "a zero offset is the cell above the click");
        }
        // The draw order and bounds: one gem draw per round, then per attempt
        // x, y, z within upstream's exclusive bounds.
        let mut expected: Vec<(i32, i32)> = vec![(0, 21)];
        for _ in 0..SPARKLE_ROUNDS {
            for _ in 0..SPARKLE_TRIES {
                expected.push(SPARKLE_HORIZONTAL);
                expected.push(SPARKLE_VERTICAL);
                expected.push(SPARKLE_HORIZONTAL);
            }
            if expected.len() < 1 + (SPARKLE_ROUNDS * SPARKLE_TRIES * 3) {
                expected.push((0, 21));
            }
        }
        assert_eq!(script.asked, expected);
    }

    #[test]
    fn a_round_whose_center_is_not_air_draws_only_its_gem() {
        let above = [0, 10, 0];
        let world = Open {
            solid: vec![above],
            barren: Vec::new(),
        };
        let mut script = Script::new(&[0, 1, 2, 3]);
        assert_eq!(sparkle(&mut script, above, &world), []);
        assert_eq!(script.asked, [(0, 21); 4]);
    }

    #[test]
    fn an_attempt_needs_air_at_the_target_and_grass_below() {
        let above = [0, 10, 0];
        let world = Open {
            solid: vec![[1, 10, 0]],
            barren: vec![[2, 9, 0]],
        };
        // Every round: the first attempt is a valid cell, the second hits a
        // solid block, the third an air cell over a non-grass floor, the rest
        // valid.
        let mut values = Vec::new();
        for _ in 0..SPARKLE_ROUNDS {
            values.extend([0, 0, 0, 0, 1, 0, 0, 2, 0, 0]);
            for _ in 3..SPARKLE_TRIES {
                values.extend([0, 0, 0]);
            }
        }
        let mut script = Script::new(&values);
        let placed = sparkle(&mut script, above, &world);
        assert_eq!(placed.len(), SPARKLE_ROUNDS * (SPARKLE_TRIES - 2));
        assert!(
            placed
                .iter()
                .all(|(gem, pos)| gem.name == "ruby" && *pos == above)
        );
    }

    #[test]
    fn the_deterministic_scatter_repeats_and_stays_in_its_bounds() {
        let mut a = Scatter::seeded(20_261_218);
        let mut b = Scatter::seeded(20_261_218);
        let mut seen = std::collections::BTreeSet::new();
        for _ in 0..512 {
            let x = a.range(SPARKLE_HORIZONTAL.0, SPARKLE_HORIZONTAL.1);
            assert!(
                SPARKLE_HORIZONTAL.0 <= x && x < SPARKLE_HORIZONTAL.1,
                "x={x}"
            );
            assert_eq!(x, b.range(SPARKLE_HORIZONTAL.0, SPARKLE_HORIZONTAL.1));
            seen.insert(x);
            let y = a.range(SPARKLE_VERTICAL.0, SPARKLE_VERTICAL.1);
            assert!(SPARKLE_VERTICAL.0 <= y && y < SPARKLE_VERTICAL.1, "y={y}");
            assert_eq!(y, b.range(SPARKLE_VERTICAL.0, SPARKLE_VERTICAL.1));
            let gem = a.below(GEMS.len() as u32);
            assert!(gem < GEMS.len() as u32);
            assert_eq!(gem, b.below(GEMS.len() as u32));
        }
        assert_eq!(seen.len(), 8, "every horizontal offset is reachable");
        let mut zero = Scatter::seeded(1);
        assert_eq!(zero.below(0), 0, "a zero bound draws nothing");
        let series = |seed: u64| {
            let mut source = Scatter::seeded(seed);
            (0..16).map(|_| source.below(1_000_000)).collect::<Vec<_>>()
        };
        assert_ne!(series(1), series(2), "different seeds, different draws");
    }

    #[test]
    fn the_summoner_table_names_upstreams_two_items_and_pets() {
        let items = Summoner::ALL.map(Summoner::item_id);
        assert_eq!(items, [SUMMON_KITTY, SUMMON_PUPPY]);
        let pets = Summoner::ALL.map(Summoner::pet_kind);
        assert_eq!(pets, ["minecraft:cat", "minecraft:wolf"]);
        for summoner in Summoner::ALL {
            assert_eq!(Summoner::from_item(summoner.item_id()), Some(summoner));
        }
        assert_eq!(Summoner::from_item("silentgems:ruby"), None);
        assert_eq!(Summoner::from_item(""), None);
    }

    #[test]
    fn a_summoner_spawns_in_the_block_the_click_faces() {
        assert_eq!(summon_pos([20, 79, 0], [0, 1, 0]), [20.0, 80.0, 0.0]);
        assert_eq!(summon_pos([20, 80, 6], [0, 0, -1]), [20.0, 80.0, 5.0]);
        assert_eq!(summon_pos([-3, 64, 7], [-1, 0, 0]), [-4.0, 64.0, 7.0]);
    }

    #[test]
    fn the_owner_tag_is_the_uuids_four_big_endian_words() {
        // `uuid_ints`: the most significant word first, each the next 32 bits.
        assert_eq!(
            owner_tag(0x0011_2233_4455_6677_8899_aabb_ccdd_eeff),
            [1_122_867, 1_146_447_479, -2_003_195_205, -857_870_593]
        );
        assert_eq!(owner_tag(0), [0; 4]);
        assert_eq!(owner_tag(u128::MAX), [-1; 4]);
    }

    #[test]
    fn air_is_the_three_air_blocks() {
        assert!(air_block("minecraft:air"));
        assert!(air_block("minecraft:cave_air"));
        assert!(air_block("minecraft:void_air"));
        assert!(!air_block("minecraft:short_grass"));
        assert!(!air_block("silentgems:ruby_glowrose"));
        assert!(!air_block(""));
    }
}
