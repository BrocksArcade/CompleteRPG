# Complete RPG Project - Agent Reference Guide

## Project Overview
This is a comprehensive RPG project built in Unreal Engine with a complete quest system, combat system, inventory, skills, dialogue, and more. The project uses a data-driven architecture with Data Tables and Structs for all game data.

---

## QUEST SYSTEM - Complete Analysis

### Core Quest Data Structures (Information/Quests/)

#### 1. E_QuestCompleteType (Enum)
**Path:** `/Game/CompleteRPG/Blueprints/Information/Quests/E_QuestCompleteType`
Defines how a quest/task can be completed. Based on the project structure, likely contains:
- `Interact` - Player interacts with an object
- `Kill` - Player kills a specific enemy/actor
- `Collect` - Player collects items
- `ReachLocation` - Player reaches a location
- `Talk` - Player talks to NPC
- `Custom` - Custom completion logic

#### 2. S_QuestsMain (Struct)
**Path:** `/Game/CompleteRPG/Blueprints/Information/Quests/S_QuestsMain`
Main quest definition struct. Likely contains:
- Quest ID/Name
- Quest Description
- Quest Type (Main/Side/Daily)
- Required Level
- Rewards (Experience, Money, Items)
- Prerequisite Quests
- Area Reference
- Task List

#### 3. S_QuestDynam (Struct)
**Path:** `/Game/CompleteRPG/Blueprints/Information/Quests/S_QuestDynam`
Dynamic quest state struct. Likely contains:
- Current Progress
- Completed Subtasks
- Quest State (NotStarted, InProgress, Completed, Failed)
- Dynamic Data (kill counts, collected items, etc.)

#### 4. S_SubtaskComplete (Struct)
**Path:** `/Game/CompleteRPG/Blueprints/Information/Quests/S_SubtaskComplete`
Subtask completion tracking. Likely contains:
- Subtask ID
- Completion Type (references E_QuestCompleteType)
- Target Actor/Object Reference
- Required Count
- Current Count
- Is Complete Flag

#### 5. DT_Quests (Data Table)
**Path:** `/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests`
Main quest database using S_QuestsMain as row struct.
Contains all quest definitions in the game.

---

### Quest Blueprint Components (Blueprints/Quests/)

#### 1. AC_QuestActor (Actor Component)
**Path:** `/Game/CompleteRPG/Blueprints/Quests/AC_QuestActor`
Core quest logic component that can be added to any actor.
Key Functions:
- `StartQuest(QuestID)` - Initialize quest
- `UpdateQuestProgress(SubtaskID, Progress)` - Update progress
- `CompleteQuest(QuestID)` - Mark quest complete
- `FailQuest(QuestID)` - Mark quest failed
- `GetQuestState(QuestID)` - Get current state
- Events: `OnQuestStarted`, `OnQuestUpdated`, `OnQuestCompleted`, `OnQuestFailed`

#### 2. BP_QuestActor (Blueprint Actor)
**Path:** `/Game/CompleteRPG/Blueprints/Quests/BP_QuestActor`
Standalone quest actor that can be placed in levels.
Inherits from Actor + AC_QuestActor component.
Used for: Quest triggers, quest objects, area-based quests.

#### 3. BP_QuestCharacter (Blueprint Character)
**Path:** `/Game/CompleteRPG/Blueprints/Quests/BP_QuestCharacter`
Quest-giving NPC character.
Features:
- Dialogue integration (uses BP_DialogueCharacter base)
- Quest availability checks
- Quest reward distribution
- Visual indicators (quest markers above head)

#### 4. BP_QuestPlaceHelper (Blueprint Actor)
**Path:** `/Game/CompleteRPG/Blueprints/Quests/BP_QuestPlaceHelper`
Editor helper for placing quest areas and tasks in levels.
Used during level design to define quest zones.

---

### Quest Management (MapComponents/)

