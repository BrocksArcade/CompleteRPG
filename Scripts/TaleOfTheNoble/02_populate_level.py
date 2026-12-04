#!/usr/bin/env python3
"""
Tale of the Noble — Level Population (02_populate_level.py)
Run in UE 5.9 editor: py "Scripts/TaleOfTheNoble/02_populate_level.py"

Spawns into /Game/CompleteRPG/Maps/L_MainLevel (user's "MainLand"):
- 5 quest givers (Merrow, Yeva, Aldric, Rhodric, Seraphine)
- 7 bosses (Kaiidojr, Druga, Drugiin, Raiilor, Kaidon, Kaidiin, Kaidos)
- 2 soldiers (Siege + Royal variants)
- 4 BP_Area actors at town anchors for discovery

Uses runtime property discovery — no hardcoded property names.
Reports to Saved/TaleOfTheNoble/level_population_report.txt
"""
import unreal
import os
import sys
import traceback
from datetime import datetime

# ===== CONFIG =====
DRY_RUN = False
TARGET_LEVEL = "/Game/CompleteRPG/Maps/L_MainLevel"  # User's "MainLand"
FALLBACK_LEVEL = "/Game/MyGame/Maps/L_MadmansTale"
BACKUP_DIR = os.path.join(unreal.Paths.project_saved_dir(), "TaleOfTheNoble")
REPORT_FILE = os.path.join(BACKUP_DIR, "level_population_report.txt")

# Asset paths (base, without _C)
GAVER_BP = "/Game/MyGame/Quests/NPC/BP_TaleQuestGiver"
BOSS_BPS = {
    "Kaiidojr": "/Game/MyGame/Quests/Bosses/BP_Boss_Kaiidojr",
    "Druga": "/Game/MyGame/Quests/Bosses/BP_Boss_Druga",
    "Drugiin": "/Game/MyGame/Quests/Bosses/BP_Boss_Drugiin",
    "Raiilor": "/Game/MyGame/Quests/Bosses/BP_Boss_Raiilor",
    "Kaidon": "/Game/MyGame/Quests/Bosses/BP_Boss_Kaidon",
    "Kaidiin": "/Game/MyGame/Quests/Bosses/BP_Boss_Kaidiin",
    "Kaidos": "/Game/MyGame/Quests/Bosses/BP_Boss_Kaidos",
}
SOLDIER_BPS = [
    "/Game/MyGame/Quests/Bosses/BP_Soldier_Siege",
    "/Game/MyGame/Quests/Bosses/BP_Soldier_Royal",
]
AREA_BP = "/Game/CompleteRPG/Blueprints/Areas/BP_Area"
DT_QUESTS_PATH = "/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests"
DT_AREAS_PATH = "/Game/CompleteRPG/Blueprints/Information/Area/DT_Areas.DT_Areas"

# Quest assignments (giver -> quest row, town, boss keys)
GAVER_CONFIGS = [
    {
        "label": "NPC_Q1_Merrow_MadSoldier",
        "name": "Merrow the Mad Soldier",
        "quest": "Q_MadmansTale",
        "town": "Rowan",
        "boss_keys": ["Kaiidojr"],
        "prereq": None,
    },
    {
        "label": "NPC_Q2_HuntressYeva",
        "name": "Huntress Yeva",
        "quest": "Q_TheWolf",
        "town": "Kharan",
        "boss_keys": ["Druga"],
        "prereq": "NPC_Q1_Merrow_MadSoldier",
    },
    {
        "label": "NPC_Q3_ElderAldric",
        "name": "Elder Aldric",
        "quest": "Q_RemnantsOfDraconia",
        "town": "Draconia",
        "boss_keys": ["Drugiin"],
        "prereq": "NPC_Q2_HuntressYeva",
    },
    {
        "label": "NPC_Q4_CaptainRhodric",
        "name": "Captain Rhodric",
        "quest": "Q_TheWarDemon",
        "town": "Sannis",
        "boss_keys": ["Raiilor"],
        "prereq": "NPC_Q3_ElderAldric",
    },
    {
        "label": "NPC_Q5_LadySeraphine",
        "name": "Lady Seraphine",
        "quest": "Q_TheFallenNoble",
        "town": "Rowan",
        "boss_keys": ["Kaidon", "Kaidiin", "Kaidos"],
        "prereq": "NPC_Q4_CaptainRhodric",
    },
]

