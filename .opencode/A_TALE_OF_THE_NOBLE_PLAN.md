# A TALE OF THE NOBLE — Season 1 Implementation Plan

**Project:** `H:\New folder\Rpg Project\CompleteRPG` (UE 5.9, live editor connected over Unreal MCP at `http://127.0.0.1:8000/mcp`)
**Design source:** `A Tale Of The Noble.pdf` / user brief (Season 1)
**Spec references:** `.opencode/agent.md` (quest system guide), `.opencode/index.md` (asset index)
**Decisions confirmed with user:**
- Use `agent.md` + `index.md` as the **spec**; implement real assets through Unreal MCP.
- **Use existing in-project assets** for visuals; leave clearly labelled slots for the named Fab assets (Dark Knight, Errant Knight A, `SKM_Assassin_Skin1..4`, female NPC clothes). Do not install Fab content now.
- **Placeholder text** for the 10 Corrupted Pages; final text document to be supplied later.

---

## 1. Current-state assessment (verified live in editor)

Already implemented by earlier work — **do not redo**:

| Area | State |
| --- | --- |
| `DT_Quests` | Rows `Q_MadmansTale`, `Q_TheWolf`, `Q_RemnantsOfDraconia`, `Q_TheWarDemon`, `Q_TheFallenNoble` with localized descriptions, 2 subtasks each (Kill + Speak), XP/gold rewards, Corrupted Page rewards |
| `DT_BpoksInfo` | Rows `CP_CorruptedPage_01..10` with placeholder lore text and book icons |
| `DT_Items` | Rows `CP_CorruptedPage_01..10` (page items exist and are grantable) |
| Bosses | `BP_Boss_Kaiidojr`, `_Druga`, `_Drugiin`, `_Raiilor`, `_Kaidon`, `_Kaidiin`, `_Kaidos` (+ `BP_Soldier_Siege`, `BP_Soldier_Royal`) under `/Game/MyGame/Quests/Bosses/`; parents chain to `BP_Warrior_AI` which broadcasts `OnDeath` |
| Quest givers | `BP_TaleQuestGiver` with full chain logic: BeginPlay binds boss `OnDeath`, 5 states (locked/offer/progress/return/complete), prerequisite giver gating, quest-log integration via `AC_QuestsHandler` |
| Level | `/Game/MyGame/Maps/L_MadmansTale` has 5 NPCs, 7 bosses, 4 soldiers, navmesh, PlayerStart, triggers and location text signs |
| Game mode | `/Game/MyGame/Blueprints/GM_MyGameMode` (child of `BP_ThirdPersonGameMode`) |

Gaps to close:

1. **Identity / visuals** — player is still `BP_MyPlayerCharacter` (parent `BP_DemoCharacter`), unnamed visually; no "Raii Blood-Raven / Errant Knight" identity; bosses share generic enemy meshes; no marked slots for Fab swaps.
2. **Locations** — the four towns (Rowan, Kharan, Forest Town of Draconia, Sannis) exist only as text signs; no `BP_Area` actors / `DT_Areas` rows / discovery markers.
3. **Corrupted Pages** — placeholder rows exist but there is no single source-of-truth document for swapping in final text, no "all 10 pages" completion hook, and page item/book linkage needs verification.
4. **Chain / rewards / persistence** — `nextQuest` handles in `DT_Quests` are empty (chain is enforced by NPC `PrerequisiteGiver`); NPC `QuestState` is not persisted by the save system; 3-prince boss count must be verified.
5. **QA** — known compile warning: `BPL_DataTableSlotInfo.GetCharacterInfo` has an incompatible output type (`S_CreatureInfo` vs `S_CharacterInfoStat`); PIE smoke test of the full chain not yet done.
6. **Docs** — `agent.md` / `index.md` do not yet describe the Tale of the Noble content.

---

## 2. Work streams and ownership (parallel subagents)

Non-overlapping asset ownership is mandatory; only one agent may edit a given asset or load/save a level.

### WS-A — Quest data & Corrupted Pages (agent `tale-data`)
Owns: `DT_Quests`, `DT_TaskInformation`, `DT_Items`, `DT_BpoksInfo`, new `.opencode/Corrupted_Pages_Source.md`.
Tasks:
- Verify each quest row's `nextQuest.Quest` handle, subtask types and reward handles; wire the 5-quest chain (`Q_MadmansTale` → `Q_TheWolf` → `Q_RemnantsOfDraconia` → `Q_TheWarDemon` → `Q_TheFallenNoble`) in `nextQuest` while keeping NPC prerequisite gating authoritative.
- Confirm `CP_CorruptedPage_01..10` item rows reference the matching book rows in `DT_BpoksInfo` and use a book-type icon; fix mismatches.
- Add a human-readable source document listing all 10 page rows with placeholders and a clear "replace text here" instruction for when the final document arrives.
- Save all modified assets; report exact changed rows.

