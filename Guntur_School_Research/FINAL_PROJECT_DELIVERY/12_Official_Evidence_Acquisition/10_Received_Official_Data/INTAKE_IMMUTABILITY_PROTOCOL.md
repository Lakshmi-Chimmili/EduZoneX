# Official Data Intake & Immutability Protocol

1. Store every received external agency release strictly read-only under a dated batch subdirectory.
2. Generate a `.sha256` receipt sidecar recording UTC receipt timestamp, custodial officer/dispatch reference, declared CRS, and byte count.
3. **NEVER overwrite original downloaded or officially released files.** Derived geometry repairs/reprojections go to `11_Evidence_Validation/`.
4. Currently **0 restricted datasets** have been received or downloaded here because `restricted_access_authorized = False` (`REQUEST_DRAFT_READY` / `BLOCKED_BY_AUTHORIZATION`). Verified existing public Stage 12A/14 assets remain in their immutable original directories and are cross-referenced in `MASTER_OFFICIAL_EVIDENCE_REGISTER.csv`.
