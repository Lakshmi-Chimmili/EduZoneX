# -*- coding: utf-8 -*-
"""Stage 13 Batch 5 Runtime Guard Extension (OPEN-B5-01, OPEN-B5-03, OPEN-B5-05).

Preserves v1.1_Runtime_Guards completely unchanged while adding fail-closed Batch 5
preflight verification, AST + runtime source-access safeguards for SENS-01, and
SENS-05 border / non-summation / pending-promotion enforcement.
"""

from __future__ import annotations

import ast
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

import pandas as pd

V11_GUARD_DIR = Path(__file__).resolve().parent.parent / "v1.1_Runtime_Guards"
if str(V11_GUARD_DIR) not in sys.path:
    sys.path.insert(0, str(V11_GUARD_DIR))

import stage13_runtime_guards as base_guards  # noqa: E402

RuntimeGuardError = base_guards.RuntimeGuardError
sha256_file = base_guards.sha256_file
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def load_batch5_config(config_path: Path) -> dict[str, Any]:
    """Load Batch 5 runtime guard configuration."""
    return json.loads(config_path.read_text(encoding="utf-8"))


def assert_batch5_execution_authorized(
    b5_config: Mapping[str, Any],
    v11_config: Mapping[str, Any],
    cli_authorized: bool = False,
) -> None:
    """Block accidental Batch 5 sensitivity execution unless explicitly authorized in both configs and CLI."""
    base_guards.assert_execution_authorized(v11_config, cli_authorized=cli_authorized)
    if not (b5_config.get("execution_authorized") and b5_config.get("batch5_execution_authorized") and cli_authorized):
        raise RuntimeGuardError("EXECUTION_LOCKED: Batch 5 execution requires explicit supervisor authorization.")


def _resolve_entry_path(root: Path, exec_root: Path, mp: Path, base_mode: str, rel: str) -> Path:
    if base_mode == "ROOT":
        cand = root / rel
        if cand.is_file():
            return cand
    if base_mode == "EX_ROOT":
        cand = exec_root / rel
        if cand.is_file():
            return cand
    for fallback in (exec_root / rel, mp.parent / rel, root / rel):
        if fallback.is_file():
            return fallback
    return (exec_root / rel) if base_mode == "EX_ROOT" else (root / rel)


def _verify_single_manifest(
    root: Path,
    exec_root: Path,
    label: str,
    mp: Path,
    base_mode: str,
    expected_count: int | None = None,
) -> dict[str, Any]:
    if not mp.is_file():
        raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Missing manifest '{label}' at {mp}.")
    with mp.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if expected_count is not None and len(rows) != expected_count:
        raise RuntimeGuardError(
            f"OPEN-B5-01 PREFLIGHT FAIL: Manifest '{label}' entry count={len(rows)}, expected {expected_count}."
        )
    for r in rows:
        rel = r.get("relative_path") or r.get("file_path") or ""
        expected_sha = str(r.get("sha256", "")).strip().lower()
        if not HEX64.match(expected_sha):
            raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Non-64-hex sha256 in {label} ({rel}): {expected_sha}")
        fp = _resolve_entry_path(root, exec_root, mp, base_mode, rel)
        if not fp.is_file():
            raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Missing referenced file in {label}: {fp}")
        if r.get("size_bytes") is not None and str(r["size_bytes"]).strip() != "":
            if fp.stat().st_size != int(r["size_bytes"]):
                raise RuntimeGuardError(
                    f"OPEN-B5-01 PREFLIGHT FAIL: Byte size mismatch in {label} for {fp} "
                    f"(got {fp.stat().st_size}, expected {r['size_bytes']})."
                )
        actual_sha = sha256_file(fp).lower()
        if actual_sha != expected_sha:
            raise RuntimeGuardError(
                f"OPEN-B5-01 PREFLIGHT FAIL: SHA-256 mismatch in {label} for {fp} "
                f"(got {actual_sha}, expected {expected_sha})."
            )
    return {"label": label, "entries_verified": len(rows), "manifest_sha256": sha256_file(mp)}


