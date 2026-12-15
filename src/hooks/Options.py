from BaseClasses import PlandoOptions
from Utils import get_fuzzy_results
from worlds.AutoWorld import World

from Options import (
    Choice,
    DefaultOnToggle,
    LocalItems,
    Option,
    OptionError,
    OptionGroup,
    OptionSet,
    PerGameCommonOptions,
    Range,
    Toggle,
    Visibility,
)

# These helper methods allow you to determine if an option has been set, or what its value is, for any player in the multiworld
from .common import (
    CASTER,
    DOH,
    DOL,
    HEALERS,
    LEVEL_CAP,
    MELEE,
    RANGED,
    TANKS,
)
from .Data import FULL_NAME_TO_JOB


class XivLocalItems(LocalItems):
    """Forces these items to be in their native world."""
    default = frozenset(["Memory of a Distant World"])

class OceanFishing(Toggle):
    """
    Ocean Fishing departs once every two real-world hours on a specified route.
    There are seven total routes, four in Eorzea, three in the East.  They do not loop evenly, you may see duplicates before you see all seven.
    This means it will take at least 14 hours to complete all the relevant checks.
    This option is absolutely not sync-viable.
    """
    display_name = "Enable Ocean Fishing"
    default = False

class Fatesanity(Choice):
    """
    Include individual FATEs in the location pool.

    If disabled, you only need to complete 5 FATEs of your choice per zone.
    If enabled, each named FATE is a check.

    Achievement FATEs can either require large amounts of players or long/messy chains.
        You may need to form a party with other players to complete them.

    Unreasonable FATEs will also include world bosses and other FATEs that are not reasonable to complete.
        These fates often spawn once every 2-3 days, don't show up on the map, and can require a large number of players to defeat.
        If you use this option, keep an eye on Faloop (or your DC's equivalent) to know when they're up.
    """
    display_name = "Fatesanity"
    option_disabled = 0
    option_enabled_normal_fates = 1
    option_enabled_include_achievement_fates = 2
    option_enabled_include_unreasonable_fates = 3
    option_enabled_include_achievement_fates_and_unreasonable_fates = 4

    alias_true = option_enabled_normal_fates
    alias_false = option_disabled

    default = 0

class UnreasonableFates(Toggle):
    """
    Include World Bosses and other FATEs that are not reasonable to complete.

    These fates often spawn once every 2-3 days, don't show up on the map, and can require a large number of players to defeat.
    If you use this option, keep an eye on Faloop (or your DC's equivalent) to know when they're up.
    """
    display_name = "Include Unreasonable FATEs"
    default = False
    visibility = Visibility.none  # deprecated, sets above option to 4 if enabled.

class Fetesanity(Toggle):
    """
    Include Fêtes in the FATEsanity pool.

    Fêtes are part of the Skyrise Celebration.  They run back-to-back every two hours for a day, then go on cooldown for two days.
    """
    display_name = "Include Fêtes"
    default = False

class DutyDifficulty(Choice):
    """
    Maximum difficulty of the duty content.
    [normal] Dungeons, trials, normal raids, and alliance raids are included in the location pool.
    [extreme] As above, but extreme trials are included in the location pool.
    [savage] As above, but old savage raids are included in the location pool.
    [endgame] As above, but the current savage tier is included in the location pool.
    """
    default = 1
    display_name = "Duty Difficulty"
    option_no_duties = 0
    option_normal = 1
    option_extreme = 2
    option_savage = 3
    option_endgame = 4
    # option_ultimate = 5  # Not allowed.
    # visibility = Visibility.none

class MaxPartySize(Choice):
    """
    Maximum party size for duty content.

    This does not stop you from entering undersized, but simply prevents duties that would expect more players from being in the location pool.
    """
    default = 3
    display_name = "Max Party Size"
    option_solo = 0
    option_light_party = 1
    option_full_party = 2
    option_alliance = 3
    visibility = Visibility.none

class IncludeDungeons(DefaultOnToggle):
    """
    Dungeons are generally longer than other locations. You may want to exclude them in a sync.
    """
    visibility = Visibility.none

