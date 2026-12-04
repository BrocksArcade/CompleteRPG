# A Tale of the Noble — Data-Layer Fix Runbook (READY TO EXECUTE)

**Audience:** main agent, AFTER the Unreal MCP is connected.
**Authoring constraint:** this file was written in a session where `search({namespace:"unreal-mcp"})` and `list_mcp_resources()` both return empty. **No `.uasset` was read live or edited, and no editor command was executed.** Everything below is an instruction, not a report of work done.
**Scope:** one data-layer bug (missing page 10 reward), verification of the 5-row chain, two PROPOSALS (all-pages hook, `BPL_DataTableSlotInfo` warning). No blueprint edits, no level edits, no PIE.

---

## Legend / ground truth

- ✅ **VERIFIED** — taken from the user's ground-truth statement or from `.opencode/Corrupted_Pages_Source.md`.
- ⚠️ **CONFIRM LIVE** — depends on `GetSchema` / `describe_tools` output. Do not guess; copy from discovery.
- 🚫 **DO NOT** — hard stop, see §6.

| Fact | Status |
| --- | --- |
| MCP endpoint intended: `http://127.0.0.1:8000/mcp` | ✅ (from plan), ⚠️ must be re-verified live |
| `DT_Quests` = `/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests` | ✅ |
| 5 rows: `Q_MadmansTale`, `Q_TheWolf`, `Q_RemnantsOfDraconia`, `Q_TheWarDemon`, `Q_TheFallenNoble` | ✅ |
| Each row: localized Name/Desc, 2 subtasks (Kill + Speak), `nextQuest`, XP/gold, page rewards | ✅ |
| `CP_CorruptedPage_10` appears **0** times in `DT_Quests`; `01`–`09` each once | ✅ — the bug |
| `DT_Items` and `DT_BpoksInfo` already contain all 10 page rows | ✅ — so this is a **quest reward** fix only |
| Intended mapping Q1:01+02, Q2:03, Q3:04+05, Q4:06+07, Q5:08+09+10 | ✅ |
| Chain `Q_MadmansTale → Q_TheWolf → Q_RemnantsOfDraconia → Q_TheWarDemon → Q_TheFallenNoble`; NPC `PrerequisiteGiver` gating authoritative | ✅ |
| No "all 10 pages" hook exists | ✅ |
| Final quest must count Kaidon, Kaidiin, Kaidos — not yet verified | ⚠️ verify in §3 |
| `BPL_DataTableSlotInfo.GetCharacterInfo` warning (`S_CreatureInfo` vs `S_CharacterInfoStat`) — asset untouched | ✅ |
| Page text is placeholder; final document pending | ✅ — do not author final text |

**Working-tree status:** the earlier dirty assets (`DT_Items`, `AC_QuestsHandler`, `BP_TaleQuestGiver`, all `BP_Boss_*` / `BP_Soldier_*`, `L_MadmansTale`) were committed in `ec80fde`, so the working tree is clean as of authoring. `DT_Quests.uasset` and `DT_BpoksInfo.uasset` were **not** modified. Touch only `DT_Quests` here; re-check `git status --short` live before writing and do not save another agent's dirty assets.

---

## Step 0 — Connect and discover BEFORE writing anything

Nothing in §§2–3 may run until this step passes. Run inside `execute`.

```js
// 0a — prove the bridge is live
const found = await search({ namespace: "unreal-mcp" });
if (!found || found.length === 0) {
  throw new Error("unreal-mcp NOT connected — STOP. Do not run any write step.");
}
const resources = await tools.opencode.list_mcp_resources({});
if (!resources || resources.resources.length === 0) {
  throw new Error("No MCP resources — STOP.");
}
console.log("MCP OK:", found.length, "tools/resources");

// 0b — discover exact tool IDs and argument names.
// ⚠️ search/describe_toolsets/describe_tools are execute-bridge helpers as documented in
//    .opencode/A_TALE_OF_THE_NOBLE_PLAN.md §4. If they are not global, call them as
//    tools["unreal-mcp"]["describe_toolsets"](...) after discovery.
const tsets = await describe_toolsets({ namespace: "unreal-mcp" });
const dtools = await describe_tools({ namespace: "unreal-mcp" });
console.log(JSON.stringify({ tsets, dtools }, null, 2));
// From this output, record the EXACT ids/args for:
//   EditorToolset.DataTableToolset.GetSchema
//   EditorToolset.DataTableToolset.ListRows
//   EditorToolset.DataTableToolset.GetRows
//   EditorToolset.DataTableToolset.SetRows
//   EditorToolset.DataTableToolset.AddRows
//   EditorToolset.AssetToolset.SaveAsset
//   editor_toolset.toolsets.python_scripting.PythonScriptingTools.read_me
//   editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python
//   BlueprintToolsets.BlueprintToolset.Read / CompileBlueprint
// ⚠️ Arg keys below are written as {table, rowNames, rows, asset, script}. If discovery
//    says {tablePath, RowNames, RowsJson, AssetPath, Code}, USE THE DISCOVERED NAMES.
```

