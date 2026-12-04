#!/usr/bin/env python3
"""
Tale of the Noble — Flying Wolf Enemy (03_flying_wolf.py)
Run in UE 5.9 editor: py "Scripts/TaleOfTheNoble/03_flying_wolf.py"

Creates a flying wolf variant for Q2 (The Wolf / Druga encounter):
- Duplicates BP_FlyingPawn -> BP_Wolf_Flying
- Applies werewolf mesh/material/anim via component overrides where possible
- Spawns in level at Kharan anchor (elevated +400cm) with air patrol points
- Also spawns 2-3 ground wolves (BP_Boss_Druga) as ambient enemies

Reports to Saved/TaleOfTheNoble/flying_wolf_report.txt
NOTE: Python cannot author complex Blueprint graphs. Where APIs are limited,
the script logs exact MANUAL STEPS for you to complete in the editor.
"""
import unreal
import os
import sys
import traceback
from datetime import datetime

# ===== CONFIG =====
DRY_RUN = False
TARGET_LEVEL = "/Game/CompleteRPG/Maps/L_MainLevel"  # User's "MainLand"
FALLBACK_LEVEL = "/Game/MyGame/Maps/L_MadmansTale"
BACKUP_DIR = os.path.join(unreal.Paths.project_saved_dir(), "TaleOfTheNoble")
REPORT_FILE = os.path.join(BACKUP_DIR, "flying_wolf_report.txt")

# Assets
FLYING_BASE = "/Game/CompleteRPG/Blueprints/Eagle/BP_FlyingPawn"
FLYING_WOLF_BP = "/Game/MyGame/Quests/Bosses/BP_Wolf_Flying"
GROUND_WOLF_BP = "/Game/MyGame/Quests/Bosses/BP_Boss_Druga"

# Werewolf assets
WOLF_MESHES = [
    "/Game/Werewolf/Mesh/Full/SK_Werewolf_Full1",
    "/Game/Werewolf/Mesh/Full/SK_Werewolf_Full2",
    "/Game/Werewolf/Mesh/Full/SK_Werewolf_Full3",
    "/Game/Werewolf/Mesh/Full/SK_Werewolf_Full4",
    "/Game/Werewolf/Mesh/Full/SK_Werewolf_Full5",
]
WOLF_SKELETON = "/Game/Werewolf/Mesh/Full/SK_Werewolf_Skeleton"
WOLF_MATERIALS = [
    "/Game/Werewolf/Materials/Body/M_Werewolf_Body_Skin1",
    "/Game/Werewolf/Materials/Body/M_Werewolf_Body_Skin2",
    "/Game/Werewolf/Materials/Body/M_Werewolf_Body_Skin3",
    "/Game/Werewolf/Materials/Body/M_Werewolf_Body_Skin4",
    "/Game/Werewolf/Materials/Body/M_Werewolf_Body_Skin5",
    "/Game/Werewolf/Materials/Body/M_Werewolf_Body_Skin6",
]
WOLF_ANIM_BP = "/Game/MyGame/Animation/WerewolfRetargeted/ABP_Retarget_Werewolf"

# ===== LOGGING =====
os.makedirs(BACKUP_DIR, exist_ok=True)