#### AC_QuestsHandler (Actor Component)
**Path:** `/Game/CompleteRPG/Blueprints/MapComponents/AC_QuestsHandler`
Global quest manager attached to GameMode or persistent actor.
Key Functions:
- `RegisterQuest(QuestData)` - Register new quest definition
- `ActivateQuest(QuestID, Player)` - Start quest for player
- `UpdateQuestProgress(QuestID, SubtaskID, Amount)` - Update progress
- `CheckQuestCompletion(QuestID)` - Check if quest complete
- `GiveQuestRewards(QuestID, Player)` - Distribute rewards
- `SaveQuestProgress()` / `LoadQuestProgress()` - Persistence

---

### Quest Save System (MapComponents/ComponentsSaves/Quests/)

#### BP_Save_Quests (Blueprint)
**Path:** `/Game/CompleteRPG/Blueprints/MapComponents/ComponentsSaves/Quests/BP_Save_Quests`
Handles saving/loading quest progress.

#### S_SaveQuestCharacter (Struct)
**Path:** `/Game/CompleteRPG/Blueprints/MapComponents/ComponentsSaves/Quests/S_SaveQuestCharacter`
Save structure for character quest data.

#### S_qLocation (Struct)
**Path:** `/Game/CompleteRPG/Blueprints/MapComponents/ComponentsSaves/Quests/S_qLocation`
Quest location save data.

---

### Quest UI (Widgets/Quests/)

#### Modern Quest UI (Widgets/Quests/New/)
- `WB_QuestsInfo.uasset` - Main quest log widget
- `WB_QuestsInfoWidget.uasset` - Quest detail widget
- `WB_QuestSlot.uasset` - Quest list entry
- `WB_QuestSlotType.uasset` - Quest type indicator (Main/Side/Daily)
- `WB_QuestSubSlot.uasset` - Subtask display
- `E_QuestType.uasset` - Quest type enum for UI
- `E_QuestSubslotState.uasset` - Subtask state enum (Locked, Active, Complete)
- `DT_QuestColor.uasset` - Quest type colors
- `S_QuestTypeColor.uasset` - Quest color struct
- `S_SubtaskActors.uasset` - Subtask actor references
- `S_SubtaskDescription.uasset` - Subtask description struct

#### Legacy Quest UI
- `WB_Quests.uasset` - Old quest log
- `WB_QuestAnnounce.uasset` - Quest announcement popup
- `E_QuestAnnounce.uasset` - Announcement types
- `WB_TaskWidget.uasset` - Task display widget

#### World Map Quest Integration (Widgets/WorldMap/Quest/)
- `WB_QuestPoint.uasset` - Quest markers on world map

---

## HOW TO CREATE A KILL QUEST

### Step 1: Define Quest in Data Table (DT_Quests)

Open `DT_Quests` in the editor and add a new row with:
```csv
QuestID: "Q_Kill_BanditLeader"
QuestName: "Eliminate the Bandit Leader"
QuestDescription: "The bandit leader at the old fort has been terrorizing travelers. Defeat him."
QuestType: "Side"
RequiredLevel: 5
AreaID: "Area_OldFort"
Tasks: [Task_Kill_BanditLeader]
Rewards: Experience=500, Money=200, Items=[Item_HealthPotion x3]
Prerequisites: []
```

### Step 2: Define Task in DT_TaskInformation

Open `DT_TaskInformation` (Information/Tasks/) and add:
```csv
TaskID: "Task_Kill_BanditLeader"
TaskName: "Defeat Bandit Leader"
TaskType: "Kill"
AreaID: "Area_OldFort"
TargetActor: "BP_BanditLeader_Character"  // Reference to the enemy blueprint
RequiredCount: 1
CompletionType: "Kill"  // From E_QuestCompleteType
Description: "Kill the bandit leader at the old fort"
```

### Step 3: Create/Configure the Enemy

Ensure your enemy (e.g., `BP_BanditLeader_Character`) has:
1. **AI Controller** - `AIController_Enemy` or custom
2. **Behavior Tree** - `BT_EnemyCombat` or custom
3. **Implements Interface** - `BP_I_CanBeAttacked` (for damage system)
4. **Death Event** - On death, broadcast to quest system