```js
// 0c — schemas. These determine the JSON shape used in §2. DO NOT skip.
const DT_Q = "/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests";
const S_QMAIN = "/Game/CompleteRPG/Blueprints/Information/Quests/S_QuestsMain.S_QuestsMain";
// ⚠️ Reward element struct: most likely /Game/CompleteRPG/Blueprints/Information/Items/S_RewardStat.S_RewardStat
//    Confirm from the GetSchema output for DT_Quests — do not assume.
const GetSchema = tools["unreal-mcp"]["EditorToolset.DataTableToolset.GetSchema"];
const questSchema = await GetSchema({ table: DT_Q });
const rowStructSchema = await GetSchema({ table: S_QMAIN });        // ⚠️ tool may only accept tables; fall back to ObjectToolset.GetProperties
console.log("DT_Quests schema:", JSON.stringify(questSchema, null, 2));
console.log("Row struct schema:", JSON.stringify(rowStructSchema, null, 2));

// Write these down before proceeding:
//  [ ] exact field name for localized Name   (e.g. "questName" / "Name")
//  [ ] exact field name for localized Desc   (e.g. "questDescription" / "Desc")
//  [ ] exact field name for subtask array    (e.g. "subtasks" / "tasks")
//  [ ] exact field name for nextQuest handle (e.g. "nextQuest")
//  [ ] exact field names for XP and gold
//  [ ] exact field name for the reward array AND the serialized shape of ONE page-reward entry
//      (FDataTableRowHandle often serializes as {dataTable:"...DT_Items", rowName:"CP_CorruptedPage_09"}
//       or "DT_Items:CP_CorruptedPage_09" — the schema decides)
```

```js
// 0d — mandatory read_me before any execute_python call.
const pyReadMe = await tools["unreal-mcp"]["editor_toolset.toolsets.python_scripting.PythonScriptingTools.read_me"]({});
console.log(pyReadMe);
// Confirms: the execute_python arg name (script vs code) and the exact name string
// accepted by call_tool(name, **args), e.g. "EditorToolset.DataTableToolset.GetRows"
// vs "DataTableToolset.GetRows". Use the form printed here in §3.
```

Also decide the NSLOCTEXT convention from live data before writing. The convention used elsewhere in the Tale data (`Corrupted_Pages_Source.md`) is:

```
NSLOCTEXT("<Namespace>", "<RowID>_<Field>", "<text>")
NSLOCTEXT("TaleOfTheNoble", "CP_CorruptedPage_01_Text", "<placeholder body>")
```

Applying the same pattern to quest fields gives `NSLOCTEXT("TaleOfTheNoble", "Q_TheFallenNoble_Name", "...")` and `NSLOCTEXT("TaleOfTheNoble", "Q_TheFallenNoble_Desc", "...")`. ⚠️ **CONFIRM LIVE**: copy Name/Desc strings byte-for-byte out of `GetRows`; never retype, retranslate, or whitespace-normalize them. If the live namespace/key differs, the live value wins.

---

## Step 1 — Read and back up the broken row (read-only)

```js
const DT_Q = "/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests";
const ROW  = "Q_TheFallenNoble";
const raw = await tools["unreal-mcp"]["EditorToolset.DataTableToolset.GetRows"]({ table: DT_Q, rowNames: [ROW] });

// execute_python AND MCP tools may return a bare value, not a result object.
function norm(v){
  if (v == null) return v;
  if (typeof v === "string") { try { return JSON.parse(v); } catch { return v; } }
  if (typeof v === "object" && !Array.isArray(v)) {
    for (const k of ["rows","Rows","result","Result","data","Data","value","Value"])
      if (k in v) return norm(v[k]);
  }
  return v;
}
function rowmap(v){
  v = norm(v);
  if (Array.isArray(v)) {
    const o = {};
    for (const it of v) if (it && typeof it === "object")
      o[it.rowName ?? it.RowName ?? it.name ?? it.Name] = it;
    return o;
  }
  return v && typeof v === "object" ? v : {};
}
const rows = rowmap(raw);
console.log("RAW:", JSON.stringify(raw, null, 2));
const row = rows[ROW];
if (!row) throw new Error("Q_TheFallenNoble not found — stop; the add-row path in §2 does not apply");

// Persist a backup on disk before any write (main agent's `write` tool):
//   C:\Users\Chaitanya\AppData\Local\Temp\opencode\DT_Quests_Q_TheFallenNoble_before.json
//   content = JSON.stringify(raw, null, 2)
```

**Expected observation:** the reward array contains `CP_CorruptedPage_08` and `_09`, plus XP/gold; `_10` is absent. Subtasks and localized text must already be correct — do not touch them.

---

## Step 2 — THE FIX: append `CP_CorruptedPage_10` to `Q_TheFallenNoble`

### 2.1 Rule (read this first)

`SetRows` **replaces the whole row struct**. A call like

```json
{"Q_TheFallenNoble":{"rewards":[{"rowName":"CP_CorruptedPage_08"},{"rowName":"CP_CorruptedPage_09"},{"rowName":"CP_CorruptedPage_10"}]}}
```

