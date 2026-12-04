# Tale of the Noble — Season 1 Implementation Scripts

Unreal Python scripts to implement the full "A Tale of the Noble" Season 1 quest chain in the Complete RPG project.

## Quick Start

1. **Open the project in Unreal Editor 5.9**
   - `D:\EpicVault\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe "H:\New folder\Rpg Project\CompleteRPG\CompleteRPG.uproject"`

2. **Enable Python Plugin** (if not already)
   - Edit → Plugins → Search "Python" → Enable "Python Editor Script Plugin"
   - Restart editor if prompted

3. **Run the master script**
   - In editor: Tools → Execute Python Script → Select `Scripts/TaleOfTheNoble/run_all.py`
   - Or in Output Log console: `py "H:/New folder/Rpg Project/CompleteRPG/Scripts/TaleOfTheNoble/run_all.py"`

4. **Watch the Output Log** for progress and MANUAL STEPS

## Scripts Overview

| Script | Purpose | Key Outputs |
|--------|---------|-------------|
| `01_data_fixes.py` | Fix `DT_Quests` reward (add page 10), create `DT_Areas` rows, verify 5-quest chain | `Saved/TaleOfTheNoble/data_fix_report.txt` |
| `02_populate_level.py` | Spawn 5 NPCs, 7 bosses, 2 soldiers, 4 `BP_Area` actors in `L_MainLevel` using town anchors | `Saved/TaleOfTheNoble/level_population_report.txt` |
| `03_flying_wolf.py` | Create `BP_Wolf_Flying` (werewolf mesh + flying pawn), spawn at Kharan + air patrol points, spawn 3 ground wolves | `Saved/TaleOfTheNoble/flying_wolf_report.txt` |
| `run_all.py` | Master runner — executes all three in order | `Saved/TaleOfTheNoble/run_all_report.txt` |

## Reports Location

All reports go to: `Saved/TaleOfTheNoble/`
- `data_fix_report.txt`
- `level_population_report.txt`
- `flying_wolf_report.txt`
- `run_all_report.txt`
- Backups: `DT_Quests_Q_TheFallenNoble_backup_*.json`, `DT_Areas_backup_*.json`

## What You Must Do Manually (Python Limitations)

**After running the scripts, complete these in the editor:**

### From `03_flying_wolf.py` (highest priority):
1. Open `BP_Wolf_Flying` (`/Game/MyGame/Quests/Bosses/BP_Wolf_Flying`)
2. Verify **SkeletalMeshComponent** → Skeletal Mesh = `SK_Werewolf_Full1`
3. Verify **AnimBP** = `ABP_Retarget_Werewolf`
4. Verify **Material** = `M_Werewolf_Body_Skin1`
5. Verify **CharacterMovementComponent** → MovementMode = `Flying`, GravityScale = `0`, MaxFlySpeed = `1200`
6. Verify **CapsuleComponent** → HalfHeight = `120`, Radius = `60`
7. **Compile & Save**
8. Wire **air patrol**: In the BP or AIController, set patrol route to `AirPatrol_Druga_1/2/3` (created by script)

### From `02_populate_level.py`:
1. Check **anchor → town mapping** in `level_population_report.txt` — the script guesses which TargetPoint is which town; verify each NPC/boss is at the correct town
2. Verify **property sets** on each `BP_TaleQuestGiver`:
   - `QuestRow` → correct quest (`Q_MadmansTale`, `Q_TheWolf`, etc.)
   - `PrerequisiteGiver` → previous giver actor
   - `Bosses`/`BossArray` → correct boss actor(s) (Q5 needs all 3 princes)
3. Verify `BP_Area` actors at each town sign have correct `AreaRow` and discovery enabled

### General:
- Ensure all boss BPs have `OnDeath` event that calls `AC_QuestsHandler.UpdateQuestProgress` (should already be in `BP_Warrior_AI` parent)
- Verify `DT_Quests` `nextQuest` handles chain: Q1→Q2→Q3→Q4→Q5
- Save all modified assets

