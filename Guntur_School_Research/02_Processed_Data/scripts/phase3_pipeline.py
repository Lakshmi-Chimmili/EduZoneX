# -*- coding: utf-8 -*-
# Phase 3 pipeline - Guntur UDISE+ 2024-25: school master table, enrolment, infrastructure indicators,
# mandal-level statistics. Reads the six original UDISE+ CSVs READ-ONLY and writes NEW files only:
# every export refuses to run if any target file already exists.
# Usage (QGIS Python console): exec(open(PATH).read()); R = prepare(); export(R)
import os, hashlib, datetime
import numpy as np
import pandas as pd

RAW = "C:/Guntur_School_Research/01 Raw UDISE Data"
OUT = "C:/Guntur_School_Research/02_Processed_Data"
MANDAL_LAYER_ID = "Guntur_Mandals_fd7a69a8_4931_4e98_8881_30be6af271e7"
TARGET_CRS = "EPSG:7755"
EXPECTED_TOTAL = 385004
OUTPUTS = {
    "master": OUT + "/Guntur_School_Master_2024_25.csv",
    "units": OUT + "/Guntur_Mandal_School_Statistics.csv",
    "gpkg": OUT + "/Guntur_School_Analysis.gpkg",
    "qa": OUT + "/Phase3_Data_Quality_Report.xlsx",
}
FILES = {
    "prof1": "profile_data_1_GUNTUR_2024-25/2817_prof1.csv",
    "prof2": "profile_data_2_GUNTUR_2024-25/2817_prof2.csv",
    "fac": "facility_data_GUNTUR_2024-25/2817_fac.csv",
    "tch": "teacher_data_GUNTUR_2024-25/2817_tch.csv",
    "enr1": "enrolment_data_1_GUNTUR_2024-25/2817_enr1.csv",
    "enr2": "enrolment_data_2_GUNTUR_2024-25/2817_enr2.csv",
}
CLS = ["cpp_b", "cpp_g"] + ["c%d_%s" % (i, s) for i in range(1, 13) for s in "bg"]
BOYS = [c for c in CLS if c.endswith("_b")]
GIRLS = [c for c in CLS if c.endswith("_g")]

# ---- Verified code lists (Phase 2: DSP schema S1, DCF 2024-25 S2, DCF 2022-23 S3) ----
RU = {1: "Rural", 2: "Urban"}
MGMT = {1: "Department of Education", 2: "Tribal Welfare Department", 3: "Local Body", 4: "Government Aided",
        5: "Private Unaided (Recognised)", 90: "Social Welfare Department", 92: "Kendriya Vidyalaya",
        98: "Madarsa Unrecognised (code from DCF 2022-24; medium confidence)"}
MGMT_GROUP = {1: "Government", 2: "Government", 3: "Government", 90: "Government", 92: "Government",
              4: "Government Aided", 5: "Private Unaided", 98: "Other / Unrecognised"}
CATEGORY = {1: "Primary (1-5)", 2: "Upper Primary (1-8)", 3: "Higher Secondary (1-12)", 4: "Upper Primary only (6-8)",
            5: "Higher Secondary (6-12)", 6: "Secondary (1-10)", 7: "Secondary (6-10)", 8: "Secondary only (9-10)",
            10: "Higher Secondary (9-12)", 11: "Higher Secondary only / Junior College (11-12)", 12: "Pre-primary only"}
STYPE = {1: "Boys", 2: "Girls", 3: "Co-educational"}
BUILDING = {1: "Private owned", 2: "Rented", 3: "Government owned", 4: "Government school in rent-free building",
            5: "No building", 6: "Other department building"}
BOUNDARY = {1: "Pucca", 2: "Pucca but broken", 3: "Barbed wire fencing", 4: "Hedges", 5: "No boundary wall",
            6: "Others", 7: "Partial", 8: "Under construction"}
SOCIAL = {1: "gen", 2: "sc", 3: "st", 4: "obc"}
SOCIAL_LABEL = {1: "General", 2: "SC", 3: "ST", 4: "OBC"}
MINORITY = {5: "muslim", 6: "christian", 7: "sikh", 8: "buddhist", 9: "parsi", 10: "jain"}
CWSN = {1: "Blindness", 2: "Low-vision", 3: "Hearing impairment (deaf and hard of hearing)", 4: "Speech and language",
        5: "Locomotor disability", 6: "Mental illness", 7: "Specific learning disabilities", 8: "Cerebral palsy",
        9: "Autism spectrum disorder", 10: "Multiple disability including deaf-blindness", 11: "Leprosy cured",
        12: "Dwarfism", 13: "Intellectual disability", 14: "Muscular dystrophy", 15: "Chronic neurological conditions",
        16: "Multiple sclerosis", 17: "Thalassemia", 18: "Hemophilia", 19: "Sickle cell disease", 20: "Acid attack victim",
        21: "Parkinson's disease (DCF 2024-25 only; not in DSP schema)"}
AGE_BANDS = [("age_03_05", 3, 5), ("age_06_10", 6, 10), ("age_11_13", 11, 13), ("age_14_15", 14, 15),
             ("age_16_17", 16, 17), ("age_18_21", 18, 21)]

# ---- Verified LGD crosswalk (Phase 2) ----
BLOCK2LGD = {"CHEBROLU": (5079, "Chebrolu"), "DUGGIRALA": (5076, "Duggirala"), "GUNTUR": (5074, "Guntur West"),
             "GUNTUR EAST": (6833, "Guntur East"), "KAKUMANU": (5083, "Kakumanu"), "KOLLIPARA": (5077, "Kollipara"),
             "MANGALAGIRI": (5055, "Mangalagiri"), "MEDIKONDURU": (5073, "Medikonduru"), "PEDAKAKANI": (5075, "Pedakakani"),
             "PEDANANDIPADU": (5082, "Pedanandipadu"), "PHIRANGIPURAM": (5072, "Phirangipuram"), "PONNURU": (5084, "Ponnur"),
             "PRATHIPADU": (5081, "Prathipadu"), "TADIKONDA": (5056, "Tadikonda"), "TENALI": (5078, "Tenali"),
             "THADEPALLE": (5054, "Tadepalle"), "THULLUR": (5053, "Thullur"), "VATTICHERUKURU": (5080, "Vatticherukuru")}
GUNTUR_BLOCKS = ["GUNTUR", "GUNTUR EAST"]
COMBINED_ID = "GNT_EW"
COMBINED_NAME = "Guntur East + Guntur West (combined: urban split unresolved)"

SENTINEL_NOTES = {
    "avg_instr_days": "0 = missing (not reported)",
    "pincode": "null or 0 = missing",
    "anganwadi_yn": "9 = not asked (mostly private schools) - inferred",
    "balavatika_located_yn": "9 = not asked - inferred",
    "smc_exists": "9 = not asked (private schools) - inferred",
    "special_training": "9 for every school - UNUSABLE",
    "pre_primary": "9 = undocumented code (400 schools)",
    "playground_alt_yn": "9 = not asked because playground exists - inferred (exact match)",
    "availability_of_handrails": "9 = no ramp - inferred (exact match)",
    "ict_lab_yn": "9 = not asked - inferred",
    "resi_type": "0 = non-residential (not applicable)",
    "aff_board_sec": "0 = no secondary classes (not applicable)",
    "aff_board_hsec": "0 = probably no higher secondary classes (not verified)",
    "medium_of_instr2": "0 = no second medium", "medium_of_instr3": "0 = none", "medium_of_instr4": "0 = none",
    "total_class_rooms": "SUPPRESSED: 0 for all schools - never used; see ind_classrooms_derived",
    "no_building_blocks": "SUPPRESSED: 0 for all schools - never used",
    "electricity_availability": "Constant (1 for all) - likely genuine; excluded from composite",
    "library_availability": "Constant (1 for all) - likely genuine; excluded from composite",
    "internet": "Constant (1 for all) - likely genuine; excluded from composite",
    "approachable_road": "Constant (1 for all) - likely genuine; no analytic value",
    "transgender": "Constant (0 for all) - plausible",
}
for _c in ["phy", "chem", "bio", "math", "lang", "geo", "home_sc", "psycho", "comp"]:
    SENTINEL_NOTES[_c + "_lab_cond"] = "0 = no higher secondary section (not applicable)"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def input_inventory():
    rows = []
    for k, v in FILES.items():
        p = RAW + "/" + v
        rows.append(dict(table=k, path=p, bytes=os.path.getsize(p), sha256=sha256(p)))
    return pd.DataFrame(rows)


def load_raw():
    return {k: pd.read_csv(RAW + "/" + v, dtype={"pseudocode": str}, encoding="utf-8-sig") for k, v in FILES.items()}


