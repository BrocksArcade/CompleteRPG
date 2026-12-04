#!/usr/bin/env python3
"""
Tale of the Noble — Master Runner (run_all.py)
Run in UE 5.9 editor: py "Scripts/TaleOfTheNoble/run_all.py"

Executes all implementation scripts in order:
  01_data_fixes.py   - Data table fixes (page 10, areas, chain verify)
  02_populate_level.py - Level population (NPCs, bosses, soldiers, areas)
  03_flying_wolf.py  - Flying wolf enemy for Q2

Reports to Saved/TaleOfTheNoble/run_all_report.txt
"""
import runpy
import sys
import os
from datetime import datetime

# ===== CONFIG =====
DRY_RUN = False  # Global flag - each script also has its own
SCRIPTS_DIR = os.path.join(os.path.dirname(__file__))
SCRIPTS = [
    ("01_data_fixes", "Data Fixes (page 10, DT_Areas, chain verify)"),
    ("02_populate_level", "Level Population (NPCs, bosses, soldiers, areas)"),
    ("03_flying_wolf", "Flying Wolf (airborne enemy + ground wolves)"),
]

BACKUP_DIR = os.path.join(os.environ.get("UNREAL_PROJECT_SAVED_DIR", ""), "TaleOfTheNoble")
if not BACKUP_DIR or not os.path.isdir(os.path.dirname(BACKUP_DIR)):
    # Fallback: try to find Saved folder
    project_root = os.path.dirname(os.path.dirname(SCRIPTS_DIR))
    BACKUP_DIR = os.path.join(project_root, "Saved", "TaleOfTheNoble")

REPORT_FILE = os.path.join(BACKUP_DIR, "run_all_report.txt")

# ===== LOGGING =====
os.makedirs(BACKUP_DIR, exist_ok=True)

def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(REPORT_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def log_section(title):
    line = "\n" + "=" * 70
    log(line)
    log(f"  {title}")
    log(line)

# ===== MAIN =====
def main():
    log("=" * 70)
    log(f"TALE OF THE NOBLE — MASTER RUNNER (DRY_RUN={DRY_RUN})")
    log("=" * 70)
    log(f"Project: {os.path.basename(os.path.dirname(os.path.dirname(SCRIPTS_DIR)))}")
    log(f"Scripts dir: {SCRIPTS_DIR}")
    log(f"Reports dir: {BACKUP_DIR}")
    log("")

    # Inject DRY_RUN into each script's namespace before running
    # Note: each script reads its own DRY_RUN constant; this is best-effort
    results = {}

    for script_name, description in SCRIPTS:
        log_section(f"RUNNING: {script_name}.py — {description}")
        script_path = os.path.join(SCRIPTS_DIR, f"{script_name}.py")

        if not os.path.exists(script_path):
            log(f"  SKIPPED — file not found: {script_path}")
            results[script_name] = {"status": "MISSING", "error": "File not found"}
            continue

        try:
            # Run the script as __main__
            # We can't easily inject DRY_RUN into the module, so each script
            # must be edited or use an env var. For now, just run.
            log(f"  Executing {script_path}...")
            runpy.run_path(script_path, run_name="__main__")
            results[script_name] = {"status": "OK"}
            log(f"  {script_name}: COMPLETED")
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if code == 0:
                results[script_name] = {"status": "OK"}
                log(f"  {script_name}: SUCCESS (exit code 0)")
            else:
                results[script_name] = {"status": "FAIL", "exit_code": code}
                log(f"  {script_name}: FAILED (exit code {code})")
        except Exception as e:
            results[script_name] = {"status": "ERROR", "error": str(e)}
            log(f"  {script_name}: EXCEPTION — {e}")
            import traceback
            traceback.print_exc()

    # Final summary
    log_section("CONSOLIDATED SUMMARY")
    all_ok = True
    for script_name, description in SCRIPTS:
        status = results.get(script_name, {}).get("status", "UNKNOWN")
        ok = status == "OK"
        all_ok = all_ok and ok
        log(f"  {script_name:25s} : {status}")

    log("")
    log(f"Overall: {'ALL SCRIPTS PASSED' if all_ok else 'SOME SCRIPTS FAILED — CHECK REPORTS'}")
    log(f"Master report: {REPORT_FILE}")
    log(f"Individual reports in: {BACKUP_DIR}")

    # Print next steps
    log("")
    log("NEXT STEPS FOR USER:")
    log("  1. Open each script's report in Saved/TaleOfTheNoble/")
    log("  2. Complete any MANUAL STEPS listed (Blueprint edits, patrol wiring, etc.)")
    log("  3. Load /Game/CompleteRPG/Maps/L_MainLevel in editor")
    log("  4. Start PIE (Alt+P) and test the full quest chain:")
    log("     - Talk to Merrow (Rowan) -> Kill Kaiidojr -> Return -> Get pages 01,02")
    log("     - Talk to Yeva (Kharan) -> Kill Druga (ground + flying wolf) -> Return -> Page 03")
    log("     - Talk to Aldric (Draconia) -> Kill Drugiin -> Return -> Pages 04,05")
    log("     - Talk to Rhodric (Sannis) -> Kill Raiilor -> Return -> Pages 06,07")
    log("     - Talk to Seraphine (Rowan) -> Kill 3 Princes -> Return -> Pages 08,09,10")
    log("  5. Verify area discovery toasts at each town")
    log("  6. Check Output Log for errors (LogQuest Verbose recommended)")

    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())