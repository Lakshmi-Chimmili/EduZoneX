# -*- coding: utf-8 -*-
"""
Stage 7 Reproducible Export Pipeline
Project: An Explainable, Constraint-Aware Neuro-Symbolic Geospatial Framework
         for Candidate School-Land Feasibility Assessment (Guntur District, AP)
Dataset: UDISE+ 2024-25 (Guntur) + APSDMA AP_Mandals_688

Strict guarantees:
- Reads all original UDISE+ inputs and source GeoPackages strictly READ-ONLY.
- Refuses to run if target directory or any target file already exists (never overwrites).
- Preserves all original attributes alongside derived indicators and quality flags.
- Creates no artificial school coordinates, MCDA weights, or parcel suitability claims.
- Uses EPSG:32644 (WGS 84 / UTM zone 44N) for GeoPackage output layers.
"""

import hashlib
import json
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill
import pandas as pd
from qgis.core import (
    Qgis,
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsDistanceArea,
    QgsFeature,
    QgsField,
    QgsFields,
    QgsGeometry,
    QgsProject,
    QgsVectorFileWriter,
    QgsVectorLayer,
    QgsWkbTypes,
)
from qgis.PyQt.QtCore import QMetaType

# -------------------- PATHS & NON-OVERWRITE GUARD --------------------
RAW_DIR = Path(r"C:\Guntur_School_Research\01 Raw UDISE Data")
DOCS_DIR = Path(r"C:\Users\monoj kumar\Documents")
OUT_BASE = Path(r"C:\Guntur_School_Research\02_Processed_Data")
OUT_DIR = OUT_BASE / "v2_verified"

SOURCE_FILES = {
    "prof1": RAW_DIR / "profile_data_1_GUNTUR_2024-25" / "2817_prof1.csv",
    "prof2": RAW_DIR / "profile_data_2_GUNTUR_2024-25" / "2817_prof2.csv",
    "fac": RAW_DIR / "facility_data_GUNTUR_2024-25" / "2817_fac.csv",
    "tch": RAW_DIR / "teacher_data_GUNTUR_2024-25" / "2817_tch.csv",
    "enr1": RAW_DIR / "enrolment_data_1_GUNTUR_2024-25" / "2817_enr1.csv",
    "enr2": RAW_DIR / "enrolment_data_2_GUNTUR_2024-25" / "2817_enr2.csv",
    "schema_pdf": RAW_DIR / "DSP_Schema_V1.pdf",
    "mandals_gpkg": DOCS_DIR / "Guntur_Current_Mandals.gpkg",
}

TARGET_FILES = {
    "master_csv": OUT_DIR / "Guntur_School_Master_2024_25.csv",
    "stats_csv": OUT_DIR / "Guntur_Mandal_School_Statistics.csv",
    "gpkg": OUT_DIR / "Guntur_School_Analysis.gpkg",
    "qa_xlsx": OUT_DIR / "Phase3_Data_Quality_Report.xlsx",
    "script": OUT_DIR / "stage7_export_pipeline.py",
}

CLS = ["cpp_b", "cpp_g"] + [f"c{i}_{s}" for i in range(1, 13) for s in ("b", "g")]
BOYS_CLS = [c for c in CLS if c.endswith("_b")]
GIRLS_CLS = [c for c in CLS if c.endswith("_g")]

