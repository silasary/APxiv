import csv
import json
import pkgutil
import re
from itertools import chain
from typing import NamedTuple, NotRequired, TypedDict, cast

from .common import (
    BOSS_GOAL_DATA,
    DOH,
    DOL,
    LEVEL_CAP,
    LIMITED_LEVEL_CAPS,
)


# Location ID Starts
# 1-7999: Duties
# 8000-9999: FATEs (Generic)
# 10,000-18,999: FATEs (Fatesanity)
# 19,000-19,999: Ocean Fishing
# 20,000-29,999: Fish
# 30,000-39,999: Extra Dungeon checks
# 40,000-40,499: Boss Goal locations and their clear items
# 45,000-49,999: Hunt Marks (Huntsanity)
# 50,000-54,999: Aetherite Locations
class LocationDict(TypedDict):
    name: str
    region: str
    category: NotRequired[list[str]]
    requires: NotRequired[str]
    level: NotRequired[int | str]
    id: NotRequired[int]
    duty_name: NotRequired[str | None]
    party: NotRequired[int | None]
    diff: NotRequired[int | None]
    extra_number: NotRequired[int | None]
    expansion: NotRequired[str | None]
    filler: NotRequired[bool | None]
    victory: NotRequired[bool | None]
    is_dungeon: NotRequired[bool | None]
    rank: NotRequired[str | None]
    fate_number: NotRequired[int]
    nm_number: NotRequired[int]

# Item ID Starts
# 1-999:  Access Keys
# 1000-4999: Bait
# 5000-9999: Class Level Items
# 10,000-10,999: Deep Dungeon items
# 40,000-40,999: Victory Trophies
# 999,000-999,999: Filler items

class ItemDict(TypedDict):
    name: str
    category: NotRequired[list[str]]
    id: NotRequired[int]
    count: NotRequired[int]
    max_count: NotRequired[int]

    progression: NotRequired[bool | None]
    useful: NotRequired[bool | None]
    filler: NotRequired[bool | None]

    abbreviation: NotRequired[str]
    DoWoM: NotRequired[bool | None]
    DoH: NotRequired[bool | None]
    DoL: NotRequired[bool | None]
    LimitedJob: NotRequired[bool | None]


# called after the game.json file has been loaded
def after_load_game_file(game_table: dict) -> dict:
    return game_table

HEADER_VALUES = ["", "Name", "ARR", "HW", "STB", "SHB", "EW", "DT"]

JOB_FULL_NAMES = {}
FULL_NAME_TO_JOB = {}