# ================= STAGE 1: attribute tables =================
def build_attributes(D):
    jv = []
    m = D["prof1"].copy()
    jv.append(dict(table="prof1 (Profile-1)", join_role="base table", key="pseudocode", input_rows=len(m),
                   distinct_ids=m.pseudocode.nunique(), null_ids=int(m.pseudocode.isna().sum()),
                   duplicate_keys=int(m.pseudocode.duplicated().sum()), matched_schools=len(m), ids_not_in_base=0,
                   base_schools_without_match=0, method="base table: one row per school"))
    names = {"prof2": "prof2 (Profile-2)", "fac": "fac (Facility)", "tch": "tch (Teacher)"}
    for k in ["prof2", "fac", "tch"]:
        t = D[k]
        overlap = (set(t.columns) & set(m.columns)) - {"pseudocode"}
        if overlap:
            raise RuntimeError("column name collision %s" % overlap)
        m = m.merge(t, on="pseudocode", how="outer", validate="one_to_one", indicator=True)
        vc = m["_merge"].value_counts()
        jv.append(dict(table=names[k], join_role="1:1 attribute join", key="pseudocode", input_rows=len(t),
                       distinct_ids=t.pseudocode.nunique(), null_ids=int(t.pseudocode.isna().sum()),
                       duplicate_keys=int(t.pseudocode.duplicated().sum()), matched_schools=int(vc.get("both", 0)),
                       ids_not_in_base=int(vc.get("right_only", 0)), base_schools_without_match=int(vc.get("left_only", 0)),
                       method="outer join, validate one_to_one (unmatched rows kept and flagged, never dropped)"))
        m["src_in_" + k] = m["_merge"].isin(["both", "right_only"]).astype(int)
        m = m.drop(columns="_merge")
    m["src_in_prof1"] = m.pseudocode.isin(set(D["prof1"].pseudocode)).astype(int)
    if "pincode" in m:
        m["pincode"] = m["pincode"].astype("Int64")
    return m, jv


# ================= STAGE 2: enrolment =================
def _by_sex(df):
    b = int(df[BOYS].to_numpy().sum()); g = int(df[GIRLS].to_numpy().sum())
    return b, g, b + g


def build_enrolment(D, jv):
    e1 = D["enr1"].copy(); e2 = D["enr2"].copy()
    base = set(D["prof1"].pseudocode)
    key = ["pseudocode", "item_group", "item_id"]
    for lab, e in [("enr1 (Enrolment-1)", e1), ("enr2 (Enrolment-2)", e2)]:
        ids = set(e.pseudocode)
        jv.append(dict(table=lab, join_role="long table aggregated to one row per school", key="pseudocode + item_group + item_id",
                       input_rows=len(e), distinct_ids=len(ids), null_ids=int(e.pseudocode.isna().sum()),
                       duplicate_keys=int(e.duplicated(key).sum()), matched_schools=len(ids & base),
                       ids_not_in_base=len(ids - base), base_schools_without_match=len(base - ids),
                       method="decode item_group/item_id, sum to school, outer join"))
    for e in (e1, e2):
        e["row_total"] = e[CLS].sum(axis=1)
    known = {1: set(SOCIAL), 2: set(MINORITY), 3: {13}, 4: set(CWSN), 5: {0}, 10: {32}}
    bad1 = e1[[iid not in known.get(g, set()) for g, iid in zip(e1.item_group, e1.item_id)]]
    bad2 = e2[(e2.item_group != 8) | (~e2.item_id.between(2, 22))]
    idx = pd.Index(sorted(base | set(e1.pseudocode) | set(e2.pseudocode)), name="pseudocode")
    S = pd.DataFrame(index=idx)
    g1 = e1[e1.item_group == 1]
    s = g1.groupby("pseudocode")[CLS].sum().reindex(idx, fill_value=0)
    S["enr_total"] = s.sum(axis=1)
    S["enr_preprimary"] = s.cpp_b + s.cpp_g
    for i in range(1, 13):
        S["enr_class%d" % i] = s["c%d_b" % i] + s["c%d_g" % i]
    for nm, lo, hi in [("1_5", 1, 5), ("6_8", 6, 8), ("9_10", 9, 10), ("11_12", 11, 12), ("1_12", 1, 12)]:
        S["enr_class" + nm] = S[["enr_class%d" % i for i in range(lo, hi + 1)]].sum(axis=1)
    S["enr_boys_incl_tg"] = s[BOYS].sum(axis=1)
    S["enr_girls"] = s[GIRLS].sum(axis=1)

    def grp(g, iid):
        return e1[(e1.item_group == g) & (e1.item_id == iid)].groupby("pseudocode").row_total.sum().reindex(idx, fill_value=0)
    for iid, n in SOCIAL.items():
        S["enr_" + n] = grp(1, iid)
    for iid, n in MINORITY.items():
        S["enr_" + n] = grp(2, iid)
    S["enr_minority_total"] = S[["enr_" + n for n in MINORITY.values()]].sum(axis=1)
    S["enr_bpl"] = grp(3, 13)
    S["enr_cwsn_total"] = e1[e1.item_group == 4].groupby("pseudocode").row_total.sum().reindex(idx, fill_value=0)
    rs = e1[(e1.item_group == 5) & (e1.item_id == 0)].groupby("pseudocode")[CLS].sum().reindex(idx, fill_value=0)
    S["enr_repeaters"] = rs.sum(axis=1)
    S["enr_repeaters_preprimary"] = rs.cpp_b + rs.cpp_g
    S["enr_repeaters_class1_12"] = rs[CLS[2:]].sum(axis=1)
    S["enr_ews"] = grp(10, 32)
    sub = e2[e2.item_group == 8]
    a = sub.groupby(["pseudocode", "item_id"]).row_total.sum().unstack(fill_value=0).reindex(idx, fill_value=0)
    ages_present = sorted(int(x) for x in a.columns)
    for age in range(3, 23):
        col = "age_22_uncertain" if age == 22 else "age_%02d" % age
        S[col] = a[age] if age in a.columns else 0
    for nm, lo, hi in AGE_BANDS:
        S[nm] = a[[x for x in a.columns if lo <= x <= hi]].sum(axis=1)
    S["enr_age_total"] = a.sum(axis=1)
    over = pd.Series(0, index=idx, dtype="int64")
    for k in range(1, 13):
        rows = sub[sub.item_id >= k + 7]
        over = over.add(rows.groupby("pseudocode")[["c%d_b" % k, "c%d_g" % k]].sum().sum(axis=1), fill_value=0)
    S["enr_overage2plus_class1_12"] = over.reindex(idx, fill_value=0).astype("int64")
    S["ind_pct_overage2plus_class1_12"] = np.where(S.enr_class1_12 > 0, 100 * S.enr_overage2plus_class1_12 / S.enr_class1_12.where(S.enr_class1_12 > 0), np.nan)
    S["ind_pct_girls"] = np.where(S.enr_total > 0, 100 * S.enr_girls / S.enr_total.where(S.enr_total > 0), np.nan)
    S["ind_pct_sc_st"] = np.where(S.enr_total > 0, 100 * (S.enr_sc + S.enr_st) / S.enr_total.where(S.enr_total > 0), np.nan)
    S["ind_pct_cwsn"] = np.where(S.enr_total > 0, 100 * S.enr_cwsn_total / S.enr_total.where(S.enr_total > 0), np.nan)
    S["ind_pct_repeaters_class1_12"] = np.where(S.enr_class1_12 > 0, 100 * S.enr_repeaters_class1_12 / S.enr_class1_12.where(S.enr_class1_12 > 0), np.nan)
    s2 = sub.groupby("pseudocode")[CLS].sum().reindex(idx, fill_value=0)
    S["chk_enr1_enr2_classwise_equal"] = (s[CLS].to_numpy() == s2[CLS].to_numpy()).all(axis=1).astype(int)
    S["chk_age_total_equals_total"] = (S.enr_age_total == S.enr_total).astype(int)
    S["chk_social_sum_equals_total"] = ((S.enr_gen + S.enr_sc + S.enr_st + S.enr_obc) == S.enr_total).astype(int)
    S["chk_subgroups_le_total"] = ((S.enr_minority_total <= S.enr_total) & (S.enr_bpl <= S.enr_total) &
                                   (S.enr_cwsn_total <= S.enr_total) & (S.enr_repeaters <= S.enr_total)).astype(int)
    S["flag_cwsn_code21"] = e1[(e1.item_group == 4) & (e1.item_id == 21)].groupby("pseudocode").size().reindex(idx, fill_value=0).gt(0).astype(int)

    # district tables
    T = {}
    rows = []
    for (g, iid), df in e1.groupby(["item_group", "item_id"]):
        b, gg, t = _by_sex(df)
        label = {1: SOCIAL_LABEL, 2: {k: v.title() for k, v in MINORITY.items()}, 3: {13: "BPL"}, 4: CWSN,
                 5: {0: "Repeater"}, 10: {32: "EWS"}}.get(g, {}).get(iid, "UNKNOWN CODE")
        grpname = {1: "1 Social category", 2: "2 Minority religion", 3: "3 BPL", 4: "4 CWSN (disability type)",
                   5: "5 Repeaters", 10: "10 EWS"}.get(g, str(g))
        rows.append(dict(item_group=grpname, item_id=int(iid), label=label, schools_reporting=df.pseudocode.nunique(),
                         boys_incl_transgender=b, girls=gg, total=t, pct_of_district_enrolment=100 * t / EXPECTED_TOTAL))
    T["enr1_groups"] = pd.DataFrame(rows)
    rows = []
    for iid, df in sub.groupby("item_id"):
        b, gg, t = _by_sex(df)
        rows.append(dict(age_years=int(iid), boys_incl_transgender=b, girls=gg, total=t,
                         pct_of_district_enrolment=100 * t / EXPECTED_TOTAL,
                         certainty="UNCERTAIN: schema says 'Age id 2 to 22'; 22 may mean 22 and above" if iid == 22 else "Exact age (schema)"))
    T["age"] = pd.DataFrame(rows)
    rows = []
    for lab, b, gcol in [("Pre-primary", "cpp_b", "cpp_g")] + [("Class %d" % i, "c%d_b" % i, "c%d_g" % i) for i in range(1, 13)]:
        rows.append(dict(level=lab, enr1_boys=int(g1[b].sum()), enr1_girls=int(g1[gcol].sum()),
                         enr1_total=int(g1[b].sum() + g1[gcol].sum()), enr2_total=int(sub[b].sum() + sub[gcol].sum())))
    T["class"] = pd.DataFrame(rows)
    T["class"]["difference"] = T["class"].enr1_total - T["class"].enr2_total
    tot1 = int(g1[CLS].to_numpy().sum()); tot2 = int(sub[CLS].to_numpy().sum())
    recon = [
        dict(check="District total from Enrolment-1 group 1 (social category)", value=tot1, expected=EXPECTED_TOTAL, result="PASS" if tot1 == EXPECTED_TOTAL else "FAIL"),
        dict(check="District total from Enrolment-2 (age-wise)", value=tot2, expected=EXPECTED_TOTAL, result="PASS" if tot2 == EXPECTED_TOTAL else "FAIL"),
        dict(check="Sum of school-level enr_total", value=int(S.enr_total.sum()), expected=EXPECTED_TOTAL, result="PASS" if int(S.enr_total.sum()) == EXPECTED_TOTAL else "FAIL"),
        dict(check="Pre-primary + Classes 1-12 = total", value=int(S.enr_preprimary.sum() + S.enr_class1_12.sum()), expected=EXPECTED_TOTAL, result="PASS" if int(S.enr_preprimary.sum() + S.enr_class1_12.sum()) == EXPECTED_TOTAL else "FAIL"),
        dict(check="Boys (incl. transgender) + girls = total", value=int(S.enr_boys_incl_tg.sum() + S.enr_girls.sum()), expected=EXPECTED_TOTAL, result="PASS" if int(S.enr_boys_incl_tg.sum() + S.enr_girls.sum()) == EXPECTED_TOTAL else "FAIL"),
        dict(check="Schools where age total differs from social total", value=int((S.chk_age_total_equals_total == 0).sum()), expected=0, result="PASS" if (S.chk_age_total_equals_total == 0).sum() == 0 else "FAIL"),
        dict(check="Schools where any class/sex cell differs between Enrolment-1 and Enrolment-2", value=int((S.chk_enr1_enr2_classwise_equal == 0).sum()), expected=0, result="PASS" if (S.chk_enr1_enr2_classwise_equal == 0).sum() == 0 else "FAIL"),
        dict(check="Schools where a sub-group (minority, BPL, CWSN, repeaters) exceeds total", value=int((S.chk_subgroups_le_total == 0).sum()), expected=0, result="PASS" if (S.chk_subgroups_le_total == 0).sum() == 0 else "FAIL"),
        dict(check="Schools with zero enrolment", value=int((S.enr_total == 0).sum()), expected=0, result="PASS" if (S.enr_total == 0).sum() == 0 else "REVIEW"),
        dict(check="Enrolment-1 rows with unknown item_group/item_id", value=len(bad1), expected=0, result="PASS" if len(bad1) == 0 else "FAIL"),
        dict(check="Enrolment-2 rows outside group 8 / age 2-22", value=len(bad2), expected=0, result="PASS" if len(bad2) == 0 else "FAIL"),
        dict(check="Enrolment-1 rows that are all zeros", value=int((e1.row_total == 0).sum()), expected="info", result="INFO"),
        dict(check="Enrolment-2 rows that are all zeros", value=int((e2.row_total == 0).sum()), expected="info", result="INFO"),
        dict(check="Ages present in Enrolment-2", value=", ".join(str(x) for x in ages_present), expected="2-22 allowed", result="INFO"),
        dict(check="Pupils recorded at age 22 (uncertain category)", value=int(S.age_22_uncertain.sum()), expected="info", result="FLAG"),
        dict(check="Schools reporting CWSN code 21 (not in DSP schema)", value=int(S.flag_cwsn_code21.sum()), expected="info", result="FLAG"),
        dict(check="Age-22 pupils enrolled in Classes 11-12", value=int(sub[sub.item_id == 22][["c11_b", "c11_g", "c12_b", "c12_g"]].to_numpy().sum()), expected="info", result="FLAG: age 22 (337) exceeds ages 20 (228) and 21 (74): pattern consistent with an open-ended 22+ top code, not confirmed"),
        dict(check="Repeaters in pre-primary / Classes 1-12", value="%d / %d" % (int(S.enr_repeaters_preprimary.sum()), int(S.enr_repeaters_class1_12.sum())), expected="info", result="INFO"),
    ]
    return S, T, pd.DataFrame(recon)


