# RUNBOOK — Finish "A Tale of the Noble" Level Population & Discoverable Towns

**Owner of this runbook:** `tale-world` work stream (WS-C) from `A_TALE_OF_THE_NOBLE_PLAN.md`.
**Executor:** the **main agent**, in a session where the Unreal MCP is connected. This runbook was authored in a session where the MCP was **not** connected, so no editor state was read or written by the author. Every tool call shape below is a **template** — see §0.1.

**Goal:** bring `/Game/MyGame/Maps/L_MadmansTale` from its verified saved state (1 giver, 1 boss, 2 soldiers, 4 TextRenderActors, no areas) to 5 givers / 7 bosses / 4 soldiers / 4 discoverable `BP_Area` actors with 4 rows in `DT_Areas`.

**Scope reference:** plan §2 WS-C + §3 criteria 3–4; quest guide `.opencode/agent.md`; asset index `.opencode/index.md`; reward/chain map `.opencode/Corrupted_Pages_Source.md`.

---

## GROUND TRUTH — what the saved map actually contains (do not redo / do not move)

| Kind | Verified actors in `L_MadmansTale.umap` as saved |
| --- | --- |
| Quest giver | `BP_TaleQuestGiver_C_0`, label `NPC_Q1_Merrow_MadSoldier`, folder `Tale/QuestGivers` |
| Boss | `BP_Boss_Kaiidojr_C_0`, label `Boss_Kaiidojr_LordOfSieges` |
| Soldiers | `BP_Soldier_Siege_C_0`, `BP_Soldier_Siege_Skin3_C_0` |
| TextRenderActors (4) | `Sign_SIEGE`, `Sign_TOWN`, `Label_NPC_Q1_Merrow_MadSoldier`, `Label_Boss_Kaiidojr_LordOfSieges` |
| Other | navmesh volumes, `PlayerStart_0`, `TriggerBox_0` (`Trigger_FindKaiidojr`), sky/weather actors |
| Areas | **none** — no `BP_Area` actors; no `Area_Rowan` / `Area_Kharan` / `Area_Draconia` / `Area_Sannis` rows in `DT_Areas` (the table asset itself exists) |
| Sublevels | **none** — keep everything in the persistent level |

The plan's "5 NPCs, 7 bosses, 4 soldiers" is an aspiration, **not** the saved state. Missing: **4 givers, 6 bosses, 2 soldiers** (12 actors) and **4 `BP_Area` actors** (plus 4 data rows).

---

## 0. STEP 0 — Connect, verify tools, load level, READ BEFORE PLACING

### 0.1 Connect and discover the live tool surface (mandatory first)

The author's environment had **no Unreal MCP**: `search({namespace:"unreal-mcp"})` and `list_mcp_resources` both returned empty. Therefore:

1. In the live session, run discovery first:
   ```js
   // TEMPLATE — signature must be confirmed from live discovery output
   const found = await tools["unreal-mcp"].search({ namespace: "unreal-mcp" });
   const sets  = await tools["unreal-mcp"].describe_toolsets();     // or describe_tools()
   return { found, sets };
   ```
2. Confirm these toolsets/tools are actually reachable before continuing. If a name differs, use the discovered name and adjust every template in this runbook accordingly:
   - `EditorToolset.LevelToolset` → `LoadLevel`, `GetCurrentLevel`
   - top-level `GetActorsByType`
   - `EditorToolset.ObjectToolset` → `GetProperties`, `SetProperties`
   - `EditorToolset.DataTableToolset` → `GetSchema`, `ListRows`, `GetRows`, `SetRows`, `AddRows`
   - `EditorToolset.AssetToolset` → `FindAssets`, `Exists`, `SaveAsset`
   - `BlueprintToolsets.BlueprintToolset` / `BlueprintDslToolset` → `Read`, `CompileBlueprint`
   - `editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` → call `read_me` **first**; `call_tool(name, **args)` may return either a declared result object or a bare value — **inspect the shape before using `.get`**.
   - an actor spawn tool (name unknown) — find it with `search` keywords `spawn`, `place actor`, `create actor`, `ActorToolset`.
3. **Every call template in this document is a SHAPE, not a verified signature.** Parameter names shown (`levelPath`, `tablePath`, `rows`, `actorClass`, `properties`, …) are placeholders. Use `describe_tools` output as authority.