### WS-B — Player & boss visual identity (agent `tale-visuals`)
Owns: `/Game/MyGame/Blueprints/Characters/BP_MyPlayerCharacter`, all `/Game/MyGame/Quests/Bosses/BP_Boss_*` and `BP_Soldier_*`.
Tasks:
- Give the player the "Raii Blood-Raven" identity using an existing in-project humanoid skeletal mesh (prefer a dark/knight-like mesh already in Content); set display name/labels.
- Differentiate the 7 bosses with existing meshes/materials/scales so each is visually distinct; `BP_Boss_Kaiidojr` should read as a siege lord; the three princes share a family look.
- Add a clearly named variable or note slot on each boss BP for the intended Fab asset (`Dark Knight`, `Knight_Gold_Black_Brown`, `SKM_Assassin_Skin1..4`) so a later Fab install can be swapped in without rewiring logic.
- Recompile and save all touched blueprints. **Do not** change quest logic or `OnDeath` bindings.

### WS-C — Locations, areas & dialogue (agent `tale-world`)
Owns: `DT_Areas`, new area actors in `L_MadmansTale`, `DT_DialogueInfo`, `DT_CharacterTitleText`.
Tasks:
- Add 4 area rows (`Area_Rowan`, `Area_Kharan`, `Area_Draconia`, `Area_Sannis`) to `DT_Areas` and place `BP_Area` actors at the existing town sign locations (read actor transforms from the level first), with discovery enabled.
- Add Tale-of-the-Noble dialogue rows to `DT_DialogueInfo` for the 5 quest givers (offer/progress/return/complete lines) so content also lives in the project's dialogue data layer even if the NPC BP currently uses proximity text.
- Save level and data tables; report row/actor names.

### WS-D — Static QA & test plan (agent `tale-qa`)
Owns: no assets (read-only).
Tasks:
- Audit cross-references: quest row IDs vs NPC `QuestRow` handles, boss arrays vs placed actors, reward item rows, `OnDeath` binding, prerequisite chain, `nextQuest` handles.
- Inspect `BPL_DataTableSlotInfo.GetCharacterInfo` warning and propose a concrete fix (do not edit).
- Produce ` .opencode/QA_A_TALE_OF_THE_NOBLE.md` with a step-by-step PIE test script covering acceptance criteria below.
- Do **not** load levels, start PIE or modify assets (avoids conflicting with WS-C level edits).

### Integration & try-out (main agent, after A–D finish)
- Resolve any conflicting findings, fix the `BPL_DataTableSlotInfo` warning if it blocks play, save all, run PIE on `L_MadmansTale`, verify acceptance criteria, capture log/errors, update `agent.md`/`index.md` with the new content map.

---

## 3. Acceptance criteria

1. Five main quests exist in `DT_Quests` in order, each with a Kill + Speak subtask and page/XP/gold rewards.
2. Ten corrupted-page items and book rows exist, with placeholders and a documented swap-in path.
3. Player has the Blood-Raven identity; seven bosses and two soldiers are visually distinct; Fab slots are labelled.
4. Four towns exist as discoverable `BP_Area` actors with `DT_Areas` rows; dialogue rows cover all five givers.
5. Killing a boss advances its giver's quest; returning to the giver completes it and unlocks the next; the final quest counts all three princes.
6. PIE starts in `L_MadmansTale` without blocking compile errors; QA script executed and results recorded.
7. Documentation updated so `agent.md` describes where the Tale content lives.

---

## 4. MCP usage notes

- Call tools via `execute` → `tools["unreal-mcp"]...`; discover non-listed tools with `search({namespace:"unreal-mcp"})` and `describe_toolsets` / `describe_tools`.
- Useful toolsets: `EditorToolset.DataTableToolset` (`GetSchema`, `ListRows`, `GetRows`, `SetRows`, `AddRows`), `EditorToolset.AssetToolset` (`FindAssets`, `Exists`, `SaveAsset`), `EditorToolset.ObjectToolset` (`GetProperties`, `SetProperties`), `BlueprintToolsets.BlueprintToolset` / `BlueprintDslToolset` (`Read`, `Write`, `Edit`, `CompileBlueprint`), `EditorToolset.LevelToolset` (`LoadLevel`, `GetCurrentLevel`), top-level `GetActorsByType`, `editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` (call `read_me` first).
- DataTable refs must be full object paths: `/Game/.../DT_Quests.DT_Quests`.
- `execute_python`: `call_tool(name, **args)` returns either the tool's declared result object or a bare value; inspect before using `.get`.
- Only the main agent loads levels / starts PIE. Subagents must not.
