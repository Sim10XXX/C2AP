from __future__ import annotations

from typing import TYPE_CHECKING
from unittest import case

from BaseClasses import CollectionState
from rule_builder.options import OptionFilter
from worlds.generic.Rules import add_rule, set_rule

from . import locations

from rule_builder.rules import Has, HasAll, HasAny, And, Or, CanReachEntrance, True_
from .options import AbilityLockLogic, SpeedrunLogic

from . import data
#
# import os, json
#
# with open(os.path.join(os.path.dirname(__file__), 'abilitylockrules.json'), 'r') as file:
#     rule_table = json.loads(file.read())

# from .regions import crystal_counts

if TYPE_CHECKING:
    from .world import Crash2World

levelNameToGimmick = {
    "Turtle Woods": None,
    "Snow Go": None,
    "Hang Eight": "Jetboard",
    "The Pits": None,
    "Crash Dash": None,
    "Ripper Roo": None,
    "Snow Biz": None,
    "Air Crash": "Jetboard",
    "Bear It": "Polar",
    "Crash Crush": None,
    "The Eel Deal": None,
    "Komodo Brothers": None,
    "Plant Food": "Jetboard",
    "Sewer or Later": None,
    "Bear Down": "Polar",
    "Road to Ruin": None,
    "Un-Bearable": "Polar",
    "Tiny Tiger": None,
    "Hangin' Out": None,
    "Diggin' It": None,
    "Cold Hard Crash": None,
    "Ruination": None,
    "Bee-Having": None,
    "Dr. N. Gin": None,
    "Piston it Away": None,
    "Rock It": "Jetpack",
    "Night Fight": "Fireflies",
    "Pack Attack": "Jetpack",
    "Spaced Out": None,
    "Dr. Neo Cortex": "Jetpack",
    "Totally Bear": "Polar",
    "Totally Fly": "Fireflies",
}

def gimmick_option(world: Crash2World, gimmick: str) -> int:
    match gimmick:
        case "Jetpack":
            return int(world.options.jetpack_lock_logic)
        case "Jetboard":
            return int(world.options.jetboard_lock_logic)
        case "Polar":
            return int(world.options.polar_lock_logic)
        case "Fireflies":
            return int(world.options.firefly_lock_logic)
    return 0

def set_all_rules(world: Crash2World) -> None:
    # In order for AP to generate an item layout that is actually possible for the player to complete,
    # we need to define rules for our Entrances and Locations.
    # Note: Regions do not have rules, the Entrances connecting them do!
    # We'll do entrances first, then locations, and then finally we set our victory condition.
    set_all_entrance_rules(world)
    set_all_location_rules(world)
    set_completion_condition(world)


