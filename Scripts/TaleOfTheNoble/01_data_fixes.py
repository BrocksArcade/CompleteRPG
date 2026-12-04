#!/usr/bin/env python3
"""
Tale of the Noble — Data Fixes (01_data_fixes.py)
Run in UE 5.9 editor: py "Scripts/TaleOfTheNoble/01_data_fixes.py"

Fixes:
1. Appends CP_CorruptedPage_10 to Q_TheFallenNoble rewards (clones _09 entry).
2. Ensures 4 DT_Areas rows exist (Area_Rowan, Area_Kharan, Area_Draconia, Area_Sannis).
3. Verifies the 5-quest chain (nextQuest, subtasks, rewards, 3-prince count).

Backups written to Saved/TaleOfTheNoble/
Report written to Saved/TaleOfTheNoble/data_fix_report.txt
"""
import unreal
import json
import os
import sys
import traceback
from datetime import datetime

# ===== CONFIG =====
DRY_RUN = False  # Set True to preview without writing
DT_QUESTS_PATH = "/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests"
DT_AREAS_PATH = "/Game/CompleteRPG/Blueprints/Information/Area/DT_Areas.DT_Areas"
DT_ITEMS_PATH = "/Game/CompleteRPG/Blueprints/Information/Items/DT_Items.DT_Items"
BACKUP_DIR = os.path.join(unreal.Paths.project_saved_dir(), "TaleOfTheNoble")
REPORT_FILE = os.path.join(BACKUP_DIR, "data_fix_report.txt")

# ===== LOGGING =====
os.makedirs(BACKUP_DIR, exist_ok=True)

