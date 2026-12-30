# -*- coding: utf-8 -*-
"""Stage 13 Batch 6 Runtime Guard Package (v1.3_Batch6_Runtime_Guards).

Strictly read-only extension over frozen v1.1_Runtime_Guards and v1.2_Batch5_Runtime_Guards.
Provides fail-closed Batch 6 preflight verification (Batches 0-5 + Batch 5 Independent Audit),
4,644-cell WorldCover border reconciliation & S4 promotion gating (DEP-07), IND-F04
eight-construct invariant & anti-false-promotion enforcement, IND-F05 zero-blending /
Census quarantine / legal-inactive checks, and Batch 7 pre-acceptance execution blocking.
"""

from __future__ import annotations

import ast
import csv
import json
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

import pandas as pd

EXEC_PLAN_DIR = Path(__file__).resolve().parent.parent
V11_GUARD_DIR = EXEC_PLAN_DIR / "v1.1_Runtime_Guards"
V12_GUARD_DIR = EXEC_PLAN_DIR / "v1.2_Batch5_Runtime_Guards"
for _p in (str(V12_GUARD_DIR), str(V11_GUARD_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stage13_runtime_guards as v11  # noqa: E402
import stage13_batch5_runtime_guards as v12  # noqa: E402

RuntimeGuardError = v11.RuntimeGuardError
sha256_file = v11.sha256_file


def load_batch6_config(config_path: Path) -> dict[str, Any]:
    """Load Batch 6 runtime guard configuration."""
    return json.loads(config_path.read_text(encoding="utf-8"))


def assert_batch6_execution_authorized(
    b6_config: Mapping[str, Any],
    v11_config: Mapping[str, Any],
    cli_authorized: bool = False,
) -> None:
    """Block accidental Batch 6 execution unless explicitly authorized in both configs and CLI."""
    v11.assert_execution_authorized(v11_config, cli_authorized=cli_authorized)
    if not (b6_config.get("execution_authorized") and b6_config.get("batch6_execution_authorized") and cli_authorized):
        raise RuntimeGuardError("EXECUTION_LOCKED: Batch 6 execution requires explicit supervisor authorization.")


def assert_batch7_blocked_until_b6_accepted(
    exec_root: Path,
    b6_config: Mapping[str, Any],
    batch6_accepted: bool = False,
) -> None:
    """Fail closed if Batch 7 execution is attempted before Batch 6 completion and acceptance."""
    b6_done = exec_root / "_markers" / "batch_6_DONE.json"
    b6_fail = exec_root / "_markers" / "batch_6_FAILED.json"
    if b6_fail.exists():
        raise RuntimeGuardError(f"BATCH7 BLOCKED: Failure marker exists at {b6_fail}.")
    if not b6_done.is_file():
        raise RuntimeGuardError("BATCH7 BLOCKED: Missing _markers/batch_6_DONE.json.")
    marker = json.loads(b6_done.read_text(encoding="utf-8"))
    if marker.get("status") != "DONE" or marker.get("qa_passed") is not True:
        raise RuntimeGuardError("BATCH7 BLOCKED: batch_6_DONE.json is not DONE/qa_passed=True.")
    if not (batch6_accepted and b6_config.get("batch7_execution_authorized", False)):
        raise RuntimeGuardError("BATCH7 BLOCKED: Batch 7 requires formal Batch 6 acceptance and separate authorization.")


def verify_batch5_audit_accepted(exec_root: Path, b6_config: Mapping[str, Any]) -> dict[str, Any]:
    """Verify Batch 5 Independent Audit exists, passes 13/13 contracts, and holds ACCEPT BATCH 5."""
    req = b6_config["mandatory_batch6_upstream"]["batch5_audit_requirements"]
    rep_fp = exec_root / req["audit_report_path"]
    of_fp = exec_root / req["open_findings_path"]
    cv_fp = exec_root / req["contract_validation_path"]
    for fp in (rep_fp, of_fp, cv_fp):
        if not fp.is_file():
            raise RuntimeGuardError(f"BATCH6 PREFLIGHT FAIL: Missing Batch 5 audit artifact {fp}.")

    rep_txt = rep_fp.read_text(encoding="utf-8")
    if req["required_verdict_token"] not in rep_txt:
        raise RuntimeGuardError("BATCH6 PREFLIGHT FAIL: Batch 5 Independent Audit verdict is NOT 'ACCEPT BATCH 5'.")

    bad_sev = set(req["forbidden_finding_severities"])
    with of_fp.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            sev = str(row.get("severity", "")).strip().upper()
            if sev in bad_sev:
                raise RuntimeGuardError(
                    f"BATCH6 PREFLIGHT FAIL: Batch 5 audit has blocking finding {row.get('finding_id')} ({sev})."
                )

    with cv_fp.open("r", encoding="utf-8-sig", newline="") as fh:
        cv_rows = list(csv.DictReader(fh))
    if len(cv_rows) != int(req["expected_contracts_count"]):
        raise RuntimeGuardError(
            f"BATCH6 PREFLIGHT FAIL: Batch 5 Contract Validation rows={len(cv_rows)} != {req['expected_contracts_count']}."
        )
    for row in cv_rows:
        if row.get("audit_status") != "PASS":
            raise RuntimeGuardError(f"BATCH6 PREFLIGHT FAIL: Contract {row.get('contract_artifact_id')} did not PASS.")

    return {"batch5_audit_verdict": "ACCEPT BATCH 5", "contracts_verified": len(cv_rows)}


def verify_batch6_preflight(
    root: Path,
    exec_root: Path,
    b6_config: Mapping[str, Any],
    b5_config: Mapping[str, Any],
    v11_config: Mapping[str, Any],
    verify_parquet_content: bool = True,
) -> dict[str, Any]:
    """Fail-closed Batch 6 preflight verifying Batches 0-5, IND-C05, WorldCover 4,644 split, and Batch 5 Audit."""
    # 1. Run v1.2 Batch 5 preflight checks (15 upstream manifests, v1.1 guards, Batch 0-4 markers, AUD-B4-01 Parquet)
    pre_b5 = v12.verify_batch5_preflight(root, exec_root, b5_config, v11_config, verify_parquet_content=verify_parquet_content)

    # 2. Verify v1.2_Batch5_Runtime_Guards manifest intact
    v12_mp = root / b6_config["mandatory_batch6_upstream"]["v1_2_guard_manifest"]
    v12_res = v12._verify_single_manifest(root, exec_root, "v1.2_Batch5_Runtime_Guards", v12_mp, "ROOT", expected_count=3)

    # 3. Block if any _FAILED marker exists (including batch_5/batch_6)
    for rel_fail in b6_config["mandatory_batch6_upstream"]["forbidden_failed_markers"]:
        fp = exec_root / rel_fail
        if fp.exists():
            raise RuntimeGuardError(f"BATCH6 PREFLIGHT FAIL: Forbidden failure marker present: {fp}")

    # 4. Require ALL Batch 0..5 DONE markers and verify every persisted output SHA-256 hash
    marker_summaries = []
    for rel_mrk in b6_config["mandatory_batch6_upstream"]["required_done_markers"]:
        mp = exec_root / rel_mrk
        if not mp.is_file():
            raise RuntimeGuardError(f"BATCH6 PREFLIGHT FAIL: Missing completion marker {mp}")
        marker = json.loads(mp.read_text(encoding="utf-8"))
        if marker.get("status") != "DONE" or marker.get("qa_passed") is not True:
            raise RuntimeGuardError(f"BATCH6 PREFLIGHT FAIL: Marker {mp.name} not DONE/qa_passed=True.")
        outputs = marker.get("outputs", [])
        if not outputs:
            raise RuntimeGuardError(f"BATCH6 PREFLIGHT FAIL: Marker {mp.name} has empty outputs ledger.")
        for entry in outputs:
            out_fp = exec_root / entry.get("relative_path", "")
            exp_h = str(entry.get("sha256", "")).lower()
            if not v12.HEX64.match(exp_h) or not out_fp.is_file() or sha256_file(out_fp).lower() != exp_h:
                raise RuntimeGuardError(f"BATCH6 PREFLIGHT FAIL: Marker {mp.name} verification failed on {entry.get('relative_path')}.")
        marker_summaries.append({"marker": mp.name, "outputs_verified": len(outputs)})

    # 5. Verify all 13 Batch 0-5 / Audit / Reconciliation manifests
    man_summaries = []
    for item in b6_config["mandatory_batch6_upstream"]["required_execution_manifests"]:
        res = v12._verify_single_manifest(
            root, exec_root, item["label"], exec_root / item["path"], item["base"], expected_count=item.get("expected_count")
        )
        man_summaries.append(res)

    # 6. Verify Batch 5 Independent Audit accepted status
    b5_aud = verify_batch5_audit_accepted(exec_root, b6_config)

    # 7. Verify 4,644 WorldCover border reconciliation (4,409 pixel-centre + 235 fallback with area > 0)
    if verify_parquet_content:
        d02_df = pd.read_parquet(exec_root / "02_Tier3_Grid" / "stage13_ind_d02_wc21_clipped_243931.parquet")
        b4_df = pd.read_parquet(exec_root / "02_Tier3_Grid" / "stage13_batch4_tier3_indicators_243931.parquet")
        v12.verify_sens05_border_safeguards(d02_df, b4_df, b5_config)
        fb = d02_df.loc[d02_df["wc21_clip_method"] == "SUBPIXEL_VECTOR_FALLBACK"]
        if len(fb) != 235 or not (fb["wc21_clip_valid_area_m2"] > 0).all() or not (fb["wc21_clip_px_n"] == 0).all():
            raise RuntimeGuardError("BATCH6 PREFLIGHT FAIL: 235 vector-fallback cells failed positive-area or 0-px separation check.")

    return {
        "status": "PASS",
        "upstream_manifests": pre_b5["upstream_manifests"],
        "v12_guard_entries": v12_res["entries_verified"],
        "markers_verified": marker_summaries,
        "execution_manifests_verified": len(man_summaries),
        "batch5_audit": b5_aud,
        "border_reconciliation_verified": verify_parquet_content,
    }


def verify_s4_border_promotion_allowed(
    exec_root: Path,
    d02_df: pd.DataFrame,
    b4_df: pd.DataFrame,
    b6_config: Mapping[str, Any],
    b5_config: Mapping[str, Any],
    b6_authorized: bool = False,
) -> dict[str, Any]:
    """Enforce DEP-07: S4 border promotion permitted ONLY after Batch 3, Batch 5, Batch 5 Audit, and AUTH-B6."""
    if not b6_authorized:
        raise RuntimeGuardError("S4 PROMOTION BLOCKED: Premature S4 border promotion without Batch 6 authorization.")
    for mrk_name in ("batch_3_DONE.json", "batch_5_DONE.json"):
        mp = exec_root / "_markers" / mrk_name
        if not mp.is_file():
            raise RuntimeGuardError(f"S4 PROMOTION BLOCKED: Missing prerequisite marker {mrk_name}.")
        m = json.loads(mp.read_text(encoding="utf-8"))
        if m.get("status") != "DONE" or m.get("qa_passed") is not True:
            raise RuntimeGuardError(f"S4 PROMOTION BLOCKED: {mrk_name} not DONE/qa_passed=True.")
    verify_batch5_audit_accepted(exec_root, b6_config)
    s5_res = v12.verify_sens05_border_safeguards(d02_df, b4_df, b5_config)
    return {"s4_border_promotion_allowed": True, **s5_res}


def verify_ind_f04_dataframe(
    df: pd.DataFrame,
    tier: str,
    b6_config: Mapping[str, Any],
    s4_border_promotion_authorized: bool = False,
) -> dict[str, Any]:
    """Enforce IND-F04 8-construct invariant, single-token enum, anti-false-promotion, and tier rules."""
    rules = b6_config["ind_f04_rules"]
    allowed = set(rules["allowed_single_tokens"])
    scols = rules["status_columns"]
    tcols = rules["tally_columns"]

    for col in scols + tcols:
        if col not in df.columns:
            raise RuntimeGuardError(f"IND-F04 SCHEMA FAIL: Missing locked column '{col}'.")

    # Zero hybrid/slash strings and strict single-token membership
    for col in scols:
        vals = df[col].astype(str)
        bad = vals[~vals.isin(allowed)]
        if len(bad) > 0:
            raise RuntimeGuardError(f"IND-F04 ENUM FAIL in '{col}': invalid/hybrid token(s) {bad.unique().tolist()[:5]}.")

    # Anti-false-promotion across S2, S5, S6, S7, S8
    if not (df["ev_s2_worldpop_1km_status"].isin(["PROVISIONAL", "NOT_APPLICABLE"])).all():
        raise RuntimeGuardError("IND-F04 ANTI-FALSE-PROMOTION FAIL: S2 cannot be promoted beyond PROVISIONAL/NOT_APPLICABLE.")
    if not (df["ev_s5_roads_3src_status"] == "PROVISIONAL").all():
        raise RuntimeGuardError("IND-F04 ANTI-FALSE-PROMOTION FAIL: S5 cannot be promoted beyond PROVISIONAL.")
    if not (df["ev_s6_phys_con_local_status"] == "PROVISIONAL").all():
        raise RuntimeGuardError("IND-F04 ANTI-FALSE-PROMOTION FAIL: S6 cannot be promoted beyond PROVISIONAL.")
    if not (df["ev_s7_legal_apbr_status"] == "UNRESOLVED").all():
        raise RuntimeGuardError("IND-F04 ANTI-FALSE-PROMOTION FAIL: S7 must remain UNRESOLVED.")
    if not (df["ev_s8_crit_unavail_status"] == "UNAVAILABLE").all():
        raise RuntimeGuardError("IND-F04 ANTI-FALSE-PROMOTION FAIL: S8 must remain UNAVAILABLE.")

    # Exact tally reconciliation and sum == 8
    tally_sum = df[tcols].sum(axis=1)
    if not (tally_sum == int(rules["invariant_sum"])).all():
        raise RuntimeGuardError("IND-F04 INVARIANT FAIL: Tally columns do not sum to 8 on 100% of rows.")

    token_map = {
        "ev_n_verified": "VERIFIED",
        "ev_n_provisional": "PROVISIONAL",
        "ev_n_unresolved": "UNRESOLVED",
        "ev_n_unavailable": "UNAVAILABLE",
        "ev_n_not_applicable": "NOT_APPLICABLE",
    }
    for tcol, tok in token_map.items():
        expected_cnt = (df[scols] == tok).sum(axis=1)
        if not (df[tcol].astype(int) == expected_cnt).all():
            raise RuntimeGuardError(f"IND-F04 TALLY MISMATCH: '{tcol}' disagrees with [ev_s1..ev_s8] counts of '{tok}'.")

    # Tier-specific constraints
    if tier == "mandals_18":
        gnt_mask = df["mandal_lgd"].astype(int).isin(rules["gnt_ew_split_mandal_lgds"])
        if not (df.loc[gnt_mask, "ev_s1_udise_core_status"] == "UNRESOLVED").all():
            raise RuntimeGuardError("IND-F04 MANDAL FAIL: Guntur East/West S1 must remain UNRESOLVED.")
    elif tier == "grid_243931":
        if not ((df["ev_s1_udise_core_status"] == "NOT_APPLICABLE") & (df["ev_s2_worldpop_1km_status"] == "NOT_APPLICABLE")).all():
            raise RuntimeGuardError("IND-F04 GRID FAIL: S1 and S2 must be NOT_APPLICABLE at 100 m grid tier.")
        b_mask = df["is_boundary_cell"].astype(bool)
        if not s4_border_promotion_authorized and (df.loc[b_mask, "ev_s4_wc21_cover_status"] == "VERIFIED").any():
            raise RuntimeGuardError("IND-F04 S4 GATE FAIL: Border S4 promoted to VERIFIED without authorization gate.")

    return {"tier": tier, "rows_verified": int(len(df)), "eight_construct_invariant": "PASS"}


def verify_ind_f05_and_guardrails(
    df: pd.DataFrame,
    b6_config: Mapping[str, Any],
) -> dict[str, Any]:
    """Enforce IND-F05 systemic booleans, Census quarantine, legal-inactive, zero-blending, and non-summation."""
    rules = b6_config["ind_f05_rules"]
    for col in rules["systemic_booleans"]:
        if col not in df.columns or not df[col].astype(bool).all():
            raise RuntimeGuardError(f"IND-F05 GUARD FAIL: Systemic boolean '{col}' must be True on 100% of rows.")
    if "legal_rule_status" not in df.columns or not (df["legal_rule_status"] == rules["required_legal_rule_status"]).all():
        raise RuntimeGuardError("IND-F05 LEGAL FAIL: legal_rule_status must remain INACTIVE_PENDING_STAGE12A_LEGAL_COMPLETENESS.")
    if "ind_b04_census_excluded" not in df.columns or not df["ind_b04_census_excluded"].astype(bool).all():
        raise RuntimeGuardError("IND-F05 CENSUS FAIL: ind_b04_census_excluded must be True on 100% of rows.")
    for forbidden_col in ("suitability_score", "composite_score", "mcda_rank", "wc21_clip_valid_area_m2_district_sum"):
        if forbidden_col in df.columns:
            raise RuntimeGuardError(f"IND-F05 ZERO-BLENDING FAIL: Prohibited column '{forbidden_col}' present.")
    return {"ind_f05_guardrails": "PASS", "rows_verified": int(len(df))}


def scan_batch6_script_ast(source_code: str, b6_config: Mapping[str, Any], script_label: str = "<script>") -> dict[str, Any]:
    """Static AST scan prohibiting UDISE+ pooled fields, arbitrary thresholds, and suitability/blending tokens."""
    try:
        tree = ast.parse(source_code, filename=script_label)
    except SyntaxError as exc:
        raise RuntimeGuardError(f"BATCH6 AST FAIL: SyntaxError in {script_label}: {exc}") from exc

    bad_tokens = tuple(t.lower() for t in b6_config["ind_f05_rules"]["prohibited_ast_tokens"])
    violations: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            low = node.value.lower()
            for tok in bad_tokens:
                if tok in low:
                    violations.append(f"Line {getattr(node, 'lineno', '?')}: prohibited token '{tok}'")
        elif isinstance(node, ast.Name):
            low = node.id.lower()
            if any(low.startswith(p) for p in ("udise_pub_",)) or low in ("udise_scr_calc", "udise_ptr_calc"):
                violations.append(f"Line {getattr(node, 'lineno', '?')}: prohibited identifier '{node.id}'")
        elif isinstance(node, ast.Attribute):
            low = node.attr.lower()
            if any(low.startswith(p) for p in ("udise_pub_",)) or low in ("udise_scr_calc", "udise_ptr_calc"):
                violations.append(f"Line {getattr(node, 'lineno', '?')}: prohibited attribute '.{node.attr}'")
    if violations:
        raise RuntimeGuardError(f"BATCH6 AST HALT in {script_label}: " + "; ".join(violations[:10]))
    return {"script": script_label, "ast_status": "PASS", "violations": 0}


def guard_wc21_non_summation(columns_requested: Sequence[str], b6_config: Mapping[str, Any], operation: str = "read") -> None:
    """Block district-wide summation of wc21_clip_valid_area_m2."""
    if operation == "district_sum":
        non_sum = {c.lower() for c in b6_config["ind_f05_rules"]["non_summable_district_fields"]}
        bad = [c for c in columns_requested if str(c).strip().lower() in non_sum]
        if bad:
            raise RuntimeGuardError(f"AUD-B3-01 RUNTIME BLOCK: Forbidden district_sum on {bad}.")