### 0.2 Load the correct level

```js
// SHAPE — verify parameter name from describe_tools
await tools["unreal-mcp"]["EditorToolset.LevelToolset.LoadLevel"]({
  levelPath: "/Game/MyGame/Maps/L_MadmansTale"
});
const current = await tools["unreal-mcp"]["EditorToolset.LevelToolset.GetCurrentLevel"]({});
// ASSERT current resolves to /Game/MyGame/Maps/L_MadmansTale before any write.
```

Do not proceed if `GetCurrentLevel` reports a different map.

### 0.3 Read the existing actors — RECORD THESE VALUES BEFORE PLACING ANYTHING

Use `GetActorsByType` once per class (SHAPE: `actorClass` / `classPath` — confirm live), and `ObjectToolset.GetProperties` for property detail. Capture a written snapshot in your report; these values are the anchors for §1 and §2.

| Actor | What to read | Why |
| --- | --- | --- |
| `Sign_SIEGE` (TextRenderActor) | location, rotation, scale, **text content** | Anchor for siege-side placement; verify what the text says |
| `Sign_TOWN` (TextRenderActor) | location, rotation, scale, **text content** | Primary town anchor; may enumerate all four towns |
| `Label_NPC_Q1_Merrow_MadSoldier` (TextRenderActor) | location, rotation, scale, text | Confirms Q1 giver label offset convention |
| `Label_Boss_Kaiidojr_LordOfSieges` (TextRenderActor) | location, rotation, scale, text | Confirms Q1 boss label offset convention |
| `BP_TaleQuestGiver_C_0` (`NPC_Q1_Merrow_MadSoldier`) | full transform, folder, **all instance properties** — especially `QuestRow`, `PrerequisiteGiver`, and the array property that holds boss references | **This is the template for all 4 new givers.** The exact property names and Q1 values were NOT available to the author — read them live |
| `BP_Boss_Kaiidojr_C_0` | full transform, folder, `OnDeath` binding evidence/any exposed refs | Template for boss placement & giver array element shape |
| `BP_Soldier_Siege_C_0`, `BP_Soldier_Siege_Skin3_C_0` | transforms, folders | Spacing convention for soldiers |
| `TriggerBox_0` (`Trigger_FindKaiidojr`) | transform, referenced target (if exposed) | Determine whether Q1 wires its boss via trigger as well as `OnDeath`; mirror only if the pattern requires it |
| navmesh volumes, `PlayerStart_0` | extents / transform | Ensure all proposed spawns land on navmesh and away from PlayerStart |

Record each transform as `Location (X,Y,Z)`, `Rotation (Pitch,Yaw,Roll)`, `Scale`. Do not round or "clean up" the numbers — copy them.

```js
// SHAPE — one call per class; inspect result shape (list vs object) before indexing
const actors = await tools["unreal-mcp"].GetActorsByType({ actorClass: "TextRenderActor" });
const props  = await tools["unreal-mcp"]["EditorToolset.ObjectToolset.GetProperties"]({
  objectPath: "<actor path from GetActorsByType result>"
});
```

### 0.4 Map text signs to the four towns (decision tree — do not guess)

Read the `Text` property of all four TextRenderActors first, then:

1. **Best case:** a sign's text names a town → that actor is the anchor for that town (`Area_Rowan`, `Area_Kharan`, `Area_Draconia`, `Area_Sannis`). Use its transform verbatim.
2. **If `Sign_TOWN` lists several towns on one sign:** it is the shared town hub. Use `Sign_TOWN` as the **Rowan** anchor and derive the other three town anchors with the PROPOSED offsets in §2.3 (clearly marked `VERIFY IN EDITOR`).
3. **If fewer than four town anchors exist:** still create the four rows and four `BP_Area` actors, but derive the missing anchors from `Sign_TOWN` per §2.3 and **report the gap explicitly** in your final message. Do not silently invent coordinates.

Also decide whether `Sign_SIEGE` is a *separate* combat site (Q1 Kaiidojr) or the Rowan siege approach — this affects where Q5 princes go. State your decision in the report.

### 0.5 Read the Q1 giver template properties (critical — author could not)