def verify_batch5_preflight(
    root: Path,
    exec_root: Path,
    b5_config: Mapping[str, Any],
    v11_config: Mapping[str, Any],
    verify_parquet_content: bool = True,
) -> dict[str, Any]:
    """OPEN-B5-01: Fail-closed Batch 5 preflight checking Batch 0-4 markers, manifests, audits, AUD-B4-01 & upstream."""
    base_guards.assert_blk02_resolved(v11_config)

    # 1. Verify all 15 upstream manifests + required governance docs (v1.1 guard)
    upstream_res = base_guards.verify_batch0_manifests(root, v11_config)
    if upstream_res.get("status") != "PASS":
        raise RuntimeGuardError("OPEN-B5-01 PREFLIGHT FAIL: Upstream 15-manifest check did not pass.")

    # 2. Verify v1.1 Runtime Guards manifest remains intact
    v11_mp = root / b5_config["mandatory_batch5_upstream"]["v1_1_guard_manifest"]
    v11_res = _verify_single_manifest(root, exec_root, "v1.1_Runtime_Guards", v11_mp, "ROOT", expected_count=5)

    # 3. Block if any _FAILED marker exists
    for rel_fail in b5_config["mandatory_batch5_upstream"]["forbidden_failed_markers"]:
        fp = exec_root / rel_fail
        if fp.exists():
            raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Forbidden failure marker present: {fp}")

    # 4. Require ALL Batch 0..4 DONE markers, verify qa_passed==True AND verify every output hash inside each marker!
    marker_summaries = []
    for rel_mrk in b5_config["mandatory_batch5_upstream"]["required_done_markers"]:
        mp = exec_root / rel_mrk
        if not mp.is_file():
            raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Missing completion marker {mp}")
        marker = json.loads(mp.read_text(encoding="utf-8"))
        if marker.get("status") != "DONE" or marker.get("qa_passed") is not True:
            raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Marker {mp.name} not DONE/qa_passed=True.")
        outputs = marker.get("outputs", [])
        if not outputs:
            raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Marker {mp.name} has empty outputs ledger.")
        for entry in outputs:
            out_rel = entry.get("relative_path", "")
            exp_h = str(entry.get("sha256", "")).lower()
            if not HEX64.match(exp_h):
                raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Invalid 64-hex hash in {mp.name} for {out_rel}")
            out_fp = exec_root / out_rel
            if not out_fp.is_file():
                raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Marker {mp.name} output missing: {out_fp}")
            act_h = sha256_file(out_fp).lower()
            if act_h != exp_h:
                raise RuntimeGuardError(
                    f"OPEN-B5-01 PREFLIGHT FAIL: Marker {mp.name} hash mismatch on {out_rel} ({act_h} != {exp_h})"
                )
        if mp.name == "batch_4_DONE.json":
            aud_meta = marker.get("aud_b4_01_targeted_correction", {})
            if aud_meta.get("zero_split_ties") is not True or aud_meta.get("row_order_invariant") is not True:
                raise RuntimeGuardError("OPEN-B5-01 PREFLIGHT FAIL: batch_4_DONE.json lacks verified AUD-B4-01 closure metadata.")
        marker_summaries.append({"marker": mp.name, "outputs_verified": len(outputs)})

    # 5. Verify v1.1 Batch 3 IND-D02 gate explicitly for Batch 5
    base_guards.verify_batch3_d02_prerequisite(exec_root, "Batch 5", "SENS-05", v11_config)

    # 6. Verify all 10 execution/audit/correction manifests against live disk
    man_summaries = []
    for item in b5_config["mandatory_batch5_upstream"]["required_execution_manifests"]:
        res = _verify_single_manifest(
            root,
            exec_root,
            item["label"],
            exec_root / item["path"],
            item["base"],
            expected_count=item.get("expected_count"),
        )
        man_summaries.append(res)

    # 7. Verify authoritative post-AUD-B4-01 IND-C05 & Batch 4 Parquet invariants directly on disk (do not trust markers alone!)
    aud_req = b5_config["mandatory_batch5_upstream"]["aud_b4_01_requirements"]
    pq_path = exec_root / aud_req["authoritative_parquet"]
    if not pq_path.is_file():
        raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Missing Batch 4 Parquet {pq_path}")
    if verify_parquet_content:
        df = pd.read_parquet(pq_path)
        if len(df) != int(aud_req["total_cells"]):
            raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Batch 4 Parquet row count={len(df)} != {aud_req['total_cells']}.")
        z_mask = df["dsm_surface_cover_bias_pct"].values == 0.0
        p_mask = df["dsm_surface_cover_bias_pct"].values > 0.0
        if int(z_mask.sum()) != int(aud_req["zero_bias_count"]) or int(p_mask.sum()) != int(aud_req["pos_bias_count"]):
            raise RuntimeGuardError("OPEN-B5-01 PREFLIGHT FAIL: IND-C05 zero/positive bias population mismatch.")
        z_bins = sorted(df.loc[z_mask, "ind_c05_bias_decile"].unique().tolist())
        all_b_bins = sorted(df["ind_c05_bias_decile"].unique().tolist())
        all_s_bins = sorted(df["ind_c05_slope_decile"].unique().tolist())
        if z_bins != [0] or all_b_bins != list(aud_req["expected_bias_bins"]) or all_s_bins != list(aud_req["expected_slope_bins"]):
            raise RuntimeGuardError(
                f"OPEN-B5-01 PREFLIGHT FAIL: Stale/invalid IND-C05 tie-preserving bins on disk "
                f"(z_bins={z_bins}, b_bins={all_b_bins}, s_bins={all_s_bins})."
            )
        pos_splits = int((df.loc[p_mask].groupby("dsm_surface_cover_bias_pct")["ind_c05_bias_decile"].nunique() > 1).sum())
        if pos_splits > 0:
            raise RuntimeGuardError(f"OPEN-B5-01 PREFLIGHT FAIL: Found {pos_splits} split positive-bias ties in IND-C05.")

    return {
        "status": "PASS",
        "upstream_manifests": len(upstream_res["manifests"]),
        "v11_guard_entries": v11_res["entries_verified"],
        "markers_verified": marker_summaries,
        "execution_manifests_verified": len(man_summaries),
        "aud_b4_01_parquet_verified": verify_parquet_content,
    }