def log(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line)
    with open(REPORT_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def warn(msg):
    log(f"WARNING: {msg}")

def fail(msg):
    log(f"ERROR: {msg}")

# ===== HELPERS =====
def safe_call(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)
    except Exception as e:
        log(f"  Exception in {func.__name__}: {e}")
        return None

def backup_json(name, data):
    if DRY_RUN:
        log(f"  [DRY_RUN] Would backup {name}")
        return
    path = os.path.join(BACKUP_DIR, f"{name}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    log(f"  Backed up {name} to {path}")

def get_data_table_rows_json(table_path):
    """Export data table to JSON string using available API."""
    try:
        # Try the modern export function
        json_str = unreal.DataTableFunctionLibrary.export_data_table_to_json_string(table_path)
        return json.loads(json_str) if json_str else None
    except AttributeError:
        log("  export_data_table_to_json_string not available, trying legacy")
        try:
            # Legacy: get row names then get each row
            rows = unreal.DataTableFunctionLibrary.get_data_table_row_names(table_path)
            result = {}
            for row_name in rows:
                struct = unreal.DataTableFunctionLibrary.get_data_table_row_from_name(table_path, row_name)
                if struct:
                    # Convert struct to dict via JSON serialization
                    row_json = unreal.DataTableFunctionLibrary.get_data_table_row_as_json(table_path, row_name)
                    if row_json:
                        result[row_name] = json.loads(row_json)
            return result
        except Exception as e:
            log(f"  Legacy method failed: {e}")
            return None
    except Exception as e:
        log(f"  Export failed: {e}")
        return None

def set_data_table_rows_json(table_path, json_data):
    """Import data table from JSON using available API."""
    try:
        json_str = json.dumps(json_data, ensure_ascii=False)
        result = unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(table_path, json_str)
        return result
    except AttributeError:
        log("  fill_data_table_from_json_string not available")
        return False
    except Exception as e:
        log(f"  Import failed: {e}")
        return False

def save_asset(asset_path):
    if DRY_RUN:
        log(f"  [DRY_RUN] Would save {asset_path}")
        return True
    try:
        result = unreal.EditorAssetLibrary.save_asset(asset_path, only_if_is_dirty=True)
        log(f"  Saved {asset_path}: {result}")
        return result
    except Exception as e:
        log(f"  Save failed: {e}")
        return False

def asset_exists(path):
    try:
        return unreal.EditorAssetLibrary.does_asset_exist(path)
    except:
        return False

# ===== FIX 1: Page 10 Reward =====
def fix_page_10_reward():
    log("=" * 60)
    log("FIX 1: Append CP_CorruptedPage_10 to Q_TheFallenNoble")
    log("=" * 60)

    all_rows = get_data_table_rows_json(DT_QUESTS_PATH)
    if all_rows is None:
        fail("Failed to read DT_Quests")
        return False

    row = all_rows.get("Q_TheFallenNoble")
    if not row:
        fail("Q_TheFallenNoble not found in DT_Quests")
        return False

    # Find reward array - try common field names
    reward_field = None
    for field in ["Rewards", "rewards", "RewardItems", "rewardItems", "PageRewards", "pageRewards"]:
        if field in row:
            reward_field = field
            break

    if reward_field is None:
        # Dump keys to help user find it
        log(f"  Available fields in Q_TheFallenNoble: {list(row.keys())}")
        fail("Could not locate reward array field in Q_TheFallenNoble")
        return False

    rewards = row[reward_field]
    if not isinstance(rewards, list):
        fail(f"Reward field '{reward_field}' is not a list: {type(rewards)}")
        return False

    log(f"  Found reward field: '{reward_field}' with {len(rewards)} entries")

    # Check if _10 already present
    for r in rewards:
        if isinstance(r, dict):
            row_name = r.get("RowName") or r.get("rowName") or r.get("Name") or r.get("name")
            if row_name == "CP_CorruptedPage_10":
                log("  CP_CorruptedPage_10 already present — skipping")
                return True

    # Find _09 entry to clone
    template = None
    for r in rewards:
        if isinstance(r, dict):
            row_name = r.get("RowName") or r.get("rowName") or r.get("Name") or r.get("name")
            if row_name == "CP_CorruptedPage_09":
                template = dict(r)  # deep copy
                break

    if template is None:
        fail("Could not find CP_CorruptedPage_09 to clone — cannot safely append")
        return False

    # Clone and change row name
    new_entry = dict(template)
    # Try all possible row name keys
    for key in ["RowName", "rowName", "Name", "name"]:
        if key in new_entry:
            new_entry[key] = "CP_CorruptedPage_10"

    # Backup before modifying
    backup_json("DT_Quests_Q_TheFallenNoble", row)

    # Append
    rewards.append(new_entry)
    log(f"  Appended CP_CorruptedPage_10 (cloned from _09). New count: {len(rewards)}")

    # Write back
    if not DRY_RUN:
        if set_data_table_rows_json(DT_QUESTS_PATH, all_rows):
            log("  DT_Quests updated successfully")
        else:
            fail("Failed to write back DT_Quests")
            return False

    return True

# ===== FIX 2: DT_Areas Rows =====
def ensure_areas_rows():
    log("=" * 60)
    log("FIX 2: Ensure 4 DT_Areas rows exist")
    log("=" * 60)

    if not asset_exists(DT_AREAS_PATH):
        fail(f"DT_Areas not found at {DT_AREAS_PATH}")
        return False

    all_rows = get_data_table_rows_json(DT_AREAS_PATH)
    if all_rows is None:
        # Might be empty table - that's okay, we'll try to add
        log("  No existing rows found (empty table or read failed)")
        all_rows = {}

    required = {
        "Area_Rowan": {"DisplayName": "Town of Rowan", "AreaName": "Town of Rowan"},
        "Area_Kharan": {"DisplayName": "Kharan Town", "AreaName": "Kharan Town"},
        "Area_Draconia": {"DisplayName": "Forest Town of Draconia", "AreaName": "Forest Town of Draconia"},
        "Area_Sannis": {"DisplayName": "Sannis", "AreaName": "Sannis"},
    }

    # Probe schema from existing row if any
    schema_fields = set()
    if all_rows:
        first_row = next(iter(all_rows.values()))
        schema_fields.update(first_row.keys())
        log(f"  Detected schema fields: {schema_fields}")

    added = 0
    for row_name, base_data in required.items():
        if row_name in all_rows:
            log(f"  {row_name} already exists — skipping")
            continue

        # Build row with detected schema fields
        row_data = dict(base_data)
        # Add common fields if schema has them
        if "bDiscoveredByDefault" in schema_fields:
            row_data["bDiscoveredByDefault"] = True
        if "IsDiscovered" in schema_fields:
            row_data["IsDiscovered"] = True
        if "bIsDiscovered" in schema_fields:
            row_data["bIsDiscovered"] = True
        if "Owner" in schema_fields or "AreaOwner" in schema_fields:
            row_data["Owner"] = "Player"  # enum value might need adjustment

        all_rows[row_name] = row_data
        added += 1
        log(f"  Added {row_name}: {row_data}")

    if added == 0:
        log("  No new rows needed")
        return True

    if not DRY_RUN:
        backup_json("DT_Areas", all_rows)
        if set_data_table_rows_json(DT_AREAS_PATH, all_rows):
            log("  DT_Areas updated successfully")
        else:
            fail("Failed to write back DT_Areas")
            return False

    return True

# ===== FIX 3: Verify Chain =====
def verify_chain():
    log("=" * 60)
    log("FIX 3: Verify 5-quest chain integrity")
    log("=" * 60)

    all_rows = get_data_table_rows_json(DT_QUESTS_PATH)
    if all_rows is None:
        fail("Failed to read DT_Quests for verification")
        return False

    quest_order = ["Q_MadmansTale", "Q_TheWolf", "Q_RemnantsOfDraconia", "Q_TheWarDemon", "Q_TheFallenNoble"]
    expected_rewards = {
        "Q_MadmansTale": ["CP_CorruptedPage_01", "CP_CorruptedPage_02"],
        "Q_TheWolf": ["CP_CorruptedPage_03"],
        "Q_RemnantsOfDraconia": ["CP_CorruptedPage_04", "CP_CorruptedPage_05"],
        "Q_TheWarDemon": ["CP_CorruptedPage_06", "CP_CorruptedPage_07"],
        "Q_TheFallenNoble": ["CP_CorruptedPage_08", "CP_CorruptedPage_09", "CP_CorruptedPage_10"],
    }

    all_pass = True

    for i, qid in enumerate(quest_order):
        row = all_rows.get(qid)
        if not row:
            fail(f"  MISSING: {qid} not in DT_Quests")
            all_pass = False
            continue

        log(f"  {qid}:")
        # nextQuest
        next_q = row.get("nextQuest") or row.get("NextQuest")
        if next_q:
            next_name = next_q.get("RowName") or next_q.get("rowName") or next_q.get("Name") or str(next_q)
            log(f"    nextQuest -> {next_name}")
        else:
            log(f"    nextQuest -> (empty)")

        # Subtasks
        subtasks = row.get("Subtasks") or row.get("subtasks") or row.get("Tasks") or row.get("tasks")
        if subtasks and isinstance(subtasks, list):
            kill_count = sum(1 for s in subtasks if "kill" in str(s).lower())
            speak_count = sum(1 for s in subtasks if "speak" in str(s).lower() or "talk" in str(s).lower())
            log(f"    Subtasks: {len(subtasks)} total (Kill: {kill_count}, Speak: {speak_count})")
            if kill_count != 1 or speak_count != 1:
                warn(f"    Expected 1 Kill + 1 Speak, got Kill={kill_count} Speak={speak_count}")
                all_pass = False
        else:
            warn(f"    No subtasks array found")
            all_pass = False

        # Rewards
        reward_field = None
        for f in ["Rewards", "rewards", "RewardItems", "rewardItems"]:
            if f in row:
                reward_field = f
                break
        if reward_field:
            rewards = row[reward_field]
            found_pages = []
            for r in rewards:
                if isinstance(r, dict):
                    rn = r.get("RowName") or r.get("rowName") or r.get("Name") or r.get("name")
                    if rn and rn.startswith("CP_CorruptedPage"):
                        found_pages.append(rn)
            expected = expected_rewards.get(qid, [])
            log(f"    Pages: {found_pages} (expected {expected})")
            if set(found_pages) != set(expected):
                warn(f"    Page mismatch!")
                all_pass = False
        else:
            warn(f"    No reward field found")
            all_pass = False

    # Special check: Q_TheFallenNoble has 3 princes
    q5 = all_rows.get("Q_TheFallenNoble")
    if q5:
        subtasks = q5.get("Subtasks") or q5.get("subtasks") or q5.get("Tasks") or q5.get("tasks")
        if subtasks:
            for s in subtasks:
                s_str = str(s).lower()
                if "kaidon" in s_str and "kaidiin" in s_str and "kaidos" in s_str:
                    log("    Q5 Kill subtask references all 3 princes: PASS")
                    break
            else:
                warn("    Q5 Kill subtask may not reference all 3 princes (Kaidon, Kaidiin, Kaidos)")
                all_pass = False

    log(f"  Chain verification: {'PASS' if all_pass else 'FAIL (see warnings)'}")
    return all_pass

# ===== MAIN =====
def main():
    log("=" * 60)
    log(f"Tale of the Noble — Data Fixes Started (DRY_RUN={DRY_RUN})")
    log("=" * 60)

    if not asset_exists(DT_QUESTS_PATH):
        fail(f"DT_Quests not found at {DT_QUESTS_PATH}")
        return 1

    results = []
    results.append(("Page 10 Reward", fix_page_10_reward()))
    results.append(("Areas Rows", ensure_areas_rows()))
    results.append(("Chain Verify", verify_chain()))

    # Save assets
    log("=" * 60)
    log("Saving assets...")
    log("=" * 60)
    save_asset(DT_QUESTS_PATH)
    save_asset(DT_AREAS_PATH)

    # Summary
    log("=" * 60)
    log("SUMMARY")
    log("=" * 60)
    for name, ok in results:
        log(f"  {name}: {'OK' if ok else 'FAIL/WARN'}")
    log(f"\nReport: {REPORT_FILE}")
    log(f"Backups: {BACKUP_DIR}")

    return 0 if all(r[1] for r in results) else 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        fail(f"Unhandled exception: {e}")
        traceback.print_exc()
        sys.exit(1)