The author's sources confirm: `BP_TaleQuestGiver` uses **QuestRow handles**, **PrerequisiteGiver gating**, and binds boss **`OnDeath` in BeginPlay**. They do **not** contain the exact instance property names or Q1 values. Before writing anything:

1. `GetProperties` on `BP_TaleQuestGiver_C_0`; also `BlueprintToolset.Read` on `BP_TaleQuestGiver` if needed to see variable names/defaults.
2. Identify and write down:
   - the exact `QuestRow`-style property name(s) and the Q1 value (expected row `Q_MadmansTale`, full table path `/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests` — **verify**);
   - the exact `PrerequisiteGiver` property name and its declared type (actor ref? soft object path? class? row name?) — Q1 likely has `None`, so check the BP variable type;
   - the exact **boss-array property name** (e.g. something like `Bosses` / `QuestTargets` — **do not assume**) and the shape of its single Q1 element (hard actor ref vs soft path vs row handle);
   - any proximity-text / display-name properties so new givers match Q1's convention.
3. Use **those exact names and shapes** for all new instances. If a name cannot be confirmed, stop and report rather than guessing.

---

## 1. PLACEMENT — the 12 missing actors

### 1.1 Transform rules (all values below are PROPOSED — `VERIFY IN EDITOR`)

No precise world coordinates were verified by the author. Every new actor's transform is **derived from an anchor read in §0.3**, using these rules. Freeze the resulting numbers only after you have read the anchors and visually confirmed placement (navmesh contact, no overlap with geometry, sensible facing).

| Rule | Location | Rotation | Scale |
| --- | --- | --- | --- |
| **G** — quest giver | `Anchor.Location + (X:+250, Y:0, Z:0)` | `Anchor.Rotation + Yaw 180°` (face the plaza/sign) | `1.0` |
| **B** — single boss | `Anchor.Location + (X:-500, Y:0, Z:0)` | `Anchor.Rotation + Yaw 180°` | `1.0` |
| **B3** — three princes | `Anchor.Location + (X:-800, Y:-300 / 0 / +300, Z:0)` | `Anchor.Rotation + Yaw 180°` | `1.0` |
| **S** — soldiers | `A_ROWAN.Location + (X:-200, Y:+350 / +500, Z:0)` | `A_ROWAN.Rotation + Yaw 180°` | `1.0` |

`Z` is inherited from the anchor. **If ground height differs, snap via navmesh / ground trace in editor — do not hand-type a Z.** All spawn locations must be on navmesh (bosses use AI movement).

Anchor shorthand: `A_ROWAN` / `A_KHARAN` / `A_DRN` / `A_SANNIS` = the town sign resolved in §0.4 (use §2.3 offsets if a dedicated sign is missing).

### 1.2 Missing quest givers (4)

Folder for all: `Tale/QuestGivers`. Class: `BP_TaleQuestGiver`. Properties use the **exact field names discovered in §0.5**.

| Label | Class | Anchor / rule | QuestRow (verify vs Q1 value) | PrerequisiteGiver (verify type from Q1/BP) | Boss array → `OnDeath` binding |
| --- | --- | --- | --- | --- | --- |
| `NPC_Q2_HuntressYeva` | `BP_TaleQuestGiver` | `A_KHARAN`, rule **G** | `Q_TheWolf` | `NPC_Q1_Merrow_MadSoldier` | `[Boss_Druga_TheDeadWalker]` |
| `NPC_Q3_ElderAldric` | `BP_TaleQuestGiver` | `A_DRN`, rule **G** | `Q_RemnantsOfDraconia` | `NPC_Q2_HuntressYeva` | `[Boss_Drugiin_TheDemonPriest]` |
| `NPC_Q4_CaptainRhodric` | `BP_TaleQuestGiver` | `A_SANNIS`, rule **G** | `Q_TheWarDemon` | `NPC_Q3_ElderAldric` | `[Boss_Raiilor_KingOfDraga]` |
| `NPC_Q5_LadySeraphine` | `BP_TaleQuestGiver` | `A_ROWAN`, rule **G** (choose Y offset so she does not overlap Merrow — `VERIFY IN EDITOR`) | `Q_TheFallenNoble` | `NPC_Q4_CaptainRhodric` | `[Boss_Kaidon_FallenPrince, Boss_Kaidiin_FallenPrince, Boss_Kaidos_FallenPrince]` |