# ================= STAGE 3: infrastructure indicators =================
def build_indicators(m):
    I = pd.DataFrame(index=m.index)
    good, mnr, mjr = m.classrooms_in_good_condition, m.classrooms_needs_minor_repair, m.classrooms_needs_major_repair
    cls = good + mnr + mjr
    clsn = cls.where(cls > 0); tchn = m.total_tch.where(m.total_tch > 0)
    I["ind_classrooms_derived"] = cls
    I["ind_pct_classrooms_good"] = 100 * good / clsn
    I["ind_pct_classrooms_major_repair"] = 100 * mjr / clsn
    I["ind_pupils_per_classroom"] = m.enr_total / clsn
    I["ind_classrooms_per_teacher"] = cls / tchn
    I["ind_ptr_all"] = m.enr_total / tchn
    t112 = (m.total_tch - m.class_taugt_pre_primary_only)
    I["ind_ptr_class1_12"] = m.enr_class1_12 / t112.where(t112 > 0)
    I["ind_water_any_functional"] = (m[["hand_pump_fun_yn", "well_prot_fun_yn", "tap_fun_yn", "pack_water_fun_yn", "othsrc_fun_yn", "well_unprot_fun_yn"]] == 1).any(axis=1)
    I["ind_water_safe_functional"] = (m[["hand_pump_fun_yn", "well_prot_fun_yn", "tap_fun_yn", "pack_water_fun_yn"]] == 1).any(axis=1)
    I["ind_water_tap_functional"] = m.tap_fun_yn == 1
    bt, bf, gt, gf = m.total_boys_toilet, m.total_boys_func_toilet, m.total_girls_toilet, m.total_girls_func_toilet
    I["ind_toilet_seats_boys_functional"] = bf
    I["ind_toilet_seats_girls_functional"] = gf
    I["ind_pct_toilet_seats_functional"] = 100 * (bf + gf) / (bt + gt).where((bt + gt) > 0)
    need_b = m.enr_boys_incl_tg > 0; need_g = m.enr_girls > 0
    I["ind_separate_functional_toilets"] = (~need_b | (bf > 0)) & (~need_g | (gf > 0))
    I["ind_girls_per_functional_girls_seat"] = m.enr_girls / gf.where(gf > 0)
    I["ind_boys_per_functional_boys_seat"] = m.enr_boys_incl_tg / bf.where(bf > 0)
    I["ind_cwsn_toilet_functional"] = (m.func_boys_cwsn_friendly + m.func_girls_cwsn_friendly) > 0
    I["ind_handwash_near_toilet"] = m.handwash_near_toilet == 1
    I["ind_electricity"] = m.electricity_availability == 1
    I["ind_solar_functional"] = m.solar_panel == 1
    I["ind_library"] = m.library_availability == 1
    I["ind_book_bank"] = m.book_bank == 1
    I["ind_reading_corner"] = m.reading_corner == 1
    I["ind_internet"] = m.internet == 1
    I["ind_ramp"] = m.availability_ramps == 1
    I["ind_ramp_with_handrails"] = (m.availability_ramps == 1) & (m.availability_of_handrails == 1)
    hs = m.highclass == 12
    sci = m[["phy_lab_cond", "chem_lab_cond", "bio_lab_cond"]]
    I["ind_hs_science_labs_equipped_share"] = (sci.isin([1, 2]).sum(axis=1) / 3).where(hs)
    I["ind_hs_computer_lab_equipped"] = m.comp_lab_cond.isin([1, 2]).astype(float).where(hs)
    I["ind_ict_or_computer_lab"] = m.comp_ict_lab_yn == 1
    I["ind_digital_devices_total"] = m.laptop + m.tablet + m.desktop + m.teachdev_tot
    I["ind_premises_insecure_tenure"] = m.building_status.isin([2, 4, 5, 6])
    I["ind_no_building"] = m.building_status == 5
    I["ind_has_pucca_block"] = m.pucca_building_blocks > 0
    I["ind_boundary_wall_or_fence"] = m.boundary_wall.isin([1, 3, 4])
    I["ind_boundary_none"] = m.boundary_wall == 5
    I["ind_playground"] = m.playground_available == 1
    I["ind_play_space_any"] = (m.playground_available == 1) | (m.playground_alt_yn == 1)
    I["ind_furniture_all_students"] = m.furniture_availability == 1
    I["ind_head_teacher_room"] = m.separate_room_for_hm == 1
    I["ind_rwh_functional"] = m.rain_water_harvesting == 1
    I["ind_medical_checkup"] = m.medical_checkups == 1
    I["ind_special_educator_dedicated"] = m.spl_educator_yn == 1
    C = pd.DataFrame(index=m.index)
    C["bii_c1_classroom_per_teacher"] = I.ind_classrooms_per_teacher.clip(upper=1.0)
    C["bii_c2_classroom_good_share"] = I.ind_pct_classrooms_good / 100
    C["bii_c3_safe_water"] = I.ind_water_safe_functional.astype(float)
    C["bii_c4_separate_toilets"] = I.ind_separate_functional_toilets.astype(float)
    C["bii_c5_ramp"] = I.ind_ramp.astype(float)
    C["bii_c6_play_space"] = I.ind_play_space_any.astype(float)
    C["bii_c7_boundary"] = I.ind_boundary_wall_or_fence.astype(float)
    I = pd.concat([I, C], axis=1)
    I["ind_bii_0_100"] = C.mean(axis=1, skipna=False) * 100
    I["ind_bii_components_available"] = C.notna().sum(axis=1)
    for c in I.columns:
        if I[c].dtype == bool:
            I[c] = I[c].astype(int)
    return I


