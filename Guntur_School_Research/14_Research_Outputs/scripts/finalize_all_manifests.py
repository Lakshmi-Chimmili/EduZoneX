"""Generate & verify SHA-256 manifests for 13_WebGIS_App and 14_Research_Outputs, and audit all protected baselines."""

import csv
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Guntur_School_Research")
V15_DIR = ROOT / "11_Stage14_Design/Execution_Plan/v1.5_Stage14_Phase1_Guards"
V16_DIR = ROOT / "12_Project_Completion_Program/01_Authorization_and_Guards/v1.6_UI_And_Screening_Guards"
sys.path.insert(0, str(V16_DIR))
import stage14_v16_runtime_guards as v16  # noqa: E402


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def write_dir_manifest(target_dir: Path, manifest_name: str, now_utc: str) -> tuple[int, str]:
    files = sorted(
        [p for p in target_dir.rglob("*") if p.is_file() and p.name != manifest_name and "__pycache__" not in p.parts],
        key=lambda x: str(x.relative_to(target_dir)),
    )
    rows = []
    for p in files:
        rows.append({
            "file_name": p.name,
            "relative_path": str(p.relative_to(ROOT)).replace("\\", "/"),
            "size_bytes": p.stat().st_size,
            "sha256": sha256_file(p),
            "generated_utc": now_utc,
            "authorization_id": "AUTH-S14-UI-DEV-01",
        })
    man_p = target_dir / manifest_name
    with man_p.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return len(rows), sha256_file(man_p)


def verify_manifest_csv(manifest_path: Path) -> tuple[int, int]:
    checked, mm = 0, 0
    with manifest_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            rel = row.get("relative_path") or row.get("path") or ""
            fname = row.get("file_name") or row.get("filename") or ""
            exp = (row.get("sha256") or row.get("expected_sha256") or "").strip().lower()
            if not exp:
                continue
            cands = [ROOT / rel, ROOT / "10_Stage13_Execution/v1" / rel, ROOT / "12_Stage14_Execution/v1" / rel, manifest_path.parent / rel, manifest_path.parent / fname]
            tgt = next((c for c in cands if c.exists() and c.is_file()), None)
            if tgt is None or sha256_file(tgt) != exp:
                mm += 1
            checked += 1
    return checked, mm


def main() -> None:
    now_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    app_n, app_sha = write_dir_manifest(ROOT / "13_WebGIS_App", "13_WebGIS_App_SHA256_Manifest.csv", now_utc)
    res_n, res_sha = write_dir_manifest(ROOT / "14_Research_Outputs", "14_Research_Outputs_SHA256_Manifest.csv", now_utc)

    # Verify all non-backup manifests across entire workspace
    skip_dirs = {"_v1_backup", "_tmp", "_pre_correction_backup", "_backups"}
    all_manifests = []
    for base in [
        ROOT / "10_Stage13_Execution/v1/05_QA_Reports",
        ROOT / "11_Stage14_Design",
        ROOT / "12_Stage14_Execution/v1",
        ROOT / "12_Project_Completion_Program",
        ROOT / "13_WebGIS_App",
        ROOT / "14_Research_Outputs",
    ]:
        for p in list(base.rglob("*SHA256_Manifest*.csv")) + list(base.rglob("*Verification_Manifest*.csv")):
            if not skip_dirs.intersection(p.parts) and p not in all_manifests:
                all_manifests.append(p)

    total_entries = 0
    total_mm = 0
    for m in sorted(all_manifests):
        c, mm = verify_manifest_csv(m)
        total_entries += c
        total_mm += mm
        assert mm == 0, f"Manifest mismatch in {m}: {mm}"

    pf16 = v16.verify_v16_preflight(ROOT)
    u15 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(V15_DIR), "-p", "test_*.py"], capture_output=True, text=True, check=True)
    u16 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(V16_DIR), "-p", "test_*.py"], capture_output=True, text=True, check=True)

    print(json.dumps({
        "status": "FINAL_MANIFESTS_AND_GUARDS_VERIFIED",
        "webgis_manifest_entries": app_n,
        "webgis_manifest_sha256": app_sha,
        "research_manifest_entries": res_n,
        "research_manifest_sha256": res_sha,
        "all_workspace_manifests_verified": len(all_manifests),
        "total_manifest_entries_checked": total_entries,
        "total_mismatches": total_mm,
        "preflight_v16": pf16,
        "v15_unit_tests": u15.stderr.strip().splitlines()[-3:],
        "v16_unit_tests": u16.stderr.strip().splitlines()[-3:],
    }, indent=2))


if __name__ == "__main__":
    main()