class ExtraDungeonChecks(Range):
    """
    Number of checks per dungeon to include in the location pool.

    Each dungeon has a base of 1 check.  This option adds additional checks to each dungeon.

    These can be sent when you open chests, defeat minibosses, or just all at the end.
    """
    display_name = "Extra Dungeons"
    default = 0
    range_start = 0
    range_end = 10


class DungeonCount(Range):
    """
    Number of Dungeons per expansion to include in the location pool
    """
    display_name = "Dungeon Count"
    default = 31
    range_start = 0
    range_end = 31

class VariantDungeonCount(Range):
    """
    Number of Variant Dungeons per expansion to include in the location pool
    """
    display_name = "Variant Dungeon Count"
    default = 3
    range_start = 0
    range_end = 3

class TrialCount(Range):
    """
    Number of Trials per expansion to include in the location pool
    """
    display_name = "Trial Count"
    default = 18
    range_start = 0
    range_end = 18

class ExtremeTrialCount(Range):
    """
    Number of non-current Extreme Trials per expansion to include in the location pool
    """
    display_name = "Extreme Trial Count"
    default = 8
    range_start = 0
    range_end = 8

class EndgameTrialCount(Range):
    """
    Number of current Extreme Trials to include in the location pool
    """
    display_name = "Endgame Extreme Trial Count"
    default = 8
    range_start = 0
    range_end = 8

class AllianceRaidCount(Range):
    """
    Number of Alliance Raids per expansion to include in the location pool
    """
    display_name = "Alliance Raid Count"
    default = 3
    range_start = 0
    range_end = 3

class NormalRaidCount(Range):
    """
    Number of Normal Raids per expansion to include in the location pool
    """
    display_name = "Normal Raid Count"
    default = 12
    range_start = 0
    range_end = 12

class SavageRaidCount(Range):
    """
    Number of Savage Raids per expansion to include in the location pool
    """
    display_name = "Savage Raid Count"
    default = 17
    range_start = 0
    range_end = 17

class EndgameRaidCount(Range):
    """
    Number of Endgame Savage Raids to include in the location pool
    """
    display_name = "Endgame Savage Raid Count"
    default = 12
    range_start = 0
    range_end = 12

class FieldOperationCriticalEncounterCount(Range):
    """
    Number of Field Operation Critical Encounters per expansion to include in the location pool
    """
    display_name = "Field Operation CE Count"
    default = 33
    range_start = 0
    range_end = 33

class PotDCount(Range):
    """
    Number of The Palace of the Dead Floorsets to include in the location pool

    This could take dozens of hours if maxed out, as the nearest checkpoint is at floor 51
    """
    display_name = "The Palace of the Dead Floorset Count"
    default = 5
    range_start = 0
    range_end = 20

class HoHCount(Range):
    """
    Number of Heaven-on-High Floorsets to include in the location pool

    This could take multiple hours if maxed out, as the nearest checkpoint is at floor 21
    """
    display_name = "Heaven-on-High Floorset Count"
    default = 3
    range_start = 0
    range_end = 10

class EOCount(Range):
    """
    Number of Eureka Orthos Floorsets to include in the location pool

    This could take multiple hours if maxed out, as the nearest checkpoint is at floor 21
    """
    display_name = "Eureka Orthos Floorset Count"
    default = 3
    range_start = 0
    range_end = 10

class PTCount(Range):
    """
    Number of Pilgrim's Traverse Floorsets to include in the location pool
    """
    display_name = "Pilgrim's Traverse Floorset Count"
    default = 3
    range_start = 0
    range_end = 10

class UltimateCount(Range):
    """
    Number of Ultimate Raids to include in the location pool
    """
    display_name = "Ultimate Raid Count"
    default = 10
    range_start = 0
    range_end = 10
    visibility = Visibility.none


class GuildhestCount(Range):
    """
    Number of Guildhests to include in the location pool
    """
    display_name = "Guildhest Count"
    default = 14
    range_start = 0
    range_end = 14

class McGuffinsNeeded(Range):
    """
    Percentage of Distant Memories needed to win the game.
    """
    display_name = "McGuffins Needed"
    default = 30
    range_start = 1
    range_end = 100