def scan_script_ast_restrictions(
    source_code: str,
    b5_config: Mapping[str, Any],
    script_label: str = "<script>",
) -> dict[str, Any]:
    """OPEN-B5-03: Static AST + string literal scan barring prohibited UDISE+, retired IDs, and arbitrary cutoffs."""
    try:
        tree = ast.parse(source_code, filename=script_label)
    except SyntaxError as exc:
        raise RuntimeGuardError(f"OPEN-B5-03 AST FAIL: SyntaxError parsing {script_label}: {exc}") from exc

    restr = b5_config["sens01_source_restrictions"]
    exact_cols = set(restr["prohibited_column_exact"])
    prefixes = tuple(restr["prohibited_column_prefixes"])
    bad_tokens = tuple(restr["prohibited_ast_string_tokens"])

    violations: list[str] = []

    for node in ast.walk(tree):
        # Inspect constant string literals (column keys, SQL/query fragments, indicator IDs)
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            val = node.value
            low = val.lower()
            for pfx in prefixes:
                if pfx in low:
                    violations.append(f"Line {getattr(node, 'lineno', '?')}: prohibited prefix '{pfx}' in literal '{val}'")
            for ex in exact_cols:
                if ex in low:
                    violations.append(f"Line {getattr(node, 'lineno', '?')}: prohibited field '{ex}' in literal '{val}'")
            for tok in bad_tokens:
                if tok.lower() in low:
                    violations.append(f"Line {getattr(node, 'lineno', '?')}: prohibited token '{tok}' in literal '{val}'")
            # Reject creating IND-A02 / IND-B05 / IND-F03 inside indicator_id assignments
            for ret_id in restr["prohibited_indicator_emissions"]:
                if val.strip() == ret_id:
                    violations.append(f"Line {getattr(node, 'lineno', '?')}: prohibited active/retired indicator ID literal '{ret_id}'")
        elif isinstance(node, ast.Name):
            low = node.id.lower()
            if low in exact_cols or any(low.startswith(pfx) for pfx in prefixes):
                violations.append(f"Line {getattr(node, 'lineno', '?')}: prohibited identifier '{node.id}'")
        elif isinstance(node, ast.Attribute):
            low = node.attr.lower()
            if low in exact_cols or any(low.startswith(pfx) for pfx in prefixes):
                violations.append(f"Line {getattr(node, 'lineno', '?')}: prohibited attribute '.{node.attr}'")

    if violations:
        raise RuntimeGuardError(f"OPEN-B5-03 AST HALT in {script_label}: " + "; ".join(violations[:10]))

    return {"script": script_label, "ast_status": "PASS", "violations": 0}