is **forbidden**: it drops Name/Desc, both subtasks, XP, gold and any reward fields not written. Never hand-author a partial row and never assume the tool deep-merges. The only safe pattern is **GetRows → merge in memory → SetRows with the complete row**.

The method below is schema-tolerant: it clones the existing `_09` reward entry, so amount flags, `FDataTableRowHandle` serialization and any nested fields are preserved exactly.

### 2.2 Recommended: GetRows → merge → SetRows → SaveAsset (paste-ready)

```js
const DT_Q = "/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests";
const ROW  = "Q_TheFallenNoble";
const OLD  = "CP_CorruptedPage_09";
const NEW  = "CP_CorruptedPage_10";
// ⚠️ Exact tool IDs/arg keys come from Step 0b.
const GetRows = tools["unreal-mcp"]["EditorToolset.DataTableToolset.GetRows"];
const SetRows = tools["unreal-mcp"]["EditorToolset.DataTableToolset.SetRows"];
const SaveAsset = tools["unreal-mcp"]["EditorToolset.AssetToolset.SaveAsset"];

function norm(v){
  if (v == null) return v;
  if (typeof v === "string") { try { return JSON.parse(v); } catch { return v; } }
  if (typeof v === "object" && !Array.isArray(v))
    for (const k of ["rows","Rows","result","Result","data","Data","value","Value"])
      if (k in v) return norm(v[k]);
  return v;
}
function rowmap(v){
  v = norm(v);
  if (Array.isArray(v)) {
    const o = {};
    for (const it of v) if (it && typeof it === "object")
      o[it.rowName ?? it.RowName ?? it.name ?? it.Name] = it;
    return o;
  }
  return v && typeof v === "object" ? v : {};
}

const r0 = await GetRows({ table: DT_Q, rowNames: [ROW] });
let row = rowmap(r0)[ROW];
if (!row) throw new Error("Row missing — STOP, this runbook assumes the row exists");
if (typeof row === "string") row = JSON.parse(row);

// Locate the reward array by the entry that already contains page 09 (no field-name guessing).
let field = null;
for (const [k, v] of Object.entries(row)) {
  if (Array.isArray(v) && v.some(x => JSON.stringify(x).includes(OLD))) { field = k; break; }
}
if (!field) throw new Error("Reward array containing " + OLD + " not found — re-run Step 0c GetSchema");
const arr = row[field];
const before = JSON.stringify(arr);
if (JSON.stringify(arr).includes(NEW)) {
  console.log("NO-OP: " + NEW + " already present; nothing written.");
} else {
  const tpl = structuredClone(arr.find(x => JSON.stringify(x).includes(OLD)));
  const swap = o =>
    typeof o === "string" ? o.split(OLD).join(NEW)
    : Array.isArray(o) ? o.map(swap)
    : o && typeof o === "object" ? Object.fromEntries(Object.entries(o).map(([k,v]) => [k, swap(v)]))
    : o;
  arr.push(swap(tpl));                      // preserves amount/handle shape byte-for-byte
  const payload = { [ROW]: row };           // FULL row — XP/gold/08/09/text/subtasks untouched
  // ⚠️ SetRows may expect rows as a JSON string OR as an object. Use the discovered form.
  await SetRows({ table: DT_Q, rows: JSON.stringify(payload) });
  await SaveAsset({ asset: DT_Q });         // ⚠️ key may be path/assetPath — use discovered form
  console.log("BEFORE:", before);
  console.log("AFTER :", JSON.stringify(row[field]));
}
```

**Alternative inside the editor** (only if `execute_python` is available per Step 0d). Same logic; `call_tool` may return a bare value, hence `norm`:

```python
import json, copy

DT_Q = "/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests"
ROW, OLD, NEW = "Q_TheFallenNoble", "CP_CorruptedPage_09", "CP_CorruptedPage_10"

def norm(v):
    if v is None: return None
    if isinstance(v, str):
        try: return json.loads(v)
        except Exception: return v
    if isinstance(v, dict):
        for k in ("rows","Rows","result","Result","data","Data","value","Value"):
            if k in v: return norm(v[k])
    return v

def call(name, **args):          # ⚠️ exact name string from read_me (Step 0d)
    return norm(call_tool(name, **args))

res = call("EditorToolset.DataTableToolset.GetRows", table=DT_Q, rowNames=[ROW])
row = res[ROW] if isinstance(res, dict) and ROW in res else (res[0] if isinstance(res, list) else None)
if isinstance(row, str): row = json.loads(row)
if not isinstance(row, dict): raise RuntimeError("Unexpected GetRows shape; adapt the normalizer")

field = next((k for k, v in row.items()
              if isinstance(v, list) and any(OLD in json.dumps(x, ensure_ascii=False) for x in v)), None)
if field is None: raise RuntimeError("Reward array not found — run Step 0c GetSchema")
if NEW in json.dumps(row[field], ensure_ascii=False):
    print("NO-OP: page 10 already present")
else:
    tpl = copy.deepcopy(next(x for x in row[field] if OLD in json.dumps(x, ensure_ascii=False)))
    def swap(o):
        if isinstance(o, str): return o.replace(OLD, NEW)
        if isinstance(o, list): return [swap(i) for i in o]
        if isinstance(o, dict): return {k: swap(v) for k, v in o.items()}
        return o
    row[field].append(swap(tpl))
    # ⚠️ dict-vs-JSON-string for SetRows comes from Step 0d read_me
    call("EditorToolset.DataTableToolset.SetRows", table=DT_Q, rows=json.dumps({ROW: row}, ensure_ascii=False))
    call("EditorToolset.AssetToolset.SaveAsset", asset=DT_Q)
    print("WROTE", NEW)
```