class BossKeyPieces(Range):
    """
    Number of key pieces required to challenge the final boss (boss goal only).

    When set to 0, no key is required and the victory location is accessible on region and level alone.
    When set to 1-10, that many key items are shuffled into the item pool
    and must all be collected before the goal location is accessible.
    Has no effect when the goal is set to McGuffin Hunt (Collect Memories).
    """
    display_name = "Boss Key Pieces"
    default = 0
    range_start = 0
    range_end = 10
    visibility = Visibility.none # Depreciated, when used will set Required and Amount to the specified number for backwards compatibility

class BossKeyPiecesRequired(Range):
    """
    Number of key pieces required to challenge the final boss (boss goal only).

    When set to 0, no key is required and the victory location is accessible on region and level alone.
    When set to 1-10, that many key items must all be collected before the goal location is accessible.
    If Boss Key Pieces Required is greater than Boss Key Pieces Amount, then the values will be flipped.
    Has no effect when the goal is set to McGuffin Hunt (Collect Memories).
    """
    display_name = "Boss Key Pieces Required"
    default = 0
    range_start = 0
    range_end = 10

class BossKeyPiecesAmount(Range):
    """
    Number of key pieces total to be added to the item pool (boss goal only).

    When set to 0, no key is required and the victory location is accessible on region and level alone.
    When set to 1-10, that many key items are shuffled into the item pool.
    If Boss Key Pieces Required is greater than Boss Key Pieces Amount, then the values will be flipped.
    Has no effect when the goal is set to McGuffin Hunt (Collect Memories).
    """
    display_name = "Boss Key Pieces Amount"
    default = 0
    range_start = 0
    range_end = 10

class JobSet(OptionSet):
    """
    Superclass for optionsets that allow you to pick jobs.
    """

    valid_keys = frozenset(TANKS + HEALERS + MELEE + CASTER + RANGED)


    def verify(self, world: type[World], player_name: str, plando_options: PlandoOptions) -> None:
        for item_name in self.value.copy():
            if item_name not in self.valid_keys and item_name in FULL_NAME_TO_JOB:
                self.value.remove(item_name)
                item_name = FULL_NAME_TO_JOB[item_name]
                self.value.add(item_name)
            if item_name not in self.valid_keys:
                picks = get_fuzzy_results(item_name, self.valid_keys, limit=1) # type: ignore
                raise OptionError(f"Item {item_name} from option {self} "
                                f"is not a valid job from {world.game}. "
                                f"Did you mean '{picks[0][0]}' ({picks[0][1]}% sure)")


        return super().verify(world, player_name, plando_options)


class ForceJob(JobSet):
    """
    Choose which classes are progression.

    If none are selected, five (one tank, one healer, one melee, one phys range, one caster) are chosen at random.
    """
    display_name = "Force Progression Jobs"



class ExcludeJob(JobSet):
    """
    Choose which jobs to exclude from the game entirely.

    Excluded jobs will not be chosen as progression or filler jobs.
    """
    display_name = "Exclude Jobs"



class LevelCap(Range):
    """
    Maximum level of the player.
    """
    display_name = "Level Cap"
    default = LEVEL_CAP
    range_start = 30
    range_end = LEVEL_CAP

class AllowMainScenario(Toggle):
    """
    Include Castrum Meridianum, Praetorium, and The Porta Decumana in the location pool.
    These duties are long and contain unskippable cutscenes.
    """

class Fishsanity(Choice):
    """
    Include individual fish in the location pool.

    Each tier of fish includes the previous tiers.  For example, if you select "timed fish", you will also get "normal fish".
    Big fish includes things like the "Ruby Dragon" and "Python Discus", which can be unavailable for weeks at a time. Note that if Allow Big Fish is disabled in host.yaml, it will default down to the Timed Fish option.
    """
    option_disabled = 0
    option_normal_fish = 1
    option_timed_fish = 2
    option_big_fish = 3
    default = 0