INDICATOR_METHODS = [
    # indicator, formula, source fields, variable type, in BII, note
    ("ind_classrooms_derived", "good + minor repair + major repair", "classrooms_in_good_condition, classrooms_needs_minor_repair, classrooms_needs_major_repair", "Derived", "via c1/c2", "Replaces suppressed total_class_rooms (0 for all). DCF Q2.4(b) defines the three as a breakdown of instructional classrooms."),
    ("ind_pct_classrooms_good", "100 x good / derived classrooms", "as above", "Derived", "c2", "Condition is self-reported by the school."),
    ("ind_pct_classrooms_major_repair", "100 x major repair / derived classrooms", "as above", "Derived", "No", ""),
    ("ind_pupils_per_classroom", "enr_total / derived classrooms", "enrolment, classrooms", "Derived", "No", "Includes pre-primary pupils; shift schools may share rooms."),
    ("ind_classrooms_per_teacher", "derived classrooms / total_tch", "classrooms, total_tch", "Derived", "c1 (capped at 1)", "RTE Act 2009 Schedule: at least one classroom for every teacher."),
    ("ind_ptr_all", "enr_total / total_tch", "enrolment, total_tch", "Derived", "No", "Includes pre-primary pupils and teachers."),
    ("ind_ptr_class1_12", "enr_class1_12 / (total_tch - pre-primary-only teachers)", "enrolment, class_taugt_pre_primary_only", "Derived", "No", "Teachers teaching both pre-primary and primary stay in the denominator."),
    ("ind_water_any_functional", "any *_fun_yn = 1", "6 water-source functional fields", "Measured (combined)", "No", "Includes unprotected well and 'other'."),
    ("ind_water_safe_functional", "tap, hand pump, protected well or packaged water functional", "tap_fun_yn, hand_pump_fun_yn, well_prot_fun_yn, pack_water_fun_yn", "Measured (combined)", "c3", "Excludes unprotected well and unspecified 'other' source. Water quality itself is not measured."),
    ("ind_separate_functional_toilets", "functional boys' seat if boys enrolled AND functional girls' seat if girls enrolled", "toilet seats, enrolment by sex", "Derived", "c4", "RTE Schedule: separate toilets for boys and girls. Based on enrolment, so single-sex schools are not penalised."),
    ("ind_pct_toilet_seats_functional", "100 x functional / total seats (boys+girls, excl. CWSN)", "toilet fields", "Derived", "No", ""),
    ("ind_girls_per_functional_girls_seat", "enr_girls / functional girls' seats", "", "Derived", "No", "Blank where no functional seat."),
    ("ind_cwsn_toilet_functional", "functional CWSN seats (boys+girls) > 0", "func_boys_cwsn_friendly, func_girls_cwsn_friendly", "Measured (combined)", "No", ""),
    ("ind_ramp", "availability_ramps = 1", "availability_ramps", "Measured", "c5", "RTE Schedule: barrier-free access."),
    ("ind_ramp_with_handrails", "ramp = 1 and handrails = 1", "availability_ramps, availability_of_handrails", "Measured (combined)", "No", "Handrails code 9 = no ramp (inferred)."),
    ("ind_play_space_any", "playground = 1 OR alternative arrangement = 1", "playground_available, playground_alt_yn", "Measured (combined)", "c6", "RTE Schedule: playground. Also an on-site open-space signal for land analysis (proxy)."),
    ("ind_boundary_wall_or_fence", "boundary_wall in {1 pucca, 3 barbed wire fencing, 4 hedges}", "boundary_wall", "Measured (recoded)", "c7", "RTE Schedule: boundary wall or fencing. Broken, partial, under construction, 'others' and none count as 0 (conservative)."),
    ("ind_premises_insecure_tenure", "building_status in {2 rented, 4 rent-free govt, 5 no building, 6 other dept}", "building_status", "Proxy", "No", "Proxy for need for own land/building. Not a land measure."),
    ("ind_has_pucca_block", "pucca_building_blocks > 0", "pucca_building_blocks", "Measured", "No", "no_building_blocks is suppressed, so the share of pucca blocks cannot be computed."),
    ("ind_hs_science_labs_equipped_share", "(physics, chemistry, biology labs fully or partly equipped) / 3", "phy/chem/bio_lab_cond", "Derived", "No", "Higher secondary schools (highclass 12, n=188) only; blank otherwise."),
    ("ind_ict_or_computer_lab", "comp_ict_lab_yn = 1", "comp_ict_lab_yn", "Measured", "No", ""),
    ("ind_digital_devices_total", "laptop + tablet + desktop + teaching devices", "device counts", "Derived", "No", "Contains implausible outliers (see flag_device_outlier). Not used in composite."),
    ("ind_electricity / ind_library / ind_internet", "field = 1", "electricity_availability, library_availability, internet", "Measured", "No - EXCLUDED", "Constant (1 for all 1,818 schools). Consistent with official AP rates (99.8 %, 99.98 %, 99.04 %) so likely genuine, but a constant cannot discriminate between schools."),
    ("ind_bii_0_100", "100 x mean(c1..c7), equal weights", "components c1-c7", "Derived composite", "-", "Basic Infrastructure Index aligned to RTE Act 2009 Schedule norms. Equal weights are a transparent default, not an empirically estimated weighting; sensitivity testing belongs to a later phase. Scores are blank if any component is missing."),
    ("ind_pct_overage2plus_class1_12", "100 x pupils with age >= class + 7 / enrolment classes 1-12", "Enrolment-2 age x class", "Derived", "No", "Assumes expected age = class + 5 (entry at 6 in Class 1). Pupils recorded at age 22 are counted as over-age under either reading of code 22."),
    ("ind_pct_girls / ind_pct_sc_st / ind_pct_cwsn", "100 x group / enr_total", "Enrolment-1", "Derived", "No", "Boys include transgender pupils (schema)."),
    ("ind_pct_repeaters_class1_12", "100 x repeaters / enrolment classes 1-12", "Enrolment-1 group 5", "Derived", "No", "Uses Class 1-12 repeaters only; repeaters are also reported in pre-primary (4,104 district-wide), shown separately as enr_repeaters_preprimary."),
]
EXCLUDED = [
    ("total_class_rooms", "Suppressed (0 for all schools; contradicted by the classroom-condition fields)"),
    ("no_building_blocks", "Suppressed (0 for all schools; contradicted by pucca_building_blocks)"),
    ("electricity_availability", "Constant (all = 1) - no variation"),
    ("library_availability", "Constant (all = 1) - no variation"),
    ("internet", "Constant (all = 1) - no variation"),
    ("approachable_road", "Constant (all = 1) - no variation"),
    ("special_training", "9 for every school - unusable"),
    ("handwash_near_toilet / handwash_facility_for_meal", "Near-constant (>= 99.5 % yes) - reported, not scored"),
    ("Lab condition fields", "Apply to 188 higher-secondary schools only - kept as separate HS indicator"),
    ("Device counts", "Implausible outliers (e.g. digiboard 1,500) - reported and flagged, not scored"),
    ("book_bank / reading_corner", "Not an RTE schedule item in this form; library itself is constant"),
]