def set_all_entrance_rules(world: Crash2World) -> None:
    # First, we need to actually grab our entrances. Luckily, there is a helper method for this.
    # overworld_to_bottom_right_room = world.get_entrance("Overworld to Bottom Right Room")
    # overworld_to_top_left_room = world.get_entrance("Overworld to Top Left Room")
    # right_room_to_final_boss_room = world.get_entrance("Right Room to Final Boss Room")

    # An access rule is a function. We can define this function like any other function.
    # This function must accept exactly one parameter: A "CollectionState".
    # A CollectionState describes the current progress of the players in the multiworld, i.e. what items they have,
    # which regions they've reached, etc.
    # In an access rule, we can ask whether the player has a collected a certain item.
    # We can do this via the state.has(...) function.
    # This function takes an item name, a player number, and an optional count parameter (more on that below)
    # Since a rule only takes a CollectionState parameter, but we also need the player number in the state.has call,
    # our function needs to be locally defined so that it has access to the player number from the outer scope.
    # In our case, we are inside a function that has access to the "world" parameter, so we can use world.player.
    # def can_destroy_bush(state: CollectionState) -> bool:
    #     return state.has("Sword", world.player)

    # Now we can set our "can_destroy_bush" rule to our entrance which requires slashing a bush to clear the path.
    # One way to set rules is via the set_rule() function, which works on both Entrances and Locations.
    # set_rule(overworld_to_bottom_right_room, can_destroy_bush)

    # Because the function has to be defined locally, most worlds prefer the lambda syntax.
    # set_rule(overworld_to_top_left_room, lambda state: state.has("Key", world.player))

    set_rule(world.get_entrance("Warp Room 1 to Warp Room 2"), lambda state: state.has("Crystal", world.player, 5))
    set_rule(world.get_entrance("Warp Room 1 to Ripper Roo"), lambda state: state.has("Crystal", world.player, 5))

    set_rule(world.get_entrance("Warp Room 2 to Warp Room 3"), lambda state: state.has("Crystal", world.player, 10) and state.can_reach_location("Komodo Brothers Defeated", world.player))
    set_rule(world.get_entrance("Warp Room 2 to Komodo Brothers"), lambda state: state.has("Crystal", world.player, 10))

    set_rule(world.get_entrance("Warp Room 3 to Warp Room 4"), lambda state: state.has("Crystal", world.player, 15))
    set_rule(world.get_entrance("Warp Room 3 to Tiny Tiger"), lambda state: state.has("Crystal", world.player, 15))

    set_rule(world.get_entrance("Warp Room 4 to Warp Room 5"), lambda state: state.has("Crystal", world.player, 20))
    set_rule(world.get_entrance("Warp Room 4 to Dr. N. Gin"), lambda state: state.has("Crystal", world.player, 20))

    set_rule(world.get_entrance("Warp Room 5 to Dr. Neo Cortex"), lambda state: state.has("Crystal", world.player, 25))

    #print(world.secret_warp_room_levels)
    set_rule(world.get_entrance("Warp Room 6 to " + world.secret_warp_room_levels[4]),
             lambda state: state.has("Air Crash: Secret Entrance", world.player))
    set_rule(world.get_entrance("Warp Room 6 to " + world.secret_warp_room_levels[3]),
             lambda state: state.has("Snow Go: Secret Entrance", world.player))
    set_rule(world.get_entrance("Warp Room 6 to " + world.secret_warp_room_levels[2]),
             lambda state: state.has("Road to Ruin: Secret Entrance", world.player))
    set_rule(world.get_entrance("Warp Room 6 to " + world.secret_warp_room_levels[1]),
             lambda state: state.has("Totally Bear: Secret Entrance", world.player))
    set_rule(world.get_entrance("Warp Room 6 to " + world.secret_warp_room_levels[0]),
             lambda state: state.has("Totally Fly: Secret Entrance", world.player))


    # set rules for crystal count regions
    crystal_counts = world.crystal_counts[world.player]
    if len(crystal_counts) > 0:
        region = "Warp Room 1"
        for count in crystal_counts:
            next_region = str(count) + " Crystals"
            set_rule(world.get_entrance(region + " to " + next_region), lambda state, count=count: state.has("Crystal", world.player, count))
            #print(region + " to " + next_region + " takes " + str(count) + " Crystals")
            region = next_region

    # Conditions can depend on event items.
    # set_rule(right_room_to_final_boss_room, lambda state: state.has("Top Left Room Button Pressed", world.player))

    # Some entrance rules may only apply if the player enabled certain options.
    # In our case, if the hammer option is enabled, we need to add the Hammer requirement to the Entrance from
    # Overworld to the Top Middle Room.
    # if world.options.hammer:
    #     overworld_to_top_middle_room = world.get_entrance("Overworld to Top Middle Room")
    #     set_rule(overworld_to_top_middle_room, lambda state: state.has("Hammer", world.player))