class FishsanityDisableStartingBait(Toggle):
    """
    If Fishsanity is the only option enabled for locations, you will start with a random bait to not be immediately BK'd.
    Turning this option on will disable that starting bait.

    This option may cause generation to fail.
    """
    visibility = Visibility.none  # This needs to be locked behind a host.yaml setting

class IncludeGuildhests(Toggle):
    """
    Include Guildhests in the location pool.
    """

class IncludePvP(Toggle):
    """
    Include PvP duties in the location pool.
    """
    visibility = Visibility.none  # Obsolete in favour of separate CC/Frontline options, but left here for backwards compatibility.

class IncludeCrystalineConflict(Toggle):
    """
    Include Crystaline Conflict matches in the location pool.
    """

class IncludeFrontline(Toggle):
    """
    Include Frontline matches in the location pool.
    """

class IncludeBozja(Toggle):
    """
    Include Save the Queen content in the location pool.

    This includes the Fates, CEs and Alliance Raids of the Bozjan Southern Front, Delubrum Reginae and Zadnor.
    """

class IncludeDuels(Toggle):
    """
    Include Field Operation Duels in the location pool.

    These are 1v1 boss fights that spawn at the end of a CE chain, and only one participating player can qualify for.
    They are hard to beat and time-consuming to even attempt.
    """

class IncludeOccultCrescent(Toggle):
    """
    Include Occult Crescent content in the location pool.

    This includes the Fates, CEs and Alliance Raids of the Occult Crescent.
    """


class DeepDungeonSanity(Toggle):
    """
    Include all floors per enabled floor set.

    Disabled: Only the final floor of each floor set will become a location.
    Enabled: All individual floors will become locations.
    """

class IncludePotD(Toggle):
    """
    Include The Palace of the Dead in the location pool.
    """

class IncludeHoH(Toggle):
    """
    Include Heaven-on-High in the location pool.
    """

class IncludeEO(Toggle):
    """
    Include Eureka Orthos in the location pool.
    """

class IncludePT(Toggle):
    """
    Include Pilgrim's Traverse in the location pool.
    """

class FatesPerZone(Range):
    """
    Number of FATEs required per zone.

    Does not apply if Fatesanity is enabled.
    """
    display_name = "FATEs Per Zone"
    default = 5
    range_start = 0
    range_end = 10

class Huntsanity(OptionSet):
    """
    Include Hunt Marks in the location pool.

    Each selected rank adds those hunts as checks.
    - B: B-rank hunts - 2 per zone. Respawning indefinitely.
    - A: A-rank hunts - 2 per zone. Hours of respawn time. Hunts from expansions older than the most recent two are usually not relayed. Finishing this goal may require a long time.
    - S: S-rank hunts - rare spawns with very long respawn timers. If you use this option, keep an eye on Faloop (or your DC's equivalent) to know when they're up.

    List any wanted ranks. For example ["B"] / ["B", "A", "S"] / ... / omit or [] to disable entirely.
    """
    display_name = "Huntsanity"
    valid_keys = {"B", "A", "S"}
    default = frozenset()