In the enemy's death event (in its Blueprint):
```blueprint
Event OnDeath
  -> Get GameMode -> Cast to BP_ThirdPersonGameMode
  -> Get AC_QuestsHandler component
  -> Call UpdateQuestProgress(QuestID="Q_Kill_BanditLeader", SubtaskID="Task_Kill_BanditLeader", Amount=1)
```

### Step 4: Create Quest Giver NPC

1. Place `BP_QuestCharacter` in level
2. Configure in Details panel:
   - **Quest ID:** `Q_Kill_BanditLeader`
   - **Dialogue Data Table:** Reference to dialogue DT
   - **Available When:** Check prerequisites
3. Set up dialogue in `DT_DialogueInfo` or `DT_CharacterTalk`:
   - Initial: "Travelers speak of a bandit leader at the old fort..."
   - Accept: "I'll handle it." -> Call `AC_QuestsHandler.ActivateQuest("Q_Kill_BanditLeader")`
   - Progress: "Have you dealt with him yet?"
   - Complete: "Well done! Here's your reward." -> Call `GiveQuestRewards`

### Step 5: Set Up Quest Area (Optional)

1. Place `BP_QuestPlaceHelper` in level at the old fort
2. Configure:
   - **Area ID:** `Area_OldFort`
   - **Area Type:** `CombatZone` (from DT_Areas)
   - **Discovered By Default:** False
3. This enables map markers and area discovery

### Step 6: Test the Quest Flow

1. **Start Game** → Talk to Quest NPC → Quest appears in log (WB_QuestsInfo)
2. **Go to Area** → World map shows quest marker (WB_QuestPoint)
3. **Find Enemy** → Fight and kill Bandit Leader
4. **Quest Updates** → Subtask completes → Quest completes
5. **Return to NPC** → Dialogue shows completion → Rewards given
6. **Check Save** → Quit and reload → Quest state persisted

---

## ENEMY AI SYSTEM (For Kill Quest Targets)

### Existing AI Assets (Blueprints/Combat/AI/)

#### Behavior Tree: `BT_EnemyCombat`
Standard enemy combat tree with:
- **Selector** (priority order):
  1. **Attack** (Sequence: InRange? → SelectAttack → Attack)
  2. **Chase** (Sequence: HasTarget? → MoveToTarget)
  3. **Patrol/Idle** (Wait or Patrol)

#### Key Tasks:
- `BTT_Attack` - Executes attack montage
- `BTT_Block` - Blocks incoming attacks
- `BTT_Dodge` - Dodges attacks
- `BTT_MoveToTarget` - Moves to blackboard TargetActor
- `BTT_SelectAttack` - Chooses attack based on range/state
- `BTT_Wait` - Idle wait

#### Services:
- `BTS_CheckHealth` - Updates health blackboard key
- `BTS_CheckTarget` - Validates current target
- `BTS_UpdateTarget` - Finds new targets via perception

#### Decorators:
- `CanAttack` - Checks attack cooldown, range, stamina
- `HasTarget` - Blackboard TargetActor is set
- `InRange` - Distance to target < attack range
- `IsDead` - Health <= 0
- `ShouldBlock` - Random/weighted chance to block
- `ShouldDodge` - Random/weighted chance to dodge

### Creating a Custom Boss Enemy (Bandit Leader)

1. **Create Blueprint:** `BP_BanditLeader_Character` (inherit from `BP_DialogueCharacter` or base enemy)
2. **Add Components:**
   - `AC_MeleeCombat` (for melee attacks)
   - `AC_RangedCombat` (if has ranged attacks)
   - `AC_EffectHandle` (for visual effects)
3. **Configure AI:**
   - AI Controller Class: `AIController_Enemy`
   - Behavior Tree: `BT_EnemyCombat` (or create `BT_BanditLeader` variant)
   - Blackboard: Use standard enemy blackboard
4. **Adjust Stats** (in Character Info Data Table):
   - Higher Health, Damage, Armor
   - Unique attack patterns
   - Phase changes at health thresholds
5. **Add Quest Death Event:**
   ```blueprint
   Event AnyDamage (or Death Event)
     -> Branch: Health <= 0?
       -> True: Get AC_QuestsHandler -> UpdateQuestProgress("Q_Kill_BanditLeader", "Task_Kill_BanditLeader", 1)
       -> False: Normal damage handling
   ```