Notes:
- `Merrow` (Q1) keeps **no prerequisite** and is **not moved or edited**.
- Prerequisite chain is authoritative per plan §2 / `nextQuest` note: Merrow → Yeva → Aldric → Rhodric → Seraphine.
- `OnDeath` is bound by `BP_TaleQuestGiver.BeginPlay` to whatever is in its boss array — set the array **in the editor before PIE**; do not add/change blueprint logic. For Q5 confirm that all three bosses increment the same quest and that the "3 princes" subtask counts correctly (plan §3 criterion 5); report if the existing BP cannot count three.
- Optional (not part of the 12): create TextRenderActor name labels mirroring `Label_NPC_Q1_Merrow_MadSoldier` for the four new givers, folder `Tale/Labels`. Skip if `BP_TaleQuestGiver` already renders its own name.

### 1.3 Missing bosses (6)

Folder for all: `Tale/Bosses`. No quest properties to set; they only need to exist before their giver's `BeginPlay` resolves the array.

| Label | Class | Anchor / rule | Notes |
| --- | --- | --- | --- |
| `Boss_Druga_TheDeadWalker` | `BP_Boss_Druga` | `A_KHARAN`, rule **B** | Q2 kill target |
| `Boss_Drugiin_TheDemonPriest` | `BP_Boss_Drugiin` | `A_DRN`, rule **B** | Q3 kill target |
| `Boss_Raiilor_KingOfDraga` | `BP_Boss_Raiilor` | `A_SANNIS`, rule **B** | Q4 kill target |
| `Boss_Kaidon_FallenPrince` | `BP_Boss_Kaidon` | `A_ROWAN`, rule **B3**, `Y:-300` | Q5 prince 1 |
| `Boss_Kaidiin_FallenPrince` | `BP_Boss_Kaidiin` | `A_ROWAN`, rule **B3**, `Y:0` | Q5 prince 2 |
| `Boss_Kaidos_FallenPrince` | `BP_Boss_Kaidos` | `A_ROWAN`, rule **B3**, `Y:+300` | Q5 prince 3 |

`BP_Boss_Kaiidojr_C_0` (Q1) already exists — do not duplicate or move it.

### 1.4 Missing soldiers (2)

Folder for all: `Tale/Soldiers`. Class names below are **PROPOSED — confirm with `AssetToolset.FindAssets` / `GetActorsByType` first** (only `BP_Soldier_Siege`, `BP_Soldier_Siege_Skin3`, `BP_Soldier_Royal`, and skins `_Skin3` / `_Skin4` are known to exist per the plan).

| Label | Proposed class | Anchor / rule | Notes |
| --- | --- | --- | --- |
| `Soldier_Royal_Q5_01` | `BP_Soldier_Royal` | `A_ROWAN`, rule **S**, `Y:+350` | Fallback if class missing: `BP_Soldier_Siege_Skin4` (`VERIFY IN EDITOR`) |
| `Soldier_Royal_Q5_02` | `BP_Soldier_Royal_Skin3` (or `_Skin4`) | `A_ROWAN`, rule **S**, `Y:+500` | Pick the existing Royal skin class actually present |

The two existing Siege soldiers stay where they are. Final count must be **4 soldiers**.

### 1.5 Spawn + set-property procedure (SHAPES — discover exact tool IDs/signatures first)