ACHIEVEMENT_FATES = [
    "Poor Maid's Mess (FATE)", "Poor Maid's Mishap (FATE)", "Poor Maid's Misfortune (FATE)",
    "It's Not Lupus (FATE)",
    "Lazy for You (FATE)",
    "Breaching the Hive (FATE)", "Clearing the Hive (FATE)", "Defending the Hive (FATE)", "Keeping the Hive (FATE)",
    "Attack on Highbridge: Prelude (FATE)", "Attack on Highbridge: Denouement (FATE)", "Attack on Highbridge: Act I (FATE)", "Attack on Highbridge: Act II (FATE)", "Attack on Highbridge: Act III (FATE)",
    "Dark Devices - The Plea (FATE)", "Dark Devices - The Bait (FATE)", "Dark Devices - The Switch", "Dark Devices - The End",
    "Go, Go, Gorgimera (FATE)",
    "Svara's Flight (FATE)", "Svara's Fear (FATE)", "Svara's Fall (FATE)", "Svara's Fury (FATE)",
    "The Eyes Have It (FATE)",
    "We Fought a Dzu (FATE)",
    "Special Tarasque Force (FATE)",
    "Darkscale Descendeth (FATE)", "Darkscale Disappeareth (FATE)", "Darkscale Devoureth (FATE)", "Vedrfolnir Devoteth (FATE)",
    "On Dangerous Ground (FATE)",
    "Metal Gears Rising (FATE)", "Metal Gears Revengeance (FATE)", "Metal Gears Revengeance 2 (FATE)",
    "The Evil Seed (FATE)",
    "Mouth for Water (FATE)",
    "Rattle and Humbaba (FATE)",
    "Tall Tale (FATE)",
    "Never Say Daimyo (FATE)",
    "The Dataqi Chronicles: Departures (FATE)", "The Dataqi Chronicles: Distractions (FATE)", "The Dataqi Chronicles: Duty (FATE)", "The Dataqi Chronicles: Deprivation (FATE)", "The Dataqi Chronicles: Deterrence (FATE)", "The Dataqi Chronicles: Desperation (FATE)", "The Dataqi Chronicles: Distress (FATE)", "The Dataqi Chronicles: Displacement (FATE)", "The Dataqi Chronicles: Diplomacy (FATE)", "The Dataqi Chronicles: Decimation (FATE)", "The Dataqi Chronicles: Divergence (FATE)", "The Dataqi Chronicles: Declarations (FATE)", "The Dataqi Chronicles: Dominion (FATE)",
    "Wham, Bam, Thank You, Mammoth (FATE)",
    "Curiosity Killed the Catfish (FATE)",
    "Subtle Nightshade (FATE)", "Toxic Nightshade (FATE)", "Deadly Nightshade (FATE)",
    "Frog Standard (FATE)", "Great Daens (FATE)", "Fuath of Habit (FATE)", "Back and Fuath (FATE)", "Brute Fuath (FATE)", "Breaking the Fuath Wall (FATE)", "Go Fuath a Conqueror (FATE)", "Fuath to Be Reckoned With (FATE)",
    "Barking Mad (FATE)", "Creepy Crawlers (FATE)", "Pluck of the Draw (FATE)", "The End of the Sentry (FATE)", "Tojil War (FATE)", "Tojil Annihilation (FATE)", "Tojil Carnage (FATE)", "Tojil Eclipse (FATE)",
    "Scavengers Hunted (FATE)", "Reptilian Roadblock (FATE)", "Cactus Makes Perfect (FATE)", "Theft from Above (FATE)", "Sand and Deliver (FATE)", "This Time, It's Personal (FATE)", "Armadillo Peccadillo (FATE)", "The Elderblade (FATE)",
    ]

UNREASONABLE_FATES = [
    "Behold Now Behemoth (FATE)", "He Taketh It with His Eyes (FATE)", "Steel Reign (FATE)",
    "Long Live the Coeurl (FATE)", "Coeurls Chase Boys (FATE)", "Coeurls Chase Boys Chase Coeurls (FATE)", "Prey Online (FATE)",
    "A Horse Outside (FATE)", "Foxy Lady (FATE)", "Outfoxed (FATE)", # Outfoxed is the third FATE in the Foxy Lady chain, and respawns every 2 hours
    "Nothing Like a Trappin' Life (FATE)", "A Finale Most Formidable (FATE)", "The Head the Tail the Whole Damned Thing (FATE)",

    "Devout Pilgrims vs. Daivadipa (FATE)", "Omicron Recall: Killing Order (FATE)",
    "The Serpentlord Seethes (FATE)", "Mascot Murder (FATE)",
    ]

FILLER_ITEMS = {
    '/pet': 1.0,
    '/dote': 1.0,
    '/slap': 1.0,
    '/beesknees': 1.0,
    '/lookout': 1.0,
    '/cheer': 1.0,
    '/shrug': 1.0,
    '/wave': 1.0,
    '/toast': 1.0,

    'Fire Shard': 0.1,
    'Ice Shard': 0.1,
    'Wind Shard': 0.1,
    'Earth Shard': 0.1,
    'Lightning Shard': 0.1,
    'Water Shard': 0.1,

    'Fire Crystal': 0.1,
    'Ice Crystal': 0.1,
    'Wind Crystal': 0.1,
    'Earth Crystal': 0.1,
    'Lightning Crystal': 0.1,
    'Water Crystal': 0.1,

    'Fire Cluster': 0.1,
    'Ice Cluster': 0.1,
    'Wind Cluster': 0.1,
    'Earth Cluster': 0.1,
    'Lightning Cluster': 0.1,
    'Water Cluster': 0.1,

    '1 Gil': 0.1,
    '3 Gil': 0.1,
    '5 Gil': 0.1,
    }