# ================= STAGE 4: geography =================
def assign_units(m):
    A = pd.DataFrame(index=m.index)
    code = m.block.map({k: v[0] for k, v in BLOCK2LGD.items()})
    name = m.block.map({k: v[1] for k, v in BLOCK2LGD.items()})
    if code.isna().any():
        raise RuntimeError("Unknown UDISE block(s): %s" % sorted(m.block[code.isna()].unique()))
    rural = m.rural_urban == 1; urban = m.rural_urban == 2
    gb = m.block.isin(GUNTUR_BLOCKS)
    unresolved = gb & urban
    A["udise_block"] = m.block
    A["lgd_mandal_code_of_block"] = code.astype("Int64")
    A["mandal_lgd_code"] = code.where(~unresolved).astype("Int64")
    A["mandal_name_lgd"] = name.where(~unresolved)
    A["mandal_assignment_status"] = np.select(
        [unresolved, gb & rural, ~gb],
        ["UNRESOLVED: urban school in Guntur Municipal Corporation; ward numbers overlap Guntur East and Guntur West",
         "Resolved: rural village belongs to this mandal (village-level evidence, Phase 2)",
         "Resolved: UDISE block = LGD mandal (verified crosswalk, Phase 2)"], default="CHECK")
    gud = m.lgd_urban_local_body_name.fillna("").str.contains("Gudivada", case=False)
    A["mandal_assignment_confidence"] = np.select([gud, unresolved], ["Low: ULB recorded as Gudivada (Krishna district) - kept in its UDISE block", "Unresolved"], default="High")
    A["analysis_unit_id"] = np.where(gb, COMBINED_ID, code.astype("Int64").astype(str))
    A["analysis_unit_name"] = np.where(gb, COMBINED_NAME, name)
    L = pd.DataFrame(index=m.index)
    L["rural_urban_label"] = m.rural_urban.map(RU)
    L["management_label"] = m.managment.map(MGMT)
    L["management_group"] = m.managment.map(MGMT_GROUP)
    L["school_category_label"] = m.school_category.map(CATEGORY)
    L["school_type_label"] = m.school_type.map(STYPE)
    L["building_status_label"] = m.building_status.map(BUILDING)
    L["boundary_wall_label"] = m.boundary_wall.map(BOUNDARY)
    return A, L, gud


def build_flags(m, gud):
    F = pd.DataFrame(index=m.index)
    rural = m.rural_urban == 1; urban = m.rural_urban == 2
    F["flag_gudivada_ulb_anomaly"] = gud
    F["flag_urban_missing_ulb"] = urban & m.lgd_urban_local_body_name.isna()
    F["flag_urban_missing_ward"] = urban & m.lgd_urban_local_body_name.notna() & m.lgd_ward_name.isna()
    F["flag_rural_missing_village_or_panchayat"] = rural & (m.lgd_vill_name.isna() | m.lgd_vill_panchayat_name.isna())
    F["flag_mgmt_code98"] = m.managment == 98
    F["flag_avg_instr_days_zero"] = m.avg_instr_days == 0
    F["flag_pincode_missing_or_zero"] = m.pincode.isna() | (m.pincode == 0)
    F["flag_device_outlier"] = (m.digiboard > (m.ind_classrooms_derived + m.other_rooms)) | ((m.laptop + m.tablet + m.desktop) > (m.enr_total + m.total_tch))
    F["flag_cwsn_code21"] = m.flag_cwsn_code21 == 1
    F["flag_extreme_ratio"] = (m.ind_ptr_all > 100) | (m.ind_pupils_per_classroom > 100)
    F["flag_enrolment_check_failed"] = (m[["chk_enr1_enr2_classwise_equal", "chk_age_total_equals_total", "chk_social_sum_equals_total", "chk_subgroups_le_total"]] == 0).any(axis=1)
    F["flag_unmatched_in_any_table"] = (m[["src_in_prof1", "src_in_prof2", "src_in_fac", "src_in_tch"]] == 0).any(axis=1)
    F = F.fillna(False).astype(bool)
    names = [c.replace("flag_", "") for c in F.columns]
    F["qa_flags"] = [";".join(n for n, v in zip(names, row) if v) for row in F.to_numpy()]
    F["qa_flag_count"] = F[[c for c in F.columns if c.startswith("flag_")]].sum(axis=1)
    for c in F.columns:
        if F[c].dtype == bool:
            F[c] = F[c].astype(int)
    return F


def mandal_geometries():
    from qgis.core import QgsProject, QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsDistanceArea, QgsGeometry, QgsWkbTypes
    prj = QgsProject.instance()
    lyr = prj.mapLayer(MANDAL_LAYER_ID)
    if lyr is None:
        raise RuntimeError("Mandal layer not found")
    src = lyr.crs(); dst = QgsCoordinateReferenceSystem(TARGET_CRS)
    ct = QgsCoordinateTransform(src, dst, prj.transformContext())
    da = QgsDistanceArea(); da.setSourceCrs(src, prj.transformContext()); da.setEllipsoid("EPSG:7030")
    recs = []
    for f in lyr.getFeatures():
        g0 = QgsGeometry(f.geometry())
        g1 = QgsGeometry(g0); g1.transform(ct); g1.convertToMultiType()
        recs.append(dict(mandal_lgd=int(f["mandal_lgd"]), mandal_name=str(f["mandal_name"]), revenue_division=str(f["revenue_division"]),
                         district_lgd=str(f["district_lgd"]), source_fid=int(f.id()), geom_src=g0, geom=g1,
                         area_km2=da.measureArea(g0) / 1e6, valid_src=g0.isGeosValid(), valid_out=g1.isGeosValid(),
                         empty=g0.isEmpty(), wkb=QgsWkbTypes.displayString(g1.wkbType()), parts=g1.constGet().numGeometries()))
    W = [r for r in recs if r["mandal_lgd"] in (5074, 6833)]
    gu0 = QgsGeometry.unaryUnion([r["geom_src"] for r in W])
    gu = QgsGeometry(gu0); gu.transform(ct); gu.convertToMultiType()
    comb = dict(area_km2=da.measureArea(gu0) / 1e6, geom=gu, valid_out=gu.isGeosValid(), parts=gu.constGet().numGeometries(),
                sum_parts_km2=sum(r["area_km2"] for r in W))
    return lyr, recs, comb