```js
// 1) Find class paths (do not assume folder names)
const bp = await tools["unreal-mcp"]["EditorToolset.AssetToolset.FindAssets"]({
  query: "BP_Boss_Druga"   // repeat for every class in §1.2–1.4 and for BP_Area
});

// 2) Spawn into the persistent level. Tool ID/params UNKNOWN — discover with search.
const spawned = await tools["unreal-mcp"]["<DISCOVERED_SPAWN_TOOL_ID>"]({
  levelPath: "/Game/MyGame/Maps/L_MadmansTale",
  actorClass: "<full class path from FindAssets>",
  label: "NPC_Q2_HuntressYeva",
  folder: "Tale/QuestGivers",
  location: { x: <anchor.X + 250>, y: <anchor.Y>, z: <anchor.Z> },
  rotation: { pitch: <anchor.P>, yaw: <anchor.Yaw + 180>, roll: <anchor.R> }
});

// Fallback if no dedicated spawn tool exists: PythonScriptingTools.execute_python
// (call read_me first; inspect call_tool result before using .get)
await tools["unreal-mcp"]["editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python"]({
  code: "import unreal\n# use call_tool(name, **args) with the discovered spawn tool name\n..."
});

// 3) Set instance properties using the EXACT names from §0.5
await tools["unreal-mcp"]["EditorToolset.ObjectToolset.SetProperties"]({
  objectPath: "<spawned actor path>",
  properties: {
    "<QUESTROW_PROP>": { DataTable: "/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests", RowName: "Q_TheWolf" },
    "<PREREQ_PROP>": "<actor ref/path of NPC_Q1_Merrow_MadSoldier — shape per §0.5>",
    "<BOSS_ARRAY_PROP>": ["<actor ref/path of Boss_Druga_TheDeadWalker>"]
  }
});
```

Set properties **immediately after each spawn**, while the actor path is known. After all 12 actors exist, run `GetActorsByType` and `GetProperties` again to confirm labels, folders, transforms, and property values (§3).

---

## 2. DISCOVERABLE TOWNS — `DT_Areas` rows + `BP_Area` actors

### 2.1 Inspect schema / existing rows FIRST (field names are unknown)

Full object path: `/Game/CompleteRPG/Blueprints/Information/Area/DT_Areas.DT_Areas`. Per the index the row struct is likely `S_AreaInfoStat` (related: `S_AreaStateStat`, enum `E_AreaOwners`) — **verify**, do not assume.

```js
// SHAPES — confirm params from describe_tools
const schema = await tools["unreal-mcp"]["EditorToolset.DataTableToolset.GetSchema"]({
  tablePath: "/Game/CompleteRPG/Blueprints/Information/Area/DT_Areas.DT_Areas"
});
const existing = await tools["unreal-mcp"]["EditorToolset.DataTableToolset.ListRows"]({
  tablePath: "/Game/CompleteRPG/Blueprints/Information/Area/DT_Areas.DT_Areas"
});
```

Field names to check against `GetSchema` (all **"inspect schema first"** — none were verified by the author):

| Purpose | Candidate field names to look for (UNVERIFIED) | Action if absent |
| --- | --- | --- |
| Display name | `AreaName` / `areaName` / `Name` | Omit; use row name as display name |
| Description | `AreaDescription` / `description` | Omit |
| Owner/faction | `AreaOwner` / `owner` (enum `E_AreaOwners`) | Omit |
| Map icon / emblem | `Icon` / `AreaEmblem` / `picture` | Omit |
| Discovery default | `bDiscoveredByDefault` / `bIsDiscovered` / `Discovered` | Set on the **actor**, not the row |
| Quest/area handle | `AreaRow` / `AreaID` handle fields | Omit |

If `ListRows` returns existing rows, **copy one row's exact JSON shape** instead of hand-building fields. Only send fields that exist in the schema.

### 2.2 Add the four rows

```js
// SHAPE — AddRows params must be confirmed live
await tools["unreal-mcp"]["EditorToolset.DataTableToolset.AddRows"]({
  tablePath: "/Game/CompleteRPG/Blueprints/Information/Area/DT_Areas.DT_Areas",
  rows: {
    Area_Rowan:    { /* schema-valid fields, display name "Town of Rowan" */ },
    Area_Kharan:   { /* schema-valid fields, display name "Kharan Town" */ },
    Area_Draconia: { /* schema-valid fields, display name "Forest Town of Draconia" */ },
    Area_Sannis:   { /* schema-valid fields, display name "Sannis" */ }
  }
});
```

