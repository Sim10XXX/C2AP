from dataclasses import dataclass

from Options import Toggle, DefaultOnToggle, Option, Range, Choice, ItemDict, OptionList, DeathLink, \
    PerGameCommonOptions, FreeText
from Options import OptionGroup, OptionSet


# In this file, we define the options the player can pick.
# The most common types of options are Toggle, Range and Choice.

# Options will be in the game's template yaml.
# They will be represented by checkboxes, sliders etc. on the game's options page on the website.
# (Note: Options can also be made invisible from either of these places by overriding Option.visibility.
#  APQuest doesn't have an example of this, but this can be used for secret / hidden / advanced options.)

# For further reading on options, you can also read the Options API Document:
# https://github.com/ArchipelagoMW/Archipelago/blob/main/docs/options%20api.md


# The first type of Option we'll discuss is the Toggle.
# A toggle is an option that can either be on or off. This will be represented by a checkbox on the website.
# The default for a toggle is "off".
# If you want a toggle to be on by default, you can use the "DefaultOnToggle" class instead of the "Toggle" class.

class LevelExitLocations(Toggle):
    """
    Add all 27 level exits as checks into the pool
    These are distinct from the secret exit checks
    Exits from death routes or gem paths are considered as "regular exits"
    """
    display_name = "Level Exit Locations"

class AddExtraCrystals(Range):
    """
    Add extra crystals to the pool
    Note: adding crystals can cause there to be more items than locations, which will error on generation
    """
    display_name = "Add Extra Crystals"

    range_start = 0
    range_end = 64-25
    default = 0

class SpeedrunLogic(OptionSet):
    """
    This option lets you choose to enable any of a few implemented speedrun skips.
    For any that you enable, you may be required to do it in your seed, depending on how
    the randomization plays out. List them using the names provided below.

    Supported tricks:
    red_gem_early: get the red gem in Snow Go without using the secret entrance.
    road_to_ruin_gem: get the box gem in Road to Ruin without using the secret entrance.
    ruination_skip_green: access the green gem path in Ruination without needing the green gem.
    """
    display_name = "Speedrun Logic"
    valid_keys = ["red_gem_early", "road_to_ruin_gem", "ruination_skip_green"]
    default = []
    
class DeathLinkAmnesty(Range):
    """
    Set an x amount of deaths required to send a deathlink to the server
    """
    display_name = "Death Link Amnesty"

    range_start = 1
    range_end = 10
    default = 3

class WumpaFruitChance(Range):

    """
    Chance that a filler item is a single wumpa fruit instead of a life
    """
    display_name = "Wumpa Fruit Chance"

    range_start = 0
    range_end = 100
    default = 80

class LifeSanity(Toggle):
    """
    Adds collecting unique life items as checks
    This applies only to freestanding lives (not lives spawned from boxes or from collecting 100 wumpas)
    This option adds 42 checks into the pool
    """
    display_name = "Life-Sanity"

class LifeCountChecksRange(FreeText):
    """
    *RECOMMENDED TO KEEP DISABLED* (there is a bug that can cause these checks to not collect)
    Add checks for reaching certain life counts
    Logic uses crystal count in order to consider higher life counts as occurring later in the run
    This works like the Python Range function, so the first number is the start point,
    second number is the stop point (not inclusive), and the third is the step size
    Example: "10, 31, 10" will add checks for collecting 10, 20, and 30 lives

    Values that fall outside the range of 5-99 will be ignored

    Setting step size to 0 will disable this option, so just use something like "0, 0, 0"
    """

    display_name = "Life Count Checks (Range)"
    default = "0, 0, 0"

class LifeCountChecksCustom(OptionSet):
    """
    *RECOMMENDED TO KEEP DISABLED* (there is a bug that can cause these checks to not collect)
    Add any custom values to the previous option
    These need to be written as strings. Valid values are in the range 5 - 99
    """
    display_name = "Life Count Checks (Custom)"
    #valid_keys = range(5, 100)
    valid_keys = []
    for i in range(5, 100):
        valid_keys.append(str(i))
    default = []