### 2.3 Literal `SetRows` JSON template (fill from GetRows — NOT paste-and-run)

⚠️ All `<...>` tokens must be replaced with values copied verbatim from Step 1. This template exists to show the **complete-row** shape; the merge snippet in §2.2 is the safe executable path.

```json
{
  "Q_TheFallenNoble": {
    "<Name field from GetSchema>": "NSLOCTEXT(\"TaleOfTheNoble\", \"Q_TheFallenNoble_Name\", \"<COPY EXACT NAME STRING FROM GETROWS>\")",
    "<Desc field from GetSchema>": "NSLOCTEXT(\"TaleOfTheNoble\", \"Q_TheFallenNoble_Desc\", \"<COPY EXACT DESC STRING FROM GETROWS>\")",
    "<Subtasks field from GetSchema>": "<COPY VERBATIM FROM GETROWS — exactly 2 entries, 1 Kill + 1 Speak>",
    "<XP field from GetSchema>": "<COPY VERBATIM FROM GETROWS>",
    "<Gold field from GetSchema>": "<COPY VERBATIM FROM GETROWS>",
    "<nextQuest field from GetSchema>": "<COPY VERBATIM FROM GETROWS — final quest, normally empty>",
    "<Reward array field from GetSchema>": [
      "<COPY THE ENTIRE EXISTING CP_CorruptedPage_08 ENTRY VERBATIM>",
      "<COPY THE ENTIRE EXISTING CP_CorruptedPage_09 ENTRY VERBATIM>",
      "<DEEP CLONE OF THE 09 ENTRY WITH ONLY CP_CorruptedPage_09 -> CP_CorruptedPage_10>"
    ]
  }
}
```

### 2.4 `AddRows` — supplied for completeness, **not recommended here**

`Q_TheFallenNoble` already exists, so `AddRows` is the wrong operation: it can fail with a duplicate-row error or silently overwrite depending on the tool implementation. Use it **only** if Step 1 proved the row absent. The payload is identical to §2.3:

```json
{
  "Q_TheFallenNoble": {
    "<Name field from GetSchema>": "NSLOCTEXT(\"TaleOfTheNoble\", \"Q_TheFallenNoble_Name\", \"<COPY FROM GETROWS>\")",
    "<Desc field from GetSchema>": "NSLOCTEXT(\"TaleOfTheNoble\", \"Q_TheFallenNoble_Desc\", \"<COPY FROM GETROWS>\")",
    "<Subtasks field from GetSchema>": "<COPY VERBATIM FROM GETROWS>",
    "<XP field from GetSchema>": "<COPY VERBATIM FROM GETROWS>",
    "<Gold field from GetSchema>": "<COPY VERBATIM FROM GETROWS>",
    "<nextQuest field from GetSchema>": "<COPY VERBATIM FROM GETROWS>",
    "<Reward array field from GetSchema>": [
      "<VERBATIM 08 entry>", "<VERBATIM 09 entry>", "<CLONED 10 entry>"
    ]
  }
}
```

### 2.5 Post-write assertions (re-read after save)

```js
const chk = await tools["unreal-mcp"]["EditorToolset.DataTableToolset.GetRows"]({ table: DT_Q });
const all = JSON.stringify(norm(chk));
const pages = all.match(/CP_CorruptedPage_\d{2}/g) || [];
console.log("page 10 count:", pages.filter(x => x === "CP_CorruptedPage_10").length); // must be 1
console.log("all pages:", [...new Set(pages)].sort().join(", "));                      // 01..10
// Also diff against the Step 1 backup: only the reward array may differ.
```

If any count is not exactly 1, or 08/09/XP/gold/subtasks differ from the backup, **stop** and restore from the backup via `SetRows` with the saved full row.

---

## Step 3 — Verification checklist for the 5-row chain (read-only)

### 3.1 Expected values

