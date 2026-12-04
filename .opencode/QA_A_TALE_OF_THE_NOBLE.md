# QA / Test Plan — A Tale of the Noble — Season 1

**Status:** 🛑 **NOT EXECUTED — BLOCKED.** Unreal MCP is not connected in the QA session.
**Owner:** `tale-qa` (WS-D — read-only audit; no assets were loaded, edited or saved while authoring this document).
**Execution owner:** the main agent / integrator — the only agent permitted to load a level and start PIE (see plan §4).
**Scope:** static cross-reference audit + step-by-step PIE smoke-test script covering acceptance criteria **AC1–AC7** in `.opencode/A_TALE_OF_THE_NOBLE_PLAN.md`.
**References:**
- `.opencode/A_TALE_OF_THE_NOBLE_PLAN.md` — implementation plan and AC list
- `.opencode/Corrupted_Pages_Source.md` — page rows + placeholder-text swap path
- `.opencode/agent.md` / `.opencode/index.md` — asset index and quest-system spec

> ⚠️ **This is a test script, not a test report.** No PIE session was started, no map was loaded, and no `.uasset` / `.umap` was touched while writing it. In this session `search({namespace:"unreal-mcp"})` and `list_mcp_resources()` both return **empty**, so **this plan cannot be run until a live UE 5.9 editor is connected over Unreal MCP at `http://127.0.0.1:8000/mcp`**. Every **Pass / Fail** cell below is deliberately blank and must be filled in during a real run.

---

## 1. KNOWN BLOCKERS / current gaps (read before running)

These are **verified from saved files**, not guesses. They will cause specific tests to fail or be unrunnable; do not start PIE until the required actions are taken.

| ID | Verified gap | Impact on tests | Required action before run |
| --- | --- | --- | --- |
| **B1** | Unreal MCP disconnected in QA session (`search` + `list_mcp_resources` empty). | **All MCP and PIE tests (T0–T6) are blocked.** | Connect live editor/MCP; re-run pre-flight §2.1. |
| **B2** | `CP_CorruptedPage_10` exists in `DT_Items` and `DT_BpoksInfo` but is **MISSING from `DT_Quests`** reward arrays. | AC1 / AC2 reward cross-check (T1.6, T2.6, T5.7) will FAIL; Q5 grants only 08–09. | Add `CP_CorruptedPage_10` to `Q_TheFallenNoble` reward list (main agent). |
| **B3** | Saved `L_MadmansTale.umap` contains only **1 giver** (`NPC_Q1_Merrow_MadSoldier`), **1 boss** (`Boss_Kaiidojr_LordOfSieges`), **2 soldiers**, **4 TextRenderActor signs**, navmesh, `PlayerStart`, `TriggerBox_0`. Plan's "5 NPCs / 7 bosses / 4 soldiers" is **not true in the saved map**. | AC3 boss/soldier in-level check and AC5 chain run (T3.6, T5.5, T5.7) blocked/FAIL. | Place the other 4 givers + 6 bosses (and remaining soldiers) in the level, save, then run. |
| **B4** | No `Area_Rowan`, `Area_Kharan`, `Area_Draconia`, `Area_Sannis` rows in `DT_Areas`; no `BP_Area` actors in the level. | AC4 area discovery (T4.1, T4.2) will FAIL. | Add area rows + place `BP_Area` actors at the 4 town signs (WS-C follow-up). |
| **B5** | Compile warning: `BPL_DataTableSlotInfo.GetCharacterInfo` — incompatible output type `S_CreatureInfo` vs `S_CharacterInfoStat`. **Unfixed.** | AC6 "no blocking compile errors" (T6.1–T6.2) at risk. | Fix function signature/return struct, recompile; if non-blocking, document as accepted warning. |
| **B6** | ~~Player/boss/soldier BPs uncommitted~~ — **RESOLVED**: saved and committed in `ec80fde`. | None; kept for traceability only. | Verify `git status` is clean for touched assets (T3.7). |
| **B7** | All 10 corrupted-page `bookText` values are **placeholder** text (final story doc not supplied). | AC2 "placeholder + swap path" is expected PASS; final story text is intentionally out of scope. | Replace text later via `.opencode/Corrupted_Pages_Source.md` §"How to swap in the final story text". |
| **B8** | No "all 10 pages" completion hook; NPC `QuestState` is not persisted by the save system. | Any persistence / all-pages-hook check is out of scope and will FAIL if asserted. | Track as follow-up; do not assert in this script. |
| **B9** | Fab assets (Dark Knight, Errant Knight A, `SKM_Assassin_Skin1..4`, female NPC clothes) are **not installed**; only labelled slots exist. | AC3 Fab-slot check is PASS for *labels only*, not for installed meshes. | Verify labels; defer actual swaps to a later Fab install. |