class FruitSanity(Choice):
    """
    Adds wumpa fruit checks
    This applies only to freestanding wumpa fruit (not fruit spawned from boxes/enemies)
    Full sanity adds a total of 2395 individual wumpa checks to the game
    Fruit bundles condenses this into 404 grouped wumpa checks (you still have to pick up all the same fruit as in full sanity)
    """
    display_name = "Fruit-Sanity"

    option_disabled = 0
    option_fruit_bundles = 1
    option_full_sanity = 2

    default = option_disabled
class ExcludeDifficultWumpas(DefaultOnToggle):
    """
    Excludes particularly difficult/annoying wumpa fruit locations, which makes it so they won't contain useful/progression items
    The specific locations affected by this option are marked with a "*" in their name
    """
    display_name = "Exclude Difficult Wumpas"
class FillWumpaChecksLocally(Range):
    """
    % chance to pre-emptively fill wumpa checks with a Crash 2 filler item
    The purpose of this is to prevent games with fewer checks from being clogged with Crash 2 filler
    (and also makes wumpa checks less valuable than something like a crystal check)
    This runs before the multiworld item placement algorithm and serves as a better alternative to using the default local_items option
    You could also set this option to 100% and have traps enabled if you want an "avoid the wumpa fruit" gamemode
    """
    display_name = "Fill Wumpa Checks Locally Chance"

    range_start = 0
    range_end = 100
    default = 70

class RandomizeWarpDestinations(Toggle):
    """
    Randomize the destination of the 25 basic warp portals in the Warp Room.
    This currently does not include the secret warp room.
    Bosses are not randomized.
    """
    display_name = "Randomize Warp Destinations"

class NonRandomizedWarpDestinations(OptionList):
    """
    If "randomize_warp_destinations" is enabled, any levels placed in this list will retain their original position in the Warp Room.
    You must specify the secret entrances separately.
    For example, "Snow Go (Secret Entrance)" will keep the Snow Go secret entrance portal as the second portal in the secret warp room.
    """
    # todo: decouple secret entrances
    display_name = "Non-Randomized Warp Destinations"
    valid_keys = [
        "Turtle Woods",
        "Snow Go",
        "Snow Go (Secret Entrance)",
        "Hang Eight",
        "The Pits",
        "Crash Dash",
        "Snow Biz",
        "Air Crash",
        "Air Crash (Secret Entrance)",
        "Bear It",
        "Crash Crush",
        "The Eel Deal",
        "Plant Food",
        "Sewer or Later",
        "Bear Down",
        "Road to Ruin",
        "Road to Ruin (Secret Entrance)",
        "Un-Bearable",
        "Hangin' Out",
        "Diggin' It",
        "Cold Hard Crash",
        "Ruination",
        "Bee-Having",
        "Piston it Away",
        "Rock It",
        "Night Fight",
        "Pack Attack",
        "Spaced Out",
        "Totally Fly",
        "Totally Bear"
    ]

class TrapChance(Range):

    """
    Chance to replace a filler life/fruit with a trap
    If playing with fruit sanity you should use a low chance because otherwise there will be a LOT of traps
    """
    display_name = "Trap Chance"

    range_start = 0
    range_end = 100
    default = 0

class SmallCrashTrapWeight(Range):

    """
    Relative chance for a trap to be a Small Crash Trap
    This makes Crash smol
    (Due to an issue with Polar + small Crash, this trap will be inactive in bear levels)
    Chance for a specific trap to be picked is weight / totalWeight
    """
    display_name = "Small Crash Trap Weight"

    range_start = 0
    range_end = 100
    default = 10