Use `SetRows` instead if `AddRows` is unavailable (per the plan's toolset list both exist). Row IDs must match exactly: `Area_Rowan`, `Area_Kharan`, `Area_Draconia`, `Area_Sannis`.

### 2.3 Place four `BP_Area` actors at the town signs

1. Resolve the class asset first: `AssetToolset.FindAssets({ query: "BP_Area" })` — ground truth says `BP_Area.uasset` exists, but its full content path was not verified by the author.
2. Spawn one per town, folder `Tale/Areas`, labels `Area_Rowan`, `Area_Kharan`, `Area_Draconia`, `Area_Sannis`.
3. Transform: **copy the matching town sign transform verbatim** (`Location = sign.Location`, `Rotation = sign.Rotation`, `Scale = 1.0`). A small lift of `Z + 50 cm` is **PROPOSED — VERIFY IN EDITOR** and only if visual overlap requires it.
4. Set the area row handle to the matching `DT_Areas` row (`Area_Rowan` → `Area_Rowan`, etc.). Exact property name unknown → read with `GetProperties` on the spawned actor (candidate: `AreaRow` / `AreaInfo` / `AreaID` — **inspect schema first**).
5. Enable discovery. Exact field name unknown → inspect `GetProperties` on the actor (candidates `bDiscoveredByDefault`, `bIsDiscovered`, `bDiscoveryEnabled`, `Discovered` — **inspect schema first**). Set to `true` unless the schema's default already means "discoverable"; state what you found in the report.

If a dedicated sign for a town does not exist (§0.4 case 2/3), use these **PROPOSED** offsets from `Sign_TOWN` and mark them `VERIFY IN EDITOR` in the report:

| Town | Proposed anchor derivation from `Sign_TOWN` (NOT verified) |
| --- | --- |
| `Area_Rowan` | `Sign_TOWN.Location` (no offset) |
| `Area_Kharan` | `Sign_TOWN.Location + (X:-1200, Y:+600, Z:0)` |
| `Area_Draconia` | `Sign_TOWN.Location + (X:+1200, Y:+600, Z:0)` |
| `Area_Sannis` | `Sign_TOWN.Location + (X:0, Y:+1200, Z:0)` |

Re-use the same anchors (`A_ROWAN` … `A_SANNIS`) for §1 givers/bosses so each quest is co-located with its discoverable town.

---

## 3. VERIFICATION, SAVE, RECOMPILE

### 3.1 Re-read (do this before saving)

```js
const rows = await tools["unreal-mcp"]["EditorToolset.DataTableToolset.GetRows"]({
  tablePath: "/Game/CompleteRPG/Blueprints/Information/Area/DT_Areas.DT_Areas",
  rowNames: ["Area_Rowan","Area_Kharan","Area_Draconia","Area_Sannis"] // param shape: confirm
});
const givers   = await tools["unreal-mcp"].GetActorsByType({ actorClass: "BP_TaleQuestGiver" });
const bosses   = await tools["unreal-mcp"].GetActorsByType({ /* each of the 7 boss classes */ });
const soldiers = await tools["unreal-mcp"].GetActorsByType({ /* each soldier class */ });
const areas    = await tools["unreal-mcp"].GetActorsByType({ actorClass: "BP_Area" });
const level    = await tools["unreal-mcp"]["EditorToolset.LevelToolset.GetCurrentLevel"]({});
```

Acceptance checks:
- `GetCurrentLevel` still `/Game/MyGame/Maps/L_MadmansTale`.
- Counts: **5** `BP_TaleQuestGiver`, **7** bosses (Kaiidojr + 6 new), **4** soldiers (2 existing + 2 new), **4** `BP_Area`.
- All 4 `DT_Areas` rows present with schema-valid values; no duplicate or misspelled row IDs.
- `GetProperties` on each new giver: `QuestRow` row name matches §1.2, `PrerequisiteGiver` points at the previous giver, boss array element count 1/1/1/3 and refs resolve to placed boss actors.
- `GetProperties` on each `BP_Area`: row handle matches its town; discovery flag enabled.
- No actor was added to a sublevel; no existing Q1 actor changed transform (compare with §0.3 snapshot).

### 3.2 Save

```js
// SHAPES — full object paths, per plan §4
await tools["unreal-mcp"]["EditorToolset.AssetToolset.SaveAsset"]({
  assetPath: "/Game/CompleteRPG/Blueprints/Information/Area/DT_Areas.DT_Areas"
});
await tools["unreal-mcp"]["EditorToolset.AssetToolset.SaveAsset"]({
  assetPath: "/Game/MyGame/Maps/L_MadmansTale.L_MadmansTale"   // or the path GetCurrentLevel returns
});
```

Confirm both calls return success. Re-run `GetRows` once after saving to prove persistence.

### 3.3 Recompile (conditional)

No blueprint graphs should be edited in this runbook. Recompile **only** if you touched a blueprint's defaults (e.g., set a default on `BP_TaleQuestGiver` or `BP_Area` rather than the instance), or if compile warnings appear for placed classes:

```js
await tools["unreal-mcp"]["BlueprintToolsets.BlueprintToolset.CompileBlueprint"]({
  blueprintPath: "/Game/MyGame/Quests/.../BP_TaleQuestGiver"  // exact path from FindAssets
});
```

Repeat for `BP_Area` and any boss BP whose defaults changed; then save those assets. If nothing was edited, state "no blueprints touched; no recompile needed" in the report.

### 3.4 What to report back to the main agent

- Level loaded/saved paths and confirmation `GetCurrentLevel` was correct throughout.
- The §0.3 transform snapshot (at minimum the four TextRenderActors and the Q1 giver/boss), plus the **actual property names/values** discovered in §0.5.
- A table of the 12 spawned actors: label, class, folder, final transform, and every property value set.
- Sign→town anchor decisions, including any §0.4 fallback used and every `VERIFY IN EDITOR` item.
- `DT_Areas` schema fields actually written for each of the 4 rows, and the `BP_Area` discovery field name used.
- Final counts from §3.1 and save/compile results (or "no recompile needed").
- Any blockers: unresolved class paths, unknown property shapes, Q5 3-prince counting issue, navmesh/overlap problems, or conflicts with another agent.

---

## 5. DO NOT

- **Do NOT start PIE.** Only the main agent runs play tests (plan §2/§4).
- **Do NOT edit any blueprint's quest logic**, `OnDeath` bindings, `PrerequisiteGiver` logic, or `nextQuest` handles. `BP_TaleQuestGiver` and the boss BPs are owned by other work streams; this runbook only places instances and sets instance properties.
- **Do NOT move, rename, re-folder, or re-scale the existing Q1 actors** (`NPC_Q1_Merrow_MadSoldier`, `Boss_Kaiidojr_LordOfSieges`, `BP_Soldier_Siege_C_0`, `BP_Soldier_Siege_Skin3_C_0`), the four TextRenderActors, `TriggerBox_0`, navmesh, PlayerStart or sky/weather actors.
- **Do NOT create sublevels or external actor layers** — the verified map has none; place actors in the persistent level.
- **Do NOT present proposed offsets as verified coordinates.** Every derived transform must be visibly checked in the editor and labelled `VERIFY IN EDITOR` until it is.
- **Do NOT load/save the level while another agent owns it.** Only one agent touches `L_MadmansTale` at a time; coordinate with the main agent and WS-A / WS-B / WS-D before starting.
- **Do NOT touch assets outside this scope:** `DT_Quests`, `DT_TaskInformation`, `DT_Items`, `DT_BpoksInfo`, `Corrupted_Pages_Source.md` (WS-A); boss/player visual edits (WS-B); dialogue tables `/Game/CompleteRPG/Blueprints/Information/DialogueInfo/DT_DialogueInfo` and `DT_CharacterTitleText` are listed in WS-C but are **not** included in this runbook — handle them in a separate, explicitly scoped pass if still required.
- **Do NOT install Fab content** or guess at the labelled visual slots; that is deferred by the plan.
- **Do NOT modify `.uasset` / `.umap` binaries directly** — all changes go through the live Unreal MCP tools while the editor is connected.

---

### Appendix — placeholder tokens used in this runbook

| Token | Meaning |
| --- | --- |
| `<DISCOVERED_SPAWN_TOOL_ID>` | Actor-spawn tool name discovered via `search` when MCP is live |
| `<QUESTROW_PROP>` / `<PREREQ_PROP>` / `<BOSS_ARRAY_PROP>` | Exact instance property names read from `BP_TaleQuestGiver_C_0` in §0.5 — **do not guess** |
| `A_ROWAN` … `A_SANNIS` | Town sign transforms resolved in §0.4 |
| `VERIFY IN EDITOR` | Proposed value that must be checked/confirmed before it is treated as final |
| `SHAPE` | Tool-call template; parameter names must be confirmed via `describe_tools` |