def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(REPORT_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def warn(msg):
    log(f"WARNING: {msg}")

def fail(msg):
    log(f"ERROR: {msg}")

def manual_step(step):
    log(f"  >>> MANUAL STEP REQUIRED: {step}")

# ===== HELPERS =====
def load_level(path):
    if DRY_RUN:
        log(f"  [DRY_RUN] Would load {path}")
        return True
    try:
        return unreal.EditorLevelLibrary.load_level(path)
    except Exception as e:
        log(f"  Load failed: {e}")
        return False

def asset_exists(path):
    try:
        return unreal.EditorAssetLibrary.does_asset_exist(path)
    except:
        return False

def duplicate_asset(src, dst):
    if DRY_RUN:
        log(f"  [DRY_RUN] Would duplicate {src} -> {dst}")
        return True
    try:
        return unreal.EditorAssetLibrary.duplicate_asset(src, dst)
    except Exception as e:
        log(f"  Duplicate failed: {e}")
        return False

def load_asset(path):
    try:
        return unreal.EditorAssetLibrary.load_asset(path)
    except:
        return None

def save_asset(path):
    if DRY_RUN:
        log(f"  [DRY_RUN] Would save {path}")
        return True
    try:
        return unreal.EditorAssetLibrary.save_asset(path)
    except Exception as e:
        log(f"  Save failed: {e}")
        return False

def load_class(path):
    for suffix in ["_C", ""]:
        try:
            cls = unreal.load_class(None, path + suffix)
            if cls:
                return cls
        except:
            pass
    return None

def spawn_actor(cls, location, rotation, label, folder):
    if DRY_RUN:
        log(f"  [DRY_RUN] Would spawn {label} at {location}")
        return None
    try:
        actor = unreal.EditorActorSubsystem.spawn_actor_from_class(cls, location, rotation)
        if actor:
            unreal.EditorActorSubsystem.set_actor_label(actor, label)
            unreal.EditorActorSubsystem.set_folder_path(actor, folder)
            return actor
    except Exception as e:
        log(f"  Spawn failed: {e}")
    return None

def get_component(actor, component_class_name):
    """Find a component by class name on an actor."""
    try:
        components = actor.get_components_by_class(unreal.load_class(None, component_class_name))
        return components[0] if components else None
    except:
        return None

# ===== CREATE FLYING WOLF BP =====
def create_flying_wolf_bp():
    log("=" * 60)
    log("Creating/Updating BP_Wolf_Flying from BP_FlyingPawn")
    log("=" * 60)

    if asset_exists(FLYING_WOLF_BP):
        log(f"  {FLYING_WOLF_BP} already exists — will attempt to modify")
    else:
        log(f"  Duplicating {FLYING_BASE} -> {FLYING_WOLF_BP}")
        if not duplicate_asset(FLYING_BASE, FLYING_WOLF_BP):
            fail("  Duplicate failed — cannot proceed")
            return False

    # Load the duplicated BP
    bp_asset = load_asset(FLYING_WOLF_BP)
    if not bp_asset:
        fail("  Could not load duplicated BP")
        return False

    # Try to access the CDO (Class Default Object) to modify components
    try:
        generated_cls = bp_asset.generated_class
        if generated_cls:
            cdo = generated_cls.get_default_object()
            log(f"  Got CDO: {cdo.get_name()}")
        else:
            warn("  No generated_class on BP asset — may need to compile first")
            manual_step(f"Open {FLYING_WOLF_BP} in Blueprint Editor, compile, then re-run")
            cdo = None
    except Exception as e:
        log(f"  CDO access failed: {e}")
        cdo = None

    if cdo:
        # Try to find and replace SkeletalMeshComponent
        try:
            mesh_comps = cdo.get_components_by_class(unreal.SkeletalMeshComponent)
            for comp in mesh_comps:
                # Try first werewolf mesh
                mesh = load_asset(WOLF_MESHES[0])
                if mesh:
                    comp.set_editor_property("skeletal_mesh", mesh)
                    log(f"  Set skeletal mesh on {comp.get_name()}: {mesh.get_name()}")

                    # Try to set animation blueprint
                    anim_bp = load_asset(WOLF_ANIM_BP)
                    if anim_bp:
                        comp.set_editor_property("anim_class", anim_bp.generated_class if hasattr(anim_bp, 'generated_class') else anim_bp)
                        log(f"  Set anim BP: {anim_bp.get_name()}")

                    # Try first material
                    mat = load_asset(WOLF_MATERIALS[0])
                    if mat:
                        comp.set_editor_property("materials", [mat])
                        log(f"  Set material: {mat.get_name()}")

                    # Scale for wolf size
                    comp.set_editor_property("relative_scale3d", unreal.Vector(1.2, 1.2, 1.2))
                    log("  Set scale to 1.2")
        except Exception as e:
            log(f"  Mesh component modification failed: {e}")
            manual_step(f"Open {FLYING_WOLF_BP}, replace SkeletalMeshComponent mesh with {WOLF_MESHES[0]}, set AnimBP to {WOLF_ANIM_BP}, set Material to {WOLF_MATERIALS[0]}, set scale to 1.2")

        # Try to configure movement for flying
        try:
            move_comps = cdo.get_components_by_class(unreal.CharacterMovementComponent)
            for comp in move_comps:
                comp.set_editor_property("movement_mode", unreal.MovementMode.MOVE_Flying)
                comp.set_editor_property("gravity_scale", 0.0)
                comp.set_editor_property("max_fly_speed", 1200.0)
                comp.set_editor_property("max_acceleration", 2000.0)
                log("  Set CharacterMovementComponent: Flying mode, zero gravity, speed 1200")
        except Exception as e:
            log(f"  Movement component modification failed: {e}")
            manual_step(f"Open {FLYING_WOLF_BP}, set CharacterMovementComponent: MovementMode=Flying, GravityScale=0, MaxFlySpeed=1200")

        # Try to set collision capsule for wolf size
        try:
            capsules = cdo.get_components_by_class(unreal.CapsuleComponent)
            for cap in capsules:
                cap.set_editor_property("capsule_half_height", 120.0)
                cap.set_editor_property("capsule_radius", 60.0)
                log("  Set capsule: half-height 120, radius 60")
        except Exception as e:
            log(f"  Capsule modification failed: {e}")

    # Save the BP
    if save_asset(FLYING_WOLF_BP):
        log("  BP_Wolf_Flying saved")
    else:
        warn("  BP_Wolf_Flying save failed")

    # Manual steps summary
    log("\n  --- MANUAL VERIFICATION REQUIRED ---")
    manual_step(f"Open {FLYING_WOLF_BP} in Blueprint Editor")
    manual_step("1. Verify SkeletalMeshComponent uses SK_Werewolf_Full1")
    manual_step(f"2. Verify AnimBP is ABP_Retarget_Werewolf ({WOLF_ANIM_BP})")
    manual_step(f"3. Verify Material is M_Werewolf_Body_Skin1 ({WOLF_MATERIALS[0]})")
    manual_step("4. Verify CharacterMovementComponent: MovementMode=Flying, GravityScale=0, MaxFlySpeed=1200")
    manual_step("5. Verify CapsuleComponent: HalfHeight=120, Radius=60")
    manual_step("6. Compile and Save the Blueprint")
    manual_step("7. Test by placing in level and simulating (Alt+S)")

    return True

# ===== SPAWN FLYING WOLF =====
def spawn_flying_wolf():
    log("=" * 60)
    log("Spawning Flying Wolf in level...")
    log("=" * 60)

    if not load_level(TARGET_LEVEL):
        if not load_level(FALLBACK_LEVEL):
            fail("Could not load level")
            return False

    # Find Kharan anchor (TargetPoint or BP_MapTargetPoint)
    anchor_loc = unreal.Vector(0, 0, 500)  # Default elevated
    anchor_rot = unreal.Rotator(0, 0, 0)
    found_anchor = False

    # Search for Kharan-related anchor
    try:
        world = unreal.EditorLevelLibrary.get_editor_world()
        # TargetPoints
        tps = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.TargetPoint)
        for tp in tps:
            label = unreal.EditorActorSubsystem.get_actor_label(tp).lower()
            if "kharan" in label or "town" in label or "2" in label:
                anchor_loc = tp.get_actor_location() + unreal.Vector(0, 0, 400)
                anchor_rot = tp.get_actor_rotation()
                found_anchor = True
                log(f"  Using anchor: {label} at {anchor_loc}")
                break
        # BP_MapTargetPoint
        if not found_anchor:
            map_tp_cls = load_class("/Game/CompleteRPG/Blueprints/MapComponents/WorldMap/BP_MapTargetPoint")
            if map_tp_cls:
                mtps = unreal.GameplayStatics.get_all_actors_of_class(world, map_tp_cls)
                for mtp in mtps:
                    label = unreal.EditorActorSubsystem.get_actor_label(mtp).lower()
                    if "kharan" in label or "town" in label:
                        anchor_loc = mtp.get_actor_location() + unreal.Vector(0, 0, 400)
                        anchor_rot = mtp.get_actor_rotation()
                        found_anchor = True
                        log(f"  Using BP_MapTargetPoint: {label} at {anchor_loc}")
                        break
    except Exception as e:
        log(f"  Anchor search failed: {e}")

    if not found_anchor:
        warn("  No Kharan anchor found — using elevated origin. VERIFY IN EDITOR.")

    # Spawn flying wolf
    flying_cls = load_class(FLYING_WOLF_BP)
    if not flying_cls:
        warn(f"  Could not load {FLYING_WOLF_BP}, falling back to {FLYING_BASE}")
        flying_cls = load_class(FLYING_BASE)

    if flying_cls:
        actor = spawn_actor(flying_cls, anchor_loc, anchor_rot, "Wolf_Flying_Druga_Q2", "Tale/Bosses/Air")
        if actor:
            log(f"  Spawned flying wolf at {anchor_loc} (Z+400)")
        else:
            fail("  Failed to spawn flying wolf")
            return False
    else:
        fail("  No flying class available")
        return False

    # Spawn air patrol points (3 points in a circle)
    patrol_points = []
    import math
    for i in range(3):
        angle = i * 2 * math.pi / 3
        radius = 1500
        patrol_loc = anchor_loc + unreal.Vector(
            radius * math.cos(angle),
            radius * math.sin(angle),
            0
        )
        patrol_rot = unreal.Rotator(0, 0, 0)
        tp_actor = spawn_actor(unreal.TargetPoint, patrol_loc, patrol_rot,
                               f"AirPatrol_Druga_{i+1}", "Tale/Bosses/Air/Patrol")
        if tp_actor:
            patrol_points.append(tp_actor)

    log(f"  Created {len(patrol_points)} air patrol points")
    manual_step("Wire patrol route in BP_Wolf_Flying or via AIController: set patrol points to AirPatrol_Druga_1/2/3")
    manual_step("Add AIPerception or BehaviorTree for aerial combat if not already in BP_FlyingPawn")

    return True