# class SmallCrashSize(Range):
#
#     """
#     For testing purposes, this option will be removed after pre-release
#     Extreme values will likely be unplayable
#     This value is read as a percent, so normal crash is size 100
#     """
#     display_name = "Small Crash Size"
#
#     range_start = 0
#     range_end = 10000
#     default = 33

class BigCrashTrapWeight(Range):

    """
    Relative chance for a trap to be a Big Crash Trap
    This makes Crash beeg
    """
    display_name = "Big Crash Trap Weight"

    range_start = 0
    range_end = 100
    default = 10

# class BigCrashSize(Range):
#
#     """
#     For testing purposes, this option will be removed after pre-release
#     Extreme values will likely be unplayable
#     This value is read as a percent, so normal crash is size 100
#     """
#     display_name = "Big Crash Size"
#
#     range_start = 0
#     range_end = 10000
#     default = 150

class NoLivesTrapWeight(Range):
    """
    Relative chance for a trap to be a No Lives Trap
    This temporarily removes all your lives
    """
    display_name = "No Lives Weight"

    range_start = 0
    range_end = 100
    default = 10

class JetpackControlsTrapWeight(Range):
    """
    Relative chance for a trap to be a Jetpack Controls Trap
    Just imagine you are in a jetpack level :)
    """
    display_name = "Jetpack Controls Weight"

    range_start = 0
    range_end = 100
    default = 10

class TrapDurationSetting(Choice):
    """
    This option determines what happens when you receive a trap which you already had active
    (Let's say you have small crash for 20 more seconds and you get another small crash for 30 seconds)
    Overwrite: set the trap's duration to the larger of the two (you'll be small for 30 more seconds)
    Stack: add the duration on top of the other trap (you'll be small for 50 more seconds)
    """

    display_name = "Trap Duration Setting"

    option_overwrite = 0
    option_stack = 1
    default = option_overwrite

class SmallCrashTrapMinimumDuration(Range):
    """
    Minimum amount of seconds that this trap can randomly roll
    If max is lower than min, the duration will just be equal to the max
    """
    display_name = "Small Crash Minimum Duration"

    range_start = 0
    range_end = 600
    default = 20

class SmallCrashTrapMaximumDuration(Range):
    """
    Maximum amount of seconds that this trap can randomly roll
    If max is lower than min, the duration will just be equal to the max
    """
    display_name = "Small Crash Maximum Duration"

    range_start = 1
    range_end = 600
    default = 35


class BigCrashTrapMinimumDuration(Range):
    """
    Minimum amount of seconds that this trap can randomly roll
    If max is lower than min, the duration will just be equal to the max
    """
    display_name = "Big Crash Minimum Duration"

    range_start = 0
    range_end = 600
    default = 20


class BigCrashTrapMaximumDuration(Range):
    """
    Maximum amount of seconds that this trap can randomly roll
    If max is lower than min, the duration will just be equal to the max
    """
    display_name = "Big Crash Maximum Duration"

    range_start = 1
    range_end = 600
    default = 35


class NoLivesTrapMinimumDuration(Range):
    """
    Minimum amount of seconds that this trap can randomly roll
    If max is lower than min, the duration will just be equal to the max
    """
    display_name = "No Lives Minimum Duration"

    range_start = 0
    range_end = 600
    default = 20


class NoLivesTrapMaximumDuration(Range):
    """
    Maximum amount of seconds that this trap can randomly roll
    If max is lower than min, the duration will just be equal to the max
    """
    display_name = "No Lives Maximum Duration"

    range_start = 1
    range_end = 600
    default = 35


class JetpackControlsTrapMinimumDuration(Range):
    """
    Minimum amount of seconds that this trap can randomly roll
    If max is lower than min, the duration will just be equal to the max
    """
    display_name = "Jetpack Controls Minimum Duration"

    range_start = 0
    range_end = 600
    default = 20


class JetpackControlsTrapMaximumDuration(Range):
    """
    Maximum amount of seconds that this trap can randomly roll
    If max is lower than min, the duration will just be equal to the max
    """
    display_name = "Jetpack Controls Maximum Duration"

    range_start = 1
    range_end = 600
    default = 35