| Quest | `nextQuest` | Kill target | Speak giver | Page rewards |
| --- | --- | --- | --- | --- |
| `Q_MadmansTale` | `Q_TheWolf` | Kaiidojr, The Lord Of Sieges (`BP_Boss_Kaiidojr`) | Merrow the Mad Soldier | 01, 02 |
| `Q_TheWolf` | `Q_RemnantsOfDraconia` | Druga, The Dead Walker (`BP_Boss_Druga`) | Huntress Yeva | 03 |
| `Q_RemnantsOfDraconia` | `Q_TheWarDemon` | Drugiin, The Demon Priest (`BP_Boss_Drugiin`) | Elder Aldric | 04, 05 |
| `Q_TheWarDemon` | `Q_TheFallenNoble` | Raiilor, King of Draga (`BP_Boss_Raiilor`) | Captain Rhodric | 06, 07 |
| `Q_TheFallenNoble` | *(terminal / empty)* | Kaidon **+** Kaidiin **+** Kaidos (`BP_Boss_Kaidon`, `_Kaidiin`, `_Kaidos`) | Lady Seraphine | 08, 09, 10 |

Bosses live under `/Game/MyGame/Quests/Bosses/`; quest givers are `BP_TaleQuestGiver` instances under `/Game/MyGame/Quests/NPC/`. ⚠️ Subtask targets may be `DT_TaskInformation` row handles rather than direct actor handles — the script below reports what it finds instead of assuming. ⚠️ The completion enum may spell "Speak" as `Talk` (see `E_QuestCompleteType` in `agent.md`); the check accepts both.

Checklist:

- [ ] Exactly 5 rows with the IDs above; no duplicates.
- [ ] `nextQuest` handles point to the successor in the table above; final has no successor. NPC `PrerequisiteGiver` remains authoritative — a wrong/missing `nextQuest` is a metadata finding, not a gameplay gate.
- [ ] Each row has exactly one Kill subtask and one Speak/Talk subtask.
- [ ] Kill targets match the boss table; Speak targets match the giver table.
- [ ] Every `CP_CorruptedPage_XX` reward handle resolves to a row in `DT_Items` and links to the matching row in `DT_BpoksInfo`.
- [ ] `CP_CorruptedPage_10` occurs exactly once in `DT_Quests`; union of all rewards is 01–10.
- [ ] `Q_TheFallenNoble` references all **three** princes (count of distinct prince boss IDs = 3).

### 3.2 Paste-ready Python via `execute_python`

⚠️ Use the exact `execute_python` arg name and the exact `call_tool(name, ...)` strings from Step 0d. Results may be bare values — `norm()` handles that before any `.get`.