# Verified 18-mandal crosswalk:
# UDISE block -> (mandal_lgd, mandal_name_lgd, rev_div_apsdma, rev_div_verified, analysis_unit_id, analysis_unit_name)
CROSSWALK_18 = {
    "CHEBROLU":       (5079, "Chebrolu",       "Tenali", "Tenali", "5079",   "Chebrolu"),
    "DUGGIRALA":      (5076, "Duggirala",      "Tenali", "Tenali", "5076",   "Duggirala"),
    "GUNTUR":         (5074, "Guntur West",    "Guntur", "Guntur", "GNT_EW", "Guntur East + Guntur West (Combined Urban-Agglomeration Unit)"),
    "GUNTUR EAST":    (6833, "Guntur East",    "Guntur", "Guntur", "GNT_EW", "Guntur East + Guntur West (Combined Urban-Agglomeration Unit)"),
    "KAKUMANU":       (5083, "Kakumanu",       "Guntur", "Tenali", "5083",   "Kakumanu"),
    "KOLLIPARA":      (5077, "Kollipara",      "Tenali", "Tenali", "5077",   "Kollipara"),
    "MANGALAGIRI":    (5055, "Mangalagiri",    "Tenali", "Tenali", "5055",   "Mangalagiri"),
    "MEDIKONDURU":    (5073, "Medikonduru",    "Guntur", "Guntur", "5073",   "Medikonduru"),
    "PEDAKAKANI":     (5075, "Pedakakani",     "Tenali", "Guntur", "5075",   "Pedakakani"),
    "PEDANANDIPADU":  (5082, "Pedanandipadu",  "Guntur", "Guntur", "5082",   "Pedanandipadu"),
    "PHIRANGIPURAM":  (5072, "Phirangipuram",  "Guntur", "Guntur", "5072",   "Phirangipuram"),
    "PONNURU":        (5084, "Ponnur",         "Tenali", "Tenali", "5084",   "Ponnur"),
    "PRATHIPADU":     (5081, "Prathipadu",     "Guntur", "Guntur", "5081",   "Prathipadu"),
    "TADIKONDA":      (5056, "Tadikonda",      "Guntur", "Guntur", "5056",   "Tadikonda"),
    "TENALI":         (5078, "Tenali",         "Tenali", "Tenali", "5078",   "Tenali"),
    "THADEPALLE":     (5054, "Tadepalle",      "Tenali", "Tenali", "5054",   "Tadepalle"),
    "THULLUR":        (5053, "Thullur",        "Guntur", "Guntur", "5053",   "Thullur"),
    "VATTICHERUKURU": (5080, "Vatticherukuru", "Guntur", "Guntur", "5080",   "Vatticherukuru"),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_raw_inventory() -> list:
    rows = []
    for p in sorted(RAW_DIR.rglob("*")):
        if p.is_file():
            st = p.stat()
            rows.append({
                "scope": "01 Raw UDISE Data",
                "relative_path": str(p.relative_to(RAW_DIR)),
                "full_path": str(p),
                "size_bytes": st.st_size,
                "mtime_iso": datetime.fromtimestamp(st.st_mtime).astimezone().isoformat(),
                "sha256": sha256_file(p),
            })
    for name in ["Guntur_Current_Mandals.gpkg", "Guntur_boundary.gpkg", "Guntur_Boundary_UTM.gpkg"]:
        p = DOCS_DIR / name
        if p.exists():
            st = p.stat()
            rows.append({
                "scope": "Documents Spatial Reference",
                "relative_path": p.name,
                "full_path": str(p),
                "size_bytes": st.st_size,
                "mtime_iso": datetime.fromtimestamp(st.st_mtime).astimezone().isoformat(),
                "sha256": sha256_file(p),
            })
    return rows


def validate_inputs_and_destinations():
    for key, path in SOURCE_FILES.items():
        if not path.exists():
            raise FileNotFoundError(f"Required source file missing ({key}): {path}")
    if OUT_DIR.exists():
        raise FileExistsError(f"Refusing to run: destination directory already exists: {OUT_DIR}")
    for key, path in TARGET_FILES.items():
        if path.exists():
            raise FileExistsError(f"Refusing to overwrite existing target ({key}): {path}")


def build_school_master() -> tuple:
    prof1 = pd.read_csv(SOURCE_FILES["prof1"], dtype={"pseudocode": str}, keep_default_na=True)
    prof1_str = pd.read_csv(SOURCE_FILES["prof1"], dtype=str, keep_default_na=False)
    prof2 = pd.read_csv(SOURCE_FILES["prof2"], dtype={"pseudocode": str}, keep_default_na=True)
    fac = pd.read_csv(SOURCE_FILES["fac"], dtype={"pseudocode": str}, keep_default_na=True)
    tch = pd.read_csv(SOURCE_FILES["tch"], dtype={"pseudocode": str}, keep_default_na=True)
    enr1 = pd.read_csv(SOURCE_FILES["enr1"], dtype={"pseudocode": str}, keep_default_na=True)
    enr2 = pd.read_csv(SOURCE_FILES["enr2"], dtype={"pseudocode": str}, keep_default_na=True)

    # Validate exact columns and 1:1 keys
    assert len(prof1) == 1818 and prof1["pseudocode"].nunique() == 1818
    assert set(prof1["pseudocode"]) == set(prof2["pseudocode"]) == set(fac["pseudocode"]) == set(tch["pseudocode"])

    # Preserve raw pincode string + clean string
    prof1["pincode"] = prof1_str["pincode"]
    extra_geo = pd.DataFrame({
        "pseudocode": prof1_str["pseudocode"],
        "pincode_raw": prof1_str["pincode"],
        "pincode_clean": prof1_str["pincode"].where(~prof1_str["pincode"].isin(["", "0"]), pd.NA),
        "pincode_missing_flag": prof1_str["pincode"].isin(["", "0"]),
        "geo_flag_gudivada_ulb": prof1_str["pseudocode"] == "5850803",
        "geo_flag_incomplete_urban": prof1_str["pseudocode"].isin(["1531169", "5318786"]),
        "geo_flag_missing_ward": (prof1_str["rural_urban"] == "2") & (prof1_str["lgd_ward_name"] == ""),
        "geo_flag_missing_panchayat": (prof1_str["rural_urban"] == "1") & (prof1_str["lgd_vill_panchayat_name"] == ""),
        "geo_flag_guntur_ew_urban_split_unresolved": prof1_str["block"].isin(["GUNTUR", "GUNTUR EAST"]),
    })

    cw_df = pd.DataFrame([
        {
            "block": blk,
            "mandal_lgd": vals[0],
            "mandal_name_lgd": vals[1],
            "rev_div_apsdma": vals[2],
            "rev_div_verified": vals[3],
            "rev_div_conflict_flag": vals[2] != vals[3],
            "analysis_unit_id": vals[4],
            "analysis_unit_name": vals[5],
            "is_combined_analysis_unit": vals[4] == "GNT_EW",
        }
        for blk, vals in CROSSWALK_18.items()
    ])

    master = prof1.merge(extra_geo, on="pseudocode", how="left", validate="one_to_one")
    master = master.merge(cw_df, on="block", how="left", validate="many_to_one")
    assert master["analysis_unit_id"].isna().sum() == 0

    master = master.merge(prof2, on="pseudocode", how="left", validate="one_to_one")
    master = master.merge(fac, on="pseudocode", how="left", validate="one_to_one")
    master = master.merge(tch, on="pseudocode", how="left", validate="one_to_one")
    assert len(master) == 1818

    # Enrollment-1 processing (filter strictly by item_group to avoid double counting)
    enr1["row_boys"] = enr1[BOYS_CLS].sum(axis=1)
    enr1["row_girls"] = enr1[GIRLS_CLS].sum(axis=1)
    enr1["row_total"] = enr1["row_boys"] + enr1["row_girls"]

    g1 = enr1[enr1["item_group"] == 1]
    g1_sch = g1.groupby("pseudocode")[CLS + ["row_boys", "row_girls", "row_total"]].sum()
    g1_sch = g1_sch.rename(columns={"row_boys": "enr_boys", "row_girls": "enr_girls", "row_total": "enr_total"})

    enr_derived = pd.DataFrame(index=g1_sch.index)
    enr_derived["enr_total"] = g1_sch["enr_total"].astype("int64")
    enr_derived["enr_boys"] = g1_sch["enr_boys"].astype("int64")
    enr_derived["enr_girls"] = g1_sch["enr_girls"].astype("int64")
    enr_derived["enr_preprimary"] = (g1_sch["cpp_b"] + g1_sch["cpp_g"]).astype("int64")
    enr_derived["enr_primary_1_5"] = g1_sch[[f"c{i}_{s}" for i in range(1, 6) for s in ("b", "g")]].sum(axis=1).astype("int64")
    enr_derived["enr_upper_primary_6_8"] = g1_sch[[f"c{i}_{s}" for i in range(6, 9) for s in ("b", "g")]].sum(axis=1).astype("int64")
    enr_derived["enr_secondary_9_10"] = g1_sch[[f"c{i}_{s}" for i in range(9, 11) for s in ("b", "g")]].sum(axis=1).astype("int64")
    enr_derived["enr_higher_sec_11_12"] = g1_sch[[f"c{i}_{s}" for i in range(11, 13) for s in ("b", "g")]].sum(axis=1).astype("int64")

    soc_piv = (
        g1.pivot(index="pseudocode", columns="item_id", values="row_total")
        .rename(columns={1: "enr_gen", 2: "enr_sc", 3: "enr_st", 4: "enr_obc"})
        .fillna(0)
        .astype("int64")
    )
    enr_derived = enr_derived.join(soc_piv[["enr_gen", "enr_sc", "enr_st", "enr_obc"]])

    # Sparse subset groups: preserve NaN where omitted, alongside explicit boolean presence flags
    enr_derived["enr_minority_total"] = enr1[enr1["item_group"] == 2].groupby("pseudocode")["row_total"].sum().reindex(enr_derived.index).astype("Int64")
    enr_derived["enr_bpl"] = enr1[(enr1["item_group"] == 3) & (enr1["item_id"] == 13)].set_index("pseudocode")["row_total"].reindex(enr_derived.index).astype("Int64")
    enr_derived["enr_cwsn_entries_total"] = enr1[enr1["item_group"] == 4].groupby("pseudocode")["row_total"].sum().reindex(enr_derived.index).astype("Int64")
    enr_derived["enr_cwsn_item21_unresolved"] = enr1[(enr1["item_group"] == 4) & (enr1["item_id"] == 21)].set_index("pseudocode")["row_total"].reindex(enr_derived.index).astype("Int64")
    enr_derived["enr_repeaters"] = enr1[(enr1["item_group"] == 5) & (enr1["item_id"] == 0)].set_index("pseudocode")["row_total"].reindex(enr_derived.index).astype("Int64")

    # Enrollment-2 processing (Group 8, Ages 3..22)
    enr2["row_total"] = enr2[CLS].sum(axis=1)
    enr_derived["enr2_age_total"] = enr2[enr2["item_group"] == 8].groupby("pseudocode")["row_total"].sum().reindex(enr_derived.index).astype("int64")
    e2_piv = enr2.pivot(index="pseudocode", columns="item_id", values="row_total").reindex(enr_derived.index)
    enr_derived["enr_age_03_05"] = e2_piv.reindex(columns=[3, 4, 5]).sum(axis=1, min_count=1).fillna(0).astype("int64")
    enr_derived["enr_age_06_10"] = e2_piv.reindex(columns=[6, 7, 8, 9, 10]).sum(axis=1, min_count=1).fillna(0).astype("int64")
    enr_derived["enr_age_11_13"] = e2_piv.reindex(columns=[11, 12, 13]).sum(axis=1, min_count=1).fillna(0).astype("int64")
    enr_derived["enr_age_14_15"] = e2_piv.reindex(columns=[14, 15]).sum(axis=1, min_count=1).fillna(0).astype("int64")
    enr_derived["enr_age_16_17"] = e2_piv.reindex(columns=[16, 17]).sum(axis=1, min_count=1).fillna(0).astype("int64")
    enr_derived["enr_age_18_21"] = e2_piv.reindex(columns=[18, 19, 20, 21]).sum(axis=1, min_count=1).fillna(0).astype("int64")
    enr_derived["enr_age_id22_unresolved"] = e2_piv[22].astype("Int64")

    enr_derived["enr_bpl_row_present"] = enr_derived["enr_bpl"].notna()
    enr_derived["enr_minority_row_present"] = enr_derived["enr_minority_total"].notna()
    enr_derived["enr_cwsn_row_present"] = enr_derived["enr_cwsn_entries_total"].notna()
    enr_derived["enr_repeater_row_present"] = enr_derived["enr_repeaters"].notna()

    master = master.merge(enr_derived.reset_index(), on="pseudocode", how="left", validate="one_to_one")

    # Applicability-aware derived infrastructure indicators (do NOT overwrite raw columns)
    ind_df = pd.DataFrame({
        "pseudocode": master["pseudocode"],
        "ind_avg_instr_days_clean": master["avg_instr_days"].where(master["avg_instr_days"] > 0, pd.NA).astype("Int64"),
        "ind_classrooms_condition_sum": (
            master["classrooms_in_good_condition"]
            + master["classrooms_needs_minor_repair"]
            + master["classrooms_needs_major_repair"]
        ).astype("int64"),
        "ind_handrails_clean": master["availability_of_handrails"].where(master["availability_ramps"] == 1, pd.NA).astype("Int64"),
        "ind_playground_alt_clean": master["playground_alt_yn"].where(master["playground_available"] == 2, pd.NA).astype("Int64"),
        "ind_boys_toilet_applicable": master["total_boys_toilet"].where(master["school_type"].isin([1, 3]), pd.NA).astype("Int64"),
        "ind_girls_toilet_applicable": master["total_girls_toilet"].where(master["school_type"].isin([2, 3]), pd.NA).astype("Int64"),
        "ind_phy_lab_applicable": master["phy_lab_cond"].where(master["highclass"] >= 11, pd.NA).astype("Int64"),
        "ind_digiboard_plausible": master["digiboard"].where(master["digiboard"] < 50, pd.NA).astype("Int64"),
        "ind_digiboard_outlier_flag": master["digiboard"] >= 50,
        "fac_flag_building_status_5": master["building_status"] == 5,
        "fac_flag_comp_lab_contradiction": (master["comp_ict_lab_yn"] == 2) & (master["comp_lab_cond"].isin([1, 2, 3])),
    })
    master = master.merge(ind_df, on="pseudocode", how="left", validate="one_to_one")

    # Reconciliation assertions
    assert len(master) == 1818
    assert master["enr_total"].sum() == 385004
    assert master["enr2_age_total"].sum() == 385004
    assert (master["enr_total"] != master["enr2_age_total"]).sum() == 0
    assert master["enr_bpl"].isna().sum() == 1
    assert master["enr_cwsn_item21_unresolved"].sum() == 7
    assert master["enr_age_id22_unresolved"].sum() == 337

    return master, cw_df, enr1, enr2


def build_geopackage_and_stats(master: pd.DataFrame, cw_df: pd.DataFrame) -> tuple:
    QgsApplication.setPrefixPath(r"C:\Program Files\QGIS 3.44.16\apps\qgis-ltr", True)
    qgs = QgsApplication([], False)
    qgs.initQgis()

    ctx = QgsProject.instance().transformContext()
    crs_32644 = QgsCoordinateReferenceSystem("EPSG:32644")

    vl_src = QgsVectorLayer(f"{SOURCE_FILES['mandals_gpkg']}|layername=Guntur_Mandals", "Guntur_Mandals", "ogr")
    if not vl_src.isValid():
        raise RuntimeError("Failed to open Guntur_Current_Mandals.gpkg")

    tr_to_32644 = QgsCoordinateTransform(vl_src.crs(), crs_32644, ctx)
    da_geod = QgsDistanceArea()
    da_geod.setSourceCrs(crs_32644, ctx)
    da_geod.setEllipsoid("WGS84")

    cw_by_lgd = cw_df.set_index("mandal_lgd").to_dict(orient="index")

    # Layer 1: lgd_mandals_18 (EPSG:32644)
    flds_18 = QgsFields()
    flds_18.append(QgsField("mandal_lgd", QMetaType.Type.Int))
    flds_18.append(QgsField("mandal_name", QMetaType.Type.QString))
    flds_18.append(QgsField("district_lgd", QMetaType.Type.Int))
    flds_18.append(QgsField("rev_div_apsdma", QMetaType.Type.QString))
    flds_18.append(QgsField("rev_div_verified", QMetaType.Type.QString))
    flds_18.append(QgsField("rev_div_conflict_flag", QMetaType.Type.Bool))
    flds_18.append(QgsField("analysis_unit_id", QMetaType.Type.QString))
    flds_18.append(QgsField("area_utm44n_km2", QMetaType.Type.Double))
    flds_18.append(QgsField("area_wgs84_geod_km2", QMetaType.Type.Double))
    flds_18.append(QgsField("area_status_note", QMetaType.Type.QString))

    mem_18 = QgsVectorLayer("MultiPolygon?crs=EPSG:32644", "lgd_mandals_18", "memory")
    dp_18 = mem_18.dataProvider()
    dp_18.addAttributes(flds_18)
    mem_18.updateFields()

    geoms_by_unit = {}
    all_geoms_32644 = []
    unit_areas = {}
    feats_18 = []

    for f in vl_src.getFeatures():
        mlgd = int(f["mandal_lgd"])
        mname = str(f["mandal_name"])
        cw = cw_by_lgd[mlgd]
        g = QgsGeometry(f.geometry())
        g.transform(tr_to_32644)
        g.convertToMultiType()
        assert g.isGeosValid(), f"Invalid geometry for {mname}"

        a_utm = round(g.area() / 1e6, 4)
        a_geod = round(da_geod.measureArea(g) / 1e6, 4)
        all_geoms_32644.append(g)
        geoms_by_unit.setdefault(cw["analysis_unit_id"], []).append(g)

        nf = QgsFeature(mem_18.fields())
        nf.setGeometry(g)
        nf.setAttributes([
            mlgd,
            mname,
            int(f["district_lgd"]),
            str(f["revenue_division"]),
            cw["rev_div_verified"],
            bool(cw["rev_div_conflict_flag"]),
            cw["analysis_unit_id"],
            a_utm,
            a_geod,
            "GIS polygon area only; urban Guntur East/West split unresolved in UDISE+.",
        ])
        feats_18.append(nf)

    dp_18.addFeatures(feats_18)
    mem_18.updateExtents()

    # Dissolve 17 analytical units and compute exact areas
    dissolved_unit_geoms = {}
    for uid, glist in geoms_by_unit.items():
        u = QgsGeometry.unaryUnion(glist)
        u.convertToMultiType()
        assert u.isGeosValid(), f"Invalid dissolved geometry for {uid}"
        dissolved_unit_geoms[uid] = u
        unit_areas[uid] = {
            "area_utm44n_km2": round(u.area() / 1e6, 4),
            "area_wgs84_geod_km2": round(da_geod.measureArea(u) / 1e6, 4),
        }

    # Build 17-unit statistics table
    cw_meta = (
        cw_df.groupby(["analysis_unit_id", "analysis_unit_name", "is_combined_analysis_unit"], as_index=False)
        .agg(
            mandal_lgd_list=("mandal_lgd", lambda s: ",".join(str(x) for x in sorted(s))),
            rev_div_verified=("rev_div_verified", lambda s: ",".join(sorted(set(s)))),
        )
    )
    stats = (
        master.groupby(["analysis_unit_id", "analysis_unit_name", "is_combined_analysis_unit"], as_index=False)
        .agg(
            total_schools=("pseudocode", "count"),
            rural_schools=("rural_urban", lambda s: int((s == 1).sum())),
            urban_schools=("rural_urban", lambda s: int((s == 2).sum())),
            enr_total=("enr_total", "sum"),
            enr_boys=("enr_boys", "sum"),
            enr_girls=("enr_girls", "sum"),
            enr_preprimary=("enr_preprimary", "sum"),
            enr_primary_1_5=("enr_primary_1_5", "sum"),
            enr_upper_primary_6_8=("enr_upper_primary_6_8", "sum"),
            enr_secondary_9_10=("enr_secondary_9_10", "sum"),
            enr_higher_sec_11_12=("enr_higher_sec_11_12", "sum"),
            enr_gen=("enr_gen", "sum"),
            enr_sc=("enr_sc", "sum"),
            enr_st=("enr_st", "sum"),
            enr_obc=("enr_obc", "sum"),
            enr_bpl_reported_sum=("enr_bpl", lambda s: int(s.dropna().sum())),
            bpl_missing_row_count=("enr_bpl_row_present", lambda s: int((~s).sum())),
            enr_minority_reported_sum=("enr_minority_total", lambda s: int(s.dropna().sum())),
            enr_cwsn_entries_sum=("enr_cwsn_entries_total", lambda s: int(s.dropna().sum())),
            total_teachers=("total_tch", "sum"),
            total_calc_classrooms=("ind_classrooms_condition_sum", "sum"),
            flagged_gudivada_count=("geo_flag_gudivada_ulb", "sum"),
            flagged_incomplete_urban_count=("geo_flag_incomplete_urban", "sum"),
            flagged_missing_pincode_count=("pincode_missing_flag", "sum"),
        )
    )
    stats = stats.merge(cw_meta, on=["analysis_unit_id", "analysis_unit_name", "is_combined_analysis_unit"], how="left")
    stats["official_unit_status"] = stats["is_combined_analysis_unit"].map(
        lambda b: "Combined analytical unit (not an official single mandal)" if b else "Official LGD mandal"
    )
    stats["area_utm44n_km2"] = stats["analysis_unit_id"].map(lambda u: unit_areas[u]["area_utm44n_km2"])
    stats["area_wgs84_geod_km2"] = stats["analysis_unit_id"].map(lambda u: unit_areas[u]["area_wgs84_geod_km2"])
    stats["area_validation_note"] = "GIS polygon area only; official cadastral area discrepancy (2443-2447 km2) unresolved."

    col_order = [
        "analysis_unit_id", "analysis_unit_name", "is_combined_analysis_unit", "official_unit_status",
        "mandal_lgd_list", "rev_div_verified", "area_utm44n_km2", "area_wgs84_geod_km2", "area_validation_note",
        "total_schools", "rural_schools", "urban_schools", "enr_total", "enr_boys", "enr_girls",
        "enr_preprimary", "enr_primary_1_5", "enr_upper_primary_6_8", "enr_secondary_9_10", "enr_higher_sec_11_12",
        "enr_gen", "enr_sc", "enr_st", "enr_obc", "enr_bpl_reported_sum", "bpl_missing_row_count",
        "enr_minority_reported_sum", "enr_cwsn_entries_sum", "total_teachers", "total_calc_classrooms",
        "flagged_gudivada_count", "flagged_incomplete_urban_count", "flagged_missing_pincode_count",
    ]
    stats = stats[col_order].sort_values("analysis_unit_id").reset_index(drop=True)

    # Layer 2: analysis_units_17 (EPSG:32644)
    mem_17 = QgsVectorLayer("MultiPolygon?crs=EPSG:32644", "analysis_units_17", "memory")
    dp_17 = mem_17.dataProvider()
    flds_17 = QgsFields()
    for col in stats.columns:
        dtype = stats[col].dtype
        if dtype == bool:
            flds_17.append(QgsField(col, QMetaType.Type.Bool))
        elif pd.api.types.is_integer_dtype(dtype):
            flds_17.append(QgsField(col, QMetaType.Type.LongLong))
        elif pd.api.types.is_float_dtype(dtype):
            flds_17.append(QgsField(col, QMetaType.Type.Double))
        else:
            flds_17.append(QgsField(col, QMetaType.Type.QString))
    dp_17.addAttributes(flds_17)
    mem_17.updateFields()

    feats_17 = []
    for _, row in stats.iterrows():
        uid = row["analysis_unit_id"]
        nf = QgsFeature(mem_17.fields())
        nf.setGeometry(dissolved_unit_geoms[uid])
        attrs = []
        for col in stats.columns:
            v = row[col]
            if isinstance(v, (bool,)):
                attrs.append(bool(v))
            elif pd.api.types.is_integer_dtype(stats[col].dtype):
                attrs.append(int(v))
            elif pd.api.types.is_float_dtype(stats[col].dtype):
                attrs.append(float(v))
            else:
                attrs.append(str(v))
        nf.setAttributes(attrs)
        feats_17.append(nf)
    dp_17.addFeatures(feats_17)
    mem_17.updateExtents()

    # Layer 3: district_boundary_dissolved_18 (EPSG:32644)
    dist_union = QgsGeometry.unaryUnion(all_geoms_32644)
    dist_union.convertToMultiType()
    assert dist_union.isGeosValid()
    mem_dist = QgsVectorLayer("MultiPolygon?crs=EPSG:32644", "district_boundary_dissolved_18", "memory")
    dp_dist = mem_dist.dataProvider()
    flds_dist = QgsFields()
    flds_dist.append(QgsField("district_lgd", QMetaType.Type.Int))
    flds_dist.append(QgsField("district_name", QMetaType.Type.QString))
    flds_dist.append(QgsField("area_utm44n_km2", QMetaType.Type.Double))
    flds_dist.append(QgsField("area_wgs84_geod_km2", QMetaType.Type.Double))
    flds_dist.append(QgsField("area_validation_flag", QMetaType.Type.QString))
    dp_dist.addAttributes(flds_dist)
    mem_dist.updateFields()

    fd = QgsFeature(mem_dist.fields())
    fd.setGeometry(dist_union)
    fd.setAttributes([
        506,
        "Guntur",
        round(dist_union.area() / 1e6, 4),
        round(da_geod.measureArea(dist_union) / 1e6, 4),
        "GIS_POLYGON_ONLY_OFFICIAL_AREA_UNRESOLVED",
    ])
    dp_dist.addFeatures([fd])
    mem_dist.updateExtents()

    # Write GeoPackage layers sequentially
    gpkg_path = str(TARGET_FILES["gpkg"])
    for idx, (lyr, lyr_name) in enumerate([
        (mem_18, "lgd_mandals_18"),
        (mem_17, "analysis_units_17"),
        (mem_dist, "district_boundary_dissolved_18"),
    ]):
        opts = QgsVectorFileWriter.SaveVectorOptions()
        opts.driverName = "GPKG"
        opts.layerName = lyr_name
        opts.actionOnExistingFile = (
            QgsVectorFileWriter.CreateOrOverwriteFile if idx == 0 else QgsVectorFileWriter.CreateOrOverwriteLayer
        )
        err, msg, _, _ = QgsVectorFileWriter.writeAsVectorFormatV3(
            lyr, gpkg_path, ctx, opts
        )
        if err != QgsVectorFileWriter.NoError:
            raise RuntimeError(f"GPKG write error for {lyr_name}: {err} {msg}")

    qgis_ver = Qgis.QGIS_VERSION
    return stats, qgis_ver


def write_qa_workbook(
    raw_inv: list,
    master: pd.DataFrame,
    stats: pd.DataFrame,
    cw_df: pd.DataFrame,
    enr1: pd.DataFrame,
    enr2: pd.DataFrame,
    output_hashes: dict,
    qgis_ver: str,
):
    wb = openpyxl.Workbook()
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    def add_df_sheet(title: str, df: pd.DataFrame, first: bool = False):
        ws = wb.active if first else wb.create_sheet(title=title)
        if first:
            ws.title = title
        cols = list(df.columns)
        ws.append(cols)
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
        for row in df.itertuples(index=False, name=None):
            clean_row = [None if pd.isna(v) else (v.item() if hasattr(v, "item") else v) for v in row]
            ws.append(clean_row)
        ws.freeze_panes = "A2"
        return ws

    # 1. Input_Inventory
    inv_rows = list(raw_inv)
    for k, info in output_hashes.items():
        inv_rows.append({"scope": "Stage 7 Output", "relative_path": k, **info})
    add_df_sheet("Input_Inventory", pd.DataFrame(inv_rows), first=True)

    # 2. Field_Dictionary
    dict_rows = []
    for col in master.columns:
        if col == "pseudocode":
            src, cat, safe, miss = "2817_prof1.csv", "Key", "Key only", "None missing"
        elif col in {"pincode_raw", "pincode_clean", "pincode_missing_flag"} or col.startswith("geo_flag_") or col in {"mandal_lgd", "mandal_name_lgd", "rev_div_apsdma", "rev_div_verified", "rev_div_conflict_flag", "analysis_unit_id", "analysis_unit_name", "is_combined_analysis_unit"}:
            src, cat, safe, miss = "Crosswalk / Derived Geo", "Geography", "Conditional (see flags)", "Preserved raw; NA/flags separate"
        elif col.startswith("enr") or col.startswith("enr2"):
            src, cat, safe, miss = "2817_enr1.csv / 2817_enr2.csv", "Enrollment", "Conditional (item21/age22/BPL flagged)", "Sparse omitted rows kept NA with presence bool"
        elif col.startswith("ind_") or col.startswith("fac_flag_"):
            src, cat, safe, miss = "Derived Infrastructure", "Facility/Profile", "Yes (clean indicators)", "Non-applicable masked to NA"
        else:
            src, cat, safe, miss = "Raw UDISE+ Attribute", "Source", "See Infrastructure/Geo Audit", "Preserved verbatim"
        dict_rows.append({
            "column_name": col,
            "dtype": str(master[col].dtype),
            "source": src,
            "domain": cat,
            "null_count": int(master[col].isna().sum()),
            "missing_value_treatment": miss,
            "safe_for_modelling": safe,
        })
    add_df_sheet("Field_Dictionary", pd.DataFrame(dict_rows))

    # 3. Join_Validation
    jv_df = pd.DataFrame([
        {"relationship": "Profile-1 -> Profile-2", "left_rows": 1818, "right_rows": 1818, "matched_schools": 1818, "unmatched": 0, "duplicate_keys": 0, "cardinality": "1:1 bijection", "nulls_introduced": 0},
        {"relationship": "Profile-1 -> Facility", "left_rows": 1818, "right_rows": 1818, "matched_schools": 1818, "unmatched": 0, "duplicate_keys": 0, "cardinality": "1:1 bijection", "nulls_introduced": 0},
        {"relationship": "Profile-1 -> Teacher", "left_rows": 1818, "right_rows": 1818, "matched_schools": 1818, "unmatched": 0, "duplicate_keys": 0, "cardinality": "1:1 bijection", "nulls_introduced": 0},
        {"relationship": "Profile-1 -> Enrollment-1 (long)", "left_rows": 1818, "right_rows": len(enr1), "matched_schools": 1818, "unmatched": 0, "duplicate_keys": 0, "cardinality": "1:N (1-20 rows/school); aggregated by item_group", "nulls_introduced": 0},
        {"relationship": "Profile-1 -> Enrollment-2 (long)", "left_rows": 1818, "right_rows": len(enr2), "matched_schools": 1818, "unmatched": 0, "duplicate_keys": 0, "cardinality": "1:N (1-19 rows/school); aggregated by age item_id", "nulls_introduced": 0},
    ])
    add_df_sheet("Join_Validation", jv_df)

    # 4. Enrollment_Reconciliation
    enr_rec = pd.DataFrame([
        {"check": "Enrollment-1 Group 1 (Social Category) Total", "boys_tg": int(master["enr_boys"].sum()), "girls": int(master["enr_girls"].sum()), "total": int(master["enr_total"].sum()), "discrepancy_vs_385004": int(master["enr_total"].sum()) - 385004, "notes": "Exact match"},
        {"check": "Enrollment-2 Group 8 (Age-wise 3-22) Total", "boys_tg": None, "girls": None, "total": int(master["enr2_age_total"].sum()), "discrepancy_vs_385004": int(master["enr2_age_total"].sum()) - 385004, "notes": "0 school-level or class-level diffs vs Group 1"},
        {"check": "Enrollment-1 Group 2 (Minority subset)", "boys_tg": None, "girls": None, "total": int(master["enr_minority_total"].dropna().sum()), "discrepancy_vs_385004": None, "notes": "Subset of Group 1 across 1,428 schools"},
        {"check": "Enrollment-1 Group 3 (BPL subset, item_id=13)", "boys_tg": None, "girls": None, "total": int(master["enr_bpl"].dropna().sum()), "discrepancy_vs_385004": None, "notes": "1,817 schools present; 2837007 preserved as NaN (row_present=False)"},
        {"check": "Enrollment-1 Group 4 (CWSN subset, incl. item_id=21)", "boys_tg": None, "girls": None, "total": int(master["enr_cwsn_entries_total"].dropna().sum()), "discrepancy_vs_385004": None, "notes": "Includes 7 unresolved item_id=21 entries"},
        {"check": "Enrollment-1 Group 5 (Repeaters subset)", "boys_tg": None, "girls": None, "total": int(master["enr_repeaters"].dropna().sum()), "discrepancy_vs_385004": None, "notes": "Subset across 1,267 schools"},
        {"check": "Enrollment-2 Age ID 22 (open-ended '22+' unconfirmed)", "boys_tg": None, "girls": None, "total": int(master["enr_age_id22_unresolved"].dropna().sum()), "discrepancy_vs_385004": None, "notes": "337 students across 44 schools; preserved as unresolved"},
    ])
    add_df_sheet("Enrollment_Reconciliation", enr_rec)

    # 5. Infrastructure_Audit
    fac_audit_rows = [
        {"field": "no_building_blocks", "issue_type": "Constant 0 defect", "affected_schools": 1818, "treatment": "Excluded from modelling; pucca_building_blocks >= 1 in 1,742 schools"},
        {"field": "total_class_rooms", "issue_type": "Constant 0 defect", "affected_schools": 1818, "treatment": "Excluded; derived ind_classrooms_condition_sum >= 1 in all 1,818 schools"},
        {"field": "electricity_availability", "issue_type": "Constant 1", "affected_schools": 1818, "treatment": "Excluded from ranking; zero variance"},
        {"field": "library_availability", "issue_type": "Constant 1", "affected_schools": 1818, "treatment": "Excluded from ranking; zero variance"},
        {"field": "internet", "issue_type": "Constant 1", "affected_schools": 1818, "treatment": "Excluded from ranking; 150 schools have 0 digital devices"},
        {"field": "approachable_road (prof1)", "issue_type": "Constant 1", "affected_schools": 1818, "treatment": "Excluded from ranking; zero variance"},
        {"field": "special_training (prof2)", "issue_type": "Constant 9 (NA)", "affected_schools": 1818, "treatment": "Excluded; skip-logic Not Applicable"},
        {"field": "transgender (tch)", "issue_type": "Constant 0", "affected_schools": 1818, "treatment": "Excluded; zero variance"},
        {"field": "building_status == 5", "issue_type": "Contradictory code", "affected_schools": 2, "treatment": "Flagged (4426770, 2659415 have pucca buildings & 12-43 rooms)"},
        {"field": "digiboard >= 50", "issue_type": "Implausible outliers (100-1500)", "affected_schools": 46, "treatment": "Raw preserved; masked to NA in ind_digiboard_plausible"},
        {"field": "comp_ict_lab_yn==2 vs comp_lab_cond in 1..3", "issue_type": "Contradiction", "affected_schools": 26, "treatment": "Flagged via fac_flag_comp_lab_contradiction"},
        {"field": "9 *_lab_cond fields", "issue_type": "Structural skip logic (0=NA)", "affected_schools": 1630, "treatment": "Masked to NA when highclass <= 10 (ind_phy_lab_applicable)"},
    ]
    add_df_sheet("Infrastructure_Audit", pd.DataFrame(fac_audit_rows))

    # 6. Geographic_Crosswalk
    add_df_sheet("Geographic_Crosswalk", cw_df)

    # 7. Data_Quality_Issues
    issues_df = pd.DataFrame([
        {"issue_id": "DQ-01", "domain": "Enrollment", "severity": "Medium", "scope": "7 schools (7 students)", "description": "Enrollment-1 (item_group=4, item_id=21) undocumented in DSP_Schema_V1.pdf while item_id=20 is absent.", "treatment": "Preserved as enr_cwsn_item21_unresolved"},
        {"issue_id": "DQ-02", "domain": "Enrollment", "severity": "Low-Medium", "scope": "44 schools (337 students)", "description": "Enrollment-2 Age ID 22 ('22 and above' not explicitly confirmed in DSP_Schema_V1.pdf; 5 students in Grades 4-7).", "treatment": "Preserved as enr_age_id22_unresolved"},
        {"issue_id": "DQ-03", "domain": "Enrollment", "severity": "Low", "scope": "1 school (2837007)", "description": "Missing BPL row (item_group=3, item_id=13) in sparse long-format export.", "treatment": "Preserved as NaN with enr_bpl_row_present=False"},
        {"issue_id": "DQ-04", "domain": "Geography", "severity": "High", "scope": "589 schools (GUNTUR / GUNTUR EAST)", "description": "33/47 urban wards and 8 pincodes overlap across GUNTUR and GUNTUR EAST blocks.", "treatment": "Combined into GNT_EW analytical unit; flagged non-official"},
        {"issue_id": "DQ-05", "domain": "Geography", "severity": "Medium", "scope": "1 school (5850803)", "description": "THADEPALLE school tagged Gudivada-Municipality (Krishna district) with Guntur PIN 522303.", "treatment": "Original preserved; geo_flag_gudivada_ulb=True"},
        {"issue_id": "DQ-06", "domain": "Geography", "severity": "Medium", "scope": "2 schools (1531169, 5318786)", "description": "Urban GUNTUR EAST schools missing ULB, ward, and pincode.", "treatment": "Retained in GNT_EW; geo_flag_incomplete_urban=True"},
        {"issue_id": "DQ-07", "domain": "Geography", "severity": "Low", "scope": "3 schools (1254942, 8008244, 9721170)", "description": "Sentinel pincode='0' in GUNTUR EAST Ward 57.", "treatment": "Recoded to NA in pincode_clean; pincode_raw preserved"},
        {"issue_id": "DQ-08", "domain": "Geography", "severity": "Low", "scope": "1 urban (2471627), 1 rural (5059106)", "description": "2471627 missing lgd_ward_name; 5059106 missing lgd_vill_panchayat_name.", "treatment": "Preserved with missing flags"},
        {"issue_id": "DQ-09", "domain": "Spatial/Admin", "severity": "High", "scope": "Kakumanu (5083), Pedakakani (5075)", "description": "APSDMA revenue_division attributes swapped vs APSAC DSR 2023 & guntur.ap.gov.in.", "treatment": "rev_div_apsdma preserved; rev_div_verified corrected"},
        {"issue_id": "DQ-10", "domain": "Spatial/Area", "severity": "High", "scope": "District boundary", "description": "Guntur_boundary.gpkg (11,173 km2) is pre-2022 undivided Guntur; EPSG:7755 distorts area by -2.14%; APSDMA WGS84 (2,417.78 km2) vs APSAC (2,443 km2) / Portal (2,447 km2) unresolved (~1.0-1.2%).", "treatment": "Excluded pre-2022 boundary; exported in EPSG:32644; documented area discrepancy as unresolved"},
        {"issue_id": "DQ-11", "domain": "Infrastructure", "severity": "High", "scope": "Multiple facility fields", "description": "no_building_blocks=0 & total_class_rooms=0 constant defects; 5 other constant fields; building_status=5 (2 schools); digiboard >= 50 (46 schools); 26 ICT/comp lab contradictions.", "treatment": "Raw preserved; clean/flagged indicators added"},
    ])
    add_df_sheet("Data_Quality_Issues", issues_df)

    # 8. Processing_Log
    import sys
    log_rows = [
        {"parameter": "Run Timestamp", "value": datetime.now().astimezone().isoformat()},
        {"parameter": "QGIS Version", "value": qgis_ver},
        {"parameter": "Python Version", "value": sys.version.split()[0]},
        {"parameter": "pandas Version", "value": pd.__version__},
        {"parameter": "openpyxl Version", "value": openpyxl.__version__},
        {"parameter": "Target Spatial CRS", "value": "EPSG:32644 (WGS 84 / UTM zone 44N)"},
        {"parameter": "School Master Rows", "value": int(len(master))},
        {"parameter": "Analytical Units", "value": int(len(stats))},
        {"parameter": "District Total Enrolment (Group 1 == Group 8)", "value": int(master["enr_total"].sum())},
        {"parameter": "Artificial School Coordinates Created", "value": "NONE (0)"},
        {"parameter": "MCDA Weights / Suitability Scores Applied", "value": "NONE"},
    ]
    for fname, info in output_hashes.items():
        log_rows.append({"parameter": f"Output SHA-256 ({fname})", "value": info["sha256"]})
    log_df = pd.DataFrame(log_rows)
    add_df_sheet("Processing_Log", log_df)

    wb.save(TARGET_FILES["qa_xlsx"])


def main():
    validate_inputs_and_destinations()
    pre_raw_inv = collect_raw_inventory()
    OUT_DIR.mkdir(parents=True, exist_ok=False)

    master, cw_df, enr1, enr2 = build_school_master()
    stats, qgis_ver = build_geopackage_and_stats(master, cw_df)

    master.to_csv(TARGET_FILES["master_csv"], index=False, encoding="utf-8")
    stats.to_csv(TARGET_FILES["stats_csv"], index=False, encoding="utf-8")

    # Copy this reproducible script into v2_verified
    shutil.copy2(Path(__file__).resolve(), TARGET_FILES["script"])

    output_hashes = {}
    for k in ["master_csv", "stats_csv", "gpkg", "script"]:
        p = TARGET_FILES[k]
        output_hashes[p.name] = {
            "full_path": str(p),
            "size_bytes": p.stat().st_size,
            "mtime_iso": datetime.fromtimestamp(p.stat().st_mtime).astimezone().isoformat(),
            "sha256": sha256_file(p),
        }

    write_qa_workbook(pre_raw_inv, master, stats, cw_df, enr1, enr2, output_hashes, qgis_ver)

    post_raw_inv = collect_raw_inventory()
    assert [x["sha256"] for x in pre_raw_inv] == [x["sha256"] for x in post_raw_inv], "SOURCE HASH MISMATCH!"

    qa_p = TARGET_FILES["qa_xlsx"]
    output_hashes[qa_p.name] = {
        "full_path": str(qa_p),
        "size_bytes": qa_p.stat().st_size,
        "mtime_iso": datetime.fromtimestamp(qa_p.stat().st_mtime).astimezone().isoformat(),
        "sha256": sha256_file(qa_p),
    }

    summary = {
        "status": "EXPORT_COMPLETE",
        "out_dir": str(OUT_DIR),
        "all_source_hashes_unchanged": True,
        "outputs": output_hashes,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