## Player Journey (What to Test in PIE)

| Quest | Giver / Town | Kill Target(s) | Pages | Prereq |
|-------|--------------|----------------|-------|--------|
| Q1: A Madman's Tale | Merrow / Rowan | Kaiidojr (Siege Lord) | 01, 02 | — |
| Q2: The Wolf | Huntress Yeva / Kharan | Druga (Dead Walker) + **Flying Wolf** | 03 | Q1 |
| Q3: Remnants of Draconia | Elder Aldric / Draconia | Drugiin (Demon Priest) | 04, 05 | Q2 |
| Q4: The War Demon | Captain Rhodric / Sannis | Raiilor (King of Draga) | 06, 07 | Q3 |
| Q5: The Fallen Noble | Lady Seraphine / Rowan | **3 Princes**: Kaidon, Kaidiin, Kaidos | 08, 09, 10 | Q4 |

**Test flow:**
1. Start PIE → Player spawns at `PlayerStart` in `L_MainLevel`
2. Discover towns: walk to each → area discovery toast should fire (4 towns)
3. Talk to Merrow (Rowan) → Accept Q1
4. Fight Kaiidojr → Kill → Return to Merrow → Complete → Pages 01,02 granted
5. Talk to Yeva (Kharan) → Accept Q2
6. Fight **ground Druga** + **flying wolf** → Kill both → Return → Page 03
7. Continue chain through Aldric → Rhodric → Seraphine
8. Final: Kill all 3 princes (counter must reach 3/3) → Return → Pages 08,09,10

## Prerequisites

- Unreal Engine 5.9 installed (`D:\EpicVault\UE_5.9\...`)
- Project opens without compile errors
- Python Editor Script Plugin enabled
- `L_MainLevel` (`/Game/CompleteRPG/Maps/L_MainLevel`) exists with `TargetPoint2..7` and `BP_MapTargetPoint` actors

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `ModuleNotFoundError: unreal` | Enable Python Editor Script Plugin, restart editor |
| `EditorAssetLibrary` not found | Run script **inside** the editor (Tools → Execute Python Script), not command line |
| "Asset not found" for BP paths | Verify asset paths in Content Browser; adjust script constants if your project uses different paths |
| Scripts say "DRY_RUN" but nothing happens | Edit each script, set `DRY_RUN = False` at top |
| Town anchors not found | Check `level_population_report.txt` for discovered anchors; manually note which TargetPoint = which town, then adjust spawn offsets in `02_populate_level.py` |
| Flying wolf falls / doesn't fly | Complete MANUAL STEPS for `BP_Wolf_Flying` (MovementMode=Flying, GravityScale=0) |
| Quest doesn't advance on kill | Check boss BP has `OnDeath` → `AC_QuestsHandler.UpdateQuestProgress`; verify `BP_TaleQuestGiver` boss array has correct actor refs |

## Rollback

If something breaks:
1. Restore data tables from backups in `Saved/TaleOfTheNoble/*_backup_*.json` (use `DataTableFunctionLibrary.fill_data_table_from_json_string`)
2. Delete spawned actors in level (filter by folder `Tale/`)
3. Delete `BP_Wolf_Flying` if created
4. `git checkout -- Content/` for any unintended asset changes

## File Structure

```
Scripts/TaleOfTheNoble/
├── run_all.py              # Master runner
├── 01_data_fixes.py        # Data table fixes
├── 02_populate_level.py    # Level population
├── 03_flying_wolf.py       # Flying wolf enemy
└── README.md               # This file
```

## Related Documentation

- `.opencode/A_TALE_OF_THE_NOBLE_PLAN.md` — Full implementation plan
- `.opencode/Corrupted_Pages_Source.md` — Page text placeholder source of truth
- `.opencode/QA_A_TALE_OF_THE_NOBLE.md` — QA test script (blocked until editor connected)
- `.opencode/TALE_FULL_IMPLEMENTATION.md` — Complete player journey design (generated)
- `.opencode/agent.md` / `.opencode/index.md` — Quest system reference with Tale content map