**Acceptance verdict rule:** the run is **FAIL** overall if any of AC2, AC5 or AC6 fails. AC1/AC3/AC4 may be recorded as **PARTIAL** only when the cause is explicitly one of B2–B4 and a follow-up ticket is opened.

---

## 2. Pre-flight setup (complete before T0)

### 2.1 Prove the editor/MCP is live — **STOP if empty**

```js
// execute()
const toolsFound = await search({ namespace: "unreal-mcp" });          // must be NON-empty
const resources  = await tools.opencode.list_mcp_resources();          // must be NON-empty
```
- If either is empty → **do not proceed**; record `BLOCKED` in the results matrix and stop.
- Discover non-listed toolsets before use: `describe_toolsets`, then `describe_tools`.
- All MCP calls in this script go through `execute` → `tools["unreal-mcp"]...`.
- Python fallback: call `...PythonScriptingTools.read_me()` **before** `execute_python`, and inspect `call_tool(name, **args)` results (they may be a bare value, not a `.get()` object).

### 2.2 Editor / content state

1. Open the project `H:\New folder\Rpg Project\CompleteRPG` in **UE 5.9**.
2. Confirm the working map is `/Game/MyGame/Maps/L_MadmansTale` (`EditorToolset.LevelToolset.GetCurrentLevel`); **do not** load another level while WS-C edits are pending.
3. Confirm all touched BPs are compiled and saved (`BlueprintToolsets.BlueprintToolset.CompileBlueprint`, `EditorToolset.AssetToolset.SaveAsset`). Player/boss/soldier changes are already committed in `ec80fde` (B6 resolved); verify with `git status --short`.
4. Back up or note the current saved state. This QA agent is **read-only** and will not modify assets.
5. Open **Output Log** (`Window → Developer Tools → Output Log`), clear it, and set verbosity so `Error`, `Warning`, `LogBlueprint` and `LogQuest` lines are visible.
6. Open the **Content Browser** filtered to `/Game/CompleteRPG/Blueprints/Information/` and `/Game/MyGame/` for quick visual confirmation.

### 2.3 Console commands used in this script

Open the in-game console with `~` during PIE. Useful commands:

| Command | Purpose |
| --- | --- |
| `log LogQuest Verbose` | Surface quest-progress / reward messages |
| `log LogBlueprint Verbose` | Surface Blueprint runtime errors |
| `stat game` | Confirm PIE tick / frame health while fighting |
| `Shot` / `HighResShot 1920x1080` | Capture evidence screenshots |
| `Exit` / `Quit` | Stop PIE at the end of each run |

---

## 3. Where to capture logs and errors