```python
import json, re

DT_Q = "/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests"
DT_I = "/Game/CompleteRPG/Blueprints/Information/Items/DT_Items.DT_Items"
DT_B = "/Game/CompleteRPG/Blueprints/Information/BooksInfo/DT_BpoksInfo.DT_BpoksInfo"

ORDER = ["Q_MadmansTale", "Q_TheWolf", "Q_RemnantsOfDraconia", "Q_TheWarDemon", "Q_TheFallenNoble"]
NEXT  = {"Q_MadmansTale": "Q_TheWolf", "Q_TheWolf": "Q_RemnantsOfDraconia",
         "Q_RemnantsOfDraconia": "Q_TheWarDemon", "Q_TheWarDemon": "Q_TheFallenNoble"}
KILL  = {"Q_MadmansTale": ["Kaiidojr"], "Q_TheWolf": ["Druga"],
         "Q_RemnantsOfDraconia": ["Drugiin"], "Q_TheWarDemon": ["Raiilor"],
         "Q_TheFallenNoble": ["Kaidon", "Kaidiin", "Kaidos"]}
SPEAK = {"Q_MadmansTale": ["Merrow"], "Q_TheWolf": ["Yeva"],
         "Q_RemnantsOfDraconia": ["Aldric"], "Q_TheWarDemon": ["Rhodric"],
         "Q_TheFallenNoble": ["Seraphine"]}
PAGES = {"Q_MadmansTale": ["01", "02"], "Q_TheWolf": ["03"],
         "Q_RemnantsOfDraconia": ["04", "05"], "Q_TheWarDemon": ["06", "07"],
         "Q_TheFallenNoble": ["08", "09", "10"]}

def norm(v):
    if v is None: return None
    if isinstance(v, str):
        try: return json.loads(v)
        except Exception: return v
    if isinstance(v, dict):
        for k in ("rows", "Rows", "result", "Result", "data", "Data", "value", "Value"):
            if k in v: return norm(v[k])
    return v

def call(name, **args):                 # ⚠️ names from read_me (Step 0d)
    raw = call_tool(name, **args)
    print("[call] %s -> %s" % (name, type(raw).__name__))
    return norm(raw)

def as_rowmap(res):
    r = norm(res)
    if isinstance(r, dict):
        if all(isinstance(k, str) and k.startswith("Q_") for k in r): return r
        for k in ("rows", "Rows"):
            if k in r: return as_rowmap(r[k])
    if isinstance(r, list):
        out = {}
        for it in r:
            if isinstance(it, dict):
                rn = it.get("rowName") or it.get("RowName") or it.get("name") or it.get("Name")
                if rn: out[str(rn)] = it
        return out
    return {}

def txt(o): return json.dumps(o, ensure_ascii=False, sort_keys=True)
def next_text(row):
    if not isinstance(row, dict): return ""
    hits = [txt(v) for k, v in row.items() if "next" in k.lower()]
    return " ".join(hits) if hits else ""   # "" = no nextQuest field found -> flagged below

fails = []
def check(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond: fails.append(msg)

q = as_rowmap(call("EditorToolset.DataTableToolset.GetRows", table=DT_Q, rowNames=ORDER))
check(set(q.keys()) == set(ORDER), "DT_Quests has exactly the 5 Tale rows: %s" % sorted(q.keys()))

for r in ORDER:
    if r not in q:
        continue
    t = txt(q[r])
    nt = next_text(q[r])
    if r in NEXT:
        check(NEXT[r] in nt, "%s nextQuest -> %s (raw: %s)" % (r, NEXT[r], nt))
    else:
        check(nt.strip() in ("", "None", "null", '""'), "%s is terminal, nextQuest empty (raw: %s)" % (r, nt))

    subs = []
    if isinstance(q[r], dict):
        for k, v in q[r].items():
            if "task" in k.lower() and isinstance(v, (list, tuple)):
                subs = list(v)
    check(len(subs) == 2, "%s has exactly 2 subtasks (got %d)" % (r, len(subs)))
    low = [txt(s).lower() for s in subs]
    check(sum(1 for s in low if "kill" in s) == 1, "%s has exactly 1 Kill subtask" % r)
    check(sum(1 for s in low if ("speak" in s or "talk" in s)) == 1, "%s has exactly 1 Speak/Talk subtask" % r)
    for b in KILL[r]:  check(b.lower() in t,  "%s Kill target includes %s" % (r, b))
    for s in SPEAK[r]: check(s.lower() in t,  "%s Speak giver includes %s" % (r, s))
    got = sorted(set(re.findall(r"CP_CorruptedPage_(\d{2})", t)))
    check(got == sorted(PAGES[r]), "%s pages == %s (got %s)" % (r, PAGES[r], got))

alltxt = txt(q)
check(len(re.findall(r"CP_CorruptedPage_10", alltxt)) == 1,
      "CP_CorruptedPage_10 occurs exactly once in DT_Quests")
check(sorted(set(re.findall(r"CP_CorruptedPage_(\d{2})", alltxt))) == ["%02d" % i for i in range(1, 11)],
      "Union of page rewards across 5 quests == 01..10")

pages = ["CP_CorruptedPage_%02d" % i for i in range(1, 11)]
it = as_rowmap(call("EditorToolset.DataTableToolset.GetRows", table=DT_I, rowNames=pages))
bk = as_rowmap(call("EditorToolset.DataTableToolset.GetRows", table=DT_B, rowNames=pages))
for p in pages:
    check(p in it, "DT_Items has %s" % p)
    check(p in bk, "DT_BpoksInfo has %s" % p)
    if p in it:
        check(p in txt(it[p]), "DT_Items.%s bookInfo points to matching book row" % p)

final = txt(q.get("Q_TheFallenNoble", {}))
for p in ("Kaidon", "Kaidiin", "Kaidos"):
    check(p in final, "Q_TheFallenNoble references prince %s" % p)
check(len(set(re.findall(r"(?:BP_Boss_)?(Kaidon|Kaidiin|Kaidos)", final))) == 3,
      "Q_TheFallenNoble references all 3 distinct prince IDs")

print("\n== %d FAILED CHECKS ==" % len(fails))
for f in fails: print(" - " + f)
assert not fails, "VERIFICATION FAILED — report findings; do not claim success"
```

### 3.3 Minimal MCP-only variant (if `execute_python` is unavailable)

```js
const DT_Q = "/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests.DT_Quests";
const DT_I = "/Game/CompleteRPG/Blueprints/Information/Items/DT_Items.DT_Items";
const DT_B = "/Game/CompleteRPG/Blueprints/Information/BooksInfo/DT_BpoksInfo.DT_BpoksInfo";
const GetRows = tools["unreal-mcp"]["EditorToolset.DataTableToolset.GetRows"];
const q  = norm(await GetRows({ table: DT_Q }));
const it = norm(await GetRows({ table: DT_I }));
const bk = norm(await GetRows({ table: DT_B }));
const s  = JSON.stringify(q);
const pages = s.match(/CP_CorruptedPage_\d{2}/g) || [];
console.log("10-count:", pages.filter(x => x === "CP_CorruptedPage_10").length); // want 1
console.log("union:", [...new Set(pages)].sort().join(","));                      // want 01..10
console.log("princes:", ["Kaidon","Kaidiin","Kaidos"].map(p => p + "=" + s.includes(p)).join(" "));
// ⚠️ norm() must be defined as in §2.2 before this snippet.
```

**Record results in the final report as PASS/FAIL per checklist item — including the three-prince result, which is currently unverified.**

---

## Step 4 — PROPOSAL: "all 10 pages" completion hook (needs approval; DO NOT implement yet)

**Problem:** collecting all ten pages currently equals completing the five-quest chain, but nothing in the game asserts or celebrates that state. `Corrupted_Pages_Source.md` explicitly flags the missing hook.

### Options