def set_all_location_rules(world: Crash2World) -> None:
    # # Location rules work no differently from Entrance rules.
    # # Most of our locations are chests that can simply be opened by walking up to them.
    # # Thus, their logical requirements are covered by the Entrance rules of the Entrances that were required to
    # # reach the region that the chest sits in.
    # # However, our two enemies work differently.
    # # Entering the room with the enemy is not enough, you also need to have enough combat items to be able to defeat it.
    # # So, we need to set requirements on the Locations themselves.
    # # Since combat is a bit more complicated, we'll use this chance to cover some advanced access rule concepts.
    #
    # # Sometimes, you may want to have different rules depending on the player's chosen options.
    # # There is a wrong way to do this, and a right way to do this. Let's do the wrong way first.
    # right_room_enemy = world.get_location("Right Room Enemy Drop")
    #
    # # DON'T DO THIS!!!!
    # set_rule(
    #     right_room_enemy,
    #     lambda state: (
    #         state.has("Sword", world.player)
    #         and (not world.options.hard_mode or state.has_any(("Shield", "Health Upgrade"), world.player))
    #     ),
    # )
    # # DON'T DO THIS!!!!
    #
    # # Now, what's actually wrong with this? It works perfectly fine, right?
    # # If hard mode disabled, Sword is enough. If hard mode is enabled, we also need a Shield or a Health Upgrade.
    # # The access rule we just wrote does this correctly, so what's the problem?
    # # The problem is performance.
    # # Most of your world code doesn't need to be perfectly performant, since it just runs once per slot.
    # # However, access rules in particular are by far the hottest code path in Archipelago.
    # # An access rule will potentially be called thousands or even millions of times over the course of one generation.
    # # As a result, access rules are the one place where it's really worth putting in some effort to optimize.
    # # What's the performance problem here?
    # # Every time our access rule is called, it has to evaluate whether world.options.hard_mode is True or False.
    # # Wouldn't it be better if in easy mode, the access rule only checked for Sword to begin with?
    # # Wouldn't it also be better if in hard mode, it already knew it had to check Shield and Health Upgrade as well?
    # # Well, we can achieve this by doing the "if world.options.hard_mode" check outside the set_rule call,
    # # and instead having two *different* set_rule calls depending on which case we're in.
    is_ut = getattr(world.multiworld, "generation_is_fake", False)

    # handle some general rules for item checks
    if world.options.fruit_sanity != 0 or world.options.life_sanity:
        spaced_out_gem_order = ["Blue", "Green", "Yellow", "Red", "Purple"]
        for location in world.get_locations():
            if "Wumpa" not in location.name and "Life" not in location.name:
                continue
            level_name = ""
            for name in locations.levelNameToId:
                if name in location.name:
                    level_name = name
                    break
            if world.options.gimmick_lock:
                gimmick = levelNameToGimmick[level_name]
                if gimmick is not None:
                    logic_level = gimmick_option(world, gimmick)
                    if logic_level > 0:
                        item_logic_level = locations.Item_Location_Logic_Data[location.name]
                        # if (    (logic_level == 1) or
                        #         (logic_level == 2 and "^" not in location.name) or
                        #         (logic_level == 3 and "^" not in location.name and "&" not in location.name)):
                        if ((logic_level == 1) or
                                (logic_level == 2 and item_logic_level != 1) or
                                (logic_level == 3 and item_logic_level == 0)):
                            #print(f"Location : {location.name}, gimmick : {gimmick}")
                            add_rule(location,
                                     lambda state, gimmick=gimmick: state.has(gimmick, world.player))
            # if world.options.ability_lock:
            #     if "Hang Eight Bonus Part 1" in location.name:
            #         add_rule(location,
            #                  lambda state: state.has_any(["Slide", "Crawl"], world.player))
            #     if "The Pits Bonus Part 4" in location.name:
            #         add_rule(location,
            #                  lambda state: state.has_all(["Slide", "Crawl"], world.player))
            # location.name = location.name.replace("&", "")
            # location.name = location.name.replace("^", "")
            if "Secret Entrance" in location.name:
                #level_name = location.name[:location.name.find(" Secret Entrance")]
                if level_name == "Road to Ruin" and world.options.speedrun_logic:
                    continue
                access_item = level_name + ": Secret Entrance"
                add_rule(location,
                         lambda state, access_item=access_item: state.has(access_item, world.player))
                # print("rule: " + location.name + ", needs: " + level_name + " Secret Entrance")
            elif "Gem Path" in location.name:
                split_location = location.name.split(" ")
                gem_color = split_location[split_location.index("Gem") - 1]
                if "Life" in location.name:
                    # The only level with gem path lives is Spaced Out, so we don't need to check for level name
                    start = spaced_out_gem_order.index(gem_color)
                    for i in range(start, -1, -1):
                        #print(gem_color, i)
                        access_item = spaced_out_gem_order[i] + " Gem"
                        add_rule(location,
                                 lambda state, access_item=access_item: state.has(access_item, world.player))
                else:
                    if gem_color == "Green" and world.options.speedrun_logic:
                        continue
                    access_item = gem_color + " Gem"
                    add_rule(location,
                             lambda state, access_item=access_item: state.has(access_item, world.player))
                # print("rule: " + location.name + ", needs: " + gem_color + " Gem")


    set_rule(world.get_location("Hang Eight: Clear Gem (Box Gem)"),
             lambda state: state.has("Blue Gem", world.player))

    set_rule(world.get_location("Snow Biz: Clear Gem (Box Gem)"),
             lambda state: state.has("Red Gem", world.player))

    set_rule(world.get_location("Sewer or Later: Clear Gem (Yellow Gem Path)"),
             lambda state: state.has("Yellow Gem", world.player))

    set_rule(world.get_location("Spaced Out: Clear Gem (All Colored Gems Path)"),
             lambda state: state.has_all(("Blue Gem", "Red Gem", "Green Gem", "Yellow Gem", "Purple Gem"), world.player))

    set_rule(world.get_location("Air Crash: Clear Gem (Box Gem)"),
             lambda state: state.has("Air Crash: Secret Entrance", world.player))
    red_gem = True if "red_gem_early" in world.options.speedrun_logic.value else False
    road_to_ruin = True if "road_to_ruin_gem" in world.options.speedrun_logic.value else False
    ruination_skip_green = True if "ruination_skip_green" in world.options.speedrun_logic.value else False

    if not red_gem:
        set_rule(world.get_location("Snow Go: Red Gem"),
                 lambda state: state.has("Snow Go: Secret Entrance", world.player))
    if not road_to_ruin:
        set_rule(world.get_location("Road to Ruin: Clear Gem (Box Gem)"),
                 lambda state: state.has("Road to Ruin: Secret Entrance", world.player))
    if not ruination_skip_green:
        set_rule(world.get_location("Ruination: Clear Gem (Green Gem Path)"),
                 lambda state: state.has("Green Gem", world.player))


    # Gimmick Lock Rules
    if world.options.gimmick_lock:
        if world.options.jetpack_lock_logic > 0: # If jetpack lock is enabled
            add_rule(world.get_location("Rock It: Crystal"),
                     lambda state: state.has("Jetpack", world.player))
            add_rule(world.get_location("Dr. Neo Cortex Defeated"),
                     lambda state: state.has("Jetpack", world.player))
            if world.options.jetpack_lock_logic < 3:
                add_rule(world.get_location("Rock It: Clear Gem (Box Gem)"),
                         lambda state: state.has("Jetpack", world.player))
                add_rule(world.get_location("Pack Attack: Clear Gem (Box Gem)"),
                         lambda state: state.has("Jetpack", world.player))
                add_rule(world.get_location("Pack Attack: Crystal"),
                         lambda state: state.has("Jetpack", world.player))
                if world.options.level_exit_locations:
                    add_rule(world.get_location("Rock It: Regular Exit"),
                             lambda state: state.has("Jetpack", world.player))
                    add_rule(world.get_location("Pack Attack: Regular Exit"),
                             lambda state: state.has("Jetpack", world.player))
        if world.options.jetboard_lock_logic > 0: # If jetboard lock is enabled
            add_rule(world.get_location("Hang Eight: Clear Gem (Box Gem)"),
                     lambda state: state.has("Jetboard", world.player))
            add_rule(world.get_location("Hang Eight: Clear Gem (Timer)"),
                     lambda state: state.has("Jetboard", world.player))
            add_rule(world.get_location("Hang Eight: Crystal"),
                     lambda state: state.has("Jetboard", world.player))
            add_rule(world.get_location("Air Crash: Clear Gem (Box Gem)"),
                     lambda state: state.has("Jetboard", world.player))
            add_rule(world.get_location("Air Crash: Clear Gem (Death Route)"),
                     lambda state: state.has("Jetboard", world.player))
            add_rule(world.get_location("Air Crash: Crystal"),
                     lambda state: state.has("Jetboard", world.player))
            add_rule(world.get_location("Plant Food: Clear Gem (Box Gem)"),
                     lambda state: state.has("Jetboard", world.player))
            add_rule(world.get_location("Plant Food: Yellow Gem"),
                     lambda state: state.has("Jetboard", world.player))
            add_rule(world.get_location("Plant Food: Crystal"),
                     lambda state: state.has("Jetboard", world.player))
            if world.options.level_exit_locations:
                add_rule(world.get_location("Hang Eight: Regular Exit"),
                         lambda state: state.has("Jetboard", world.player))
                add_rule(world.get_location("Air Crash: Regular Exit"),
                         lambda state: state.has("Jetboard", world.player))
                add_rule(world.get_location("Plant Food: Regular Exit"),
                         lambda state: state.has("Jetboard", world.player))
            if world.options.jetboard_lock_logic == 1:
                add_rule(world.get_location("Air Crash: Secret Exit"),
                         lambda state: state.has("Jetboard", world.player))
                add_rule(world.get_location("Air Crash: Secret Exit Event"),
                         lambda state: state.has("Jetboard", world.player))
        if world.options.polar_lock_logic > 0: # If Polar lock is enabled
            add_rule(world.get_location("Polar Lives Secret"),
                     lambda state: state.has("Polar", world.player))
            add_rule(world.get_location("Totally Bear: Clear Gem (Box Gem)"),
                     lambda state: state.has("Polar", world.player))
            if world.options.level_exit_locations:
                add_rule(world.get_location("Totally Bear: Regular Exit"),
                         lambda state: state.has("Polar", world.player))
            if world.options.polar_lock_logic < 3:
                add_rule(world.get_location("Bear It: Clear Gem (Box Gem)"),
                         lambda state: state.has("Polar", world.player))
                add_rule(world.get_location("Bear It: Crystal"),
                         lambda state: state.has("Polar", world.player))
                add_rule(world.get_location("Bear Down: Clear Gem (Box Gem)"),
                         lambda state: state.has("Polar", world.player))
                add_rule(world.get_location("Bear Down: Crystal"),
                         lambda state: state.has("Polar", world.player))
                add_rule(world.get_location("Bear Down: Secret Exit"),
                         lambda state: state.has("Polar", world.player))
                add_rule(world.get_location("Bear Down: Secret Exit Event"),
                         lambda state: state.has("Polar", world.player))
                add_rule(world.get_location("Un-Bearable: Clear Gem (Box Gem)"),
                         lambda state: state.has("Polar", world.player))
                add_rule(world.get_location("Un-Bearable: Crystal"),
                         lambda state: state.has("Polar", world.player))
                add_rule(world.get_location("Un-Bearable: Secret Exit"),
                         lambda state: state.has("Polar", world.player))
                add_rule(world.get_location("Un-Bearable: Secret Exit Event"),
                         lambda state: state.has("Polar", world.player))
                if world.options.level_exit_locations:
                    add_rule(world.get_location("Bear It: Regular Exit"),
                             lambda state: state.has("Polar", world.player))
                    add_rule(world.get_location("Bear Down: Regular Exit"),
                             lambda state: state.has("Polar", world.player))
                    add_rule(world.get_location("Un-Bearable: Regular Exit"),
                             lambda state: state.has("Polar", world.player))

        if world.options.firefly_lock_logic > 0: # If firefly lock is enabled
            if world.options.firefly_lock_logic < 3:
                add_rule(world.get_location("Totally Fly: Clear Gem (Box Gem)"),
                         lambda state: state.has("Fireflies", world.player))
                add_rule(world.get_location("Night Fight: Clear Gem (Box Gem)"),
                         lambda state: state.has("Fireflies", world.player))
                add_rule(world.get_location("Night Fight: Clear Gem (Death Route)"),
                         lambda state: state.has("Fireflies", world.player))
                add_rule(world.get_location("Night Fight: Crystal"),
                         lambda state: state.has("Fireflies", world.player))
                if world.options.level_exit_locations:
                    add_rule(world.get_location("Totally Fly: Regular Exit"),
                             lambda state: state.has("Fireflies", world.player))
                    add_rule(world.get_location("Night Fight: Regular Exit"),
                             lambda state: state.has("Fireflies", world.player))


    def str_to_rule(item: str):
        match item:
            case "GroundSpin":
                return Has("Ground Spin")
            case "SlideSpin":
                return Has("Slide Spin")
            case "JumpSpin":
                return Has("Jump Spin")
            case "HighJumpSpin":
                return Has("High Jump Spin")
            case "CrouchJump":
                return Has("Crouch Jump")
            case "SlideJump":
                return Has("Slide Jump")
            case "SnowGoSecretEntrance":
                return CanReachEntrance(entrance_name="Warp Room 6 to Snow Go Secret Entrance")
            case "RoadToRuinSecretEntrance":
                return CanReachEntrance(entrance_name="Warp Room 6 to Road to Ruin Secret Entrance")
            case "GreenGem":
                return Has("Green Gem")
            case "Slam":
                return Has("Slam")
            case "Crawl":
                return Has("Crawl")
            case "Slide":
                return Has("Slide")
            case "Dig":
                return Has("Dig")
            case "Polar":
                if world.options.gimmick_lock:
                    if world.options.polar_lock_logic > 0:
                        return Has("Polar")
                return True_()
            case "Jetpack":
                if world.options.gimmick_lock:
                    if world.options.jetpack_lock_logic > 0:
                        return Has("Jetpack")
                return True_()
            case "DoubleMask":
                # Need extra implementation here
                return True_()
            case _:
                print("Rule parser: Unknown item:", item)
        return Has(item)

    def parse_rulestr(rulestr: str):
        if rulestr == "":
            return None
        tokenlist = rulestr.split(" ")
        #print("len : ", len(tokenlist))
        return parse_or_rule(tokenlist)

    def parse_or_rule(tokenlist: list):
        # rule [ || rule ]
        paren = 0
        for i in range(len(tokenlist)):
            if tokenlist[i] == "(":
                paren += 1
            elif tokenlist[i] == ")":
                paren -= 1
            elif tokenlist[i] == "||" and paren == 0:
                rule = parse_and_rule(tokenlist[:i]) | parse_or_rule(tokenlist[i+1:])
                return rule
        return parse_and_rule(tokenlist)

    def parse_and_rule(tokenlist: list):
        paren = 0
        for i in range(len(tokenlist)):
            if tokenlist[i] == "(":
                paren += 1
            elif tokenlist[i] == ")":
                paren -= 1
            elif tokenlist[i] == "+" and paren == 0:
                rule = parse_paren_rule(tokenlist[:i]) & parse_and_rule(tokenlist[i+1:])
                return rule
        return parse_paren_rule(tokenlist)

    def parse_paren_rule(tokenlist: list):
        if tokenlist[0] == "(":
            return parse_or_rule(tokenlist[1:-1])
        return parse_unit_rule(tokenlist)

    def parse_unit_rule(tokenlist: list):
        if len(tokenlist) != 1:
            print("invalid length :", len(tokenlist))
        return str_to_rule(tokenlist[0])

    # Ability Lock Rules
    # print("is_ut:",is_ut)
    #is_ut = True
    if world.options.ability_lock:
        for entry in data.abilitylockrules:
            if world.options.ability_lock_logic == 0:
                rulestr = entry["Normal"]
                if is_ut:
                    glitchedrulestr = entry["Lunatic"]
            else:
                rulestr = entry["Lunatic"]
            #print(rulestr)
            rule = parse_rulestr(rulestr)
            if is_ut and world.options.ability_lock_logic == 0:
                glitchrule = parse_rulestr(glitchedrulestr)
                if glitchrule is None:
                    glitchrule = Has("Lunacy")
                else:
                    glitchrule = glitchrule & Has("Lunacy")
                rule = rule | glitchrule
            # print("Name:", entry["Name"], "rule:", rule)

            if rule is None:
                continue
            if entry.get("Option") is not None:
                if entry["Option"] == "red_gem_early":
                    if not red_gem:
                        continue
            name_list = entry["Name"]
            if type(name_list) is str:
                name_list = [name_list]
            if entry.get("Wumpa") is None:
                wumpa_list = [0] * len(name_list)
            else:
                wumpa_list = entry["Wumpa"]
                if type(wumpa_list) is int:
                    wumpa_list = [wumpa_list]

            resolved_rule = rule.resolve(world)
            for i in range(len(name_list)):
                count = wumpa_list[i]
                if count > 0:
                    if world.options.fruit_sanity == 0:
                        continue
                    elif world.options.fruit_sanity == 1:
                        loc = world.get_location(name_list[i] + " Bundle (" + str(count) + " Wumpas)")

                        add_rule(loc, resolved_rule)
                        #world.set_rule(loc, rule)
                    else:
                        for j in range(count):
                            loc = world.get_location(name_list[i] + " Wumpa #" + str(j + 1))
                            add_rule(loc, resolved_rule)
                            #world.set_rule(loc, rule)
                else:
                    if world.options.life_sanity == 0:
                        if name_list[i].endswith("Life"):
                            continue
                    if world.options.level_exit_locations == 0:
                        if name_list[i].endswith("Exit") and not name_list[i].endswith("Secret Exit"):
                            continue
                    if name_list[i].endswith("Secret Exit"):
                        loc = world.get_location(name_list[i] + " Event")
                        add_rule(loc, resolved_rule)
                    loc = world.get_location(name_list[i])
                    add_rule(loc, resolved_rule)
                    #world.set_rule(loc, rule)
                    #print("Rule set for", name_list[i])


    # for level in ["Air Crash", "Bear Down", "Un-Bearable", "Diggin' It", "Hangin' Out"]:
    #     entrance = world.get_entrance(level + " to Warp Room 6")
    #     entrance.access_rule = world.get_location(level + ": Secret Exit").access_rule


    # if world.options.ability_lock:
    #
    #     world.set_rule(
    #         world.get_location("The Pits: Clear Gem (Box Gem)"),
    #         HasAll("Slam", "Slide", "Crawl")
    #     )
    #
    #     ability_logic = world.options.ability_lock_logic
    #
    #     world.set_rule(
    #         world.get_location("Turtle Woods: Clear Gem (Box Gem)"),
    #         HasAll("Slam", "Slide", "Slide Jump", options=[OptionFilter(AbilityLockLogic, 0)]) |
    #         Has("Slam", options=[OptionFilter(AbilityLockLogic, 1)])
    #     )
    #
    #     if red_gem: # If red gem early is enabled
    #         world.set_rule(
    #             world.get_location("Snow Go: Red Gem"),
    #             # might need more logic here if completing the secret path is hard with nothing
    #             Has("Snow Go: Secret Entrance") | HasAll("Slam", "Slide", "Slide Jump", "High Jump Spin")
    #         )
    #
    #     world.set_rule(
    #         world.get_location("Snow Go: Clear Gem (Box Gem)"),
    #         HasAll("Slide", "Slide Jump") |
    #         (Has("Ground Spin", options=[OptionFilter(AbilityLockLogic, 0)]) &
    #          HasAny("Slam", "Crouch Jump", options=[OptionFilter(AbilityLockLogic, 0)])) |
    #         Has("Slam", options=[OptionFilter(AbilityLockLogic, 1)]) |
    #         (Has("Crouch Jump", options=[OptionFilter(AbilityLockLogic, 1)]) &
    #          HasAny("High Jump Spin", "Ground Spin", "Jump Spin", options=[OptionFilter(AbilityLockLogic, 1)]))
    #     )
    #
    #     if world.options.ability_lock_logic == 0:
    #         # Normal Logic
    #         # add_rule(world.get_location("Turtle Woods: Clear Gem (Box Gem)"),
    #         #          lambda state: state.has_all(["Slam", "Slide", "Slide Jump"], world.player))
    #         add_rule(world.get_location("Snow Go: Clear Gem (Box Gem)"),
    #                  lambda state: state.has_all(["Slide", "Slide Jump"], world.player) or
    #                                (state.has("Ground Spin", world.player) and state.has_any(["Slam", "Crouch Jump"], world.player)))
    #         add_rule(world.get_location("Hang Eight: Clear Gem (Timer)"),
    #                  lambda state: state.has_any(["Slide", "Jump Spin", "Ground Spin"], world.player))
    #         add_rule(world.get_location("Hang Eight: Clear Gem (Box Gem)"),
    #                  lambda state: state.has("Jump Spin", world.player) or
    #                                state.has("Ground Spin", world.player) or
    #                                state.has_all(["Slide", "Slide Jump"], world.player) or
    #                                state.has_all(["Crouch Jump", "High Jump Spin"], world.player))
    #         add_rule(world.get_location("Crash Dash: Clear Gem (Box Gem)"),
    #                  lambda state: (state.has("Ground Spin", world.player) or
    #                                 state.has_all(["Slide", "Slide Jump"], world.player)) and (
    #                                 state.has("Jump Spin", world.player) or
    #                                 state.has_all(["Crouch Jump", "High Jump Spin"], world.player) or
    #                                 state.has_all(["Slide", "Slide Jump", "High Jump Spin"], world.player)
    #                                ))
    #
    #     else: #world.options.ability_lock_logic == 1
    #         # Lunatic Logic
    #         add_rule(world.get_location("Turtle Woods: Clear Gem (Box Gem)"),
    #                  lambda state: state.has("Slam", world.player))
    #         add_rule(world.get_location("Snow Go: Clear Gem (Box Gem)"),
    #                  lambda state: state.has("Slam", world.player) or
    #                                state.has_all(["Slide", "Slide Jump"], world.player) or
    #                                (state.has("Crouch Jump", world.player) and state.has_any(["Ground Spin", "Jump Spin", "High Jump Spin"], world.player)))
    #         add_rule(world.get_location("Crash Dash: Clear Gem (Box Gem)"),
    #                  lambda state: state.has_any(["Slide", "Ground Spin", "Jump Spin"], world.player))




    # if world.options.hard_mode:
    #     # If you have multiple conditions, you can obviously chain them via "or" or "and".
    #     # However, there are also the nice helper functions "state.has_any" and "state.has_all".
    #     set_rule(
    #         right_room_enemy,
    #         lambda state: (
    #             state.has("Sword", world.player) and state.has_any(("Shield", "Health Upgrade"), world.player)
    #         ),
    #     )
    # else:
    #     set_rule(right_room_enemy, lambda state: state.has("Sword", world.player))
    #
    # # Another way to chain multiple conditions is via the add_rule function.
    # # This makes the access rules a bit slower though, so it should only be used if your structure justifies it.
    # # In our case, it's pretty useful because hard mode and easy mode have different requirements.
    # final_boss = world.get_location("Final Boss Defeated")
    #
    # # For the "known" requirements, it's still better to chain them using a normal "and" condition.
    # add_rule(final_boss, lambda state: state.has_all(("Sword", "Shield"), world.player))
    #
    # if world.options.hard_mode:
    #     # You can check for multiple copies of an item by using the optional count parameter of state.has().
    #     add_rule(final_boss, lambda state: state.has("Health Upgrade", world.player, 2))


def set_completion_condition(world: Crash2World) -> None:
    # # Finally, we need to set a completion condition for our world, defining what the player needs to win the game.
    # # You can just set a completion condition directly like any other condition, referencing items the player receives:
    # world.multiworld.completion_condition[world.player] = lambda state: state.has_all(("Sword", "Shield"), world.player)
    #
    # # In our case, we went for the Victory event design pattern (see create_events() in locations.py).
    # # So lets undo what we just did, and instead set the completion condition to:
    # world.multiworld.completion_condition[world.player] = lambda state: state.has("Victory", world.player)
    world.multiworld.completion_condition[world.player] = lambda state: state.has("Victory", world.player)