class GimmickLock(Toggle):
    """
    This serves as a universal toggle to enable/disable locking the Jetpack, Jetboard, Fireflies, and Polar behind an item.
    Each gimmick can be customized in how strict the logic rules are or be disabled completely.
    Disabled: This gimmick will not be locked
    If you don't have X gimmick unlocked, then:
    Basic: An entire level that normally contains X gimmick will be out of logic
    Normal: Anything that is trivial to obtain without X gimmick will be in logic
    (trivial means it is either expected of you from the vanilla game or doesn't require any complex movement)
    Lunatic: Anything that is possible to obtain without X gimmick will be in logic
    """
    display_name = "Gimmick Lock"

class JetpackLockLogic(Choice):
    """
    -Note: Playing Jetpack levels without the Jetpack can sometimes crash the game-
    Normal: puts most of the wumpa fruit in logic
    Lunatic: getting through the invisible barrier is in logic
    """
    display_name = "Jetpack Lock Logic"

    option_disabled = 0
    option_basic = 1
    option_normal = 2
    option_lunatic = 3

    default = option_basic


class JetboardLockLogic(Choice):
    """
    Normal: a few wumpa fruit are put in logic along with the Air Crash secret exit
    Nothing crazy is possible, so normal is equivalent to lunatic
    """
    display_name = "Jetboard Lock Logic"

    option_disabled = 0
    option_basic = 1
    option_normal = 2
    #option_lunatic = 3

    default = option_basic


class PolarLockLogic(Choice):
    """
    -Note: Playing Polar levels without Polar can sometimes crash the game-
    Normal: Bear It wumpa fruit and Un-Bearable wumpa fruit up to the Polar section are in logic
    Lunatic: Everything except the Totally Bear box gem is in logic
    """
    display_name = "Polar Lock Logic"

    option_disabled = 0
    option_basic = 1
    option_normal = 2
    option_lunatic = 3

    default = option_basic

class FireflyLockLogic(Choice):
    """
    Normal: 3 wumpa fruit are available (nothing in the dark is in logic)
    Lunatic: Everything (except very missable and un-fun wumpa fruit) is in logic
    """
    display_name = "Firefly Lock Logic"

    option_disabled = 0
    option_basic = 1
    option_normal = 2
    option_lunatic = 3

    default = option_basic

class AbilityLock(Toggle):
    """
    Adds 10 items to the pool that unlock Crash's abilities
    At minimum, crash is able to run around and jump
    The locked abilities are:
    - Crawl
    - Slide
    - Ground Spin
    - Slide Spin
    - Jump Spin
    - High Jump Spin
    - Slam
    - Crouch Jump
    - Slide Jump
    - Dig
    """
    display_name = "Ability Lock"

class AbilityLockLogic(Choice):
    """
    This option determines how strict the logic is when Ability Lock is enabled
    It is highly, highly recommended to keep this on Normal (Lunatic-level logic will still show up as yellow in trackers)
    Lunatic means that a check is in logic if it is possible (which can potentially require some crazy tech)
    Gameover abuse is not considered in logic
    Also there is one edge case in Lunatic logic that is not covered yet which has a "one in a million" chance of making an impossible seed
    """
    display_name = "Ability Lock Logic"
    option_normal = 0
    option_lunatic = 1

    default = option_normal


