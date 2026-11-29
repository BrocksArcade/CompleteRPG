# Corrupted Pages — Source of Truth (PLACEHOLDER TEXT)

**Status:** ⚠️ ALL 10 PAGES ARE **PLACEHOLDER** TEXT. Final story text has NOT been supplied yet.
**Data table:** `/Game/CompleteRPG/Blueprints/Information/BooksInfo/DT_BpoksInfo`
**Text field:** `bookText` (row struct `S_BookInfo`)
**Companion item table:** `/Game/CompleteRPG/Blueprints/Information/Items/DT_Items` (rows `CP_CorruptedPage_01..10`, field `bookInfo` → matching `DT_BpoksInfo` row, `picture` → `/Game/CompleteRPG/UI/Textures/Glossary/Books/T_Book_2`)

---

## How to swap in the final story text

When the final "Corrupted Pages" story document arrives:

1. For each page below, replace the **third argument string** of the `NSLOCTEXT(...)` value in the `bookText` field of the matching row in `DT_BpoksInfo`.
2. **Keep** the `NSLOCTEXT("TaleOfTheNoble", "<RowID>_Text", "...")` wrapper and the `<RowID>_Text` key exactly as-is — only the quoted body text changes.
3. Remove the trailing `[Placeholder - final page text pending from the Corrupted Pages document]` marker from each page.
4. Recommended MCP path: `EditorToolset.DataTableToolset.SetRows` on `DT_BpoksInfo` with a JSON value per row, e.g.
   `{"CP_CorruptedPage_01":{"bookText":"NSLOCTEXT(\"TaleOfTheNoble\", \"CP_CorruptedPage_01_Text\", \"<FINAL TEXT HERE>\")"}}`
5. Optionally refresh the matching `description` in `DT_Items` (`CP_CorruptedPage_0X`) so the inventory flavour text agrees with the final page text.
6. **Save** `DT_BpoksInfo` (and `DT_Items` if edited) via `EditorToolset.AssetToolset.SaveAsset`.

The reward mapping and boss/quest associations below are already final and should NOT change when the text is replaced.

---

## All 10 pages (current PLACEHOLDER text)

> Every `Text` value below is **PLACEHOLDER** and is copied verbatim from `DT_BpoksInfo.bookText` (the body of the `NSLOCTEXT`).

| Row ID (DT_BpoksInfo / DT_Items) | Status | Current PLACEHOLDER text |
| --- | --- | --- |
| `CP_CorruptedPage_01` | **PLACEHOLDER** | Corrupted Page I. Before the kingdoms had names, there was only the Darkness, patient and hungry. It did not conquer; it waited for men to open the door. |
| `CP_CorruptedPage_02` | **PLACEHOLDER** | Corrupted Page II. Kaiidojr heard the whisper first, in the smoke of a burning siege. He carried the Darkness inside his banners and called it victory. |
| `CP_CorruptedPage_03` | **PLACEHOLDER** | Corrupted Page III. The Darkness cannot walk, so it borrows the dead. Druga rose from the barrow-fields with eyes full of night. |
| `CP_CorruptedPage_04` | **PLACEHOLDER** | Corrupted Page IV. In Draconia the priests sang to dragons that no longer answered. Drugiin learned that something else was listening. |
| `CP_CorruptedPage_05` | **PLACEHOLDER** | Corrupted Page V. The shrine beneath Draconia is not a shrine but a seal. Every prayer Drugiin spoke loosened it a little more. |
| `CP_CorruptedPage_06` | **PLACEHOLDER** | Corrupted Page VI. Raiilor, King of Draga, swore he would never kneel. He knelt only once, in the dark, and rose a War Demon. |
| `CP_CorruptedPage_07` | **PLACEHOLDER** | Corrupted Page VII. Wherever Draga marched, the Darkness followed in the shadow of its spears, feeding on the fear of both armies. |
| `CP_CorruptedPage_08` | **PLACEHOLDER** | Corrupted Page VIII. The noble house of Rowan kept the oldest secret: one of their line must stand guard against the Darkness forever. |
| `CP_CorruptedPage_09` | **PLACEHOLDER** | Corrupted Page IX. Kaidon, Kaidiin and Kaidos were taught to guard the door. Instead, the three princes opened it together. |
| `CP_CorruptedPage_10` | **PLACEHOLDER** | Corrupted Page X. The Darkness is not defeated, only scattered into pages such as these. Whoever gathers them all will learn how to end it, or how to free it. |

*Note: each live `bookText` value also carries the literal suffix `[Placeholder - final page text pending from the Corrupted Pages document]`. That suffix is omitted from the table for readability but must be removed in the final swap.*

---

## Reward mapping — which boss / quest grants which pages

Source: `DT_Quests` reward arrays. Each page is granted as a `CP_CorruptedPage_0X` item reward (amount 1) on quest completion.

| Quest row (DT_Quests) | Boss defeated (Kill subtask) | Quest giver / town | Pages granted |
| --- | --- | --- | --- |
| `Q_MadmansTale` | Kaiidojr, The Lord Of Sieges | Merrow the Mad Soldier — Town of Rowan | `CP_CorruptedPage_01`, `CP_CorruptedPage_02` |
| `Q_TheWolf` | Druga, The Dead Walker | Huntress Yeva — Kharan Town | `CP_CorruptedPage_03` |
| `Q_RemnantsOfDraconia` | Drugiin, The Demon Priest | Elder Aldric — Forest Town of Draconia | `CP_CorruptedPage_04`, `CP_CorruptedPage_05` |
| `Q_TheWarDemon` | Raiilor, King of Draga (the War Demon) | Captain Rhodric — Sannis | `CP_CorruptedPage_06`, `CP_CorruptedPage_07` |
| `Q_TheFallenNoble` | The Fallen Noble Princes: Kaidon, Kaidiin & Kaidos | Lady Seraphine — Town of Rowan | `CP_CorruptedPage_08`, `CP_CorruptedPage_09`, `CP_CorruptedPage_10` |

**Total: 10 pages** (01–10), granted across the 5-quest main chain.

Quest chain order (metadata `nextQuest` in `DT_Quests`; NPC `PrerequisiteGiver` gating remains authoritative):
`Q_MadmansTale` → `Q_TheWolf` → `Q_RemnantsOfDraconia` → `Q_TheWarDemon` → `Q_TheFallenNoble` (final).

"All 10 pages" completion: collecting all ten corresponds to completing the entire five-quest chain above (a dedicated all-pages completion hook is not yet implemented — flagged for the main agent).