def unit_stats(M, key):
    H = M.copy()
    H["n_rural"] = (H.rural_urban == 1).astype(int); H["n_urban"] = (H.rural_urban == 2).astype(int)
    for g, col in [("Government", "n_mgmt_government"), ("Government Aided", "n_mgmt_aided"), ("Private Unaided", "n_mgmt_private_unaided"), ("Other / Unrecognised", "n_mgmt_other_unrecognised")]:
        H[col] = (H.management_group == g).astype(int)
    for c in sorted(H.school_category.unique()):
        H["n_category_%d" % c] = (H.school_category == c).astype(int)
    H["n_schools_with_qa_flags"] = (H.qa_flag_count > 0).astype(int)
    H["n_unresolved_mandal"] = H.mandal_lgd_code.isna().astype(int)
    g = H.groupby(key, sort=True)
    cnt = ["n_rural", "n_urban", "n_mgmt_government", "n_mgmt_aided", "n_mgmt_private_unaided", "n_mgmt_other_unrecognised"] + [c for c in H.columns if c.startswith("n_category_")] + ["n_schools_with_qa_flags", "n_unresolved_mandal"]
    sums = ["enr_total", "enr_preprimary", "enr_class1_5", "enr_class6_8", "enr_class9_10", "enr_class11_12", "enr_class1_12", "enr_boys_incl_tg", "enr_girls", "enr_gen", "enr_sc", "enr_st", "enr_obc", "enr_minority_total", "enr_bpl", "enr_cwsn_total", "enr_repeaters", "enr_repeaters_preprimary", "enr_repeaters_class1_12", "enr_overage2plus_class1_12"] + [b[0] for b in AGE_BANDS] + ["age_22_uncertain", "total_tch", "ind_classrooms_derived", "classrooms_in_good_condition", "classrooms_needs_major_repair"]
    U = pd.concat([g.size().rename("n_schools"), g[cnt].sum(), g[sums].sum()], axis=1)
    U = U.rename(columns={"total_tch": "teachers_total", "ind_classrooms_derived": "classrooms_derived"})
    U["ptr_all"] = U.enr_total / U.teachers_total
    U["pupils_per_classroom"] = U.enr_total / U.classrooms_derived
    U["pct_classrooms_good"] = 100 * U.classrooms_in_good_condition / U.classrooms_derived
    U["pct_girls"] = 100 * U.enr_girls / U.enr_total
    U["pct_sc"] = 100 * U.enr_sc / U.enr_total
    U["pct_st"] = 100 * U.enr_st / U.enr_total
    U["pct_cwsn"] = 100 * U.enr_cwsn_total / U.enr_total
    U["pct_overage2plus_class1_12"] = 100 * U.enr_overage2plus_class1_12 / U.enr_class1_12
    U["pct_repeaters_class1_12"] = 100 * U.enr_repeaters_class1_12 / U.enr_class1_12
    for c, n in [("ind_water_safe_functional", "pct_schools_safe_water"), ("ind_separate_functional_toilets", "pct_schools_separate_toilets"),
                 ("ind_ramp", "pct_schools_ramp"), ("ind_play_space_any", "pct_schools_play_space"), ("ind_playground", "pct_schools_playground"),
                 ("ind_boundary_wall_or_fence", "pct_schools_boundary"), ("ind_premises_insecure_tenure", "pct_schools_insecure_tenure"),
                 ("ind_no_building", "pct_schools_no_building"), ("ind_ict_or_computer_lab", "pct_schools_ict_lab"),
                 ("ind_cwsn_toilet_functional", "pct_schools_cwsn_toilet"), ("ind_electricity", "pct_schools_electricity")]:
        U[n] = 100 * g[c].mean()
    b = g.ind_bii_0_100
    U["bii_mean"] = b.mean(); U["bii_median"] = b.median(); U["bii_min"] = b.min(); U["bii_max"] = b.max(); U["bii_std"] = b.std()
    return U


# ================= PREPARE (no writing) =================
def prepare():
    R = {"inputs_before": input_inventory()}
    D = load_raw(); R["D"] = D
    m, jv = build_attributes(D)
    S, T, recon = build_enrolment(D, jv)
    m = m.merge(S.reset_index(), on="pseudocode", how="outer", validate="one_to_one", indicator=True)
    R["enr_merge"] = m["_merge"].value_counts().to_dict(); m = m.drop(columns="_merge")
    I = build_indicators(m)
    m = pd.concat([m, I], axis=1)
    A, L, gud = assign_units(m)
    m = pd.concat([m, A, L], axis=1)
    F = build_flags(m, gud)
    m = pd.concat([m.drop(columns=["flag_cwsn_code21"]), F], axis=1)
    if m.columns.duplicated().any():
        raise RuntimeError("duplicate columns: %s" % list(m.columns[m.columns.duplicated()]))
    raw_cols = [c for k in ["prof1", "prof2", "fac", "tch"] for c in D[k].columns if c != "pseudocode"]
    lead = ["pseudocode"] + list(A.columns) + list(L.columns) + ["qa_flags", "qa_flag_count"]
    derived = [c for c in m.columns if c not in lead and c not in raw_cols]
    order = lead + [c for c in derived if c.startswith("enr_")] + [c for c in derived if c.startswith("age_")] + \
            [c for c in derived if c.startswith("ind_")] + [c for c in derived if c.startswith("bii_")] + \
            [c for c in derived if c.startswith("flag_")] + [c for c in derived if c.startswith("chk_") or c.startswith("src_")]
    order += [c for c in derived if c not in order] + raw_cols
    M = m[order].sort_values("pseudocode").reset_index(drop=True)
    R.update(M=M, jv=pd.DataFrame(jv), T=T, recon=recon, raw_cols=raw_cols)
    # geography
    lyr, recs, comb = mandal_geometries()
    R.update(geo=recs, comb=comb, mandal_crs=lyr.crs().authid())
    U = unit_stats(M, "analysis_unit_id")
    info = {}
    for r in recs:
        if r["mandal_lgd"] not in (5074, 6833):
            info[str(r["mandal_lgd"])] = dict(analysis_unit_name=r["mandal_name"], lgd_mandal_codes=str(r["mandal_lgd"]), unit_type="Single LGD mandal", revenue_division=r["revenue_division"], area_km2=r["area_km2"])
    rd = sorted(set(r["revenue_division"] for r in recs if r["mandal_lgd"] in (5074, 6833)))
    info[COMBINED_ID] = dict(analysis_unit_name=COMBINED_NAME, lgd_mandal_codes="5074;6833", unit_type="Two LGD mandals combined (urban split unresolved)", revenue_division=";".join(rd), area_km2=comb["area_km2"])
    meta = pd.DataFrame.from_dict(info, orient="index")
    missing_units = set(U.index) - set(meta.index)
    if missing_units:
        raise RuntimeError("Units without polygon: %s" % missing_units)
    U = meta.join(U, how="left")
    U.index.name = "analysis_unit_id"
    U["schools_per_100km2"] = 100 * U.n_schools / U.area_km2
    U["notes"] = ""
    U.loc[COMBINED_ID, "notes"] = "Guntur Municipal Corporation wards overlap the GUNTUR and GUNTUR EAST UDISE blocks, so urban schools cannot be split by mandal. Includes 2 urban schools with no ULB/ward recorded (both GUNTUR EAST block)."
    U.loc["5054", "notes"] = "Includes 1 school whose ULB is recorded as Gudivada Municipality (Krishna district): probable entry error, kept in its UDISE block (THADEPALLE) and flagged."
    U = U.reset_index().sort_values("analysis_unit_name").reset_index(drop=True)
    R["U"] = U
    # Guntur sub-units (not additive with U)
    G = M[M.udise_block.isin(GUNTUR_BLOCKS)].copy()
    G["subunit"] = np.select([(G.mandal_lgd_code == 5074).fillna(False).to_numpy(bool), (G.mandal_lgd_code == 6833).fillna(False).to_numpy(bool), (G.udise_block == "GUNTUR").to_numpy(bool)],
                             ["Guntur West (5074) - rural schools, resolved", "Guntur East (6833) - rural schools, resolved", "GUNTUR block - urban, mandal unresolved"],
                             default="GUNTUR EAST block - urban, mandal unresolved")
    R["guntur_sub"] = unit_stats(G, "subunit").reset_index()
    # 18-mandal layer attributes
    rows = []
    for r in recs:
        c = r["mandal_lgd"]
        res = M[M.mandal_lgd_code == c]; unr = M[(M.lgd_mandal_code_of_block == c) & M.mandal_lgd_code.isna()]
        rows.append(dict(mandal_lgd=c, mandal_name=r["mandal_name"], district_lgd=r["district_lgd"], revenue_division=r["revenue_division"],
                         source_fid=r["source_fid"], area_km2=r["area_km2"], analysis_unit_id=COMBINED_ID if c in (5074, 6833) else str(c),
                         n_schools_assigned=len(res), n_rural_assigned=int((res.rural_urban == 1).sum()), n_urban_assigned=int((res.rural_urban == 2).sum()),
                         enr_total_assigned=int(res.enr_total.sum()), n_urban_unresolved_in_block=len(unr), enr_urban_unresolved_in_block=int(unr.enr_total.sum()),
                         note=("Urban schools of this UDISE block cannot be assigned to a mandal (GMC ward overlap); counted only in analysis unit GNT_EW" if c in (5074, 6833) else "All schools assigned via verified block crosswalk")))
    R["mandal18"] = pd.DataFrame(rows).sort_values("mandal_name").reset_index(drop=True)
    return R