| Option | Shape | Pros | Cons |
| --- | --- | --- | --- |
| **A — data-only sentinel quest** | Add `Q_AllCorruptedPages` row to `DT_Quests` with a `Collect` subtask listing the 10 page items; chain it off `Q_TheFallenNoble.nextQuest`. | No blueprint edits; uses existing `E_QuestCompleteType.Collect` and `AC_QuestsHandler.GiveQuestRewards`. | `nextQuest` is metadata only (NPC gating authoritative), so something must still activate the row; unclear whether the handler counts 10 *distinct* item rows. Not truly zero-code. |
| **B — check in the quest handler on final completion (RECOMMENDED)** | When `CompleteQuest("Q_TheFallenNoble")` runs, **after** `GiveQuestRewards`, ask `AC_Inventory` for counts of `CP_CorruptedPage_01..10`; if all ≥1, set `bAllCorruptedPagesCollected` and broadcast `OnAllCorruptedPagesCollected`. | One precise trigger; reuses existing reward and announcement systems; all 10 pages are guaranteed in inventory at that point because the final quest grants 08/09/10. | Small blueprint edit to `AC_QuestsHandler.uasset` — **needs explicit approval**, and that asset is already dirty in the working tree (see caution above). |
| **C — separate tracker component** | New `AC_CorruptedPagesTracker` on GameMode/PlayerState binds `AC_QuestsHandler.OnQuestCompleted` + `AC_Inventory` item-added; fires at 10. | No edits to existing blueprints; cleanly decoupled. | New asset + wiring; more work; still needs a temporary "unlocked" announcement. |

**Recommendation:** **B**, falling back to **C** if the main agent wants zero changes to existing blueprints. Do not choose A alone — it leaves the activation trigger unsolved.

### Concrete proposed implementation for B (approval required before any edit)

1. ⚠️ Read first: `BlueprintToolset.Read` on `/Game/CompleteRPG/Blueprints/MapComponents/AC_QuestsHandler.AC_QuestsHandler` and on `/Game/CompleteRPG/Blueprints/MapComponents/PlayerState/AC_Inventory.AC_Inventory`. Confirm the actual names of `CompleteQuest`, `GiveQuestRewards`, the item-count query, and any announcement call — do not guess node names.
2. In the `CompleteQuest` / reward path, after rewards are granted, branch `QuestID == "Q_TheFallenNoble"`.
3. Get the player → `AC_Inventory`; for each of `CP_CorruptedPage_01..10` call the item-count/has-item function with the `DT_Items` row handle. AND the ten results (all `>= 1`).
4. On success: set new bool `bAllCorruptedPagesCollected`, broadcast new event dispatcher `OnAllCorruptedPagesCollected`, and optionally raise the existing reward/quest announcement with a **neutral** label such as `NSLOCTEXT("TaleOfTheNoble", "AllPages_Collected", "<PLACEHOLDER — final text pending>")`.
5. Compile via `BlueprintToolset.CompileBlueprint`, save, then read back the graph to confirm the wiring.
6. **Timing caveat:** run the check *after* `GiveQuestRewards`. If placed before it, pages 08/09/10 are not yet in inventory and the hook will never fire on the intended quest.

### Persistence note

If the flag must survive a save/reload, it needs a field in `/Game/CompleteRPG/Blueprints/MapComponents/ComponentsSaves/Quests/S_SaveQuestCharacter` plus save/load handling in `BP_Save_Quests`. That is a separate, approval-gated change; otherwise the hook is session-only and should be described that way in the report.

---

## Step 5 — PROPOSED fix: `BPL_DataTableSlotInfo.GetCharacterInfo` type warning (DO NOT EDIT)

**Status: PROPOSED ONLY.** No asset has been opened or changed. Requires implementation approval.

### Diagnosis (to confirm live)

- Asset: `/Game/CompleteRPG/Blueprints/Other/BPL_DataTableSlotInfo.BPL_DataTableSlotInfo`.
- Warning: the `GetCharacterInfo` function's output pin / return type is incompatible — `S_CreatureInfo` vs `S_CharacterInfoStat`.
- Paths: `S_CreatureInfo` = `/Game/CompleteRPG/Blueprints/Information/CreaturesInfo/S_CreatureInfo.S_CreatureInfo` (row struct of `DT_CreatureInfo`); `S_CharacterInfoStat` = `/Game/CompleteRPG/Blueprints/Information/CharactersInfo/S_CharacterInfoStat.S_CharacterInfoStat` (row struct of `DT_CharacterInformation`). ⚠️ Confirm with `GetSchema` on both tables.
- Likely cause: a `Get DataTable Row` node inside the function returns a row struct of one type while the function's return pin (or its callers) expects the other. The compiler reports a pin-type mismatch.

### Inspect before changing anything

