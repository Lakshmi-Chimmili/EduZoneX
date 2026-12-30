# Legal Rule Register & Activation Proposal (Stage 14 -> Track 2 Transition)

- **Machine-Readable Register:** [LEGAL_RULE_STRUCTURED_REGISTER.csv](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/12_Legal_Review/LEGAL_RULE_STRUCTURED_REGISTER.csv) (`12` structured rules)
- **Current Enforcement State:** **`LEGAL RULES: INACTIVE — PENDING OFFICIAL EVIDENCE AND APPROVAL`**
- **Draft Authorization Proposal (NOT ACTIVE):** [FORMAL_LEGAL_ACTIVATION_PROPOSAL_v1.7_DRAFT.json](file:///C:/Guntur_School_Research/15_Official_Evidence_Acquisition/13_Activation_Readiness/FORMAL_LEGAL_ACTIVATION_PROPOSAL_v1.7_DRAFT.json) (all prohibited boolean flags remain `false`).

## 1. Twelve Structured Statutory Rules (`PENDING_HUMAN_LEGAL_REVIEW` & `INACTIVE`)

| Rule ID | Domain Category | Statutory Reference | Action Class | Human Legal Review | Activation Status |
|---|---|---|---|---|---|
| `LEG-OWN-01` | Ownership & Tenure | AP Rights in Land and Pattadar Pass Books Act, 1971 & AP BSO 24 | `VERIFICATION_REQUIREMENT` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-CLS-01` | Government Land Classification | AP BSO 15/21/24 (Prabhutva Bhumi vs Kharij Khata vs Sikam vs Donka vs Smashan vs DKT) | `HARD_EXCLUSION_OR_CONDITIONAL` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-CNV-01` | Land-Use Conversion (NALA) | AP NALA Act 2006 Sec. 3-5; APCRDA Act 2014; G.O.Ms.No.157 (17.07.2026) | `CONDITIONAL_RESTRICTION` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-REG-01` | Registration & Encumbrances | Registration Act 1908 Sec. 57 / Rule 137-142 (EC Issuance) | `VERIFICATION_REQUIREMENT` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-22A-01` | Section 22-A Prohibited Properties | Section 22-A(1)(a)-(e) Prohibited Properties Register (Endowment, Waqf, Assigned, Govt, Gazette-e) | `HARD_EXCLUSION` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-LIT-01` | Court Cases & Revenue Disputes | Code of Civil Procedure Stay Orders; AP Land Encroachment Act 1905 / RoR Appeals | `HARD_EXCLUSION` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-FOR-01` | Forest & Protected Area Restrictions | FCA 1980 Sec. 2; AP Forest Act Sec. 4 & Sec. 20 Gazette Notifications | `HARD_EXCLUSION` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-ESZ-01` | Eco-Sensitive Zones (ESZ) & Wildlife Sanctuaries | MoEFCC ESZ Gazette Notifications (check S.O. 2632(E), 4373(E) applicability + Uppalapadu Sanctuary) | `VERIFICATION_OR_EXCLUSION` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-FTL-01` | FTL / MFL, WALTA & Waterbody Protection | AP WALTA 2002 Sec. 23-24; APBR 2017 Rule 54 waterbody/river/canal buffers (pending consolidated text) | `HARD_EXCLUSION` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-FLD-01` | Flood & Multi-Hazard School Safety | NDMA School Safety Policy Feb 2016 Sec. 3.3.1; APSDMA Flood2024 Inundation Standards | `HARD_OR_CONDITIONAL` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-APBR-01` | AP Building Rules (Setbacks, Road Width, HT Lines, Height) | G.O.Ms.No.119 (28.03.2017), 401 (2017), 223 (2018), 180 (2020), 175 (2022), 145 (2023), 4 (2025), 7 (2025), 20 (2025), 120 (2025), 273 (2025), 161 (2026); Rules 2,3,6,53-57,61-66,167, Table 17 & 18 | `STATUTORY_SETBACK_GATE` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |
| `LEG-GP-01` | Gram Panchayat / Utility / Educational Siting Norms | G.O.Ms.No.67 (26.02.2002) Rule 1(3)-(5), Rules 1-36; AP RTE Rules 2010 (1 km / 3 km neighborhood norm) | `PLANNING_AND_ACCESS_NORM` | `PENDING_HUMAN_LEGAL_REVIEW` | `INACTIVE` |

## 2. Rule-by-Rule Activation Prerequisites

1. **`LEG-OWN-01`, `LEG-CLS-01` (Tenure & BSO Classification):** Requires certified `OEA-OWN-01` (ROR-1B / Adangal) + `OEA-OWN-02` (BSO 24 Govt inventory) + physical inspection memo confirming vacancy and non-Sikam/non-Smashan/non-DKT status.
2. **`LEG-CNV-01` (NALA 2006 Conversion):** Requires `OEA-OWN-01` land classification + `OEA-LEG-04` APCRDA/DTCP Master Plan GIS (critical because **`78.92%`** of Track 1 `SYM-R06 VAR-A` cells lie in cropland cover).
3. **`LEG-REG-01`, `LEG-22A-01`, `LEG-LIT-01` (Registration, Sec. 22A, Court Stays):** Requires `OEA-LEG-01` (30-yr SRO EC + Sec. 22A(1)(a)–(e) schedule) + `OEA-LEG-02` Collectorate non-litigation memo.
4. **`LEG-FOR-01`, `LEG-ESZ-01`, `LEG-FTL-01`, `LEG-FLD-01` (Environment & Hazard):** Requires `OEA-ENV-01` (DFO Sec. 4/20 + MoEFCC ESZ GIS + Uppalapadu confirmation), `OEA-HAZ-02` (Irrigation FTL/MFL & WALTA resolving **`11,596`** `IND-D04` cells), and `OEA-HAZ-01` + `OEA-DEM-01` (APSDMA Flood2024 + Bare-Earth DTM).
5. **`LEG-APBR-01`, `LEG-GP-01` (APBR 2017–2026 & GP/RTE):** Blocked until `REV-SLOT-A/B/ADJ` transcribe scanned `G.O.4, 273, 175, 145` (`HUM-DEC-02/03`), `G.O.120` AP eGazette is fetched (`HUM-DEC-01`), `OEA-LEG-04` zoning GIS clarifies APCRDA vs ULB vs `G.O.67` GP pockets, `OEA-CAD-02` gives FMB *Donka* widths, and `OEA-EDU-01` links `1,818 <-> 1,790` schools.