---

## TRIGGERING QUESTS

### Method 1: NPC Dialogue (Most Common)
**Blueprint:** `BP_QuestCharacter` or `BP_DialogueCharacter`
**Flow:**
```
Player Interacts with NPC
  → Show Dialogue (WB_MainDialogue)
  → Player selects "Accept Quest"
  → Call AC_QuestsHandler.ActivateQuest(QuestID)
  → Show Quest Announcement (WB_QuestAnnounce)
  → Add to Quest Log (WB_QuestsInfo)
```

### Method 2: Area Trigger (Auto-Start)
**Blueprint:** `BP_QuestActor` with Box Collision
**Flow:**
```
Player Enters Trigger Volume
  → OnActorBeginOverlap
  → Check: HasQuest? IsEligible?
  → Call AC_QuestsHandler.ActivateQuest(QuestID)
  → Show Announcement
```

### Method 3: Item Pickup / World Interaction
**Blueprint:** `BP_InteractActor` or derived
**Flow:**
```
Player Interacts with Object (E key)
  → Check: QuestItem? QuestTrigger?
  → Call ActivateQuest or UpdateQuestProgress
```

### Method 4: Event/Script Trigger
**Any Blueprint with access to AC_QuestsHandler:**
```blueprint
Get GameMode → Cast to BP_ThirdPersonGameMode
→ Get AC_QuestsHandler component
→ Call ActivateQuest("Q_Kill_BanditLeader")
```

---

## QUEST COMPLETION FLOW

### Automatic Completion (Kill/Collect/Reach)
```
Enemy Dies / Item Collected / Location Reached
  → Broadcast Event (via Interface or Direct Call)
  → AC_QuestsHandler.UpdateQuestProgress(QuestID, SubtaskID, 1)
  → Check: All Subtasks Complete?
    → Yes: Call CompleteQuest(QuestID)
      → GiveQuestRewards(QuestID)
      → Show Completion Announcement
      → Update Quest Log (Mark Complete)
      → Save Progress
    → No: Update Quest Log (Show Progress)
```

### Manual Completion (Talk/Interact)
```
Player Talks to NPC / Interacts with Object
  → Check: Quest Active? All Subtasks Done?
  → Call CompleteQuest(QuestID)
  → Same reward flow as above
```

---

## INTEGRATION POINTS FOR KILL QUESTS

### 1. Enemy Death → Quest Progress
**In Enemy Blueprint (BP_BanditLeader_Character):**
```blueprint
Event OnDeath (or Event AnyDamage with Health<=0 check)
  → Get AC_QuestsHandler (from GameMode)
  → Call UpdateQuestProgress(
      QuestID = "Q_Kill_BanditLeader",
      SubtaskID = "Task_Kill_BanditLeader", 
      Amount = 1
    )
```

### 2. Quest System → Enemy Spawning (Optional)
**In AC_QuestsHandler or Quest Actor:**
```blueprint
Event OnQuestActivated(QuestID)
  → Switch on QuestID
    → Case "Q_Kill_BanditLeader":
        → Spawn BP_BanditLeader_Character at OldFort location
        → Store reference for cleanup
```

### 3. Quest UI Updates
Automatic via `WB_QuestsInfo` binding to `AC_QuestsHandler` events:
- `OnQuestUpdated` → Refresh quest list
- `OnQuestCompleted` → Show completion, move to completed tab

---

## SAVE/LOAD CONSIDERATIONS

### What Gets Saved (S_SaveQuestAct, S_SaveQuestCharacter)
- Active Quests with progress
- Completed Quests
- Failed Quests
- Subtask progress counts
- Quest timestamps

### Save Triggers
- Quest Activated
- Quest Progress Updated
- Quest Completed/Failed
- Area Discovered
- Player Saves Game (Menu)

### Load Process
1. Load Save Game → Get Quest Data
2. `AC_QuestsHandler.LoadQuestProgress(SaveData)`
3. Recreate quest states
4. Respawn quest-critical actors if needed
5. Update UI