FILLER_NAMES = list(FILLER_ITEMS.keys())
FILLER_WEIGHTS = list(FILLER_ITEMS.values())

bonus_regions = {}

fate_zones = {
    "Middle La Noscea": [3,3],
    "Lower La Noscea": [3,3],
    "Eastern La Noscea": [30,30],
    "Western La Noscea": [10,10,],
    "Upper La Noscea": [20,20],
    "Outer La Noscea": [30,30],

    "Central Shroud": [4,4],
    "East Shroud": [11,11],
    "South Shroud": [21,21],
    "North Shroud": [3,3],

    "Central Thanalan": [5,5],
    "Western Thanalan": [5,5],
    "Eastern Thanalan": [15,15],
    "Southern Thanalan": [25,26],
    "Northern Thanalan": [49,49],

    "Coerthas Central Highlands": [35,35],
    "Coerthas Western Highlands": [51, 130],

    "Mor Dhona": [44,44],

    "The Sea of Clouds": [51, 130],
    "Azys Lla": [59, 145],

    "The Dravanian Forelands": [52, 130],
    "The Churning Mists": [54, 130],
    "The Dravanian Hinterlands": [58, 145],

    "The Fringes": [60,0],
    "The Peaks": [60,0],
    "The Lochs": [69,0],

    "The Ruby Sea": [62],
    "Yanxia": [64],
    "The Azim Steppe": [65],

    "Lakeland": [70],
    "Kholusia": [70],
    "Il Mheg": [72],
    "Amh Araeng": [76],
    "The Rak'tika Greatwood": [74],
    "The Tempest": [79],

    "Labyrinthos": [80],
    "Thavnair": [80],
    "Garlemald": [82],
    "Mare Lamentorum": [83],
    "Elpis": [86],
    "Ultima Thule": [88],

    "Urqopacha": [90],
    "Kozama'uka": [90],
    "Yak T'el": [94],
    "Shaaloani": [96],
    "Heritage Found": [98],
    "Living Memory": [99],

    "The Bozjan Southern Front": [71],
    "Zadnor": [76],
    "The Occult Crescent: South Horn": [100],
    "The Occult Crescent: North Horn": [100],

    "The Forbidden Land, Eureka Anemos": [70],
    "The Forbidden Land, Eureka Pagos": [70],
    "The Forbidden Land, Eureka Pyros": [70],
    "The Forbidden Land, Eureka Hydatos": [70],
}

bait_to_fish: dict[str, set[str]] = {}

expansion_regex = re.compile(r"^(.*?) \(([^\)]+)\)$")
deep_dungeon_regex = re.compile(r"^(?P<dd_name>.+?) \((?P<floor_name>\w+)s (?P<start>\d+)-\d+\)$")

def generate_victory_locations(location_table: list[LocationDict]) -> list[LocationDict]:
    # Build victory location entries from BOSS_GOAL_KEY_LOCATIONS
    # to preserve existing location IDs for backwards compatibility
    _id = 40_000
    locations: list[LocationDict] = []

    for goal_name, goal_data in BOSS_GOAL_DATA.items():
        if goal_data.location_name is not None:
            original_location = next((l for l in location_table if l["name"] == goal_data.location_name), None)
            if original_location is None:
                raise ValueError(f"Original location for {goal_data.location_name} not found")
            if not goal_data.level and original_location.get("level") is not None:
                goal_data.level = int(original_location.get("level", 0))
            if not goal_data.region and original_location.get("region") is not None:
                goal_data.region = original_location["region"]
            elif goal_data.region != original_location["region"]:
                raise ValueError(f"Region mismatch for {goal_data.location_name}: expected {original_location['region']}, found {goal_data.region}")

        locations.append({
            "name": goal_name,
            "region": goal_data.region,
            "level": goal_data.level,
            "victory": True,
            "id": _id,
            })
        _id += 1

    return locations

def get_duty_expansion(category: str) -> tuple[str, str]:
    if category == "PvP":
        return "PvP", "ARR"

    expansion_match = expansion_regex.search(category)
    if expansion_match:
        return expansion_match.group(1), expansion_match.group(2)
    raise ValueError