```js
const BPL = "/Game/CompleteRPG/Blueprints/Other/BPL_DataTableSlotInfo.BPL_DataTableSlotInfo";
const DT_C = "/Game/CompleteRPG/Blueprints/Information/CreaturesInfo/DT_CreatureInfo.DT_CreatureInfo";
const DT_H = "/Game/CompleteRPG/Blueprints/Information/CharactersInfo/DT_CharacterInformation.DT_CharacterInformation";
// ⚠️ ids/args from Step 0b
const graph = await tools["unreal-mcp"]["BlueprintToolsets.BlueprintToolset.Read"]({ blueprint: BPL });
const cSchema = await tools["unreal-mcp"]["EditorToolset.DataTableToolset.GetSchema"]({ table: DT_C });
const hSchema = await tools["unreal-mcp"]["EditorToolset.DataTableToolset.GetSchema"]({ table: DT_H });
console.log(JSON.stringify({ graph, cSchema, hSchema }, null, 2));
// Determine: which table does the GetDataTableRow node actually read? Which struct is the return pin?
```

### Minimal fix, by decision rule

1. **If the function is meant to read `DT_CharacterInformation`** (most likely given its name): change the `GetCharacterInfo` return type **and** the internal `GetDataTableRow` row struct from `S_CreatureInfo` to `S_CharacterInfoStat`. Update any caller pins that were typed to `S_CreatureInfo`. This is the smallest correct change — one type, no conversion nodes.
2. **If it is meant to read `DT_CreatureInfo`:** do the inverse — type the return pin and callers as `S_CreatureInfo` and point `GetDataTableRow` at `DT_CreatureInfo`.
3. **If both are genuinely needed:** keep `GetCharacterInfo → S_CharacterInfoStat` and add a sibling `GetCreatureInfo → S_CreatureInfo`. Do not overload one function with two incompatible return types.
4. **Avoid** `BreakStruct` → `MakeStruct` conversion between the two structs unless field-by-field mapping is actually intended; it hides the bug and breaks when fields change.

### Verification after approval and edit

1. `BlueprintToolset.CompileBlueprint` on `BPL_DataTableSlotInfo` — warning must be gone; note any new errors.
2. Recompile every caller found by the `Read` step (typically inventory/UI/character-info widgets) and confirm no pin-type warnings remain.
3. `GetRows` on `DT_CharacterInformation` / `DT_CreatureInfo` and confirm the live row struct matches the new return type.
4. Save only the assets you were approved to touch; report the exact type change and recompile result.

---

## Step 6 — DO NOT

- 🚫 **Do not invent final page text.** All ten `bookText` values stay `PLACEHOLDER` until the external document arrives; swap-in procedure is in `Corrupted_Pages_Source.md` §"How to swap in the final story text". This runbook does not touch `DT_BpoksInfo`.
- 🚫 **Do not blind `SetRows`.** Never write a partial `Q_TheFallenNoble` row; always GetRows → merge → SetRows with the complete row. XP, gold, Name/Desc, both subtasks, 08 and 09 must be byte-identical to the backup.
- 🚫 **Do not edit blueprint quest logic.** No `AC_QuestsHandler`, `BP_TaleQuestGiver`, boss `OnDeath` bindings, or any other `.uasset` blueprint. §4 and §5 are **proposals** requiring explicit approval.
- 🚫 **Do not start PIE.** PIE belongs to the main agent's post-integration step after all workstreams finish (plan §"Integration & try-out").
- 🚫 **Do not load or edit levels.** `L_MadmansTale.umap` is owned by another agent and is already modified in the working tree.
- 🚫 **Do not claim this session edited Unreal assets.** The MCP is not connected here; this file is the deliverable.
- 🚫 **Do not save other agents' dirty assets** (`DT_Items`, `AC_QuestsHandler`, `BP_TaleQuestGiver`, bosses, level). Only `DT_Quests` is in scope for writes.

---

## Appendix — call-name cheat sheet (⚠️ all names must be confirmed in Step 0)

| Purpose | Name used here | Confirm via |
| --- | --- | --- |
| Discover toolsets / tools | `search({namespace:"unreal-mcp"})`, `describe_toolsets`, `describe_tools` | Step 0a/0b |
| Table schema | `EditorToolset.DataTableToolset.GetSchema` | Step 0c |
| Read rows | `EditorToolset.DataTableToolset.GetRows` | Step 0b/0d |
| Write rows | `EditorToolset.DataTableToolset.SetRows` | Step 0b |
| Add rows (not used here) | `EditorToolset.DataTableToolset.AddRows` | Step 0b |
| Save | `EditorToolset.AssetToolset.SaveAsset` | Step 0b |
| Python bridge docs | `editor_toolset.toolsets.python_scripting.PythonScriptingTools.read_me` | Step 0d |
| Python bridge exec | `editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` | Step 0d |
| In-editor tool call | `call_tool(name, **args)` — bare values possible; always `norm()` first | Step 0d |
| Blueprint read / compile | `BlueprintToolsets.BlueprintToolset.Read` / `CompileBlueprint` | Step 0b |

**Success condition for this runbook:** `DT_Quests.Q_TheFallenNoble` contains page 10 exactly once, the other 9 pages and all XP/gold/text/subtasks are unchanged, all §3 checks pass (including the three-prince check), and §§4–5 remain untouched proposals pending approval.