---

## TESTING CHECKLIST FOR KILL QUEST

- [ ] Quest appears in DT_Quests with correct data
- [ ] Task appears in DT_TaskInformation with Kill type
- [ ] Enemy Blueprint exists and has AI working
- [ ] Enemy death triggers quest progress update
- [ ] Quest Giver NPC has correct dialogue and activation
- [ ] Quest appears in Quest Log (WB_QuestsInfo)
- [ ] Quest marker shows on World Map (WB_QuestPoint)
- [ ] Killing enemy updates quest progress
- [ ] Quest completes and gives rewards
- [ ] Save/Load preserves quest state
- [ ] Quest can be abandoned/reset if needed

---

## KEY FILES TO INSPECT IN EDITOR

| System | Asset Path | Purpose |
|--------|------------|---------|
| Quest Definitions | `/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests` | Main quest database |
| Quest Completion Types | `/Game/CompleteRPG/Blueprints/Information/Quests/E_QuestCompleteType` | How quests complete |
| Quest Main Struct | `/Game/CompleteRPG/Blueprints/Information/Quests/S_QuestsMain` | Quest data structure |
| Quest Dynamic Struct | `/Game/CompleteRPG/Blueprints/Information/Quests/S_QuestDynam` | Runtime quest state |
| Task Definitions | `/Game/CompleteRPG/Blueprints/Information/Tasks/DT_TaskInformation` | Task database |
| Quest Actor Component | `/Game/CompleteRPG/Blueprints/Quests/AC_QuestActor` | Core quest logic |
| Quest Handler | `/Game/CompleteRPG/Blueprints/MapComponents/AC_QuestsHandler` | Global quest manager |
| Quest Character | `/Game/CompleteRPG/Blueprints/Quests/BP_QuestCharacter` | Quest-giving NPC |
| Enemy AI Controller | `/Game/CompleteRPG/Blueprints/Combat/AI/AIController_Enemy` | Enemy AI |
| Enemy Behavior Tree | `/Game/CompleteRPG/Blueprints/Combat/AI/BT_EnemyCombat` | Enemy behavior |
| Quest UI (Main) | `/Game/CompleteRPG/UI/Widgets/Quests/New/WB_QuestsInfo.uasset` | Quest log |
| Quest UI (Map) | `/Game/CompleteRPG/UI/Widgets/WorldMap/Quest/WB_QuestPoint.uasset` | Map markers |

---

## COMMON ISSUES & SOLUTIONS

### Quest Not Starting
- Check: Quest ID matches exactly in DT_Quests and activation call
- Check: Prerequisites met (level, other quests)
- Check: AC_QuestsHandler exists on GameMode

### Quest Progress Not Updating
- Check: SubtaskID matches between DT_TaskInformation and UpdateProgress call
- Check: Enemy has correct death event calling UpdateQuestProgress
- Check: AC_QuestsHandler is accessible (GameMode cast succeeds)

### Quest Not Completing
- Check: All subtasks marked complete in S_QuestDynam
- Check: CompleteQuest called (auto or manual)
- Check: Rewards exist in DT_Items for reward items

### Save/Load Issues
- Check: S_SaveQuestAct includes all needed fields
- Check: BP_Save_Quests saves/loads correctly
- Check: Quest actors respawn on load if needed

---

## EXTENDING THE SYSTEM

### Adding New Completion Type
1. Add to `E_QuestCompleteType` enum
2. Update `AC_QuestsHandler` to handle new type
3. Update `WB_QuestsInfo` UI to display new type
4. Add logic in relevant actors (enemies, items, triggers)

### Adding Quest Rewards
1. Add items to `DT_Items` 
2. Reference in `DT_Quests` Rewards column
3. `AC_QuestsHandler.GiveQuestRewards` handles distribution

### Quest Chains
- Use `Prerequisites` array in `DT_Quests`
- `AC_QuestsHandler` checks prerequisites on activation
- Chain: Quest A → Quest B → Quest C

---

*This guide is based on the Complete RPG project structure as of the index creation date. Always verify asset paths and class names in your specific project version.*