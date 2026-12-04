# A Tale of the Noble — Season 1: Full Player Journey & Implementation Plan

**Status:** Implementation scripts written; awaiting editor verification.
**Target Map:** `/Game/CompleteRPG/Maps/L_MainLevel` (user's "MainLand")
**Default Startup:** `/Game/CompleteRPG/Maps/L_Menu` → player starts in MainLand

---

## Player Journey Overview

### Start
1. Game launches → `L_Menu` → press Play → loads `L_MainLevel`
2. Player spawns at `PlayerStart` (central hub area)
3. Four towns are discoverable via `BP_Area` actors at town signs:
   - **Rowan** (central, appears in Q1 and Q5)
   - **Kharan** (north woods)
   - **Draconia** (forest town, ruins)
   - **Sannis** (border town)

---

## Quest Chain (5 Quests, Strict Order via PrerequisiteGiver)

| # | Quest ID | Giver / Town | Kill Target(s) | Subtasks | Rewards | Unlocks |
|---|----------|--------------|----------------|----------|---------|---------|
| 1 | `Q_MadmansTale` | **Merrow the Mad Soldier** — Town of Rowan | **Kaiidojr**, Lord of Sieges (Siege Camp) | Kill + Speak | XP, Gold, **Pages 01, 02** | Q2 |
| 2 | `Q_TheWolf` | **Huntress Yeva** — Kharan Town | **Druga**, the Dead Walker (ground) + **Flying Wolf** (air) | Kill + Speak | XP, Gold, **Page 03** | Q3 |
| 3 | `Q_RemnantsOfDraconia` | **Elder Aldric** — Forest Town of Draconia | **Drugiin**, the Demon Priest (ruined shrine) | Kill + Speak | XP, Gold, **Pages 04, 05** | Q4 |
| 4 | `Q_TheWarDemon` | **Captain Rhodric** — Sannis | **Raiilor**, King of Draga (War Demon) | Kill + Speak | XP, Gold, **Pages 06, 07** | Q5 |
| 5 | `Q_TheFallenNoble` | **Lady Seraphine** — Town of Rowan | **3 Princes**: Kaidon, Kaidiin, Kaidos (Fallen Nobles) | Kill (count 3) + Speak | XP, Gold, **Pages 08, 09, 10** | — (Finale) |

---

## Detailed Walkthrough

### Quest 1: A Madman's Tale (Rowan → Siege Camp)
1. **Discover Rowan** — walk to town sign → "Area Discovered: Town of Rowan" toast
2. **Talk to Merrow** (NPC_Q1_Merrow_MadSoldier, folder `Tale/QuestGivers`)
   - Dialogue: "Raii Blood-Raven... yes, I know that name. Kaiidojr waits at the Siege Camp..."
   - Accept quest → Quest Log shows: **Defeat Kaiidojr, The Lord Of Sieges** + **Return to Merrow**
3. **Travel to Siege Camp** (northwest of Rowan, near `Sign_SIEGE`)
4. **Fight Kaiidojr** (`Boss_Kaiidojr_LordOfSieges`, `BP_Boss_Kaiidojr`)
   - Siege Lord archetype: heavy armor, AoE slams, summons soldiers
   - Kill → "Quest Updated: Kaiidojr defeated" popup
5. **Return to Merrow** in Rowan
   - Complete → XP + Gold + **Corrupted Page I & II** added to inventory
   - Quest complete → **Q_TheWolf** unlocked (Yeva now available)

### Quest 2: The Wolf (Kharan → Northern Woods)
1. **Discover Kharan** → "Area Discovered: Kharan Town"
2. **Talk to Yeva** (NPC_Q2_HuntressYeva)
   - "A beast that should have stayed buried: Druga, the Dead Walker..."
   - Accept → **Defeat Druga** + **Return to Yeva**
3. **Enter Northern Woods** (north of Kharan)
4. **Two-part encounter:**
   - **Ground Druga** (`Boss_Druga_TheDeadWalker`, `BP_Boss_Druga`) — melee, summons spectral wolves
   - **Flying Wolf** (`Wolf_Flying_Druga_Q2`, `BP_Wolf_Flying`) — aerial strafes, dive bombs, patrol route `AirPatrol_Druga_1/2/3`
   - **Tactic:** Ranged attacks / spells for flying wolf; dodge dive bombs; ground Druga enrages when flying wolf falls
5. **Kill both** → Quest updates for each
6. **Return to Yeva** → XP + Gold + **Corrupted Page III** → **Q_RemnantsOfDraconia** unlocked

### Quest 3: Remnants of Draconia (Draconia → Ruined Shrine)
1. **Discover Draconia** → "Area Discovered: Forest Town of Draconia"
2. **Talk to Aldric** (NPC_Q3_ElderAldric)
   - "Drugiin gathers the remnants... wake what sleeps beneath..."
   - Accept → **Defeat Drugiin** + **Return to Aldric**
3. **Travel to Ruined Shrine** (beneath Draconia, cavern entrance)
4. **Fight Drugiin** (`Boss_Drugiin_TheDemonPriest`, `BP_Boss_Drugiin`)
   - Caster/priest: dark rituals, AoE corruption, minion summons
   - Phase 2 at 50% HP: transforms, gains flight briefly
5. **Kill** → Return to Aldric → XP + Gold + **Pages IV, V** → **Q_TheWarDemon** unlocked

### Quest 4: The War Demon (Sannis → Border Camp)
1. **Discover Sannis** → "Area Discovered: Sannis"
2. **Talk to Rhodric** (NPC_Q4_CaptainRhodric)
   - "Raiilor, King of Draga... if the king falls, his army will scatter."
   - Accept → **Defeat Raiilor** + **Return to Rhodric**
3. **Travel to Border Camp** (Sannis outskirts)
4. **Fight Raiilor** (`Boss_Raiilor_KingOfDraga`, `BP_Boss_Raiilor`)
   - War Demon: massive greatsword, fire AoEs, command aura buffs nearby soldiers
   - 2 `BP_Soldier_Royal` elites fight alongside him
5. **Kill** → Return to Rhodric → XP + Gold + **Pages VI, VII** → **Q_TheFallenNoble** unlocked

### Quest 5: The Fallen Noble (Rowan → Noble Estate)
1. **Return to Rowan** (already discovered)
2. **Talk to Seraphine** (NPC_Q5_LadySeraphine, distinct from Merrow)
   - "My brothers... given themselves to the Darkness. They must be stopped."
   - Accept → **Defeat the Fallen Noble Princes: Kaidon, Kaidiin & Kaidos** (3 kills) + **Return to Seraphine**
3. **Travel to Noble Estate** (Rowan district, separate area from Q1)
4. **Three-boss arena** (spawned together, shared HP pool mechanics optional):
   - **Kaidon** (`Boss_Kaidon_FallenPrince`) — eldest, greatsword, shield, tank
   - **Kaidiin** (`Boss_Kaidiin_FallenPrince`) — middle, dual blades, speed, stealth
   - **Kaidos** (`Boss_Kaidos_FallenPrince`) — youngest, dark magic, ranged
   - **Shared mechanic:** When one falls, remaining gain power (enrage)
   - **Kill counter must reach 3/3** in Kill subtask
5. **Kill all three** → Return to Seraphine → XP + Gold + **Pages VIII, IX, X** → **Season 1 Complete**

---

## Corrupted Pages (10 Total, Placeholder Text)

| Page | Quest | Lore Hook (Placeholder) |
|------|-------|-------------------------|
| 01 | Q1 | "Before the kingdoms had names, there was only the Darkness..." |
| 02 | Q1 | "Kaiidojr heard the whisper first, in the smoke of a burning siege..." |
| 03 | Q2 | "The Darkness cannot walk, so it borrows the dead. Druga rose..." |
| 04 | Q3 | "In Draconia the priests sang to dragons that no longer answered..." |
| 05 | Q3 | "The shrine beneath Draconia is not a shrine but a seal..." |
| 06 | Q4 | "Raiilor, King of Draga, swore he would never kneel..." |
| 07 | Q4 | "Wherever Draga marched, the Darkness followed in the shadow..." |
| 08 | Q5 | "The noble house of Rowan kept the oldest secret..." |
| 09 | Q5 | "Kaidon, Kaidiin and Kaidos were taught to guard the door..." |
| 10 | Q5 | "The Darkness is not defeated, only scattered into pages..." |

**Final text swap:** See `.opencode/Corrupted_Pages_Source.md` §"How to swap in the final story text"

---

## Town Anchor Mapping (VERIFY IN EDITOR)

The scripts discover anchors at runtime. Expected mapping in `L_MainLevel`:

| Town | Likely Anchor | Notes |
|------|---------------|-------|
| Rowan | `TargetPoint2` or `TargetPoint3` | Central hub; Q1 + Q5 givers here |
| Kharan | `TargetPoint4` or `TargetPoint5` | North woods; Q2 giver + flying wolf |
| Draconia | `TargetPoint6` | Forest/ruins; Q3 giver + shrine |
| Sannis | `TargetPoint7` | Border; Q4 giver + camp |

**Check `level_population_report.txt` after running `02_populate_level.py`** — it logs exactly which anchor was mapped to which town. If wrong, adjust the spawn offsets in the script and re-run.

---

## Asset Inventory (Existing, No Fab Install Needed)

### Player
- `BP_RaiiBloodRaven` — Blood-Raven / Errant Knight identity (retargeted knight mesh)

### Quest Givers (5)
- `BP_TaleQuestGiver` × 5 instances with distinct `QuestRow` + `PrerequisiteGiver` chain

### Bosses (7)
| Boss | BP Class | Visual Theme |
|------|----------|--------------|
| Kaiidojr | `BP_Boss_Kaiidojr` | Siege Lord — heavy armor, banners |
| Druga | `BP_Boss_Druga` | Dead Walker — spectral, undead |
| Drugiin | `BP_Boss_Drugiin` | Demon Priest — robes, dark magic |
| Raiilor | `BP_Boss_Raiilor` | War Demon — massive, fire, greatsword |
| Kaidon | `BP_Boss_Kaidon` | Fallen Prince — tank, shield, greatsword |
| Kaidiin | `BP_Boss_Kaidiin` | Fallen Prince — dual blades, stealth |
| Kaidos | `BP_Boss_Kaidos` | Fallen Prince — dark magic, ranged |

**All 7 carry labelled Fab slots:** `Dark Knight`, `Knight_Gold_Black_Brown`, `SKM_Assassin_Skin1..4` (deferred)

### Soldiers (2 types + skins)
- `BP_Soldier_Siege` / `BP_Soldier_Siege_Skin3` — Kaiidojr's forces
- `BP_Soldier_Royal` / `BP_Soldier_Royal_Skin4` — Raiilor's / Princes' forces

### Flying Wolf (New)
- `BP_Wolf_Flying` (duplicated from `BP_FlyingPawn` + werewolf mesh/anim)
- Spawned at Kharan +400cm with 3 air patrol points

### Areas (4)
- `BP_Area` × 4 at town signs → `DT_Areas` rows: `Area_Rowan`, `Area_Kharan`, `Area_Draconia`, `Area_Sannis`

---

## Verification Checklist (Post-Implementation)

After running all scripts and completing MANUAL STEPS, verify in editor:

### Data Tables
- [ ] `DT_Quests` has 5 Tale rows with correct `nextQuest` chain
- [ ] `Q_TheFallenNoble` rewards include `CP_CorruptedPage_10` (was missing)
- [ ] `DT_Areas` has 4 rows: `Area_Rowan`, `Area_Kharan`, `Area_Draconia`, `Area_Sannis`
- [ ] `DT_Items` / `DT_BpoksInfo` have all 10 `CP_CorruptedPage_01..10`
- [ ] `DT_DialogueInfo` has `Tale_*` rows for all 5 givers (185 total)

### Level (`L_MainLevel`)
- [ ] 5 `BP_TaleQuestGiver` actors in `Tale/QuestGivers` folder
- [ ] 7 boss actors in `Tale/Bosses` (Kaiidojr, Druga, Drugiin, Raiilor, Kaidon, Kaidiin, Kaidos)
- [ ] 2+ soldier actors in `Tale/Soldiers`
- [ ] 4 `BP_Area` actors in `Tale/Areas` at town signs
- [ ] Flying wolf `Wolf_Flying_Druga_Q2` at Kharan (+400cm Z)
- [ ] 3 air patrol points `AirPatrol_Druga_1/2/3` in `Tale/Bosses/Air/Patrol`
- [ ] 3 ground wolves in `Tale/Bosses/Wolves` (ambient only)

### Blueprint Configuration
- [ ] Each giver: `QuestRow` = correct quest row handle
- [ ] Each giver: `PrerequisiteGiver` = previous giver actor (Q1 = None)
- [ ] Each giver: boss array = correct boss actor(s) (Q5 = all 3 princes)
- [ ] `BP_Wolf_Flying`: mesh = `SK_Werewolf_Full1`, AnimBP = `ABP_Retarget_Werewolf`, Material = `M_Werewolf_Body_Skin1`, MovementMode = Flying, GravityScale = 0
- [ ] Air patrol wired in `BP_Wolf_Flying` or AIController
- [ ] All boss BPs have `OnDeath` → `AC_QuestsHandler.UpdateQuestProgress` (via `BP_Warrior_AI` parent)

### PIE Smoke Test
- [ ] Launch from `L_Menu` → loads `L_MainLevel` cleanly
- [ ] No blocking compile errors (check `BPL_DataTableSlotInfo.GetCharacterInfo` warning)
- [ ] Area discovery toasts fire at all 4 towns
- [ ] Quest chain completes Q1→Q5 with correct page rewards
- [ ] Q2 flying wolf engages (flies, strafes, dive bombs)
- [ ] Q5 counts 3 prince kills correctly
- [ ] Corrupted Pages 01–10 all obtainable

---

## Known Gaps / Follow-ups

1. **Page 10 text** — placeholder; swap when final document arrives
2. **All-pages completion hook** — not implemented; could add inventory check on Q5 completion
3. **Quest state persistence** — `NPC QuestState` not saved by save system
4. **Fab assets** — only labelled slots; install later for final visuals
5. **Compile warning** — `BPL_DataTableSlotInfo.GetCharacterInfo` (`S_CreatureInfo` vs `S_CharacterInfoStat`) — fix if blocking

---

## File References

| File | Purpose |
|------|---------|
| `.opencode/A_TALE_OF_THE_NOBLE_PLAN.md` | Original implementation plan |
| `.opencode/Corrupted_Pages_Source.md` | Page text source of truth + swap procedure |
| `.opencode/TALE_LEVEL_AND_AREAS_RUNBOOK.md` | Detailed level population steps |
| `.opencode/TALE_DATA_FIX_RUNBOOK.md` | Data fix procedures |
| `.opencode/QA_A_TALE_OF_THE_NOBLE.md` | QA test script (blocked until editor) |
| `Scripts/TaleOfTheNoble/01_data_fixes.py` | Data table fixes |
| `Scripts/TaleOfTheNoble/02_populate_level.py` | Level population |
| `Scripts/TaleOfTheNoble/03_flying_wolf.py` | Flying wolf enemy |
| `Scripts/TaleOfTheNoble/run_all.py` | Master runner |
| `Scripts/TaleOfTheNoble/README.md` | This workflow guide |