class DutyTypeExpansionDifficulty(NamedTuple):
    duty_type: str
    duty_expansion: str
    duty_difficulty: int

categorizedLocationNames: dict[DutyTypeExpansionDifficulty, list[str]] = {}  # (dutyType, dutyExpansion, dutyDifficulty) -> [locationName, ...]


nm_list: list[LocationDict] = []

def generate_duty_list() -> tuple[list[LocationDict], list[LocationDict]]:
    duty_list: list[LocationDict] = []
    extra_list: list[LocationDict] = []
    difficulties = ["None", "Normal", "Extreme", "Savage", "Endgame", "Ultimate", "Disabled"]
    sizes = ["Solo", "Light Party", "Full Party", "Alliance"]
    dutyreader = csv.DictReader(pkgutil.get_data(__name__, "duties.csv").decode().splitlines(), delimiter=',', quotechar='"')
    _id = 0
    _xid = 30_000
    prev_category = "Dungeon (ARR)"

    for row in dutyreader:
        row = {k.strip(): v.strip() if v else "" for k, v in row.items()}
        if row["Name"] not in HEADER_VALUES:
            requires_str = "{anyClassLevel(" + row["Level Sync"] + ")}"
            requires_str += (" and |" + row["Req Spells"] + "|") if  (row["Req Spells"] != "") else ""
            location: LocationDict = {
                    "name": row["Name"],
                    "duty_name": row["Name"],
                    "region": row["Location"],
                    "category": [row["Category"], row["Location"]],
                    "requires": requires_str,
                    "level" : row["Level Sync"],
                    "party" : sizes.index(row["Req Size"]),
                    "diff" : difficulties.index(row["Difficulty"]),
                    "is_dungeon": "Dungeon" in row["Category"],
                }
            content_type, expansion = get_duty_expansion(row["Category"])
            if expansion is not None:
                location["expansion"] = expansion
            category = row["Category"]

            if category == 'PvP':
                if row['Req Size'] == 'Solo':
                    location["category"].append("Crystalline Conflict")
                elif row['Req Size'] == 'Alliance':
                    location["category"].append("Frontline")

            if category.startswith("Variant Dungeon"):
                category = category.replace("Variant Dungeon", "Dungeon")
            if category != prev_category:
                _id += 50
                prev_category = category
                pomanders_count = 0
                location["id"] = _id
            #if row["Location"] in ["The Forbidden Land, Eureka Anemos", "The Forbidden Land, Eureka Pagos", "The Forbidden Land, Eureka Pyros", "The Forbidden Land, Eureka Hydatos"]:
            #    location["category"].append("Eureka")
            if row["Location"] in ["Gangos", "The Bozjan Southern Front", "Zadnor"]:
                location["category"].append("Bozja")
            if row["Location"] in ["The Occult Crescent: South Horn", "The Occult Crescent: North Horn"]:
                location["category"].append("Occult Crescent")
            if row["Location"] in ["The Palace of the Dead"]:
                location["category"].append("The Palace of the Dead")
                requires_str += " and {pomanderSoftLogicPotD(" + str(pomanders_count) + ")}"
                location["requires"] = requires_str
                pomanders_count = min(16, pomanders_count + 2)
            if row["Location"] in ["Heaven-on-High"]:
                location["category"].append("Heaven-on-High")
                requires_str += " and {pomanderSoftLogicHoH(" + str(pomanders_count) + ")}"
                location["requires"] = requires_str
                pomanders_count = min(16, pomanders_count + 3)
            if row["Location"] in ["Eureka Orthos"]:
                location["category"].append("Eureka Orthos")
                requires_str += " and {pomanderSoftLogicEO(" + str(pomanders_count) + ")}"
                location["requires"] = requires_str
                pomanders_count = min(16, pomanders_count + 3)
            if row["Location"] in ["Pilgrim's Traverse"]:
                location["category"].append("Pilgrim's Traverse")
                requires_str += " and {pomanderSoftLogicPT(" + str(pomanders_count) + ")}"
                location["requires"] = requires_str
                pomanders_count = min(16, pomanders_count + 3)
            duty_list.append(location)
            categorizedLocationNames.setdefault((content_type, expansion, location["diff"]), []).append(row["Name"])
            if "Dungeon" in row["Category"]:
                for i in range(1, 10): # TODO: This should be 11.  But it's a breaking change, so we're waiting for 8.0
                    name = f"{row['Name']} {i + 1}"
                    if "Deep Dungeon" in row["Category"]:
                        m = deep_dungeon_regex.match(row["Name"])
                        if m:
                            dd_name = m['dd_name']
                            dd_floor_name = m['floor_name']
                            start_floor = int(m['start'])
                            name = f"{dd_name} {dd_floor_name} {i - 1 + start_floor}"
                        else:
                            raise ValueError(f"Deep Dungeon name '{row['Name']}' does not match expected format. Please fix either the duty name or the regex.")

                    extra_list.append({
                        "id": _xid,
                        "name": name,
                        "duty_name": row["Name"],
                        "region": row["Location"],
                        "category": [row["Category"], row["Location"]],
                        "requires": requires_str,
                        "level" : row["Level Sync"],
                        "party" : sizes.index(row["Req Size"]),
                        "diff" : difficulties.index(row["Difficulty"]),
                        "is_dungeon": True,
                        "extra_number": i,
                    })
                    _xid += 1

    duty_list[0]["id"] = 4  # Mistakes were made, and they're not worth fixing at this point.
    return duty_list, extra_list

