# Complete RPG Project Index

## Project Overview
**Project Path:** `H:\New folder\Rpg Project\CompleteRPG`
**Content Root:** `Content/CompleteRPG/`
**Engine:** Unreal Engine (version TBD)

---

## Directory Structure

### Content/CompleteRPG/
```
├── Blueprints/           # All Blueprint assets
├── Maps/                 # Level maps
├── UI/                   # UI Widgets and Textures
└── [Other folders]
```

---

## Blueprints Folder Structure

### Blueprints/Combat/
- **AI/** - AI Behavior Trees, Tasks, Services, Decorators
  - `Tasks/` - Combat AI tasks (Attack, Block, Dodge, MoveToTarget, etc.)
  - `Services/` - AI services (CheckHealth, CheckTarget, UpdateTarget)
  - `Decorators/` - AI decorators (CanAttack, HasTarget, InRange, etc.)
- **AC_MeleeCombat.uasset** - Melee Combat Actor Component
- **AC_RangedCombat.uasset** - Ranged Combat Actor Component
- **BP_CombatManager.uasset** - Combat Manager Blueprint
- **DT_CombatAbilities.uasset** - Combat Abilities Data Table
- **E_CombatAbility.uasset** - Combat Ability Enum
- **S_CombatAbility.uasset** - Combat Ability Struct

### Blueprints/Combat/AI/ (Detailed)
- **BTT_Attack.uasset** - Attack Task
- **BTT_Block.uasset** - Block Task
- **BTT_Dodge.uasset** - Dodge Task
- **BTT_MoveToTarget.uasset** - Move to Target Task
- **BTT_SelectAttack.uasset** - Select Attack Task
- **BTT_Wait.uasset** - Wait Task
- **BT_EnemyCombat.uasset** - Enemy Combat Behavior Tree
- **BTS_CheckHealth.uasset** - Check Health Service
- **BTS_CheckTarget.uasset** - Check Target Service
- **BTS_UpdateTarget.uasset** - Update Target Service
- **AIController_Enemy.uasset** - Enemy AI Controller

### Blueprints/Dialogue/
- **MainQuest/** - Main Quest Dialogue Characters
  - `BP_LittleBrother.uasset`
  - `BP_OldHouseMan.uasset`
  - `BP_QuestDialChar.uasset`
- **SideQuests/** - Side Quest Dialogue Characters
  - `BP_NeckleCharacter.uasset`
  - `BP_ThievesTask.uasset`
- **AC_DialogueSystem.uasset** - Dialogue System Actor Component
- **BP_AdvancedCamActor.uasset** - Advanced Camera Actor
- **BP_CameraHelper.uasset** - Camera Helper
- **BP_CasualCharacter.uasset** - Casual Character
- **BP_DialogueCharacter.uasset** - Dialogue Character Base
- **BP_PatrolPoint.uasset** - Patrol Point
- **BP_TravelMan.uasset** - Travel Manager

### Blueprints/Eagle/
- **AC_Eagle.uasset** - Eagle Actor Component
- **BP_FlyingPawn.uasset** - Flying Pawn

### Blueprints/Effects/
- **AC_EffectHandle.uasset** - Effect Handler
- **BP_BloodEffect.uasset** - Blood Effect
- **BP_EffectDamageArea.uasset** - Effect Damage Area
- **BP_FireEffect.uasset** - Fire Effect
- **BP_ToxicEffect.uasset** - Toxic Effect
- **DT_EffectsMapping.uasset** - Effects Mapping Data Table
- **E_VisualEffects.uasset** - Visual Effects Enum
- **S_EffectsMapping.uasset** - Effects Mapping Struct

### Blueprints/FallDamage/
- **AC_FallDamage.uasset** - Fall Damage Actor Component
- **BP_NoFallDamage.uasset** - No Fall Damage Blueprint
- **DT_FallSound.uasset** - Fall Sound Data Table
- **E_FallType.uasset** - Fall Type Enum
- **FC_FallDamage.uasset** - Fall Damage Function Library
- **S_FallSound.uasset** - Fall Sound Struct

### Blueprints/Footsteps/
- **AC_Footsteps.uasset** - Footsteps Actor Component
- **BP_FootstepEmitter.uasset** - Footstep Emitter
- **BP_FootstepHelper.uasset** - Footstep Helper

### Blueprints/GameSettings/
- **DT_GameSettings.uasset** - Game Settings Data Table
- **E_UnlockType.uasset** - Unlock Type Enum
- **S_GameSettings.uasset** - Game Settings Struct

### Blueprints/IK/
- **HeadRotation/** - Head Rotation IK
  - `AC_HeadRotator.uasset`
  - `BP_I_HeadRotation.uasset`
- **AC_FootIK.uasset** - Foot IK Actor Component
- **BP_I_FootIK.uasset** - Foot IK Interface
- **E_WhatChange.uasset** - What Change Enum

### Blueprints/Information/ (Data Structures)
This is the core data layer with all structs, enums, and data tables.

#### Information/AIStates/
- `E_Health_AI.uasset` - AI Health Enum
- `E_MovementState_AI.uasset` - AI Movement State Enum
- `E_Patrol_AI.uasset` - AI Patrol Enum
- `E_State_AI.uasset` - AI State Enum

#### Information/Alchemy/
- `DT_Alchemy.uasset` - Alchemy Data Table
- `E_AlchemyType.uasset` - Alchemy Type Enum
- `E_AlchemyWidgetType.uasset` - Alchemy Widget Type Enum
- `S_Alchemy.uasset` - Alchemy Struct
- `WidgetSetup/` - Alchemy Widget Setup Structs

#### Information/Area/
- `DT_Areas.uasset` - Areas Data Table
- `E_AreaOwners.uasset` - Area Owners Enum
- `S_AreaInfoStat.uasset` - Area Info Stat Struct
- `S_AreaStateStat.uasset` - Area State Stat Struct

#### Information/BooksInfo/
- `DT_BpoksInfo.uasset` - Books Info Data Table
- `S_BookDynamic.uasset` - Book Dynamic Struct
- `S_BookInfo.uasset` - Book Info Struct

#### Information/CharactersInfo/
- `AC_CharactersInformation.uasset` - Characters Info Actor Component
- `BP_Save_Characters.uasset` - Save Characters Blueprint
- `DT_CharacterInformation.uasset` - Character Information Data Table
- `E_JobTypes.uasset` - Job Types Enum
- `S_CharacterDynam.uasset` - Character Dynamic Struct
- `S_CharacterInfoStat.uasset` - Character Info Stat Struct

#### Information/Combat/
- `E_AttackType.uasset` - Attack Type Enum
- `E_Combat_AI.uasset` - Combat AI Enum
- `E_HitDirection.uasset` - Hit Direction Enum
- `E_WeaponType.uasset` - Weapon Type Enum

#### Information/CombatInformation/
- `DataTable/` - Combat Data Tables
  - `DT_AI_Animations.uasset`
  - `DT_FightAnimations.uasset`
  - `DT_UnarmedAnimations.uasset`
- `RotationMovementComponent/` - Rotation Movement Components
- `S_Axis.uasset` - Axis Struct
- `Struct/` - Combat Structs
  - `S_CombatMontage.uasset`

#### Information/CreaturesInfo/
- `DT_CreatureInfo.uasset` - Creature Info Data Table
- `S_CreatureDynamic.uasset` - Creature Dynamic Struct
- `S_CreatureInfo.uasset` - Creature Info Struct
- `S_CreatureWeakness.uasset` - Creature Weakness Struct

#### Information/DialogueInfo/
- `Enums/` - Dialogue Enums
  - `e_DialogueSelection.uasset`
  - `E_OptionType.uasset`
- `Structures/` - Dialogue Structs
  - `DT_CharacterTalk.uasset`
  - `DT_DialogueInfo.uasset`
  - `S_CharacterTalk.uasset`
  - `S_CharacterTimer.uasset`
  - `S_DialogueInfo.uasset`
  - `S_DialogueInfoNew.uasset`
  - `S_DialogueOption.uasset`
  - `S_OptionInfoNew.uasset`

#### Information/Effects/
- `DT_EffectsInformation.uasset` - Effects Information Data Table
- `S_EffectsInformation.uasset` - Effects Information Struct

#### Information/FootSteps/
- `DT_Footsteps.uasset` - Footsteps Data Table
- `DT_HorseSteps.uasset` - Horse Steps Data Table
- `S_FootstepType.uasset` - Footstep Type Struct

#### Information/Inventory/
- `DT_SubslotIcon.uasset` - Subslot Icon Data Table
- `DT_SubslotsArray.uasset` - Subslots Array Data Table
- `E_InventoryOwnerType.uasset` - Inventory Owner Type Enum
- `E_InventorySort.uasset` - Inventory Sort Enum
- `E_MoveType.uasset` - Move Type Enum
- `S_SubslotIcon.uasset` - Subslot Icon Struct
- `S_SubslotsArray.uasset` - Subslots Array Struct

#### Information/Items/
- **Armor/** - Armor Items
  - `DT_ArmorInformation.uasset`
  - `E_ArmorType.uasset`
  - `S_ArmorInformation.uasset`
- **BombsInfo/** - Bomb Items
  - `DT_BombInfo.uasset`
  - `S_Bomb.uasset`
- **FoodInfo/** - Food Items
  - `DT_FoodInformation.uasset`
  - `E_FoodEffect.uasset`
  - `S_EffectValues.uasset`
  - `S_Food.uasset`
- **Modifications/** - Item Modifications
  - `DT_Modification.uasset`
  - `S_Modification.uasset`
  - `S_ModificationHandle.uasset`
- **Rarity/** - Item Rarity
  - `DT_RarityColor.uasset`
  - `E_ItemRarity.uasset`
  - `S_RarityColor.uasset`
- **Weapon/** - Weapon Items
  - `DT_WeapInfo.uasset`
  - `E_WeaponTypeLong.uasset`
  - `S_DamageRange.uasset`
  - `S_WeaponInformation.uasset`
- `DT_Items.uasset` - Main Items Data Table
- `E_ItemSubtype.uasset` - Item Subtype Enum
- `E_ItemType.uasset` - Item Type Enum
- `S_ItemsInventory.uasset` - Items Inventory Struct
- `S_ItemStatic.uasset` - Item Static Struct
- `S_RewardStat.uasset` - Reward Stat Struct

#### Information/PlayerInfo/
- `Chances/` - Effect Chances
  - `E_Effects.uasset`
  - `S_EffectChance.uasset`
- `Particles/` - Particle Effects
  - `DT_ParticleEffects.uasset`
  - `S_ParticleEffect.uasset`
- `DT_HorseSpeed.uasset` - Horse Speed Data Table
- `DT_Speed.uasset` - Speed Data Table
- `DT_StaminaConsumption.uasset` - Stamina Consumption Data Table
- `E_WalkState.uasset` - Walk State Enum
- `S_StaminaConsumption.uasset` - Stamina Consumption Struct
- `S_WalkState.uasset` - Walk State Struct

#### Information/Quests/ (QUEST SYSTEM CORE)
- `DT_Quests.uasset` - **Main Quests Data Table**
- `E_QuestCompleteType.uasset` - **Quest Completion Type Enum**
- `S_QuestDynam.uasset` - **Quest Dynamic Struct**
- `S_QuestsMain.uasset` - **Quest Main Struct**
- `S_SubtaskComplete.uasset` - **Subtask Complete Struct**

#### Information/Saves/
- `Widgets/` - Save Widgets
  - `S_PlayerViewSave.uasset`
- `BP_Save_items.uasset` - Save Items Blueprint
- `BP_SaveSaveBlueprints.uasset` - Save Blueprints Blueprint
- `S_AreaSave.uasset` - Area Save Struct
- `S_OtherMoneyAndInventory.uasset` - Other Money & Inventory Struct
- `S_SaveHitActor.uasset` - Save Hit Actor Struct
- `S_SaveQuestAct.uasset` - **Save Quest Actor Struct**
- `S_SaveSaveBlueprint.uasset` - Save Save Blueprint Struct
- `S_SaveWorldItem.uasset` - Save World Item Struct
- `S_SaveWorldParts.uasset` - Save World Parts Struct

#### Information/Skills/
- `DataTable/` - Skills Data Tables
  - `DT_Color_Icon_Skill.uasset`
  - `DT_Skills.uasset`
  - `DT_SubAndSkill.uasset`
  - `DT_SubskillIcon.uasset`
  - `DT_SubslotSkills.uasset`
- `Enums/` - Skills Enums
  - `E_SkillSubtype.uasset`
  - `E_SkillType.uasset`
- `Structs/` - Skills Structs
  - `S_ColorSkillIcon.uasset`
  - `S_EffectChances.uasset`
  - `S_SaveSkillUpgrade.uasset`
  - `S_Skill.uasset`
  - `S_SkillAndSubskill.uasset`
  - `S_SkillDynamic.uasset`
  - `S_SubskillIcon.uasset`
  - `S_SubslotSkills.uasset`

#### Information/Tasks/
- `DT_TaskInformation.uasset` - Task Information Data Table
- `E_TaskType.uasset` - Task Type Enum
- `S_PlaceTask.uasset` - Place Task Struct
- `S_pTaskList.uasset` - Task List Struct

#### Information/Tutorial/
- `DT_Tutorial.uasset` - Tutorial Data Table
- `S_Tutorial.uasset` - Tutorial Struct
- `S_TutorialDynamic.uasset` - Tutorial Dynamic Struct

#### Information/Widgets/
- `DT_DefaultMapping.uasset` - Default Mapping Data Table
- `E_InteractTypes.uasset` - Interact Types Enum
- `E_MainPromptType.uasset` - Main Prompt Type Enum
- `S_DefaultMapping.uasset` - Default Mapping Struct

#### Information/WorldActor/
- `DT_WorldActors.uasset` - World Actors Data Table
- `E_WorldActor.uasset` - World Actor Enum
- `S_ExpRange.uasset` - Exp Range Struct
- `S_MoneyRange.uasset` - Money Range Struct
- `S_WorldActor.uasset` - World Actor Struct

#### Information/WorldMap/
- `DT_DrawObjectsMapSize.uasset` - Draw Objects Map Size Data Table
- `DT_LevelMap.uasset` - Level Map Data Table
- `E_ObjectType.uasset` - Object Type Enum
- `E_TargetPointType.uasset` - Target Point Type Enum
- `S_DrawObjectsPerc.uasset` - Draw Objects Percentage Struct
- `S_LevelMap.uasset` - Level Map Struct
- `S_MarkerInformation.uasset` - Marker Information Struct
- `S_TravelMap.uasset` - Travel Map Struct

#### Information/WorldParts/
- `AreaEmblem/` - Area Emblems
  - `DT_AreaEmblem.uasset`
  - `S_AreaEmblem.uasset`
- `DT_WorldParts.uasset` - World Parts Data Table
- `E_CollisionTypeWP.uasset` - Collision Type Enum
- `S_WorldPart.uasset` - World Part Struct
- `S_WorldPartDynamic.uasset` - World Part Dynamic Struct

### Blueprints/InteractActors/
- **Doors/** - Door Interactions
  - `BP_DoorsSave.uasset`
  - `BP_InteractDoor.uasset`
  - `BP_LockedDoor.uasset`
  - `S_SaveDoor.uasset`
- **InteractItems/** - Interactive Items
  - `BP_GemWorld.uasset`
  - `BP_HitableItem.uasset`
  - `BP_InteractKey.uasset`
  - `BP_InvItem.uasset`
  - `BP_StoneWorld.uasset`
- `BP_BagWithNeckle.uasset`
- `BP_BigBagMoney.uasset`
- `BP_HardChest.uasset`
- `BP_InteractActor.uasset` - Base Interact Actor
- `BP_MultBag.uasset`
- `BP_SimpleChest.uasset`
- `BP_StarterChest.uasset`

### Blueprints/Inventory/
- `BP_InventoryHelper.uasset`
- `BP_Spawner.uasset`
- `FC_WeightSpeed.uasset`

### Blueprints/Ladder/
- `AC_LadderSystem.uasset` - Ladder System Actor Component
- `AC_WallClimbSystem.uasset` - Wall Climb System Actor Component
- `BP_LadderBase.uasset` - Ladder Base
- `BP_WallClimbBase.uasset` - Wall Climb Base
- `Enum_LadderState.uasset` - Ladder State Enum

### Blueprints/Lock/
- `AC_LockedActor.uasset` - Locked Actor Component
- `BP_LockedActorRender.uasset` - Locked Actor Render

### Blueprints/MapComponents/
- **ComponentsSaves/** - Map Component Save Systems
  - `Quests/` - Quest Saves
    - `BP_Save_Quests.uasset`
    - `S_qLocation.uasset`
    - `S_SaveQuestCharacter.uasset`
  - `BP_Save_Areas.uasset`
  - `BP_Save_Exp.uasset`
  - `BP_Save_Inventory.uasset`
  - `BP_Save_Money.uasset`
  - `BP_Save_Time.uasset`
- **Interaction/**
  - `AC_Interaction.uasset` - Interaction Actor Component
  - `BP_InteractionSpheresHelper.uasset`
- **Minimap/**
  - `AC_Minimap.uasset` - Minimap Actor Component
  - `BP_MinimapHandler.uasset`
- **PlayerState/**
  - `AC_ExpSystem.uasset` - Experience System Actor Component
  - `AC_Inventory.uasset` - Inventory Actor Component
  - `AC_MoneySystem.uasset` - Money System Actor Component
- **WorldMap/**
  - `AC_WorldMap.uasset` - World Map Actor Component
  - `BP_MapTargetPoint.uasset`
  - `BP_Marker.uasset`
- `AC_QuestsHandler.uasset` - **Quests Handler Actor Component**

### Blueprints/MultipleItems/
- `AC_MultipleItems.uasset` - Multiple Items Actor Component

### Blueprints/Other/
- **Interfaces/**
  - `BP_I_CanBeAttacked.uasset` - Can Be Attacked Interface
  - `BP_I_CanBeFocused.uasset` - Can Be Focused Interface
  - `BP_I_Interact.uasset` - Interact Interface
  - `BP_I_Widgets.uasset` - Widgets Interface
- `BP_ThirdPersonGameMode.uasset` - Third Person Game Mode
- `BPL_DataTableSlotInfo.uasset` - Data Table Slot Info Blueprint Library
- `BPL_WidgetsMacro.uasset` - Widgets Macro Blueprint Library
- `SM_MasterClass.uasset` - Master Class Struct/Object

### Blueprints/Player/
- `AC_FocusTarget.uasset` - Focus Target Actor Component
- `AC_PlayerCharaacteristics.uasset` - Player Characteristics Actor Component
- `AC_PlayerCurrentState.uasset` - Player Current State Actor Component
- `AC_SavePlayerLocation.uasset` - Save Player Location Actor Component
- `AC_SpeedChange.uasset` - Speed Change Actor Component

### Blueprints/PlayerRender/
- `BP_RenderMesh.uasset` - Render Mesh Blueprint
- `M_MeshRender.uasset` - Mesh Render Material
- `RT_MeshRender.uasset` - Mesh Render Render Target

### Blueprints/Portal/
- `BP_Portal.uasset` - Portal Blueprint

### Blueprints/Quests/ (QUEST SYSTEM BLUEPRINTS)
- `AC_QuestActor.uasset` - **Quest Actor Component**
- `BP_QuestActor.uasset` - **Quest Actor Blueprint**
- `BP_QuestCharacter.uasset` - **Quest Character Blueprint**
- `BP_QuestPlaceHelper.uasset` - **Quest Place Helper Blueprint**

### Blueprints/Saves/
- `BP_FirstEnterSave.uasset` - First Enter Save
- `BP_Save.uasset` - Main Save Blueprint
- `BP_SaveLocation.uasset` - Save Location Blueprint
- `BP_SavePlayerCharacter.uasset` - Save Player Character Blueprint
- `BP_SkillsSave.uasset` - Skills Save Blueprint

### Blueprints/Shakes/
- `BP_ShakeExample.uasset` - Shake Example

### Blueprints/Skills/
- `AC_Skills.uasset` - Skills Actor Component

### Blueprints/Skysphere/
- `Curves/` - Sky Curves
  - `FC_CloudNoise1.uasset`
  - `FC_CloudNoise2.uasset`
- `BP_SkySphere.uasset` - Sky Sphere Blueprint

### Blueprints/SlowDown/
- `BP_SlowDown.uasset` - Slow Down Blueprint

### Blueprints/Spells/
- **Bombs/** - Spell Bombs
  - `BP_Arrow.uasset`
  - `BP_BombBase.uasset`
  - `BP_FireBomb.uasset`
  - `BP_FrostBomb.uasset`
- **StartAttachers/** - Spell Attachers
  - `BP_AttacherBase.uasset`
  - `BP_FireballAttacher.uasset`
  - `BP_FireBombAttacher.uasset`
  - `BP_FrostBombAttacher.uasset`
- `BP_Fireball.uasset` - Fireball Spell
- `BP_FrostSpell.uasset` - Frost Spell
- `BP_ImpactSpell.uasset` - Impact Spell
- `BP_ProjectilePrediction.uasset` - Projectile Prediction
- `BP_SpellBase.uasset` - Spell Base
- `DT_SpellsInfo.uasset` - Spells Info Data Table
- `E_ActiveType.uasset` - Active Type Enum
- `S_Range.uasset` - Range Struct
- `S_SpellInformation.uasset` - Spell Information Struct

### Blueprints/Targeting/
- `BP_ArrowHelper.uasset` - Arrow Helper

### Blueprints/TimeManagment/
- **DayNight/**
  - `FC_DayNightIntensity.uasset`
  - `S_FTime.uasset`
- `AC_TimeManager.uasset` - Time Manager Actor Component
- `BP_TimeCamera.uasset` - Time Camera Blueprint

### Blueprints/Torch/
- `BP_AttachCrossbow.uasset` - Attach Crossbow
- `BP_Torch.uasset` - Torch Blueprint

### Blueprints/Tutorial/
- `AC_Tutorial.uasset` - Tutorial Actor Component
- `BP_SaveTutorial.uasset` - Save Tutorial Blueprint

### Blueprints/Water/
- `AC_Swimming.uasset` - Swimming Actor Component
- `BP_Water.uasset` - Water Blueprint

### Blueprints/Weather/
- **Effects/** - Weather Effects
  - `Blueprints/` - Weather Effect Blueprints
  - `Materials/` - Weather Materials
  - `Particles/` - Weather Particles
  - `Sound/` - Weather Sounds
  - `Textures/` - Weather Textures
- **Materials/** - Weather Materials
- **Particles/** - Weather Particles
- `AC_WeatherScreenEffect.uasset` - Weather Screen Effect
- `BP_WeatherManager.uasset` - Weather Manager Blueprint
- `DT_WeatherTypes.uasset` - Weather Types Data Table
- `E_WeatherState.uasset` - Weather State Enum
- `E_YearType.uasset` - Year Type Enum
- `FC_AlphaCurve.uasset` - Alpha Curve Function Library
- `FC_CloudsSun.uasset` - Clouds Sun Function Library
- `S_WeatherSettings.uasset` - Weather Settings Struct

### Blueprints/WidgetHandler/
- `AC_MainWidgetHandler.uasset` - Main Widget Handler Actor Component

### Blueprints/WorldParts/
- `BP_WorldPart.uasset` - World Part Blueprint

---

## Maps

### Content/CompleteRPG/Maps/
- `L_MainLevel.umap` - **Main Game Level**
- `L_Menu.umap` - **Main Menu Level**
- `L_TravelMap.umap` - **Travel Map Level**
- `L_MainLevel_BuiltData.uasset` - Main Level Built Data
- `L_Menu_BuiltData.uasset` - Menu Level Built Data
- `L_TravelMap_BuiltData.uasset` - Travel Map Built Data
- `L_MainLevel_0_sharedassets/` - Shared Assets for Main Level

---

## UI Folder Structure

### UI/Textures/ (Extensive texture library)
- **Compass/** - Compass textures
- **DayNight/** - Day/Nycle cycle textures
- **Eagle/** - Eagle vision textures
- **Emblems/** - Area emblems
- **Gems/** - Modification gems (22 variations)
- **Glossary/** - Books, Characters, Creatures
- **InventorySlots/** - Inventory slot textures
- **Item/** - Item textures (Armor, Bombs, Bottles, Jewelry, Weapon)
- **Items/** - General item textures
- **Lockpick/** - Lockpick textures
- **MainGameplayGUI/** - Main GUI textures (Stats, Backgrounds)
- **Map/** - Map textures (MapImages, Minimap)
- **Menu/** - Menu textures
- **Mouse/** - Mouse cursor textures
- **Quests/** - Quest state textures (Active, Done, InProgress, NotActive)
- **Skills/** - Skill textures (DNA, spells, etc.)
- **Tasks/** - Task textures (MapTasks, Quests)
- **Tutorial/** - Tutorial textures
- **UpgradeSlot/** - Upgrade slot textures
- **WorldActors/** - World actor textures

### UI/Widgets/ (Complete UI System)
- **Alchemy/** - Alchemy UI (Alchemyst, Crafter, Fix, Parts, RemoveModification)
- **AnnounceScreen/** - Announcement widgets
- **Compas/** - Compass widgets
- **Dialogue/** - Dialogue widgets
- **Eagle/** - Eagle vision widgets
- **Effects/** - Effect widgets
- **Glossary/** - Glossary widgets (Books, Characters, Creatures, Tutorial)
- **InteractItems/** - Interactive item widgets
- **Inventory/** - Inventory system (Modification, MultipleItems, Sort, Storage, UpgradeSlot)
- **Lockpick/** - Lockpick widgets
- **MainGameplayGUI/** - Main gameplay GUI
- **Menu/** - Menu widgets (Main, Pause, Save, Settings, Loading)
- **Other/** - Miscellaneous widgets (BossFight, Crossbow, FadeOut, InBattle, etc.)
- **Player/** - Player widgets (Stats, Death, LevelUp, etc.)
- **Quests/** - **Quest UI System** (New/ with QuestSlot, QuestSubSlot, QuestInfo, etc.)
- **RewardAnnounce/** - Reward announcement
- **ScreenFastBinds/** - Fast binds screen
- **Settings/** - Settings widgets
- **Skills/** - Skills UI (Setup, Subslot, SetSpellsRow)
- **Spells/** - Spell widgets
- **WorldMap/** - World map widgets (Minimap, Quest, WorldPlace)

---

## Key Systems Identified

### 1. Quest System (Core)
- **Data Layer:** `Information/Quests/` - DT_Quests, E_QuestCompleteType, S_QuestsMain, S_QuestDynam, S_SubtaskComplete
- **Blueprint Layer:** `Quests/` - AC_QuestActor, BP_QuestActor, BP_QuestCharacter, BP_QuestPlaceHelper
- **Map Component:** `MapComponents/AC_QuestsHandler.uasset`
- **Save System:** `MapComponents/ComponentsSaves/Quests/` - BP_Save_Quests, S_SaveQuestCharacter
- **UI:** `Widgets/Quests/` - Complete quest UI with New/ subfolder for modern quest UI

### 2. Combat & AI System
- Full Behavior Tree system in `Combat/AI/`
- Enemy AI Controller, Tasks, Services, Decorators
- Melee and Ranged combat components

### 3. Dialogue System
- Main Quest and Side Quest characters
- Dialogue data tables and structures
- Camera system for dialogues

### 4. Inventory & Items System
- Comprehensive item system (Armor, Weapons, Bombs, Food, Modifications)
- Rarity system
- Inventory management with storage, sorting, upgrades

### 5. Skills & Spells System
- Skill trees with subskills
- Spell system (Fireball, Frost, Impact, Bombs)
- DNA/skill progression system

### 6. Save/Load System
- Modular save components for each system
- Quest save handling
- Player state persistence

### 7. World Systems
- Area system with emblems
- World map with minimap and fast travel
- Time management (Day/Night)
- Weather system
- Portal system

### 8. Character Systems
- Foot IK, Head rotation
- Ladder/Climbing
- Swimming
- Torch/Crossbow attachment

---

## Next Steps for Quest Creation

To create a kill quest, you'll need to:
1. Examine `DT_Quests` data table structure
2. Check `E_QuestCompleteType` enum for "Kill" type
3. Look at `BP_QuestActor` and `AC_QuestActor` for quest logic
4. Check `AC_QuestsHandler` for quest management
5. Review `BP_QuestCharacter` for quest-giving NPCs
6. Check how enemy death events connect to quest system

---

## A TALE OF THE NOBLE — Season 1 (content map)

**Status:** Season 1 data/blueprints/level content exists but is **not QA-passed**. Test script: `.opencode/QA_A_TALE_OF_THE_NOBLE.md` (blocked until live editor/MCP). Design source: `.opencode/A_TALE_OF_THE_NOBLE_PLAN.md`. Page-text source of truth: `.opencode/Corrupted_Pages_Source.md`.

### Asset locations

| Content | Path / asset | Notes |
| --- | --- | --- |
| Quests | `/Game/CompleteRPG/Blueprints/Information/Quests/DT_Quests` | `Q_MadmansTale`, `Q_TheWolf`, `Q_RemnantsOfDraconia`, `Q_TheWarDemon`, `Q_TheFallenNoble`; localized descriptions, Kill + Speak subtasks, page/XP/gold rewards, `nextQuest` |
| Tasks | `/Game/CompleteRPG/Blueprints/Information/Tasks/DT_TaskInformation` | Kill/Speak subtask rows behind the 5 quests |
| Items | `/Game/CompleteRPG/Blueprints/Information/Items/DT_Items` | `CP_CorruptedPage_01..10` items (`bookInfo` → book row; `picture` → `/Game/CompleteRPG/UI/Textures/Glossary/Books/T_Book_2`) |
| Books | `/Game/CompleteRPG/Blueprints/Information/BooksInfo/DT_BpoksInfo` | `CP_CorruptedPage_01..10`, `bookText` placeholder text |
| Dialogue | `/Game/CompleteRPG/Blueprints/Information/DialogueInfo/Structures/DT_DialogueInfo` | 185 `Tale_*` rows: Merrow 20, Yeva 18, Aldric 18, Rhodric 18, Seraphine 18, Blackstone Q1–Q5 93 |
| Areas | `/Game/CompleteRPG/Blueprints/Information/Area/DT_Areas` | **Missing** `Area_Rowan/Kharan/Draconia/Sannis` rows; no `BP_Area` actors in level |
| Giver BP | `BP_TaleQuestGiver` | `BeginPlay` binds boss `OnDeath`; 5 states; `PrerequisiteGiver` chain gating; `AC_QuestsHandler` log integration |
| Player | `BP_RaiiBloodRaven` (replaces `BP_MyPlayerCharacter`) | Blood-Raven identity; confirm exact path with `FindAssets` |
| Enemies | `/Game/MyGame/Quests/Bosses/` | Bosses `BP_Boss_Kaiidojr/_Druga/_Drugiin/_Raiilor/_Kaidon/_Kaidiin/_Kaidos`; soldiers `BP_Soldier_Siege`, `BP_Soldier_Royal` (+ skins); parent chain `BP_Warrior_AI` → `OnDeath` |
| Level | `/Game/MyGame/Maps/L_MadmansTale` | 4 town text signs, navmesh, `PlayerStart`, `TriggerBox_0` (see gaps) |
| Game mode | `/Game/MyGame/Blueprints/GM_MyGameMode` | Child of `BP_ThirdPersonGameMode` |

### Quest order, givers, towns, bosses, pages

`Q_MadmansTale` → `Q_TheWolf` → `Q_RemnantsOfDraconia` → `Q_TheWarDemon` → `Q_TheFallenNoble`. NPC `PrerequisiteGiver` gating is authoritative; `nextQuest` mirrors it.

| # | Quest | Giver — town | Boss(es) | Pages |
| --- | --- | --- | --- | --- |
| 1 | `Q_MadmansTale` | Merrow the Mad Soldier — Town of Rowan | Kaiidojr, Lord of Sieges | 01, 02 |
| 2 | `Q_TheWolf` | Huntress Yeva — Kharan Town | Druga, the Dead Walker | 03 |
| 3 | `Q_RemnantsOfDraconia` | Elder Aldric — Forest Town of Draconia | Drugiin, the Demon Priest | 04, 05 |
| 4 | `Q_TheWarDemon` | Captain Rhodric — Sannis | Raiilor, King of Draga | 06, 07 |
| 5 | `Q_TheFallenNoble` | Lady Seraphine — Town of Rowan | Kaidon + Kaidiin + Kaidos (all 3 princes) | 08, 09, 10 |

### Pages, Fab slots, dialogue

- `CP_CorruptedPage_01..10` rows exist in `DT_Items` and `DT_BpoksInfo`. All `bookText` values are **placeholders**; swap only the body of `NSLOCTEXT("TaleOfTheNoble", "<RowID>_Text", "...")`, keep the key, remove the `[Placeholder - final page text pending from the Corrupted Pages document]` suffix, optionally update `DT_Items.description`, then `SaveAsset`. Exact 6-step procedure and all 10 rows: `.opencode/Corrupted_Pages_Source.md`. No "all 10 pages" hook yet.
- Fab slots are labelled only (`Dark Knight`, `Knight_Gold_Black_Brown`, `SKM_Assassin_Skin1..4`, female NPC clothes); Fab assets not installed.
- Dialogue rows use the `Tale_*` prefix, grouped per giver above (plus Blackstone Q1–Q5). Verify exact row names with `DataTableToolset.ListRows`.

### Outstanding gaps

- `CP_CorruptedPage_10` in `DT_Items`/`DT_BpoksInfo` but **missing from `DT_Quests`** (Q5 rewards).
- Saved `L_MadmansTale.umap` has only 1 giver (`NPC_Q1_Merrow_MadSoldier`), 1 boss (`Boss_Kaiidojr_LordOfSieges`), 2 soldiers, 4 text signs, navmesh, `PlayerStart`, `TriggerBox_0` — not 5 NPCs / 7 bosses / 4 soldiers.
- No `DT_Areas` area rows and no `BP_Area` actors; towns are text signs only.
- Compile warning `BPL_DataTableSlotInfo.GetCharacterInfo` (`S_CreatureInfo` vs `S_CharacterInfoStat`) unfixed.
- Player/boss/soldier BPs committed in `ec80fde`; NPC `QuestState` not persisted by save system.
- Run `.opencode/QA_A_TALE_OF_THE_NOBLE.md` once the live editor/MCP is connected.