# ===== LOGGING =====
os.makedirs(BACKUP_DIR, exist_ok=True)

def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(REPORT_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def warn(msg):
    log(f"WARNING: {msg}")

def fail(msg):
    log(f"ERROR: {msg}")

# ===== HELPERS =====
def load_level(level_path):
    log(f"Loading level: {level_path}")
    if DRY_RUN:
        log("  [DRY_RUN] Would load level")
        return True
    try:
        result = unreal.EditorLevelLibrary.load_level(level_path)
        log(f"  Loaded: {result}")
        return result
    except Exception as e:
        log(f"  Load failed: {e}")
        return False

def find_asset(path):
    try:
        return unreal.EditorAssetLibrary.find_asset_data(path)
    except:
        return None

def load_class(class_path):
    """Try to load a Blueprint class by path."""
    # Try with _C suffix
    for suffix in ["_C", ""]:
        try:
            cls = unreal.load_class(None, class_path + suffix)
            if cls:
                return cls
        except:
            pass
    # Try load_asset then get class
    try:
        asset = unreal.EditorAssetLibrary.load_asset(class_path)
        if asset and hasattr(asset, "generated_class"):
            return asset.generated_class
    except:
        pass
    return None

def get_all_actors_of_class(cls):
    try:
        return unreal.GameplayStatics.get_all_actors_of_class(unreal.EditorLevelLibrary.get_editor_world(), cls)
    except:
        return []

def spawn_actor(cls, location, rotation, label, folder):
    if DRY_RUN:
        log(f"  [DRY_RUN] Would spawn {label} ({cls.get_name()}) at {location}")
        return None
    try:
        actor = unreal.EditorActorSubsystem.spawn_actor_from_class(cls, location, rotation)
        if actor:
            unreal.EditorActorSubsystem.set_actor_label(actor, label)
            unreal.EditorActorSubsystem.set_folder_path(actor, folder)
            log(f"  Spawned {label} at {location}")
            return actor
    except Exception as e:
        log(f"  Spawn failed for {label}: {e}")
    return None

def set_prop(actor, candidates, value):
    """Try to set a property by trying multiple candidate names."""
    for name in candidates:
        try:
            if hasattr(actor, name):
                setattr(actor, name, value)
                log(f"    Set {name} = {value}")
                return name
            # Try editor property
            unreal.EditorPropertyLibrary.set_editor_property(actor, name, value)
            log(f"    Set editor property {name} = {value}")
            return name
        except:
            pass
    return None

def get_prop(actor, candidates):
    for name in candidates:
        try:
            if hasattr(actor, name):
                return getattr(actor, name)
            val = unreal.EditorPropertyLibrary.get_editor_property(actor, name)
            if val is not None:
                return val
        except:
            pass
    return None

def make_quest_row_handle(row_name):
    """Create a quest row handle struct."""
    try:
        # Try to construct a DataTableRowHandle
        handle = unreal.DataTableRowHandle()
        handle.data_table = unreal.EditorAssetLibrary.load_asset(DT_QUESTS_PATH)
        handle.row_name = row_name
        return handle
    except:
        pass
    # Fallback: dict-like
    return {"DataTable": DT_QUESTS_PATH, "RowName": row_name}

def make_area_row_handle(row_name):
    try:
        handle = unreal.DataTableRowHandle()
        handle.data_table = unreal.EditorAssetLibrary.load_asset(DT_AREAS_PATH)
        handle.row_name = row_name
        return handle
    except:
        return {"DataTable": DT_AREAS_PATH, "RowName": row_name}

# ===== ANCHOR DISCOVERY =====
def discover_anchors():
    log("=" * 60)
    log("Discovering town anchors in level...")
    log("=" * 60)

    anchors = {}

    # TargetPoints (TargetPoint2..7)
    try:
        tps = unreal.GameplayStatics.get_all_actors_of_class(
            unreal.EditorLevelLibrary.get_editor_world(),
            unreal.TargetPoint
        )
        for tp in tps:
            label = unreal.EditorActorSubsystem.get_actor_label(tp)
            loc = tp.get_actor_location()
            rot = tp.get_actor_rotation()
            anchors[f"TargetPoint:{label}"] = {
                "label": label, "location": loc, "rotation": rot, "actor": tp
            }
            log(f"  Found TargetPoint: {label} at {loc}")
    except Exception as e:
        log(f"  TargetPoint search failed: {e}")

    # BP_MapTargetPoint
    try:
        map_tp_cls = load_class("/Game/CompleteRPG/Blueprints/MapComponents/WorldMap/BP_MapTargetPoint")
        if map_tp_cls:
            mtps = unreal.GameplayStatics.get_all_actors_of_class(
                unreal.EditorLevelLibrary.get_editor_world(), map_tp_cls
            )
            for mtp in mtps:
                label = unreal.EditorActorSubsystem.get_actor_label(mtp)
                loc = mtp.get_actor_location()
                rot = mtp.get_actor_rotation()
                anchors[f"BP_MapTargetPoint:{label}"] = {
                    "label": label, "location": loc, "rotation": rot, "actor": mtp
                }
                log(f"  Found BP_MapTargetPoint: {label} at {loc}")
    except Exception as e:
        log(f"  BP_MapTargetPoint search failed: {e}")

    # TextRenderActors (town signs)
    try:
        signs = unreal.GameplayStatics.get_all_actors_of_class(
            unreal.EditorLevelLibrary.get_editor_world(), unreal.TextRenderActor
        )
        for sign in signs:
            label = unreal.EditorActorSubsystem.get_actor_label(sign)
            text = ""
            try:
                text = sign.text_render_component.text if sign.text_render_component else ""
            except:
                pass
            loc = sign.get_actor_location()
            rot = sign.get_actor_rotation()
            anchors[f"Sign:{label}"] = {
                "label": label, "location": loc, "rotation": rot, "actor": sign, "text": text
            }
            log(f"  Found Sign: {label} text='{text[:50]}' at {loc}")
    except Exception as e:
        log(f"  TextRenderActor search failed: {e}")

    # Map anchors to towns (best effort)
    town_anchors = {}
    for town in ["Rowan", "Kharan", "Draconia", "Sannis"]:
        found = None
        for key, data in anchors.items():
            label = data["label"].lower()
            text = data.get("text", "").lower()
            if town.lower() in label or town.lower() in text:
                found = data
                break
        if found:
            town_anchors[town] = found
            log(f"  Mapped {town} -> {found['label']} (VERIFY)")
        else:
            warn(f"  No clear anchor for {town} — will use fallback")

    return anchors, town_anchors

# ===== SPAWN QUEST GIVERS =====
def spawn_givers(town_anchors):
    log("=" * 60)
    log("Spawning quest givers...")
    log("=" * 60)

    giver_cls = load_class(GAVER_BP)
    if not giver_cls:
        fail(f"Could not load giver class: {GAVER_BP}")
        return {}

    giver_actors = {}
    for cfg in GAVER_CONFIGS:
        town = cfg["town"]
        anchor = town_anchors.get(town)
        if not anchor:
            # Fallback: use first available anchor or origin
            if town_anchors:
                anchor = list(town_anchors.values())[0]
                warn(f"  {cfg['label']}: using fallback anchor for {town}")
            else:
                anchor = {"location": unreal.Vector(0,0,100), "rotation": unreal.Rotator(0,0,0)}
                warn(f"  {cfg['label']}: NO ANCHORS — using origin for {town}")

        # Offset from anchor so givers don't overlap
        offset_x = 300
        offset_y = {"Rowan": 0, "Kharan": 0, "Draconia": 0, "Sannis": 0}.get(town, 0)
        if town == "Rowan" and cfg["quest"] == "Q_TheFallenNoble":
            offset_y = 500  # Separate Seraphine from Merrow

        loc = anchor["location"] + unreal.Vector(offset_x, offset_y, 0)
        rot = anchor["rotation"] + unreal.Rotator(0, 180, 0)  # Face the plaza

        actor = spawn_actor(giver_cls, loc, rot, cfg["label"], "Tale/QuestGivers")
        if actor:
            giver_actors[cfg["label"]] = {"actor": actor, "config": cfg, "location": loc}
        else:
            fail(f"  Failed to spawn {cfg['label']}")

    return giver_actors

# ===== SPAWN BOSSES =====
def spawn_bosses(town_anchors):
    log("=" * 60)
    log("Spawning bosses...")
    log("=" * 60)

    boss_actors = {}
    for key, path in BOSS_BPS.items():
        cls = load_class(path)
        if not cls:
            warn(f"  Could not load boss class: {path}")
            continue

        # Find which town this boss belongs to
        town = None
        for cfg in GAVER_CONFIGS:
            if key in cfg["boss_keys"]:
                town = cfg["town"]
                break

        anchor = town_anchors.get(town) if town else None
        if not anchor:
            anchor = {"location": unreal.Vector(0,0,100), "rotation": unreal.Rotator(0,0,0)}
            warn(f"  Boss {key}: no town anchor, using origin")

        # Offset behind the town
        if key in ["Kaidon", "Kaidiin", "Kaidos"]:
            # Three princes spaced apart
            idx = ["Kaidon", "Kaidiin", "Kaidos"].index(key)
            offset_y = (idx - 1) * 400
        else:
            offset_y = 0

        loc = anchor["location"] + unreal.Vector(-600, offset_y, 0)
        rot = anchor["rotation"] + unreal.Rotator(0, 180, 0)

        label = f"Boss_{key}"
        if key in ["Kaidon", "Kaidiin", "Kaidos"]:
            label = f"Boss_{key}_FallenPrince"

        actor = spawn_actor(cls, loc, rot, label, "Tale/Bosses")
        if actor:
            boss_actors[key] = actor
        else:
            fail(f"  Failed to spawn {key}")

    return boss_actors

# ===== SPAWN SOLDIERS =====
def spawn_soldiers(town_anchors):
    log("=" * 60)
    log("Spawning soldiers...")
    log("=" * 60)

    soldier_actors = []
    anchor = town_anchors.get("Rowan")
    if not anchor:
        anchor = {"location": unreal.Vector(0,0,100), "rotation": unreal.Rotator(0,0,0)}

    for i, path in enumerate(SOLDIER_BPS):
        cls = load_class(path)
        if not cls:
            continue
        loc = anchor["location"] + unreal.Vector(-200, 300 + i * 200, 0)
        rot = anchor["rotation"] + unreal.Rotator(0, 180, 0)
        label = f"Soldier_{path.split('/')[-1]}_{i}"
        actor = spawn_actor(cls, loc, rot, label, "Tale/Soldiers")
        if actor:
            soldier_actors.append(actor)

    return soldier_actors

# ===== CONFIGURE GIVERS =====
def configure_givers(giver_actors, boss_actors):
    log("=" * 60)
    log("Configuring quest givers (runtime property discovery)...")
    log("=" * 60)

    # Property name candidates
    QUEST_ROW_CANDIDATES = ["QuestRow", "questRow", "QuestRowHandle", "questRowHandle", "QuestDataRow"]
    PREREQ_CANDIDATES = ["PrerequisiteGiver", "prerequisiteGiver", "PrereqGiver", "prereqGiver", "RequiredGiver"]
    BOSS_ARRAY_CANDIDATES = ["Bosses", "bosses", "BossArray", "bossArray", "QuestTargets", "questTargets", "BossRefs", "bossRefs"]

    for label, data in giver_actors.items():
        actor = data["actor"]
        cfg = data["config"]
        log(f"  Configuring {label}...")

        # QuestRow
        handle = make_quest_row_handle(cfg["quest"])
        set_name = set_prop(actor, QUEST_ROW_CANDIDATES, handle)
        if not set_name:
            warn(f"    Could not set QuestRow (tried: {QUEST_ROW_CANDIDATES})")

        # PrerequisiteGiver
        if cfg["prereq"]:
            prereq_actor = giver_actors.get(cfg["prereq"], {}).get("actor")
            if prereq_actor:
                set_name = set_prop(actor, PREREQ_CANDIDATES, prereq_actor)
                if not set_name:
                    warn(f"    Could not set PrerequisiteGiver (tried: {PREREQ_CANDIDATES})")
            else:
                warn(f"    Prerequisite actor {cfg['prereq']} not found yet")

        # Boss array
        boss_refs = []
        for bkey in cfg["boss_keys"]:
            bactor = boss_actors.get(bkey)
            if bactor:
                boss_refs.append(bactor)
            else:
                warn(f"    Boss {bkey} not found for {label}")

        if boss_refs:
            set_name = set_prop(actor, BOSS_ARRAY_CANDIDATES, boss_refs)
            if not set_name:
                warn(f"    Could not set boss array (tried: {BOSS_ARRAY_CANDIDATES})")
        else:
            warn(f"    No boss refs to set for {label}")

# ===== PLACE AREAS =====
def place_areas(town_anchors):
    log("=" * 60)
    log("Placing BP_Area actors...")
    log("=" * 60)

    area_cls = load_class(AREA_BP)
    if not area_cls:
        fail(f"Could not load BP_Area: {AREA_BP}")
        return

    AREA_ROW_CANDIDATES = ["AreaRow", "areaRow", "AreaInfo", "areaInfo", "AreaID", "areaID"]
    DISCOVERY_CANDIDATES = ["bDiscoveredByDefault", "bIsDiscovered", "IsDiscovered", "bDiscoveryEnabled", "Discovered"]

    for town in ["Rowan", "Kharan", "Draconia", "Sannis"]:
        anchor = town_anchors.get(town)
        if not anchor:
            warn(f"  No anchor for {town}, skipping BP_Area")
            continue

        loc = anchor["location"]
        rot = anchor["rotation"]
        label = f"Area_{town}"
        row_name = label

        actor = spawn_actor(area_cls, loc, rot, label, "Tale/Areas")
        if not actor:
            continue

        # Set area row
        handle = make_area_row_handle(row_name)
        set_prop(actor, AREA_ROW_CANDIDATES, handle)

        # Enable discovery
        for cand in DISCOVERY_CANDIDATES:
            try:
                if hasattr(actor, cand) or unreal.EditorPropertyLibrary.has_editor_property(actor, cand):
                    unreal.EditorPropertyLibrary.set_editor_property(actor, cand, True)
                    log(f"    Set {cand} = True")
                    break
            except:
                pass

# ===== MAIN =====
def main():
    log("=" * 60)
    log(f"Tale of the Noble — Level Population (DRY_RUN={DRY_RUN})")
    log("=" * 60)

    # Load level
    if not load_level(TARGET_LEVEL):
        log(f"Falling back to {FALLBACK_LEVEL}")
        if not load_level(FALLBACK_LEVEL):
            fail("Could not load any level")
            return 1

    # Discover anchors
    all_anchors, town_anchors = discover_anchors()

    if not town_anchors:
        warn("No town anchors mapped — spawns will cluster at origin. CHECK REPORT.")

    # Spawn everything
    giver_actors = spawn_givers(town_anchors)
    boss_actors = spawn_bosses(town_anchors)
    soldier_actors = spawn_soldiers(town_anchors)

    # Configure givers with boss refs
    configure_givers(giver_actors, boss_actors)

    # Place areas
    place_areas(town_anchors)

    # Save level
    log("=" * 60)
    log("Saving level...")
    log("=" * 60)
    if not DRY_RUN:
        try:
            unreal.EditorLevelLibrary.save_current_level()
            log("  Level saved")
        except Exception as e:
            log(f"  Save failed: {e}")

    # Summary
    log("=" * 60)
    log("SUMMARY")
    log("=" * 60)
    log(f"  Givers spawned: {len(giver_actors)}")
    log(f"  Bosses spawned: {len(boss_actors)}")
    log(f"  Soldiers spawned: {len(soldier_actors)}")
    log(f"  Town anchors found: {list(town_anchors.keys())}")
    log(f"  All anchors discovered: {list(all_anchors.keys())}")
    log(f"\nReport: {REPORT_FILE}")
    log("VERIFY: Check anchor->town mapping, actor placements, property sets in editor.")

    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        fail(f"Unhandled: {e}")
        traceback.print_exc()
        sys.exit(1)