# ================= STAGE 5: export (new files only) =================
FLAG_DEFS = [
    ("flag_gudivada_ulb_anomaly", "ULB recorded as Gudivada Municipality (Krishna district) for a THADEPALLE-block school", "Kept in its UDISE block (Tadepalle); confidence Low"),
    ("flag_urban_missing_ulb", "Urban school with no ULB and no ward recorded", "Kept in its UDISE block; both are GUNTUR EAST so they fall in unit GNT_EW"),
    ("flag_urban_missing_ward", "Urban school with ULB but no ward", "Kept; ward-level work must exclude it"),
    ("flag_rural_missing_village_or_panchayat", "Rural school missing village or panchayat name", "Kept; block assignment unaffected"),
    ("flag_mgmt_code98", "Management code 98 not in 2024-25 code list (earlier DCFs: Madarsa Unrecognised)", "Grouped as Other / Unrecognised"),
    ("flag_avg_instr_days_zero", "Average instructional days = 0 (missing)", "Do not use avg_instr_days for these schools"),
    ("flag_pincode_missing_or_zero", "PIN code null or 0", "Kept; PIN code not used for geography"),
    ("flag_device_outlier", "digiboard > all rooms, or laptops+tablets+desktops > pupils+teachers", "Device counts not used in composite"),
    ("flag_cwsn_code21", "CWSN code 21 (Parkinson's in DCF 2024-25; not in DSP schema; implausible for school pupils)", "Counted in CWSN total; verify before disability-specific analysis"),
    ("flag_extreme_ratio", "Pupil-teacher ratio > 100 or pupils per classroom > 100", "Kept; consider robust statistics or exclusion in sensitivity tests"),
    ("flag_enrolment_check_failed", "Any enrolment reconciliation check failed for this school", "None found"),
    ("flag_unmatched_in_any_table", "School missing from Profile-2, Facility or Teacher table", "None found"),
]


def _check_targets():
    exist = [p for p in OUTPUTS.values() if os.path.exists(p)]
    if exist:
        raise RuntimeError("REFUSING TO OVERWRITE existing file(s): %s" % exist)


def _clean(v):
    if isinstance(v, (bool, np.bool_)):
        return int(v)
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.floating):
        return None if np.isnan(v) else float(v)
    if v is None or (not isinstance(v, str) and pd.isna(v)):
        return None
    return v


def write_gpkg(path, layers):
    from qgis.core import QgsProject, QgsVectorLayer, QgsField, QgsFeature, QgsVectorFileWriter
    from qgis.PyQt.QtCore import QMetaType
    Act = getattr(QgsVectorFileWriter, "ActionOnExistingFile", QgsVectorFileWriter)
    Err = getattr(QgsVectorFileWriter, "WriterError", QgsVectorFileWriter)
    first = True
    for name, df, geoms in layers:
        vl = QgsVectorLayer("MultiPolygon?crs=" + TARGET_CRS, name, "memory")
        pr = vl.dataProvider(); flds = []
        for c in df.columns:
            dt = df[c].dtype
            if pd.api.types.is_bool_dtype(dt) or pd.api.types.is_integer_dtype(dt):
                t = QMetaType.Type.LongLong
            elif pd.api.types.is_float_dtype(dt):
                t = QMetaType.Type.Double
            else:
                t = QMetaType.Type.QString
            flds.append(QgsField(c, t))
        pr.addAttributes(flds); vl.updateFields()
        feats = []
        for vals, g in zip(df.itertuples(index=False), geoms):
            f = QgsFeature(vl.fields()); f.setGeometry(g); f.setAttributes([_clean(v) for v in vals]); feats.append(f)
        ok, _ = pr.addFeatures(feats)
        if not ok:
            raise RuntimeError("addFeatures failed for " + name)
        opt = QgsVectorFileWriter.SaveVectorOptions()
        opt.driverName = "GPKG"; opt.layerName = name; opt.fileEncoding = "UTF-8"
        opt.actionOnExistingFile = Act.CreateOrOverwriteFile if first else Act.CreateOrOverwriteLayer
        res = QgsVectorFileWriter.writeAsVectorFormatV3(vl, path, QgsProject.instance().transformContext(), opt)
        if res[0] != Err.NoError:
            raise RuntimeError("GPKG write failed for %s: %s" % (name, res))
        first = False


def write_xlsx(path, sheets):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    wb = Workbook(); wb.remove(wb.active)
    hf = Font(name="Arial", bold=True, color="FFFFFF"); fill = PatternFill("solid", fgColor="1F4E5A")
    bf = Font(name="Arial", size=10); nf = Font(name="Arial", size=10, italic=True)
    for name, df, note in sheets:
        ws = wb.create_sheet(name[:31]); r0 = 1
        if note:
            ws.cell(1, 1, note).font = nf; r0 = 3
        for j, c in enumerate(df.columns, 1):
            cell = ws.cell(r0, j, str(c)); cell.font = hf; cell.fill = fill
            cell.alignment = Alignment(wrap_text=True, vertical="center")
        for i, row in enumerate(df.itertuples(index=False), r0 + 1):
            for j, v in enumerate(row, 1):
                v = _clean(v); cell = ws.cell(i, j, v); cell.font = bf
                if isinstance(v, float):
                    cell.number_format = "#,##0.00"
                elif isinstance(v, int):
                    cell.number_format = "#,##0"
        for j, c in enumerate(df.columns, 1):
            w = max([len(str(c))] + [len(str(x)) for x in df.iloc[:200, j - 1].tolist()])
            ws.column_dimensions[get_column_letter(j)].width = min(70, max(10, w + 2))
        ws.freeze_panes = ws.cell(r0 + 1, 1)
    wb.save(path)


def missing_table(R):
    M, D = R["M"], R["D"]
    src = {}
    for k in ["prof1", "prof2", "fac", "tch"]:
        for c in D[k].columns:
            src.setdefault(c, k)
    rows = []
    for c in M.columns:
        s = M[c]; num = pd.api.types.is_numeric_dtype(s.dtype)
        rows.append(dict(field=c, source=src.get(c, "derived (Phase 3)"), dtype=str(s.dtype), n_null=int(s.isna().sum()),
                         n_zero=int((s == 0).sum()) if num else None,
                         n_code_9=int((s == 9).sum()) if (num and c in src and c != "pseudocode") else None,
                         distinct_values=int(s.nunique(dropna=True)),
                         interpretation=SENTINEL_NOTES.get(c, "")))
    return pd.DataFrame(rows)


def verify_outputs(R, check_xlsx=False):
    from qgis.core import QgsVectorLayer
    M, U, D = R["M"], R["U"], R["D"]
    out = []
    def chk(name, ok, detail=""):
        out.append(dict(check=name, result="PASS" if ok else "FAIL", detail=str(detail)))
    M2 = pd.read_csv(OUTPUTS["master"], dtype={"pseudocode": str}, encoding="utf-8-sig", low_memory=False)
    U2 = pd.read_csv(OUTPUTS["units"], dtype={"analysis_unit_id": str}, encoding="utf-8-sig")
    chk("Master CSV reopens; rows = 1,818", len(M2) == 1818, len(M2))
    chk("Master CSV columns = in-memory columns", list(M2.columns) == list(M.columns), M2.shape[1])
    chk("Master pseudocodes unique", M2.pseudocode.is_unique)
    chk("Master pseudocodes identical to Profile-1", set(M2.pseudocode) == set(D["prof1"].pseudocode))
    chk("Master enrolment total = 385,004", int(M2.enr_total.sum()) == EXPECTED_TOTAL, int(M2.enr_total.sum()))
    chk("Master age total = 385,004", int(M2.enr_age_total.sum()) == EXPECTED_TOTAL, int(M2.enr_age_total.sum()))
    e1 = D["enr1"]; g1 = e1[e1.item_group == 1].groupby("pseudocode")[CLS].sum().sum(axis=1)
    mm = M2.set_index("pseudocode").enr_total
    chk("Per-school enrolment equals raw Enrolment-1 for every school", bool((g1.reindex(mm.index) == mm).all()))
    for k in ["prof1", "prof2", "fac", "tch"]:
        o = D[k].set_index("pseudocode").sort_index(); n = M2.set_index("pseudocode").loc[o.index, o.columns]
        bad = []
        for c in o.columns:
            a, b = o[c], n[c]
            if pd.api.types.is_numeric_dtype(a.dtype) and pd.api.types.is_numeric_dtype(b.dtype):
                same = ((a.astype(float) == b.astype(float)) | (a.isna() & b.isna())).all()
            else:
                same = (a.astype(str).where(a.notna(), "<NA>") == b.astype(str).where(b.notna(), "<NA>")).all()
            if not same:
                bad.append(c)
        chk("Raw %s fields carried into master unchanged (%d fields)" % (k, len(o.columns)), not bad, bad)
    chk("Mandal CSV reopens; rows = 17 analysis units", len(U2) == 17, len(U2))
    chk("Mandal CSV schools sum = 1,818", int(U2.n_schools.sum()) == 1818, int(U2.n_schools.sum()))
    chk("Mandal CSV enrolment sum = 385,004", int(U2.enr_total.sum()) == EXPECTED_TOTAL, int(U2.enr_total.sum()))
    chk("Mandal CSV rural/urban = 898/920", (int(U2.n_rural.sum()), int(U2.n_urban.sum())) == (898, 920), (int(U2.n_rural.sum()), int(U2.n_urban.sum())))
    chk("Mandal CSV teachers = master teachers", int(U2.teachers_total.sum()) == int(M.total_tch.sum()), int(U2.teachers_total.sum()))
    for lname, n_exp, fld in [("analysis_units_17", 17, "n_schools"), ("lgd_mandals_18", 18, "n_schools_assigned")]:
        vl = QgsVectorLayer(OUTPUTS["gpkg"] + "|layername=" + lname, lname, "ogr")
        chk("GPKG layer %s opens" % lname, vl.isValid())
        if not vl.isValid():
            continue
        feats = list(vl.getFeatures())
        chk("GPKG %s feature count = %d" % (lname, n_exp), len(feats) == n_exp, len(feats))
        chk("GPKG %s CRS = %s" % (lname, TARGET_CRS), vl.crs().authid() == TARGET_CRS, vl.crs().authid())
        chk("GPKG %s all geometries valid and non-empty" % lname, all(f.geometry().isGeosValid() and not f.geometry().isEmpty() for f in feats))
        tot = sum(int(f[fld]) for f in feats)
        if lname == "lgd_mandals_18":
            tot += sum(int(f["n_urban_unresolved_in_block"]) for f in feats)
        chk("GPKG %s school total = 1,818" % lname, tot == 1818, tot)
        chk("GPKG %s geometry type polygon (no point features)" % lname, vl.geometryType() == 2, vl.geometryType())
    after = input_inventory()
    same = (after.sha256.values == R["inputs_before"].sha256.values).all()
    chk("Original CSVs unchanged (SHA-256 before = after)", bool(same))
    R["inputs_after"] = after
    if check_xlsx:
        from openpyxl import load_workbook
        wb = load_workbook(OUTPUTS["qa"], read_only=True)
        chk("QA workbook reopens", len(wb.sheetnames) > 0, wb.sheetnames)
    return pd.DataFrame(out)