def generate_fate_list() -> list[LocationDict]:
    fate_list: list[LocationDict] = []

    _id = 8000
    for key in list(fate_zones.keys()):
        level = fate_zones[key][0]
        #ilvl = fate_zones[key][1]
        if "The Forbidden Land, Eureka" in key:
            fate_list.append(create_NM_location(1,key,level, _id))
            fate_list.append(create_NM_location(2,key,level))
            fate_list.append(create_NM_location(3,key,level))
            fate_list.append(create_NM_location(4,key,level))
            fate_list.append(create_NM_location(5,key,level))
            fate_list.append(create_NM_location(6,key,level))
            fate_list.append(create_NM_location(7,key,level))
            fate_list.append(create_NM_location(8,key,level))
            fate_list.append(create_NM_location(9,key,level))
            fate_list.append(create_NM_location(10,key,level))
            fate_list.append(create_NM_location(11,key,level))
            fate_list.append(create_NM_location(12,key,level))
            fate_list.append(create_NM_location(13,key,level))
            fate_list.append(create_NM_location(14,key,level))
            fate_list.append(create_NM_location(15,key,level))
            fate_list.append(create_NM_location(16,key,level))
            fate_list.append(create_NM_location(17,key,level))
            fate_list.append(create_NM_location(18,key,level))
            fate_list.append(create_NM_location(19,key,level))
            fate_list.append(create_NM_location(20,key,level))
            _id += 20
        else:
            fate_list.append(create_FATE_location(1,key,level, _id))
            fate_list.append(create_FATE_location(2,key,level))
            fate_list.append(create_FATE_location(3,key,level))
            fate_list.append(create_FATE_location(4,key,level))
            fate_list.append(create_FATE_location(5,key,level))
            fate_list.append(create_FATE_location(6,key,level))
            fate_list.append(create_FATE_location(7,key,level))
            fate_list.append(create_FATE_location(8,key,level))
            fate_list.append(create_FATE_location(9,key,level))
            fate_list.append(create_FATE_location(10,key,level))
            _id += 10

    missing_fatesanity_zones = fate_zones.copy()
    fatereader = csv.DictReader(pkgutil.get_data(__name__, "fates.csv").decode().splitlines(), delimiter=',', quotechar='"')
    _id = 10_001

    for row in fatereader:
        _id += 1
        row = {k.strip(): v.strip() for k, v in row.items()}
        if row['Name'] not in HEADER_VALUES:
            name = row['Name']
            level = int(row['Level Sync'])

            if '(Removed)' in name:
                continue

            if row['Location'] == 'The Firmament':
                name += " (FETE)"
                fate_list.append(
                    {
                        "name": name,
                        "duty_name": name,
                        "region": row['Location'],
                        "category": ["FATEsanity", row['Location'], "Fêtes"],
                        # "requires": "{anyCrafterLevel(" + str(max(level - 5, level // 10 * 10)) + ")}",
                        "level" : row['Level Sync'],
                        "filler": True,
                        "id": _id
                    }
                )
                continue

            if "(FATE)" not in name:
                name += " (FATE)"

            
            if "The Forbidden Land, Eureka" in  row['Location']:
                location: LocationDict = {
                        "name": name,
                        "duty_name": name,
                        "region": row['Location'],
                        "category": ["NMsanity", row['Location']],
                        "requires": "",
                        "level" : row['Level Sync'],
                        "id": _id
                    }
                nm_list.append(location)
            else:
                location: LocationDict = {
                        "name": name,
                        "duty_name": name,
                        "region": row['Location'],
                        "category": ["FATEsanity", row['Location']],
                        "requires": "",
                        "level" : row['Level Sync'],
                        "id": _id
                    }
            if level > 5:
                location["requires"] = "{anyClassLevel(" + str(max(level - 5, level // 10 * 10)) + ")}"
            # if level > 30:
            #     location["filler"] = True

            fate_list.append(location)
            # remove generic FATEs from fate_zones if they exist
            if row['Location'] in missing_fatesanity_zones:
                missing_fatesanity_zones.pop(row['Location'])

    if missing_fatesanity_zones:
        # This is hacky, but it lets me slowly scrape the wiki for FATEs without abusing the API
        for key in list(missing_fatesanity_zones.keys()):
            import os

            from . import wiki_scraper
            additional = wiki_scraper.find_fates(key)
            fates_path = os.path.join(os.path.dirname(__file__), 'fates.csv')
            with open(fates_path, 'a', newline='') as csvfile:
                writer = csv.writer(csvfile, delimiter=',', quotechar='|', quoting=csv.QUOTE_MINIMAL)
                for line in additional:
                    writer.writerow(line.split(','))

    return fate_list

def generate_fish_list() -> list[LocationDict]:
    _id = 20_000
    from ..Helpers import load_data_file
    fish = load_data_file("fish.json")
    removed_fish = load_data_file("removed_locations.json")

    locations: list[LocationDict] = []
    for name, data in fish.items():
        requires = f"|5 FSH Levels:{data['lvl'] // 5}|"

        zones = data['zones']
        if not zones or "The *Endeavor*" in zones:
            _id += 1
            continue
        intuition = data['logical_intuition']
        if len(zones) > 1:
            # cry
            region = name
            bonus_regions[name] = {
                "entrance_requires": {k: '|' + '| OR |'.join(v) + '|' for k, v in zones.items() if v}
            }
        else:
            region = next(iter(zones.keys()))
            if not zones[region]:
                _id += 1
                continue

            if len(zones[region]) > 1:
                requires += f" and (|{zones[region][0]}"
                i = 0
                for r in zones[region]:
                    if i == 0:
                        i = 1
                        continue
                    requires += f"| OR |{r}"
                requires += "|)"

            else:
                requires += f" and |{zones[region][0]}|"


            if intuition:
                #I'm going to assume there will continue to be one hole per intuition fish, and as such only require the first baitset seen(should only be one)
                for bait_intuition in intuition[region]:
                    if bait_intuition != zones[region][0]:
                        requires += f" and |{bait_intuition}|"
        for bait in chain.from_iterable(zones.values()):
             bait_to_fish.setdefault(bait, set()).add(name)

        loc: LocationDict = {
            "name": name,
            "category": ['Fish', "fishsanity"] + list(zones.keys()) + (["Big Fishing"] if data.get('bigfish') else []) + (["Timed Fish"] if data.get('timed') else []),
            "region": region,
            "requires": requires,
            "id": _id,
            "level": data['lvl'],
        }
        if data.get('tribal'):
            if name not in removed_fish:
                del loc['category']
                removed_fish[name] = loc
                with open("removed_locations.json", "w") as f:
                    json.dump(removed_fish, f, indent=2)
            _id += 1
            continue

        locations.append(loc)
        _id += 1

    return locations


def generate_bait_list() -> list[ItemDict]:
    from ..Helpers import load_data_file
    bait = load_data_file("bait.json")
    items: list[ItemDict] = []
    _id = 1_000
    for name, data in bait.items():
        if data.get('mooch'):
            _id += 1
            continue
        items.append({
            "name": name,
            "progression": True,
            "category": ['Bait', "fishsanity"],
            "id": _id,
        })
        _id += 1
    return items

# called after the items.json file has been loaded, before any item loading or processing has occurred
# if you need access to the items after processing to add ids, etc., you should use the hooks in World.py
def after_load_item_file(item_table: list[ItemDict]) -> list[ItemDict]:
    item_table.extend(generate_bait_list())

    from ..Helpers import load_data_file
    classes = cast(list[ItemDict], load_data_file("items.levels.json"))

    for job in classes:
        assert 'abbreviation' in job, f"Job entry missing abbreviation: {job['name']}"
        max_level = LIMITED_LEVEL_CAPS.get(job['abbreviation'], LEVEL_CAP)
        n = int(max_level / 5)

        if job.get("DoWoM"):
            category = 'DoW/DoM'
        elif job.get("DoH"):
            category = 'DoH'
        elif job.get("DoL"):
            category = 'DoL'
        elif job.get("LimitedJob"):
            category = 'Limited Job'
        else:
            raise ValueError(f"Unknown job type for job: {job['name']}")
        job.update({
            "category": ["Class Level", category],
            "count": 0,
            "max_count": n,
            "filler": True,
        })
        JOB_FULL_NAMES[job['abbreviation']] = job['name']
        FULL_NAME_TO_JOB[job['name']] = job['abbreviation']

    item_table.extend(classes)
    pomanders = cast(list[ItemDict], load_data_file("items.deepdungeon.json"))
    item_table.extend(pomanders)
    trophies = cast(list[ItemDict], load_data_file("items.trophies.json"))
    for trophy in trophies:
        trophy["progression"] = True
        trophy["count"] = 0
        trophy["category"] = ["Trophies"]
    item_table.extend(trophies)

    filler_items: list[ItemDict] = []
    for emote in FILLER_NAMES:
        filler_items.append({
            "name": emote,
            "category": ["Filler"],
        })
    filler_items[0]['id'] = 999_000
    item_table.extend(filler_items)

    return item_table

# NOTE: Progressive items are not currently supported in Manual. Once they are,
#       this hook will provide the ability to meaningfully change those.
def after_load_progressive_item_file(progressive_item_table: list[ItemDict]) -> list[ItemDict]:
    return progressive_item_table

# called after the locations.json file has been loaded, before any location loading or processing has occurred
# if you need access to the locations after processing to add ids, etc., you should use the hooks in World.py
def generate_hunt_list() -> list[LocationDict]:
    hunt_list: list[LocationDict] = []
    _id = 45_000
    huntreader = csv.DictReader(pkgutil.get_data(__name__, "hunts.csv").decode().splitlines(), delimiter=',', quotechar='"')

    for row in huntreader:
        row = {k.strip(): v.strip() for k, v in row.items()}
        rank = row["Rank"]
        expansion = row["Expansion"]
        level = row["Level"]

        hunt_list.append({
            "id": _id,
            "name": f"Hunt {row['Name']}",
            "region": row["Location"],
            "category": ["Hunt Marks", f"Hunt Marks ({expansion})", f"Hunt Marks ({rank}-Rank)", row["Location"]],
            "requires": "{anyClassLevel(" + level + ")}",
            "level": level,
            "rank": rank,
        })

        _id += 1

    return hunt_list

def generate_aetheryte_list() -> list[LocationDict]:
    from ..Helpers import load_data_file
    aetheryte_list: list[LocationDict] = []
    _id = 50_000
    aetherytes = load_data_file("aetherytes.json")
    for ae in aetherytes:
        aetheryte_list.append(
            {
                'id': _id + ae['id'],
                'name': f"Attune {ae['name']}",
                'region': ae['map'],
                'category': ["Aetherytes", ae['map']],
                'level': ae['level']
            }
        )

    return aetheryte_list

def after_load_location_file(location_table: list[LocationDict]) -> list[LocationDict]:
    #add FATE locations
    duty_locations, extra_duty_locations = generate_duty_list()

    location_table.extend(duty_locations)
    location_table.extend(generate_fate_list())
    location_table.extend(ocean_fishing())
    location_table.extend(generate_fish_list())
    location_table.extend(extra_duty_locations)
    location_table.extend(generate_victory_locations(location_table))
    location_table.extend(generate_hunt_list())
    location_table.extend(generate_aetheryte_list())

    return location_table

# called after the locations.json file has been loaded, before any location loading or processing has occurred
# if you need access to the locations after processing to add ids, etc., you should use the hooks in World.py
def after_load_region_file(region_table: dict) -> dict:
    region_table.update(bonus_regions)
    for r in bonus_regions:
        for e in bonus_regions[r]['entrance_requires']:
            if 'connects_to' not in region_table[e]:
                region_table[e]['connects_to'] = []
                print(f'Warning: {e} missing connects_to')
            region_table[e]['connects_to'].append(r)
    return region_table

def create_FATE_location(number: int, key: str, lvl: int, _id: int | None = None) -> LocationDict:
    location: LocationDict = {
            "name": key + ": FATE #" + str(number),
            "region": key,
            "category": ["FATEs", key],
            "requires": "",
            "level" : lvl,
            "fate_number": number,
        }
    if lvl > 0:
        location["requires"] = "{anyClassLevel(" + str(lvl) + ")}"
    if lvl > 30 and number > 2:
        location["filler"] = True
    if key in ["The Bozjan Southern Front", "Zadnor"]:
        location["category"].append("Bozja")
    if key in ["The Occult Crescent: South Horn", "The Occult Crescent: North Horn"]:
        location["category"].append("Occult Crescent")
    if _id:
        location["id"] = _id
    return location

def create_NM_location(number: int, key: str, lvl: int, _id: int | None = None) -> LocationDict:
    location: LocationDict = {
            "name": key + ": FATE #" + str(number),
            "region": key,
            "category": ["NMs", key, "Eureka"],
            "requires": "{anyClassLevel(" + str(lvl) + ")}",
            "level" : lvl,
            "nm_number": number,
        }
    #Revisit this later, but since NMs function differently from FATEs(and are always higher than lv30), no need to force them to be Filler, at least not this quickly
    #if lvl > 30 and number > 2:
    #    location["filler"] = True
    if _id:
        location["id"] = _id
    return location

def ocean_fishing():
    _id = 19_000
    indigo_route = ["Rhotano Sea", "Bloodbrine Sea", "Rothlyt Sound", "Northern Strait of Merlthor"]
    ruby_route = ["Ruby Price", "One River", "Thavnairian Coast"]

    locations = []
    for route in indigo_route:
        locations.append({
            "name": "Ocean Fishing: " + route,
            "region": "Ocean Fishing",
            "category": ["Ocean Fishing", "Indigo Route"],
            "requires": "|5 FSH Levels:1|",
            "level": 1,
            "prehint": True,
        })

    for route in ruby_route:
        locations.append({
            "name": "Ocean Fishing: " + route,
            "region": "Kugane",
            "category": ["Ocean Fishing", "Ruby Route"],
            "requires": "|5 FSH Levels:12|",  # Level 60, because that's the minumum for the Ruby Route
            "level": 60,
            "prehint": True,
        })
    locations[0]['id'] = _id
    return locations

# called after the categories.json file has been loaded
def after_load_category_file(category_table: dict) -> dict:
    return category_table

# called after the categories.json file has been loaded
def after_load_option_file(option_table: dict) -> dict:
    # option_table["core"] is the dictionary of modification of existing options
    # option_table["user"] is the dictionary of custom options
    return option_table

# called after the meta.json file has been loaded and just before the properties of the apworld are defined. You can use this hook to change what is displayed on the webhost
# for more info check https://github.com/ArchipelagoMW/Archipelago/blob/main/docs/world%20api.md#webworld-class
def after_load_meta_file(meta_table: dict) -> dict:
    return meta_table

def after_load_event_file(event_table: list) -> list:
    return event_table