# This is called before any manual options are defined, in case you want to define your own with a clean slate or let Manual define over them
def before_options_defined(options: dict) -> dict:
    options["local_items"] = XivLocalItems
    options["mcguffin_percentage_needed"] = McGuffinsNeeded
    options["boss_key_pieces"] = BossKeyPieces
    options["boss_key_pieces_required"] = BossKeyPiecesRequired
    options["boss_key_pieces_amount"] = BossKeyPiecesAmount

    # Duties
    options["duty_difficulty"] = DutyDifficulty
    options["max_party_size"] = MaxPartySize
    options["include_dungeons"] = IncludeDungeons
    options["allow_main_scenario_duties"] = AllowMainScenario
    options["extra_dungeon_checks"] = ExtraDungeonChecks
    options["include_ocean_fishing"] = OceanFishing
    options["include_pvp"] = IncludePvP
    options["include_crystalline_conflict"] = IncludeCrystalineConflict
    options["include_frontline"] = IncludeFrontline
    options["include_guildhests"] = IncludeGuildhests

    # Duty Counts
    options["dungeon_count"] = DungeonCount
    options["variant_dungeon_count"] = VariantDungeonCount
    options["trial_count"] = TrialCount
    options["extreme_trial_count"] = ExtremeTrialCount
    options["endgame_trial_count"] = EndgameTrialCount
    options["alliance_raid_count"] = AllianceRaidCount
    options["normal_raid_count"] = NormalRaidCount
    options["savage_raid_count"] = SavageRaidCount
    options["endgame_raid_count"] = EndgameRaidCount
    options["ultimate_count"] = UltimateCount
    options["guildhest_count"] = GuildhestCount

    # Fates
    options["fates_per_zone"] = FatesPerZone
    options["fatesanity"] = Fatesanity
    options["include_unreasonable_fates"] = UnreasonableFates
    options["include_fetes"] = Fetesanity

    # Hunts
    options["huntsanity"] = Huntsanity

    # Fish
    options["fishsanity"] = Fishsanity
    options["fishsanity_disable_starting_bait"] = FishsanityDisableStartingBait

    # Jobs
    options["force_jobs"] = ForceJob
    options["exclude_jobs"] = ExcludeJob
    options["level_cap"] = LevelCap

    # Field Ops
    options["include_bozja"] = IncludeBozja
    options["field_operation_critical_encounter_count"] = FieldOperationCriticalEncounterCount
    options["include_duels"] = IncludeDuels
    options["include_occult_crescent"] = IncludeOccultCrescent

    # Deep Dungeon
    options["deep_dungeon_sanity"] = DeepDungeonSanity
    options["include_potd"] = IncludePotD
    options["include_hoh"] = IncludeHoH
    options["include_eo"] = IncludeEO
    options["include_pt"] = IncludePT
    options["potd_count"] = PotDCount
    options["hoh_count"] = HoHCount
    options["eo_count"] = EOCount
    options["pt_count"] = PTCount

    return options

# This is called after any manual options are defined, in case you want to see what options are defined or want to modify the defined options
def after_options_defined(options: type[PerGameCommonOptions]) -> None:
    # To access a modifiable version of options check the dict in options.type_hints
    # For example if you want to change DLC_enabled's display name you would do:
    # options.type_hints["DLC_enabled"].display_name = "New Display Name"

    #  Here's an example on how to add your aliases to the generated goal
    # options.type_hints['goal'].aliases.update({"example": 0, "second_alias": 1})
    # options.type_hints['goal'].options.update({"example": 0, "second_alias": 1})  #for an alias to be valid it must also be in options

    pass

# Use this Hook if you want to add your Option to an Option group (existing or not)
def before_option_groups_created(groups: dict[str, list[type[Option]]]) -> dict[str, list[type[Option]]]:
    groups["Character Settings"] = [LevelCap, ForceJob, ExcludeJob]
    groups["Fates"] = [Fatesanity, FatesPerZone, UnreasonableFates, Fetesanity]
    groups["Fishsanity"] = [Fishsanity, FishsanityDisableStartingBait, OceanFishing]
    groups["Huntsanity"] = [Huntsanity]
    groups["Field Operations"] = [IncludeBozja, IncludeOccultCrescent, FieldOperationCriticalEncounterCount, IncludeDuels]
    groups["Deep Dungeon"] = [DeepDungeonSanity, IncludePotD, IncludeHoH, IncludeEO, IncludePT,
                              PotDCount, HoHCount, EOCount, PTCount]
    groups["Duty Finder"] = [DutyDifficulty, IncludePvP, IncludeCrystalineConflict, IncludeFrontline, IncludeGuildhests,
                             ExtraDungeonChecks, AllowMainScenario,
                             DungeonCount, VariantDungeonCount, TrialCount, ExtremeTrialCount, EndgameTrialCount,
                             NormalRaidCount, SavageRaidCount,EndgameRaidCount, AllianceRaidCount, UltimateCount, GuildhestCount]
    return groups

def after_option_groups_created(groups: list[OptionGroup]) -> list[OptionGroup]:
    item_and_location_group = next((g for g in groups if g.name == "Item & Location Options"), None)
    if item_and_location_group is not None:
        item_and_location_group.options.insert(0, XivLocalItems)
    return groups