| Source | Location / how | What to save |
| --- | --- | --- |
| Output Log | Window → Developer Tools → Output Log | Copy all lines containing `Error`, `Warning`, `Blueprint Runtime Error`, `LogQuest` into the evidence file |
| Runtime log file | `CompleteRPG/Saved/Logs/CompleteRPG.log` | Attach the full log for the PIE session (note the timestamp) |
| Crash logs | `CompleteRPG/Saved/Crashes/` | Attach newest folder if PIE crashes |
| Screenshots | `CompleteRPG/Saved/Screenshots/Windows/` (from `Shot`) | Quest log, kill/progress popup, reward popup, area-discovery toast |
| MCP tool output | `execute()` return objects | Save `GetRows` / `ListRows` JSON to `.opencode/qa_evidence/` as plain text (QA creates text only) |
| Compile results | Output Log + `CompileBlueprint` return | Record any `S_CreatureInfo` / `S_CharacterInfoStat` warning verbatim (B5) |

**Naming convention:** `.opencode/qa_evidence/<YYYYMMDD>_<TestID>_<PASS|FAIL|BLOCKED>.txt` plus matching `.png` screenshots.

---

## 4. Test script

Mark each row with **⬜ PASS / ⬜ FAIL / ⛔ BLOCKED** and paste the evidence path. Quest data table path uses the full object reference form required by the MCP (plan §4).

### T0 — Environment & data-table reachability (pre-condition for AC1–AC7)

| # | Action (MCP / console) | Expected result | Pass / Fail | Evidence |
| --- | --- | --- | --- | --- |
| 0.1 | `search({namespace:"unreal-mcp"})`; `list_mcp_resources()` | Both non-empty; `EditorToolset.DataTableToolset`, `AssetToolset`, `LevelToolset`, `ObjectToolset`, `BlueprintToolset` and `PythonScriptingTools` discoverable | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 0.2 | `EditorToolset.LevelToolset.GetCurrentLevel()` | Returns `/Game/MyGame/Maps/L_MadmansTale` | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 0.3 | `DataTableToolset.GetSchema` on `/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests`, `.../Items/DT_Items.DT_Items`, `.../BooksInfo/DT_BpoksInfo.DT_BpoksInfo`, `.../Area/DT_Areas.DT_Areas`, `.../DialogueInfo/Structures/DT_DialogueInfo.DT_DialogueInfo` | All five schemas return without error | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |

---

### T1 — AC1: five quests, ordered, Kill + Speak, page/XP/gold rewards

| # | Action (MCP / console) | Expected result | Pass / Fail | Evidence |
| --- | --- | --- | --- | --- |
| 1.1 | `DataTableToolset.ListRows` on `DT_Quests.DT_Quests` | Exactly these 5 Tale rows present: `Q_MadmansTale`, `Q_TheWolf`, `Q_RemnantsOfDraconia`, `Q_TheWarDemon`, `Q_TheFallenNoble` (other non-Tale rows allowed) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 1.2 | `GetRows` for the 5 rows; read description / subtask / reward fields | Descriptions localized (non-empty `NSLOCTEXT`), each quest has exactly **2 subtasks** | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 1.3 | For each quest, inspect subtask types against `/Game/CompleteRPG/Blueprints/Information/Tasks/DT_TaskInformation.DT_TaskInformation` | One **Kill** + one **Speak/Talk** subtask per quest; Kill target handle resolves to the matching boss (T1.4) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 1.4 | Cross-check Kill targets | `Q_MadmansTale`→`BP_Boss_Kaiidojr`; `Q_TheWolf`→`BP_Boss_Druga`; `Q_RemnantsOfDraconia`→`BP_Boss_Drugiin`; `Q_TheWarDemon`→`BP_Boss_Raiilor`; `Q_TheFallenNoble`→`BP_Boss_Kaidon`, `BP_Boss_Kaidiin`, `BP_Boss_Kaidos` (count 3 — see T5.5) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 1.5 | Inspect reward arrays | Every quest: XP > 0, gold > 0, and page items: Q1→`CP_CorruptedPage_01,02`; Q2→`03`; Q3→`04,05`; Q4→`06,07`; Q5→`08,09,10` | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 1.6 | Specifically check Q5 for `CP_CorruptedPage_10` | **Expected FAIL (B2)** if page 10 is still absent from `DT_Quests` | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 1.7 | Read `nextQuest.Quest` handles on all 5 rows | Q1→Q2→Q3→Q4→Q5; Q5 empty/final. Note: NPC `PrerequisiteGiver` remains authoritative | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |

---

### T2 — AC2: ten corrupted-page items/books + documented swap path

| # | Action (MCP / console) | Expected result | Pass / Fail | Evidence |
| --- | --- | --- | --- | --- |
| 2.1 | `ListRows` on `DT_Items.DT_Items` | `CP_CorruptedPage_01` … `CP_CorruptedPage_10` all present (10 rows) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 2.2 | `ListRows` on `DT_BpoksInfo.DT_BpoksInfo` | `CP_CorruptedPage_01` … `CP_CorruptedPage_10` all present (10 rows) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 2.3 | `GetRows` on `DT_BpoksInfo`; read `bookText` | Each row uses `NSLOCTEXT("TaleOfTheNoble", "<RowID>_Text", "...")` and carries the literal suffix `[Placeholder - final page text pending from the Corrupted Pages document]` (B7 — expected) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 2.4 | `GetRows` on `DT_Items`; read `bookInfo` and `picture` per page row | `bookInfo` points at the matching `DT_BpoksInfo` row; `picture` = `/Game/CompleteRPG/UI/Textures/Glossary/Books/T_Book_2` | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 2.5 | Read `.opencode/Corrupted_Pages_Source.md` | Contains all 10 row IDs with placeholder text, reward mapping (01–02, 03, 04–05, 06–07, 08–09–10), and the 6-step `SetRows` + `SaveAsset` swap procedure | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 2.6 | Cross-reference page 10 in `DT_Quests` | **Expected FAIL (B2)** — page 10 absent from Q5 rewards | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |

---

### T3 — AC3: Blood-Raven identity, 7 bosses + 2 soldiers distinct, labelled Fab slots

| # | Action (MCP / console) | Expected result | Pass / Fail | Evidence |
| --- | --- | --- | --- | --- |
| 3.1 | `EditorToolset.AssetToolset.FindAssets` for `BP_RaiiBloodRaven`; `BlueprintToolset.Read` on it | BP exists; display name / label reads "Raii Blood-Raven" (Errant Knight identity); confirm and record its exact asset path (verified state gives the name only) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 3.2 | PIE → possess the player; `Shot` | On-screen pawn is the Blood-Raven humanoid mesh, not the old generic `BP_MyPlayerCharacter` look | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 3.3 | `AssetToolset.Exists` / `Read` on `/Game/MyGame/Quests/Bosses/` BPs: `BP_Boss_Kaiidojr`, `BP_Boss_Druga`, `BP_Boss_Drugiin`, `BP_Boss_Raiilor`, `BP_Boss_Kaidon`, `BP_Boss_Kaidiin`, `BP_Boss_Kaidos` | All 7 exist; each has a distinct mesh/material/scale; Kaiidojr reads as siege lord; Kaidon/Kaidiin/Kaidos share a family look | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 3.4 | `Read` the same 7 BPs for the Fab-slot variable/note | Each carries a clearly labelled slot for `Dark Knight` / `Knight_Gold_Black_Brown` / `SKM_Assassin_Skin1..4` (B9: labels only, no install) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 3.5 | `Read` `/Game/MyGame/Quests/Bosses/BP_Soldier_Siege`, `BP_Soldier_Royal` and skin variants | Both soldier types exist and are visually distinct from bosses and from each other; skin variants labelled | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 3.6 | In PIE, `GetActorsByType` for boss and soldier classes in `L_MadmansTale` | **Expected FAIL/PARTIAL (B3)** — saved map has only 1 boss (Kaiidojr) and 2 soldiers; 6 bosses are not placed | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 3.7 | `git status --short` for the touched BPs | **Expected PASS (B6 resolved in `ec80fde`)** — no modified `.uasset`/`.umap` tracked | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |

---

### T4 — AC4: four discoverable areas + dialogue rows for all five givers

| # | Action (MCP / console) | Expected result | Pass / Fail | Evidence |
| --- | --- | --- | --- | --- |
| 4.1 | `DataTableToolset.ListRows` on `/Game/CompleteRPG/Blueprints/Information/Area/DT_Areas.DT_Areas` | Rows `Area_Rowan`, `Area_Kharan`, `Area_Draconia`, `Area_Sannis` exist with discovery enabled — **expected FAIL (B4)** | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 4.2 | In level, `GetActorsByType` for `BP_Area`; inspect transforms | 4 `BP_Area` actors placed at the 4 `TextRenderActor` town signs — **expected FAIL (B4)** | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 4.3 | `ListRows` on `DT_DialogueInfo.DT_DialogueInfo`, filter `Tale_*` | 185 `Tale_*` rows total: Merrow 20, Yeva 18, Aldric 18, Rhodric 18, Seraphine 18, Blackstone Q1–Q5 93. All **five givers** covered | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 4.4 | Spot-check `GetRows` for a sample of each giver prefix (e.g. `Tale_Merrow*`, `Tale_Yeva*`, `Tale_Aldric*`, `Tale_Rhodric*`, `Tale_Seraphine*`) — confirm exact prefixes via `ListRows` | Rows exist and carry offer/progress/return/complete-style text for the giver | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 4.5 | PIE → walk to a town sign | Area-discovery toast / map marker appears — **blocked by B4** | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |

---

### T5 — AC5: kill advances, return completes + unlocks next, final quest counts 3 princes

Static part can run with MCP; runtime part requires B3 to be resolved (all givers/bosses placed).

| # | Action (MCP / console) | Expected result | Pass / Fail | Evidence |
| --- | --- | --- | --- | --- |
| 5.1 | `BlueprintToolset.Read` on `BP_TaleQuestGiver` | `BeginPlay` binds boss `OnDeath`; 5 states (locked/offer/progress/return/complete); `PrerequisiteGiver` gating; quest-log integration via `AC_QuestsHandler` | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 5.2 | PIE on `L_MadmansTale` → interact with `NPC_Q1_Merrow_MadSoldier`, accept `Q_MadmansTale`; open quest log (`WB_QuestsInfo`) | Quest active with one Kill and one Speak subtask visible | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 5.3 | Fight and kill `Boss_Kaiidojr_LordOfSieges` | `OnDeath` broadcasts; Kill subtask flips to complete; progress popup/log line appears (`log LogQuest Verbose`) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 5.4 | Return to Merrow, complete the Speak subtask | Quest completes; XP + gold granted; `CP_CorruptedPage_01` and `_02` added to inventory; next quest unlocked | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 5.5 | Accept `Q_TheWolf` → kill Druga → return to Yeva; then repeat for Aldric/Drugiin, Rhodric/Raiilor | Each kill advances its quest and each return completes it and unlocks the next; pages 03, 04–05, 06–07 granted — **BLOCKED by B3** (4 givers + 6 bosses not placed) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 5.6 | `GetRows` on `Q_TheFallenNoble`; inspect its Kill subtask / `DT_TaskInformation` entry | Kill subtask references **all three princes** (`BP_Boss_Kaidon`, `BP_Boss_Kaidiin`, `BP_Boss_Kaidos`) with required count 3 (not a single boss) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 5.7 | PIE (after B3 fixed) → kill Kaidon, Kaidiin, Kaidos, return to Seraphine | Kill counter reaches 3/3; completion grants pages 08, 09, **10** — note page 10 currently fails via B2 | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 5.8 | Verify gating: try to accept a later quest before finishing earlier ones | `PrerequisiteGiver` blocks early acceptance; `nextQuest` handles agree with NPC gating | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 5.9 | Quit PIE, reload level, inspect quest state | **Expected FAIL (B8)** — NPC `QuestState` not persisted by save system; record as known gap, not a regression | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |

---

### T6 — AC6: PIE starts without blocking compile errors; script executed and results recorded

| # | Action (MCP / console) | Expected result | Pass / Fail | Evidence |
| --- | --- | --- | --- | --- |
| 6.1 | `BlueprintToolset.CompileBlueprint` on `/Game/CompleteRPG/Blueprints/Other/BPL_DataTableSlotInfo` (verify exact path via `FindAssets`); read Output Log | Warning `S_CreatureInfo` vs `S_CharacterInfoStat` in `GetCharacterInfo` is either fixed (B5) or proven non-blocking; quote the exact log line | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 6.2 | `EditorToolset.LevelToolset.LoadLevel("/Game/MyGame/Maps/L_MadmansTale")` → start PIE from the editor (`Alt+P`) | Level loads; PIE starts; **no blocking compile errors / no `Blueprint Runtime Error`** in Output Log | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 6.3 | Run T1–T5 in order; capture logs/screenshots per §3 | Every Pass/Fail cell filled; evidence files exist under `.opencode/qa_evidence/` | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 6.4 | Stop PIE (`Exit`); attach `Saved/Logs/CompleteRPG.log` | Log file saved with the session timestamp and no untriaged errors | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |

---

### T7 — AC7: documentation updated

| # | Action | Expected result | Pass / Fail | Evidence |
| --- | --- | --- | --- | --- |
| 7.1 | Read `.opencode/agent.md` | Contains a clearly marked **"A Tale of the Noble — Season 1"** section with quest IDs/order, givers/towns, bosses/soldiers, page tables + swap path, dialogue prefixes, level path, gaps | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 7.2 | Read `.opencode/index.md` | Contains the same marked section; existing structure preserved (append, not rewrite) | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |
| 7.3 | Read `.opencode/QA_A_TALE_OF_THE_NOBLE.md` and `.opencode/Corrupted_Pages_Source.md` | Both exist and cross-reference each other and the plan | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | |

---

## 5. Results matrix (fill during the run)

| AC | Test(s) | Verdict | Blockers observed | Evidence path | Signed off by |
| --- | --- | --- | --- | --- | --- |
| AC1 — 5 quests / Kill+Speak / rewards | T1 | ⬜ PASS ⬜ FAIL ⬜ PARTIAL ⛔ BLOCKED | B2 | | |
| AC2 — 10 pages + swap path | T2 | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | B2, B7 | | |
| AC3 — identity / bosses / Fab slots | T3 | ⬜ PASS ⬜ FAIL ⬜ PARTIAL ⛔ BLOCKED | B3, B9 (B6 resolved in `ec80fde`) | | |
| AC4 — areas + dialogue | T4 | ⬜ PASS ⬜ FAIL ⬜ PARTIAL ⛔ BLOCKED | B4 | | |
| AC5 — chain + 3 princes | T5 | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | B2, B3, B8 | | |
| AC6 — PIE compile-clean | T6 | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | B1, B5 | | |
| AC7 — docs | T7 | ⬜ PASS ⬜ FAIL ⛔ BLOCKED | — | | |

**Overall:** ⬜ PASS ⬜ FAIL ⬜ BLOCKED — *remains BLOCKED until §2.1 passes.*

---

## 6. Notes for the integrator

- This document is **text only**. It does not load levels, start PIE, or modify binary assets; do not interpret any "Expected result" as an observed outcome.
- Resolve **B1** first (connect MCP), then **B5** (compile), then **B2/B3/B4** (data + level population), then re-run T0–T7 in a single PIE session.
- Keep NPC `PrerequisiteGiver` gating authoritative even after `nextQuest` handles are wired (plan §2, WS-A).
- When the final Corrupted Pages story document arrives, follow `.opencode/Corrupted_Pages_Source.md` exactly — keep the `NSLOCTEXT` namespace/key and row IDs, replace only the body text, and remove the placeholder suffix.