def export(R):
    _check_targets()
    os.makedirs(OUT, exist_ok=True)
    M, U = R["M"], R["U"]
    stamp = datetime.datetime.now().isoformat(timespec="seconds")
    M.to_csv(OUTPUTS["master"], index=False, encoding="utf-8-sig", mode="x")
    U.to_csv(OUTPUTS["units"], index=False, encoding="utf-8-sig", mode="x")
    gmap = {str(r["mandal_lgd"]): r["geom"] for r in R["geo"]}
    gmap[COMBINED_ID] = R["comb"]["geom"]
    m18 = R["mandal18"]; g18 = {r["mandal_lgd"]: r["geom"] for r in R["geo"]}
    write_gpkg(OUTPUTS["gpkg"], [("analysis_units_17", U, [gmap[i] for i in U.analysis_unit_id]),
                                 ("lgd_mandals_18", m18, [g18[c] for c in m18.mandal_lgd])])
    files = []
    for k in ["master", "units", "gpkg"]:
        files.append(dict(output=k, path=OUTPUTS[k], bytes=os.path.getsize(OUTPUTS[k]), sha256=sha256(OUTPUTS[k])))
    V = verify_outputs(R)
    R["verify"] = V
    M_ = M
    flags = pd.DataFrame([dict(flag=f, schools=int(M_[f].sum()), definition=d, handling=h) for f, d, h in FLAG_DEFS])
    flagged = M_[M_.qa_flag_count > 0][["pseudocode", "udise_block", "analysis_unit_id", "rural_urban_label", "management_group", "school_category_label", "lgd_urban_local_body_name", "lgd_ward_name", "enr_total", "total_tch", "qa_flags", "qa_flag_count"]]
    assign = M_.groupby(["analysis_unit_id", "analysis_unit_name", "udise_block", "rural_urban_label", "mandal_assignment_status", "mandal_assignment_confidence"], dropna=False).size().reset_index(name="schools")
    ind = [c for c in M_.columns if c.startswith("ind_") or c.startswith("bii_")]
    isum = M_[ind].describe().T.reset_index().rename(columns={"index": "indicator"})
    geo = pd.DataFrame([dict(mandal_lgd=r["mandal_lgd"], mandal_name=r["mandal_name"], source_crs=R["mandal_crs"], output_crs=TARGET_CRS,
                             valid_source=r["valid_src"], valid_output=r["valid_out"], empty=r["empty"], geometry_type=r["wkb"], parts=r["parts"],
                             area_km2_ellipsoidal=r["area_km2"]) for r in R["geo"]] +
                       [dict(mandal_lgd="5074+6833", mandal_name="GNT_EW union (dissolved)", source_crs=R["mandal_crs"], output_crs=TARGET_CRS,
                             valid_source=True, valid_output=R["comb"]["valid_out"], empty=False, geometry_type="MultiPolygon", parts=R["comb"]["parts"],
                             area_km2_ellipsoidal=R["comb"]["area_km2"])])
    inputs = R["inputs_before"].rename(columns={"sha256": "sha256_before"}).merge(R["inputs_after"][["table", "sha256"]].rename(columns={"sha256": "sha256_after"}), on="table")
    inputs["unchanged"] = inputs.sha256_before == inputs.sha256_after
    inputs["rows"] = [len(R["D"][t]) for t in inputs.table]
    meth = pd.DataFrame(INDICATOR_METHODS, columns=["indicator", "formula", "source_fields", "variable_type", "in_composite_BII", "justification_limitations"])
    excl = pd.DataFrame(EXCLUDED, columns=["variable", "reason_excluded_from_composite"])
    readme = pd.DataFrame({"Phase 3 Data Quality Report - Guntur UDISE+ 2024-25": [
        "Generated %s by 02_Processed_Data/scripts/phase3_pipeline.py inside QGIS. Original CSVs were read only; SHA-256 hashes before and after are in Input_Files." % stamp,
        "Outputs: Guntur_School_Master_2024_25.csv (1 row per school), Guntur_Mandal_School_Statistics.csv (17 additive analysis units), Guntur_School_Analysis.gpkg (mandal polygons only; NO school points).",
        "Analysis unit GNT_EW = Guntur East (6833) + Guntur West (5074) combined, because urban schools in Guntur Municipal Corporation cannot be assigned to one of the two mandals.",
        "Enrolment-1 groups overlap (social, minority, BPL, CWSN, repeaters): only group 1 is used for totals. Boys include transgender pupils (schema).",
        "Age code 22 is kept separate as age_22_uncertain (may mean 22 and above).",
        "Composite ind_bii_0_100 uses 7 RTE-schedule-aligned components, equal weights, no suppressed or constant fields. See Indicator_Methods and Excluded_Variables.",
        "All values in this workbook are computed by the script (no formulas).",
    ]})
    sheets = [("README", readme, None), ("Input_Files", inputs, "Original files: hashes before and after Phase 3"),
              ("Join_Validation", R["jv"], "Every table joined on pseudocode; outer joins so no record can be silently dropped"),
              ("Enrolment_Reconciliation", R["recon"], "Expected district total 385,004"),
              ("Enrolment_by_Class", R["T"]["class"], "Enrolment-1 group 1 vs Enrolment-2, by class"),
              ("Enrolment_by_Age", R["T"]["age"], "Enrolment-2 (item_group 8); age 22 flagged as uncertain"),
              ("Enrolment_Groups", R["T"]["enr1_groups"], "Decoded Enrolment-1 groups; groups overlap - do not add across groups"),
              ("Indicator_Methods", meth, "How each indicator is calculated"), ("Excluded_Variables", excl, None),
              ("Indicator_Summary", isum, "District distribution of school-level indicators (n = 1,818)"),
              ("Missing_Values", missing_table(R), "Every master-table field: nulls, zeros, code 9, interpretation"),
              ("QA_Flags", flags, None), ("Flagged_Schools", flagged, "Schools with at least one QA flag (kept in all outputs)"),
              ("Mandal_Assignment", assign, None),
              ("Guntur_Subunits", R["guntur_sub"], "NOT additive with the 17 analysis units: diagnostic split of unit GNT_EW"),
              ("LGD_Mandals_18", R["mandal18"], "Attributes of GPKG layer lgd_mandals_18"),
              ("Geometry_Checks", geo, None), ("Output_Files", pd.DataFrame(files), None),
              ("Verification", V, "Checks run after writing the CSVs and GeoPackage")]
    write_xlsx(OUTPUTS["qa"], sheets)
    return V