def guard_runtime_source_access(
    source_name: str,
    columns_requested: Sequence[str],
    b5_config: Mapping[str, Any],
    operation: str = "read",
) -> None:
    """OPEN-B5-03 & OPEN-B5-05: Runtime column-access & operation guard."""
    restr = b5_config["sens01_source_restrictions"]
    exact_cols = {c.lower() for c in restr["prohibited_column_exact"]}
    prefixes = tuple(p.lower() for p in restr["prohibited_column_prefixes"])

    for col in columns_requested:
        low = str(col).strip().lower()
        if low in exact_cols or any(low.startswith(pfx) for pfx in prefixes):
            raise RuntimeGuardError(
                f"OPEN-B5-03 RUNTIME BLOCK ({operation} on {source_name}): prohibited UDISE field '{col}'."
            )

    if operation == "district_sum":
        non_sum = {c.lower() for c in b5_config["sens05_border_safeguards"]["non_summable_district_fields"]}
        bad = [c for c in columns_requested if str(c).strip().lower() in non_sum]
        if bad:
            raise RuntimeGuardError(
                f"OPEN-B5-05 / AUD-B3-01 RUNTIME BLOCK: Forbidden district-wide sum on mixed-method denominator {bad}."
            )


def verify_sens05_border_safeguards(
    d02_df: pd.DataFrame,
    b4_df: pd.DataFrame,
    b5_config: Mapping[str, Any],
    sens05_output_claims_s4_promotion: bool = False,
    promoted_unavailable_slots: Sequence[str] = (),
) -> dict[str, Any]:
    """OPEN-B5-05: Verify SENS-05 border partitioning (4,644 = 4,409 + 235), pending flag preservation, and zero S8 promotion."""
    cfg = b5_config["sens05_border_safeguards"]
    if sens05_output_claims_s4_promotion:
        raise RuntimeGuardError(
            "OPEN-B5-05 HALT: SENS-05 cannot promote ev_s4_wc21_cover_status directly; promotion belongs solely to Batch 6 IND-F04."
        )
    blocked_slots = set(cfg["blocked_unavailable_evidence_slots"]) & set(promoted_unavailable_slots)
    if blocked_slots:
        raise RuntimeGuardError(
            f"OPEN-B5-05 HALT: Unavailable evidence slot(s) cannot be promoted: {sorted(blocked_slots)}."
        )

    b_mask = d02_df["is_boundary_cell"].astype(bool)
    n_border = int(b_mask.sum())
    n_interior = int((~b_mask).sum())
    if n_border != int(cfg["total_border_cells"]) or n_interior != int(cfg["interior_cells"]):
        raise RuntimeGuardError(
            f"OPEN-B5-05 BORDER COUNT HALT: border={n_border} (exp {cfg['total_border_cells']}), interior={n_interior}."
        )

    methods = d02_df.loc[b_mask, "wc21_clip_method"].value_counts().to_dict()
    px_n = int(methods.get("CLIPPED_10M_PIXEL_CENTERS", 0))
    fb_n = int(methods.get("SUBPIXEL_VECTOR_FALLBACK", 0))
    if px_n != int(cfg["pixel_centre_border_cells"]) or fb_n != int(cfg["subpixel_fallback_border_cells"]):
        raise RuntimeGuardError(
            f"OPEN-B5-05 METHOD SPLIT HALT: pixel_centre={px_n} (exp {cfg['pixel_centre_border_cells']}), "
            f"subpixel_fallback={fb_n} (exp {cfg['subpixel_fallback_border_cells']})."
        )

    # Verify Batch 4 Parquet still retains ind_d02_border_s4_sens05_pending == True on all 4,644 border cells
    pending_col = cfg["pending_flag_field"]
    b4_border = b4_df["is_boundary_cell"].astype(bool)
    if not (b4_df.loc[b4_border, pending_col].astype(bool)).all() or int(b4_df[pending_col].astype(bool).sum()) != int(cfg["total_border_cells"]):
        raise RuntimeGuardError(
            f"OPEN-B5-05 PENDING FLAG HALT: '{pending_col}' must remain True on all {cfg['total_border_cells']} border cells prior to Batch 6."
        )

    return {
        "status": "PASS",
        "interior_cells": n_interior,
        "border_cells": n_border,
        "pixel_centre_border_cells": px_n,
        "subpixel_fallback_border_cells": fb_n,
        "pending_flag_preserved": int(cfg["total_border_cells"]),
    }