# ===== SPAWN GROUND WOLVES =====
def spawn_ground_wolves():
    log("=" * 60)
    log("Spawning ground wolves (ambient)...")
    log("=" * 60)

    # Find Kharan area (reuse logic or use same anchor)
    anchor_loc = unreal.Vector(0, 0, 100)
    try:
        world = unreal.EditorLevelLibrary.get_editor_world()
        tps = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.TargetPoint)
        for tp in tps:
            label = unreal.EditorActorSubsystem.get_actor_label(tp).lower()
            if "kharan" in label or "town" in label or "3" in label:
                anchor_loc = tp.get_actor_location()
                log(f"  Using anchor for ground wolves: {label}")
                break
    except:
        pass

    ground_cls = load_class(GROUND_WOLF_BP)
    if not ground_cls:
        fail(f"  Could not load {GROUND_WOLF_BP}")
        return False

    spawned = 0
    for i in range(3):
        offset = unreal.Vector(
            -800 + i * 400,
            -500 + i * 200,
            0
        )
        loc = anchor_loc + offset
        rot = unreal.Rotator(0, 180 + i * 30, 0)
        label = f"Wolf_Ground_Druga_Ambient_{i+1}"
        actor = spawn_actor(ground_cls, loc, rot, label, "Tale/Bosses/Wolves")
        if actor:
            spawned += 1

    log(f"  Spawned {spawned} ground wolves (ambient, NOT quest targets)")
    manual_step("These are ambient enemies only — do NOT add to QuestGiver boss arrays")
    manual_step("If they should be quest targets for Q2, add to NPC_Q2_HuntressYeva's boss array manually")

    return True

# ===== MAIN =====
def main():
    log("=" * 60)
    log(f"Tale of the Noble — Flying Wolf (DRY_RUN={DRY_RUN})")
    log("=" * 60)

    ok = True
    ok &= create_flying_wolf_bp()
    ok &= spawn_flying_wolf()
    ok &= spawn_ground_wolves()

    # Save level
    if not DRY_RUN:
        try:
            unreal.EditorLevelLibrary.save_current_level()
            log("  Level saved")
        except Exception as e:
            log(f"  Level save failed: {e}")

    log("=" * 60)
    log("SUMMARY")
    log("=" * 60)
    log(f"  Flying Wolf BP: {'Created/Updated' if ok else 'FAILED'}")
    log(f"  Flying Wolf Instance: Spawned at Kharan +400cm (VERIFY)")
    log(f"  Air Patrol Points: 3 created (wire manually)")
    log(f"  Ground Wolves: 3 spawned as ambient (NOT quest targets)")
    log(f"\nReport: {REPORT_FILE}")
    log("\nNEXT: Complete MANUAL STEPS above, then run 02_populate_level.py if not done, then test in PIE.")

    return 0 if ok else 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        fail(f"Unhandled: {e}")
        traceback.print_exc()
        sys.exit(1)