# # We must now define a dataclass inheriting from PerGameCommonOptions that we put all our options in.
# # This is in the format "option_name_in_snake_case: OptionClassName".
@dataclass
class Crash2Options(PerGameCommonOptions):
    level_exit_locations: LevelExitLocations
    extra_crystals: AddExtraCrystals
    speedrun_logic: SpeedrunLogic
    death_link: DeathLink
    death_link_amnesty: DeathLinkAmnesty
    wumpa_chance: WumpaFruitChance
    life_sanity: LifeSanity
    life_count_checks_range: LifeCountChecksRange
    life_count_checks_custom: LifeCountChecksCustom
    fruit_sanity: FruitSanity
    exclude_difficult_wumpas: ExcludeDifficultWumpas
    fill_wumpa_checks_locally_chance: FillWumpaChecksLocally
    randomize_warp_destinations: RandomizeWarpDestinations
    non_randomized_warp_destinations: NonRandomizedWarpDestinations
    trap_chance: TrapChance
    small_crash_weight: SmallCrashTrapWeight
    # small_crash_size: SmallCrashSize
    big_crash_weight: BigCrashTrapWeight
    # big_crash_size: BigCrashSize
    no_lives_weight: NoLivesTrapWeight
    jetpack_controls_weight: JetpackControlsTrapWeight

    trap_duration_setting: TrapDurationSetting
    small_crash_min: SmallCrashTrapMinimumDuration
    small_crash_max: SmallCrashTrapMaximumDuration
    big_crash_min: BigCrashTrapMinimumDuration
    big_crash_max: BigCrashTrapMaximumDuration
    no_lives_min: NoLivesTrapMinimumDuration
    no_lives_max: NoLivesTrapMaximumDuration
    jetpack_controls_min: JetpackControlsTrapMinimumDuration
    jetpack_controls_max: JetpackControlsTrapMaximumDuration

    gimmick_lock: GimmickLock
    jetpack_lock_logic: JetpackLockLogic
    jetboard_lock_logic: JetboardLockLogic
    polar_lock_logic: PolarLockLogic
    firefly_lock_logic: FireflyLockLogic
    ability_lock : AbilityLock
    ability_lock_logic : AbilityLockLogic

#
# # If we want to group our options by similar type, we can do so as well. This looks nice on the website.
option_groups = [
    OptionGroup(
        "Collection Checks",
        [LifeSanity, LifeCountChecksRange, LifeCountChecksCustom, FruitSanity, ExcludeDifficultWumpas, FillWumpaChecksLocally],
    ),
    OptionGroup(
        "Warp Randomizer",
        [RandomizeWarpDestinations, NonRandomizedWarpDestinations],
    ),
    OptionGroup(
        "Trap Chance",
        [TrapChance, SmallCrashTrapWeight, BigCrashTrapWeight, NoLivesTrapWeight, JetpackControlsTrapWeight],
    ),
    OptionGroup(
        "Trap Duration",
        [TrapDurationSetting, SmallCrashTrapMinimumDuration, SmallCrashTrapMaximumDuration, BigCrashTrapMinimumDuration,
         BigCrashTrapMaximumDuration, NoLivesTrapMinimumDuration, NoLivesTrapMaximumDuration, JetpackControlsTrapMinimumDuration, JetpackControlsTrapMaximumDuration],
    ),
    OptionGroup(
        "Gimmick Lock",
        [GimmickLock, JetpackLockLogic, JetboardLockLogic, PolarLockLogic, FireflyLockLogic],
    ),
    OptionGroup(
        "Ability Lock",
        [AbilityLock, AbilityLockLogic],
    )
]

# Finally, we can define some option presets if we want the player to be able to quickly choose a specific "mode".
# option_presets = {
#     "boring": {
#         "hard_mode": False,
#         "hammer": False,
#         "extra_starting_chest": False,
#         "start_with_one_confetti_cannon": False,
#         "trap_chance": 0,
#         "confetti_explosiveness": ConfettiExplosiveness.range_start,
#         "player_sprite": PlayerSprite.option_human,
#     },
#     "the true way to play": {
#         "hard_mode": True,
#         "hammer": True,
#         "extra_starting_chest": True,
#         "start_with_one_confetti_cannon": True,
#         "trap_chance": 50,
#         "confetti_explosiveness": ConfettiExplosiveness.range_end,
#         "player_sprite": PlayerSprite.option_duck,
#     },
# }
