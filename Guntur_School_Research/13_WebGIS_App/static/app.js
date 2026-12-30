let STATE = {
  payload: null,
  activeView: 'overview',
  selectedUnit: 'ALL',
  selectedMandal: 'ALL',
  searchText: '',
  screeningVariant: 'VAR-A_BASELINE_NONLEGAL',
  mapInstance: null,
  offlineMap: null,
  leafletLayers: {},
  geojsonCache: {},
  imgCache: {},
  layerState: {
    screening_grid: true,
    district: true,
    units: false,
    mandals: true,
    schools_apsdma: false,
    roads_apsdma: false,
    roads_vts: false,
    roads_pmgsy: false,
    rf: true,
    kflood: false,
    mandal_flood: false,
    river_tanks: false,
    ind_d04: false,
    dsm_bias: false,
  }
};

async function loadJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} on ${url}`);
  return res.json();
}

function fmt(n, dec = 0) {
  if (n === null || n === undefined || Number.isNaN(Number(n))) return 'N/A';
  return Number(n).toLocaleString(undefined, { minimumFractionDigits: dec, maximumFractionDigits: dec });
}

function statusBadge(status) {
  const s = String(status || '').toUpperCase();
  if (s.startsWith('YES') || s === 'PASS' || s === 'PASSED') return `<span class="badge b-ver">${status}</span>`;
  if (s.includes('VERIFIED') && !s.includes('UNVERIFIED')) return `<span class="badge b-ver">${status}</span>`;
  if (s.includes('PROVISIONAL')) return `<span class="badge b-prov">${status}</span>`;
  if (s.includes('UNRESOLVED')) return `<span class="badge b-unres">${status}</span>`;
  if (s.includes('QUARANTIN') || s.includes('RESTRICT') || s.includes('INACTIVE')) return `<span class="badge b-quar">${status}</span>`;
  return `<span class="badge b-miss">${status}</span>`;
}

function getFilteredUnits() {
  let u = STATE.payload.units_17;
  if (STATE.selectedUnit !== 'ALL') u = u.filter(r => r.analysis_unit_id === STATE.selectedUnit);
  if (STATE.selectedMandal !== 'ALL') {
    const mObj = STATE.payload.mandals_18.find(m => String(m.mandal_lgd) === String(STATE.selectedMandal));
    if (mObj) u = u.filter(r => r.analysis_unit_id === mObj.analysis_unit_id);
  }
  if (STATE.searchText) {
    const q = STATE.searchText.toLowerCase();
    u = u.filter(r => (r.analysis_unit_name || '').toLowerCase().includes(q) || (r.analysis_unit_id || '').toLowerCase().includes(q));
  }
  return u;
}

function getFilteredMandals() {
  let m = STATE.payload.mandals_18;
  if (STATE.selectedUnit !== 'ALL') m = m.filter(r => r.analysis_unit_id === STATE.selectedUnit);
  if (STATE.selectedMandal !== 'ALL') m = m.filter(r => String(r.mandal_lgd) === String(STATE.selectedMandal));
  if (STATE.searchText) {
    const q = STATE.searchText.toLowerCase();
    m = m.filter(r => (r.mandal_name || '').toLowerCase().includes(q) || String(r.mandal_lgd).includes(q));
  }
  return m;
}

function headerHTML(title, subtitle) {
  return `<div class="section-header"><div><h2>${title}</h2><p>${subtitle}</p></div><span class="gov-pill">Read-Only EPSG:32644</span></div>`;
}

function renderOverview(el) {
  const k = STATE.payload.kpis;
  const g = STATE.payload.governance;
  const strata = STATE.payload.symbolic_sensitivity.filter(r => r.variant_id === 'VAR-A_BASELINE_NONLEGAL');
  const allM = STATE.payload.management_strata.find(x => x.mgmt_stratum_5 === 'ALL_STRATA') || {};
  const govM = STATE.payload.management_strata.find(x => x.mgmt_stratum_5 === 'MGMT_1_GOVT_LOCAL') || {};
  const prvM = STATE.payload.management_strata.find(x => x.mgmt_stratum_5 === 'MGMT_3_PRIVATE_UNAIDED') || {};
  const prioRow = strata.find(x => x.screening_class.startsWith('Priority')) || { cell_count: 0, pct_of_243931_grid: 0 };
  el.innerHTML = `
    ${headerHTML('1. Project Overview — Guntur School-Need & Spatial Screening', 'Reproducible Track-1 Baseline grounded on Stage 13 (ACCEPT BATCH 7) & Stage 14 Phase 1 Closure')}
    <div class="warn-box"><strong>Scope Notice:</strong> ${g.banner}. Screening zones do <strong>not</strong> imply verified parcel availability, ownership, vacancy, or site suitability. APSDMA school points (${fmt(k.apsdma_verified_points)}) and UDISE+ institutional records (${fmt(k.udise_schools)}) are maintained separately pending official DEO crosswalk (REQ-S14-05).</div>
    <div class="kpi-grid-overview">
      <div class="kpi-card">
        <div class="kpi-label">UDISE+ Schools (2024–25)</div>
        <div class="kpi-val">${fmt(k.udise_schools)}</div>
        <div class="kpi-sub">Total Enrolment: ${fmt(k.udise_enrolment)} | Classrooms: ${fmt(allM.cls_sum)} | Teachers: ${fmt(allM.tch_tot)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Separated SCR &amp; PTR Metrics (2024–25)</div>
        <div class="metric-split">
          <div class="metric-box">
            <div class="metric-head">SCR (Students / Classroom)</div>
            <div class="metric-row"><span>Govt {1,2,3}</span><strong>${fmt(govM.ind_a01_scr, 2)}</strong></div>
            <div class="metric-den">${fmt(govM.enr_total)} enr / ${fmt(govM.cls_sum)} cls</div>
            <div class="metric-row"><span>Pvt Unaided {5}</span><strong>${fmt(prvM.ind_a01_scr, 2)}</strong></div>
            <div class="metric-den">${fmt(prvM.enr_total)} enr / ${fmt(prvM.cls_sum)} cls</div>
            <div class="metric-row"><span>All Strata</span><strong>${fmt(allM.ind_a01_scr, 2)}</strong></div>
            <div class="metric-den">${fmt(allM.enr_total)} enr / ${fmt(allM.cls_sum)} cls</div>
          </div>
          <div class="metric-box">
            <div class="metric-head">PTR (Pupils / Teacher)</div>
            <div class="metric-row"><span>Govt {1,2,3}</span><strong>${fmt(govM.ind_a03_ptr, 2)}</strong></div>
            <div class="metric-den">${fmt(govM.enr_total)} enr / ${fmt(govM.tch_tot)} tch</div>
            <div class="metric-row"><span>Pvt Unaided {5}</span><strong>${fmt(prvM.ind_a03_ptr, 2)}</strong></div>
            <div class="metric-den">${fmt(prvM.enr_total)} enr / ${fmt(prvM.tch_tot)} tch</div>
            <div class="metric-row"><span>All Strata</span><strong>${fmt(allM.ind_a03_ptr, 2)}</strong></div>
            <div class="metric-den">${fmt(allM.enr_total)} enr / ${fmt(allM.tch_tot)} tch</div>
          </div>
        </div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">APSDMA School Points — Unlinked</div>
        <div class="kpi-val">${fmt(k.apsdma_verified_points)}</div>
        <div class="kpi-sub">Institutional identity linkage to UDISE+ (${fmt(k.udise_schools)} records) is pending DEO crosswalk (REQ-S14-05).</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">WorldPop 1 km (2020–25)</div>
        <div class="kpi-val">${fmt(k.wp2025_pop)}</div>
        <div class="kpi-sub">Up from ${fmt(k.wp2020_pop)} (+2.46%) | Census 2011 Quarantined (+${fmt(k.census_overcount_quarantined)} gap)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">100 m Screening Grid</div>
        <div class="kpi-val">${fmt(k.grid_cells_total)}</div>
        <div class="kpi-sub">${fmt(k.interior_cells)} interior + ${fmt(k.boundary_cells)} clipped border cells</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Provisional Candidate Pool (SYM-R06 VAR-A)</div>
        <div class="kpi-val" style="color:var(--emerald)">${fmt(prioRow.cell_count)}</div>
        <div class="kpi-sub">${fmt(prioRow.pct_of_243931_grid, 2)}% provisional diagnostic candidate pool (78.92% crop-only; not a verified priority corridor); tenure, access/ROW, hazard &amp; statutory verification remain necessary.</div>
      </div>
    </div>
    <div class="grid-2">
      <div class="card"><h3>Management Stratum Enrolment Distribution</h3><div class="chart-box"><canvas id="ov-mgmt-chart"></canvas></div></div>
      <div class="card">
        <h3>Symbolic 5-Category Screening Partition (N = 243,931 Cells)</h3>
        <div class="chart-box"><canvas id="ov-scr-chart"></canvas></div>
        <div class="chart-footnote">
          <strong>Excluded Area: 0 cells (0.00%).</strong> Zero legally activated exclusions (<code>legal_rule_status = INACTIVE</code>) does <strong>not</strong> mean no legal restrictions exist; statutory setbacks and prohibitions remain unverified pending WP14-03.
        </div>
      </div>
    </div>
    <div class="card"><h3>Critical Evidence Blockers Disclosed (Zero-Risk Assumption Prohibited)</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Evidence Gap</th><th>Status Badge</th><th>Scientific & Planning Impact</th></tr></thead><tbody>
        <tr><td>APSDMA Flood2024 Extent</td><td>${statusBadge('MISSING / HTTP 499')}</td><td>Absent district-wide 2024 flood polygons; missing layer NEVER implies flood safety.</td></tr>
        <tr><td>Forest / ESZ / Uppalapadu GIS</td><td>${statusBadge('RESTRICTED / NOT_VERIFIED')}</td><td>Historical pre-2022 S.O. texts do not clear current Guntur 18 mandals.</td></tr>
        <tr><td>Census 2011 (+79,959 Gap)</td><td>${statusBadge('QUARANTINED')}</td><td>DEMAND_USE_PROHIBITED = True; contemporary demand uses WorldPop 1 km Tier 2.</td></tr>
        <tr><td>Bare-Earth DTM & Vertical Datum</td><td>${statusBadge('DSM_NOT_DTM / UNRESOLVED')}</td><td>Copernicus 30 m is surface DSM; EPSG:3855 does not confirm Indian MSL.</td></tr>
        <tr><td>CCLA Webland / Sec. 22A / FMB</td><td>${statusBadge('RESTRICTED / 0% ACQUIRED')}</td><td>Zero parcel tenure or vacancy claims permitted across screening corridors.</td></tr>
        <tr><td>APBR 2017–2025 Amendments</td><td>${statusBadge('INACTIVE_LEGAL_RULES')}</td><td>Statutory setbacks remain inactive pending WP14-03 legal sign-off.</td></tr>
      </tbody></table></div>
    </div>`;

  const m6 = STATE.payload.management_strata.filter(x => x.mgmt_stratum_5 !== 'ALL_STRATA');
  window.drawBarChartAuto(document.getElementById('ov-mgmt-chart'),
    m6.map(x => x.mgmt_stratum_5.replace('MGMT_', '')),
    [{ label: 'Enrolment', data: m6.map(x => x.enr_total), backgroundColor: ['#10b981','#38bdf8','#f59e0b','#a855f7','#ef4444'] }],
    'UDISE+ Enrolment by Clean Management Stratum'
  );
  const scrLabels = strata.map(x => {
    if (x.screening_class.startsWith('Priority')) return ['1. Provisional Pool', '(Road-Hit Open)'];
    if (x.screening_class.startsWith('Potential')) return ['2. Potential Search', '(Addl Evidence)'];
    if (x.screening_class.startsWith('Constraint')) return ['3. Constraint-', 'Affected Area'];
    if (x.screening_class.startsWith('Insufficient')) return ['4. Insufficient', 'Evidence'];
    return ['5. Excluded Area', '(0 Legal Active)'];
  });
  window.drawBarChartAuto(document.getElementById('ov-scr-chart'),
    scrLabels,
    [{ label: '100 m Grid Cells', data: strata.map(x => x.cell_count), backgroundColor: ['#10b981','#f59e0b','#ef4444','#64748b','#7f1d1d'] }],
    'District 100 m Cell Screening Categories (VAR-A)',
    { showBarValues: true, totalForPct: k.grid_cells_total, pctList: strata.map(x => x.pct_of_243931_grid), horizontalLabels: true }
  );
}

async function queryCellAndShow(lat, lon) {
  const box = document.getElementById('cell-inspector-box');
  if (!box) return;
  box.innerHTML = `Querying SQLite grid near (${lat.toFixed(5)}, ${lon.toFixed(5)})...`;
  try {
    const res = await loadJSON(`/api/cell?lat=${lat}&lon=${lon}`);
    if (!res.found) {
      box.innerHTML = `<span style="color:#f87171">${res.message}</span>`;
      return;
    }
    const c = res.cell;
    const dispCls = c.user_facing_class || c.screening_class;
    box.innerHTML = `
      <div><strong>Cell ID:</strong> ${c.cell_id} (r${c.row_idx}, c${c.col_idx})</div>
      <div><strong>Mandal / Unit:</strong> ${c.mandal_name} (${c.analysis_unit_id})</div>
      <div><strong>UTM 44N:</strong> ${fmt(c.x_utm44n, 1)}, ${fmt(c.y_utm44n, 1)}</div>
      <div style="margin:5px 0"><strong>Class:</strong> <span class="badge ${c.rule_id === 'SYM-R06' ? 'b-prov' : 'b-ver'}">${dispCls}</span></div>
      <div><strong>Rule ID:</strong> <code>${c.rule_id}</code></div>
      <div><strong>Land Cover (Clip):</strong> Open ${fmt(c.ind_d03_open_clip_pct, 1)}% (Crop ${fmt(c.wc21_crop_clip_pct, 1)}% | Non-Crop ${fmt(c.ind_d03_noncrop_open_clip_pct, 1)}%) | Built ${fmt(c.wc21_built_clip_pct, 1)}% | Tree ${fmt(c.wc21_tree_clip_pct, 1)}%</div>
      <div><strong>Road Intersection (0 m):</strong> ${c.road_hit_sources_n ?? 0}/3 (APSDMA=${c.road_hit_apsdma ?? 0}, VTS=${c.road_hit_vts ?? 0}, PMGSY=${c.road_hit_pmgsy ?? 0})</div>
      <div><strong>Road Proximity (m):</strong> min=${fmt(c.ind_e02_d_min_m, 1)} | APSDMA=${fmt(c.ind_e01_dist_poly_apsdma_m, 1)} | VTS=${fmt(c.ind_e01_dist_poly_vts_m, 1)} | PMGSY=${fmt(c.ind_e01_dist_poly_pmgsy_m, 1)} (Spread ${fmt(c.road_poly_source_spread_m, 1)})</div>
      <div><strong>DSM Elev / Slope / Bias:</strong> ${fmt(c.dsm_elev_mean_m, 1)} m / ${fmt(c.dsm_slope_mean_deg, 2)}° / ${fmt(c.dsm_surface_cover_bias_pct, 1)}% <em style="color:#fbbf24">(DSM!=DTM)</em></div>
      <div><strong>Env Status:</strong> ${c.env_constraint_status || 'N/A'} (RF=${c.in_reserve_forest}, KF=${c.in_krishna_flood}, WB=${c.in_hydro_waterbody}, Canal=${c.in_hydro_canal}, Stream=${c.in_hydro_stream}, D04=${c.ind_d04_hydro_disagree_flag}, MFlood=${c.in_flood_zone_mandal})</div>
      <div style="color:#93c5fd"><strong>Evidence (8-Construct):</strong> ${c.ev_completeness_summary || 'V=2|P=2|U=1|X=1|NA=2'}</div>
      <div style="margin-top:4px; color:#fde68a"><strong>Evidence Gate:</strong> ${c.evidence_gate}</div>
      <div style="color:#cbd5e1"><strong>Legal Status:</strong> ${c.legal_rule_status}</div>`;
  } catch (e) {
    box.innerHTML = `<span style="color:#ef4444">Query error: ${e.message}</span>`;
  }
}

async function ensureGeoJSON(key, url) {
  if (!STATE.geojsonCache[key]) STATE.geojsonCache[key] = await loadJSON(url);
  return STATE.geojsonCache[key];
}

function ensureImage(key, url) {
  if (!STATE.imgCache[key]) {
    const img = new Image();
    img.src = url;
    STATE.imgCache[key] = img;
  }
  return STATE.imgCache[key];
}

async function syncMapLayers() {
  const b = STATE.payload.governance.raster_bounds_wgs84;
  const specs = [
    ['screening_grid', 'image', '/data/screening_5class_wgs84.png', { opacity: 0.78 }],
    ['ind_d04', 'image', '/data/ind_d04_disagree_wgs84.png', { opacity: 0.85 }],
    ['dsm_bias', 'image', '/data/dsm_bias_wgs84.png', { opacity: 0.72 }],
    ['mandal_flood', 'geojson', '/data/overlay_mandal_flood.geojson', { color: '#fb923c', fillColor: 'rgba(251,146,60,0.18)', weight: 1 }],
    ['kflood', 'geojson', '/data/overlay_krishna_flood.geojson', { color: '#ef4444', fillColor: 'rgba(239,68,68,0.22)', weight: 1 }],
    ['rf', 'geojson', '/data/overlay_reserve_forest.geojson', { color: '#15803d', fillColor: 'rgba(21,128,61,0.35)', weight: 1.5 }],
    ['river_tanks', 'geojson', '/data/overlay_hydro_river.geojson', { color: '#0ea5e9', fillColor: 'rgba(14,165,233,0.35)', weight: 1.5 }],
    ['roads_apsdma', 'geojson', '/data/roads_apsdma.geojson', { color: '#f472b6', weight: 1.5 }],
    ['roads_vts', 'geojson', '/data/roads_vts.geojson', { color: '#c084fc', weight: 1 }],
    ['roads_pmgsy', 'geojson', '/data/roads_pmgsy.geojson', { color: '#facc15', weight: 1.3 }],
    ['units', 'geojson', '/data/units_17.geojson', { color: '#38bdf8', fillOpacity: 0.04, weight: 2 }],
    ['mandals', 'geojson', '/data/mandals_18.geojson', { color: '#e2e8f0', fillOpacity: 0.02, weight: 1.4 }],
    ['district', 'geojson', '/data/district_boundary.geojson', { color: '#ffffff', fillOpacity: 0, weight: 2.5, interactive: false }],
    ['schools_apsdma', 'points', '/data/apsdma_schools_1790.geojson', { color: '#38bdf8' }],
  ];

  const describeFeaturePopup = (layerKey, p) => {
    if (layerKey.startsWith('roads_')) {
      const org = p.source_org || layerKey.replace('roads_', '').toUpperCase();
      const vint = p.source_vintage ? ` (${p.source_vintage})` : '';
      return `<strong>Road Segment: ${org}${vint}</strong><br/>Separate unmerged road inventory; geometric intersection != legal ROW.<br/><em>SQLite 100 m cell updated below click.</em>`;
    }
    if (layerKey === 'rf') return `<strong>Reserve Forest: ${p.beat || 'Mapped Beat'}</strong>${p.range ? ` (Range: ${p.range})` : ''}<br/><em>${p.statutory_buffer_status || 'Legal buffers INACTIVE'}</em>`;
    if (layerKey === 'kflood') return `<strong>Krishna Flood Area: ${p.dvname || p.dmname || 'Mapped Zone'}</strong><br/><em>${p.statutory_buffer_status || 'Legacy hazard zone; Flood2024 missing'}</em>`;
    if (layerKey === 'mandal_flood') return `<strong>Mandal Flood Zone: ${p.mandal_nam_legacy || 'Legacy Mandal'}</strong><br/><em>${p.layer_limitation_note || 'Coarse mandal polygon (not 100 m resolution)'}</em>`;
    if (layerKey === 'river_tanks') return `<strong>Hydrology Polygon: ${p.river_name || p.tank_n || 'Mapped Waterbody'}</strong><br/><em>${p.statutory_buffer_status || 'Certified FTL pending Irrigation verification'}</em>`;
    const lbl = p.mandal_name || p.analysis_unit_name || p.district_name || layerKey;
    return `<strong>${lbl}</strong>` + (p.n_priority_search_corridor !== undefined ? `<br/>Provisional Candidate Pool (SYM-R06 VAR-A): ${fmt(p.n_priority_search_corridor)} (${p.pct_priority_search_corridor}%)` : '');
  };

  for (const [key, kind, url, style] of specs) {
    const vis = STATE.layerState[key];
    if (window.L && STATE.mapInstance) {
      if (vis && !STATE.leafletLayers[key]) {
        if (kind === 'image') {
          STATE.leafletLayers[key] = window.L.imageOverlay(url, b, { opacity: style.opacity });
        } else {
          const gj = await ensureGeoJSON(key, url);
          if (kind === 'points') {
            STATE.leafletLayers[key] = window.L.geoJSON(gj, {
              pointToLayer: (f, ll) => window.L.circleMarker(ll, { radius: 3.5, color: '#38bdf8', fillColor: '#0284c7', fillOpacity: 0.9, weight: 1 }),
              onEachFeature: (f, lyr) => {
                lyr.bindPopup(`<strong>${f.properties.school_nam}</strong><br/>Mandal: ${f.properties.mandal} | Mgmt: ${f.properties.school_man}<br/><em>${f.properties.udise_linkage_status}</em>`);
                lyr.on('click', (e) => { if (e && e.latlng) queryCellAndShow(e.latlng.lat, e.latlng.lng); });
              }
            });
          } else {
            STATE.leafletLayers[key] = window.L.geoJSON(gj, {
              style: () => style,
              interactive: style.interactive !== false,
              onEachFeature: (f, lyr) => {
                if (style.interactive === false) return;
                const p = f.properties || {};
                lyr.bindPopup(describeFeaturePopup(key, p));
                lyr.on('click', (e) => { if (e && e.latlng) queryCellAndShow(e.latlng.lat, e.latlng.lng); });
              }
            });
          }
        }
      }
      if (STATE.leafletLayers[key]) {
        if (vis && !STATE.mapInstance.hasLayer(STATE.leafletLayers[key])) STATE.leafletLayers[key].addTo(STATE.mapInstance);
        if (!vis && STATE.mapInstance.hasLayer(STATE.leafletLayers[key])) STATE.mapInstance.removeLayer(STATE.leafletLayers[key]);
      }
    } else if (STATE.offlineMap) {
      if (kind === 'image') {
        const img = ensureImage(key, url);
        img.onload = () => STATE.offlineMap.render();
        STATE.offlineMap.setLayer(key, vis, img, { type: 'image' });
      } else if (vis) {
        const gj = await ensureGeoJSON(key, url);
        STATE.offlineMap.setLayer(key, true, gj, style);
      } else {
        STATE.offlineMap.setLayer(key, false, null, style);
      }
    }
  }
}

async function renderMap(el) {
  el.innerHTML = `
    ${headerHTML('2. Interactive GIS Map (EPSG:4326 Web Display / EPSG:32644 Metrics)', 'Click anywhere inside Guntur District to inspect exact 100 m SQLite cell attributes & rule provenance')}
    <div class="map-layout">
      <div id="map-container"></div>
      <div class="layer-panel">
        <div class="layer-group">
          <h4>Screening &amp; Boundaries</h4>
          <label class="layer-item"><input type="checkbox" data-lyr="screening_grid" ${STATE.layerState.screening_grid?'checked':''}><span class="swatch" style="background:#10b981"></span>Symbolic 5-Class Screening (243,931 cells)</label>
          <label class="layer-item"><input type="checkbox" data-lyr="district" ${STATE.layerState.district?'checked':''}><span class="swatch" style="background:#fff"></span>District Boundary (18 Mandals)</label>
          <label class="layer-item"><input type="checkbox" data-lyr="mandals" ${STATE.layerState.mandals?'checked':''}><span class="swatch" style="background:#cbd5e1"></span>Mandal Boundaries (18)</label>
          <label class="layer-item"><input type="checkbox" data-lyr="units" ${STATE.layerState.units?'checked':''}><span class="swatch" style="background:#38bdf8"></span>Analysis Units (17)</label>
        </div>
        <div class="layer-group">
          <h4>APSDMA Points (Unlinked) &amp; Separate Roads</h4>
          <label class="layer-item"><input type="checkbox" data-lyr="schools_apsdma" ${STATE.layerState.schools_apsdma?'checked':''}><span class="swatch" style="background:#0284c7"></span>APSDMA Schools (1,790 — Unlinked to UDISE+)</label>
          <label class="layer-item"><input type="checkbox" data-lyr="roads_apsdma" ${STATE.layerState.roads_apsdma?'checked':''}><span class="swatch" style="background:#f472b6"></span>Roads: APSDMA (Separate)</label>
          <label class="layer-item"><input type="checkbox" data-lyr="roads_vts" ${STATE.layerState.roads_vts?'checked':''}><span class="swatch" style="background:#c084fc"></span>Roads: APSAC VTS (Separate)</label>
          <label class="layer-item"><input type="checkbox" data-lyr="roads_pmgsy" ${STATE.layerState.roads_pmgsy?'checked':''}><span class="swatch" style="background:#facc15"></span>Roads: PMGSY DRRP (Separate)</label>
        </div>
        <div class="layer-group">
          <h4>Physical, Hazard &amp; Terrain Diagnostics</h4>
          <label class="layer-item"><input type="checkbox" data-lyr="rf" ${STATE.layerState.rf?'checked':''}><span class="swatch" style="background:#15803d"></span>Reserve Forest (Physical only; no ESZ)</label>
          <label class="layer-item"><input type="checkbox" data-lyr="kflood" ${STATE.layerState.kflood?'checked':''}><span class="swatch" style="background:#ef4444"></span>Krishna Flood Areas (Legacy)</label>
          <label class="layer-item"><input type="checkbox" data-lyr="mandal_flood" ${STATE.layerState.mandal_flood?'checked':''}><span class="swatch" style="background:#fb923c"></span>Mandal Flood Zone (Coarse Screening)</label>
          <label class="layer-item"><input type="checkbox" data-lyr="river_tanks" ${STATE.layerState.river_tanks?'checked':''}><span class="swatch" style="background:#0ea5e9"></span>Hydro River Polygons</label>
          <label class="layer-item"><input type="checkbox" data-lyr="ind_d04" ${STATE.layerState.ind_d04?'checked':''}><span class="swatch" style="background:linear-gradient(90deg,#f97316 50%,#06b6d4 50%)"></span>IND-D04 Hydro Disagreement (11,596: 10,094 Vector-Only / 1,502 Optical-Only)</label>
          <label class="layer-item"><input type="checkbox" data-lyr="dsm_bias" ${STATE.layerState.dsm_bias?'checked':''}><span class="swatch" style="background:#a855f7"></span>Copernicus DSM Surface Bias (DSM != DTM; EPSG:3855 != MSL)</label>
        </div>
        <div class="layer-group">
          <h4>Legend (5 Symbolic Classes &amp; D04 Split)</h4>
          <div><span class="swatch" style="background:#10b981"></span> 1. Provisional Candidate Pool (SYM-R06 VAR-A)</div>
          <div><span class="swatch" style="background:#f59e0b"></span> 2. Potential Search — Addl Evidence</div>
          <div><span class="swatch" style="background:#ef4444"></span> 3. Constraint-Affected Area</div>
          <div><span class="swatch" style="background:#64748b"></span> 4. Insufficient Evidence</div>
          <div><span class="swatch" style="background:#7f1d1d"></span> 5. Excluded Area (0 Legal Active; Restrictions Unverified)</div>
          <div style="margin-top:4px;font-size:11px;color:#cbd5e1"><span class="swatch" style="background:#f97316"></span> D04: WC21=0 &amp; APSAC=1 (10,094) | <span class="swatch" style="background:#06b6d4"></span> D04: WC21&gt;0 &amp; APSAC=0 (1,502)</div>
        </div>
        <div>
          <h4 style="font-size:11px; text-transform:uppercase; color:var(--accent); margin-bottom:5px;">100 m Cell Inspector (SQLite Query)</h4>
          <div class="cell-inspector" id="cell-inspector-box">Click anywhere on the Guntur map to query exact 100 m cell attributes &amp; rules.</div>
        </div>
      </div>
    </div>`;

  const container = document.getElementById('map-container');
  STATE.leafletLayers = {};
  if (window.L) {
    const map = window.L.map(container, { preferCanvas: true }).setView([16.29, 80.44], 10);
    window.L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OSM' }).addTo(map);
    map.on('click', (e) => queryCellAndShow(e.latlng.lat, e.latlng.lng));
    STATE.mapInstance = map;
    STATE.offlineMap = null;
  } else {
    STATE.mapInstance = null;
    STATE.offlineMap = new window.OfflineCanvasGIS(container, STATE.payload.governance.raster_bounds_wgs84, queryCellAndShow);
  }
  await syncMapLayers();

  document.querySelectorAll('[data-lyr]').forEach(cb => {
    cb.addEventListener('change', async (e) => {
      STATE.layerState[e.target.dataset.lyr] = e.target.checked;
      await syncMapLayers();
    });
  });
}

function renderSchoolNeed(el) {
  const units = getFilteredUnits();
  const selM = STATE.selectedMandal !== 'ALL' ? STATE.payload.mandals_18.find(m => String(m.mandal_lgd) === String(STATE.selectedMandal)) : null;
  const mandalBanner = selM ? `<div class="warn-box" style="border-color:var(--accent);background:rgba(56,189,248,0.12);color:#bae6fd"><strong>Mandal Filter Active:</strong> Showing parent Analysis Unit <code>${selM.analysis_unit_id}</code> for <strong>${selM.mandal_name} (${selM.mandal_lgd})</strong>.${selM.analysis_unit_id === 'GNT_EW' ? ' <em>(Note: Guntur East [6833] and Guntur West [5074] share combined UDISE+ analysis unit GNT_EW.)</em>' : ''}</div>` : '';
  el.innerHTML = `
    ${headerHTML('3. School-Need Dashboard (UDISE+ 2024–25 Clean 5-Stratum)', 'Clean management strata (never udise_pub_* pooled bias); dual-denominator & sparse-omission disclosures')}
    <div class="warn-box"><strong>Methodological Safeguards (SENS-01 &amp; SENS-02):</strong> Govt Local Bodies {1,2,3} and Private Unaided {5} differ sharply in SCR and PTR. Ramps/Handrails (IND-A09) &amp; Playgrounds (IND-A10d) report unblended dual denominators. Sparse BPL (1), Minority (390), and CWSN (868) rows preserve omissions without zero-filling.</div>
    ${mandalBanner}
    <div class="grid-2">
      <div class="card"><h3>Student-Classroom Ratio (SCR): Govt {1,2,3} vs Private {5}</h3><div class="chart-box"><canvas id="sn-scr-chart"></canvas></div></div>
      <div class="card"><h3>Pupil-Teacher Ratio (PTR): Govt {1,2,3} vs Private {5}</h3><div class="chart-box"><canvas id="sn-ptr-chart"></canvas></div></div>
    </div>
    <div class="card"><h3>Analysis Unit School-Need &amp; Infrastructure Deficit Table (${units.length} of 17 Units)</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Unit ID</th><th>Name</th><th>Schools</th><th>Enrolment</th><th>SCR All</th><th>SCR Govt</th><th>SCR Pvt</th><th>PTR All</th><th>PTR Govt</th><th>PTR Pvt</th><th>Cls Repair %</th><th>BWall Def %</th><th>No Water %</th><th>Ramp Def %</th><th>BPL Omit n</th></tr></thead><tbody>
        ${units.map(u => `<tr><td>${u.analysis_unit_id}</td><td>${u.analysis_unit_name}</td><td>${fmt(u.total_schools)}</td><td>${fmt(u.enr_total)}</td><td>${fmt(u.ind_a01_scr_all,2)}</td><td>${fmt(u.ind_a01_scr_govt_123,2)}</td><td>${fmt(u.ind_a01_scr_priv_5,2)}</td><td>${fmt(u.ind_a03_ptr_all,2)}</td><td>${fmt(u.ind_a03_ptr_govt_123,2)}</td><td>${fmt(u.ind_a03_ptr_priv_5,2)}</td><td>${fmt(u.ind_a05_cls_repair_pct,1)}%</td><td>${fmt(u.ind_a07_bwall_deficit_pct,1)}%</td><td>${fmt(u.ind_a10a_no_func_water_pct,1)}%</td><td>${fmt(u.ind_a09_ramp_deficit_all_pct,1)}%</td><td>${u.ind_a11c_bpl_omit_n}</td></tr>`).join('')}
      </tbody></table></div>
    </div>`;

  window.drawBarChartAuto(document.getElementById('sn-scr-chart'),
    units.map(u => u.analysis_unit_id),
    [
      { label: 'Govt {1,2,3} SCR', data: units.map(u => u.ind_a01_scr_govt_123), backgroundColor: '#10b981' },
      { label: 'Private {5} SCR', data: units.map(u => u.ind_a01_scr_priv_5), backgroundColor: '#f59e0b' }
    ], 'SCR by Unit & Management'
  );
  window.drawBarChartAuto(document.getElementById('sn-ptr-chart'),
    units.map(u => u.analysis_unit_id),
    [
      { label: 'Govt {1,2,3} PTR', data: units.map(u => u.ind_a03_ptr_govt_123), backgroundColor: '#38bdf8' },
      { label: 'Private {5} PTR', data: units.map(u => u.ind_a03_ptr_priv_5), backgroundColor: '#a855f7' }
    ], 'PTR by Unit & Management'
  );
}

function renderPopAcc(el) {
  const mandals = getFilteredMandals();
  const units = getFilteredUnits();
  el.innerHTML = `
    ${headerHTML('4. Population (Tier-2 WorldPop 1 km) & Unmerged Road Accessibility', 'Zero 100 m WorldPop downscaling; Census 2011 quarantined (+79,959); APSDMA/VTS/PMGSY roads never merged')}
    <div class="warn-box"><strong>Road Spread &amp; School Identity Guard (LIM-05 / LIM-10):</strong> APSDMA, VTS, and PMGSY road vectors remain strictly separate (district mean spread <code>262.69 m</code>; geometric line intersection <code>d_min = 0 m</code> does <strong>not</strong> verify legal public Right-of-Way). APSDMA <code>1,790</code> spatial points remain unlinked to UDISE+ <code>1,818</code> schools (<code>+71</code> urban asymmetry in <code>GNT_EW</code>).</div>
    <div class="grid-2">
      <div class="card"><h3>WorldPop 1 km Modeled Population (2020 vs 2025) by Mandal</h3><div class="chart-box"><canvas id="pa-wp-chart"></canvas></div></div>
      <div class="card"><h3>Source-Specific Road Network Density (km/km² terr excl WB/RF)</h3><div class="chart-box"><canvas id="pa-rd-chart"></canvas></div></div>
    </div>
    <div class="card"><h3>18-Mandal Population, WorldPop Sensitivity &amp; Census Quarantine Audit</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Mandal</th><th>LGD</th><th>WP 2020 (1km)</th><th>WP 2025 (1km)</th><th>WP Shift %</th><th>WP25 Dens/km²</th><th>APSDMA Sch Pts (Unlinked)</th><th>Quarantined Census Gap</th><th>Census Use</th></tr></thead><tbody>
        ${mandals.map(m => `<tr><td>${m.mandal_name}</td><td>${m.mandal_lgd}</td><td>${fmt(m.wp2020_1km_pop_sum,1)}</td><td>${fmt(m.wp2025_1km_pop_sum,1)}</td><td>${fmt(m.ind_b02_wp_rel_change_pct,2)}%</td><td>${fmt(m.wp2025_1km_dens_km2,1)}</td><td>${m.apsdma_unlinked_schools_n}</td><td>${fmt(m.ind_b04_census_gap_persons)} (${m.census_mandal_anomaly_flag})</td><td>${statusBadge('QUARANTINED')}</td></tr>`).join('')}
      </tbody></table></div>
    </div>`;

  window.drawBarChartAuto(document.getElementById('pa-wp-chart'),
    mandals.map(m => m.mandal_name),
    [
      { label: 'WorldPop 2020', data: mandals.map(m => m.wp2020_1km_pop_sum), backgroundColor: '#64748b' },
      { label: 'WorldPop 2025', data: mandals.map(m => m.wp2025_1km_pop_sum), backgroundColor: '#38bdf8' }
    ], 'Mandal Population (1 km WorldPop Tier 2)'
  );
  window.drawBarChartAuto(document.getElementById('pa-rd-chart'),
    units.map(u => u.analysis_unit_id),
    [
      { label: 'APSDMA Roads', data: units.map(u => u.road_apsdma_dens_terr_wbrf_km_km2), backgroundColor: '#f472b6' },
      { label: 'APSAC VTS Roads', data: units.map(u => u.road_vts_dens_terr_wbrf_km_km2), backgroundColor: '#c084fc' },
      { label: 'PMGSY DRRP', data: units.map(u => u.road_pmgsy_dens_terr_wbrf_km_km2), backgroundColor: '#facc15' }
    ], 'Unmerged Road Densities by Analysis Unit'
  );
}

function renderLandEnv(el) {
  const units = getFilteredUnits();
  el.innerHTML = `
    ${headerHTML('5. Land Cover, DSM Terrain & Environmental Evidence', 'WorldCover 2021 clipped (incl. 4,644 border cells), Copernicus DSM (DSM != DTM), and IND-D04 11,596-cell audit')}
    <div class="warn-box"><strong>Terrain, Hydro &amp; Cadastre Guards (LIM-01..04 / LIM-08):</strong> Copernicus 30 m DEM is a surface DSM (mean bias ${fmt(units.reduce((a,b)=>a+Number(b.mean_dsm_surface_cover_bias_pct||0),0)/(units.length||1),2)}%, <code>EPSG:3855 != Indian MSL</code>), NOT a bare-earth DTM. Flood2024 &amp; ESZ layers remain unavailable (HTTP 499). <strong>IND-D04 (11,596 cells):</strong> <code>10,094</code> mapped APSAC vector-only (dry/narrow tanks/streams) + <code>1,502</code> WorldCover optical water/wetland-only (Irrigation FTL pending). Partial <code>opt_ulb_govt_lands_unverified</code> (<code>1,858</code> rows / <code>3,736.05 ha</code> in Guntur &amp; Pedakakani only, incl. <code>789</code> Donka &amp; <code>490</code> Sikam) is retired &amp; unverified (<code>REQ-S14-01</code>).</div>
    <div class="grid-2">
      <div class="card"><h3>Open Terrestrial Land vs Hydro/Constraint Shares (%)</h3><div class="chart-box"><canvas id="le-cov-chart"></canvas></div></div>
      <div class="card"><h3>DSM Surface-Cover Bias % vs Mean DSM Slope (°)</h3><div class="chart-box"><canvas id="le-dsm-chart"></canvas></div></div>
    </div>
    <div class="card"><h3>Analysis Unit Land-Cover, Terrain &amp; Constraint Diagnostics</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Unit</th><th>Open Land %</th><th>Water/Wet %</th><th>IND-D04 Disagr Rate</th><th>RF %</th><th>Krishna Flood %</th><th>Mandal Flood %</th><th>DSM Slope°</th><th>DSM Bias %</th></tr></thead><tbody>
        ${units.map(u => `<tr><td>${u.analysis_unit_id}</td><td>${fmt(u.ind_d03_lvl1_open_pct,2)}%</td><td>${fmt(u.ind_d04_lvl1_water_wet_pct,2)}%</td><td>${fmt(u.hydro_cross_disagreement_rate,3)}</td><td>${fmt(u.con_rf_pct,2)}%</td><td>${fmt(u.con_kflood_pct,2)}%</td><td>${fmt(u.con_fz_mandal_pct,2)}%</td><td>${fmt(u.dsm_slope_mean_deg,3)}°</td><td>${fmt(u.mean_dsm_surface_cover_bias_pct,2)}%</td></tr>`).join('')}
      </tbody></table></div>
    </div>`;

  window.drawBarChartAuto(document.getElementById('le-cov-chart'),
    units.map(u => u.analysis_unit_id),
    [
      { label: 'Clipped Open Cover %', data: units.map(u => u.ind_d03_lvl1_open_pct), backgroundColor: '#10b981' },
      { label: 'Reserve Forest %', data: units.map(u => u.con_rf_pct), backgroundColor: '#15803d' },
      { label: 'Krishna Flood %', data: units.map(u => u.con_kflood_pct), backgroundColor: '#ef4444' }
    ], 'Unit Land-Cover & Physical Overlays (%)'
  );
  window.drawBarChartAuto(document.getElementById('le-dsm-chart'),
    units.map(u => u.analysis_unit_id),
    [{ label: 'DSM Surface-Cover Bias %', data: units.map(u => u.mean_dsm_surface_cover_bias_pct), backgroundColor: '#a855f7' }],
    'DSM Built+Tree Surface-Cover Bias by Unit'
  );
}

function renderScreening(el) {
  const units = getFilteredUnits();
  const rules = STATE.payload.symbolic_rules;
  const alts = STATE.payload.symbolic_r06_alternatives || [];
  const sens = STATE.payload.symbolic_sensitivity.filter(r => r.variant_id === STATE.screeningVariant);
  el.innerHTML = `
    ${headerHTML('6. Symbolic Screening Results (Non-Compensatory 5-Category Classification)', 'Provisional diagnostic screening only — zero invented suitability scores, weights, legal rules, or parcel claims')}
    <div class="warn-box"><strong>Provisional Status Disclosure (SYM-R06):</strong> <code>Priority Search Corridor</code> (<code>VAR-A = 37,183</code>) is retained as a <strong>Provisional Diagnostic Candidate Pool</strong> (<code>78.92%</code> cropland-only, <code>15.82%</code> &lt;50% open cover, <code>100%</code> road-line intersection). It does <strong>not</strong> establish tenure, vacancy, access rights (ROW), or site suitability. Zero legally activated exclusions does not mean zero legal restrictions exist.</div>
    <div class="card" style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
      <div><strong>Active Sensitivity Variant:</strong>
        <select id="sens-var-select" style="margin-left:8px; padding:5px 8px; background:var(--bg); color:var(--text); border:1px solid var(--border); border-radius:4px;">
          <option value="VAR-A_BASELINE_NONLEGAL" ${STATE.screeningVariant==='VAR-A_BASELINE_NONLEGAL'?'selected':''}>VAR-A: Baseline Non-Legalized (Provisional Candidate Pool Preserved)</option>
          <option value="VAR-B_PRECAUTIONARY_COARSE_FLOOD" ${STATE.screeningVariant==='VAR-B_PRECAUTIONARY_COARSE_FLOOD'?'selected':''}>VAR-B: Sensitivity — Shift Coarse Flood to Insufficient Evidence</option>
          <option value="VAR-C_HYPOTHETICAL_PHYS_EXCL_DEMO" ${STATE.screeningVariant==='VAR-C_HYPOTHETICAL_PHYS_EXCL_DEMO'?'selected':''}>VAR-C: Sensitivity ONLY — Separate Severe Physical Polygons into Cat 5</option>
        </select>
      </div>
      <span class="badge b-quar">legal_rule_status = INACTIVE</span>
    </div>
    <div class="kpi-grid">
      ${sens.map(s => `<div class="kpi-card"><div class="kpi-label">${s.screening_class.startsWith('Priority') ? 'Provisional Diagnostic Candidate Pool (SYM-R06)' : s.screening_class}</div><div class="kpi-val">${fmt(s.cell_count)}</div><div class="kpi-sub">${fmt(s.pct_of_243931_grid,2)}% of 243,931 grid (${s.operational_status})${s.screening_class === 'Excluded Area' ? ' — 0 legally activated; does NOT mean 0 legal restrictions exist' : ''}</div></div>`).join('')}
    </div>
    <div class="card"><h3>Explainable Symbolic Rule Register (${rules.length} Deterministic Precedence Rules)</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Rule ID</th><th>Precedence</th><th>User-Facing / Output Class</th><th>Matched Cells</th><th>Logical Condition</th><th>Unresolved Dependencies</th></tr></thead><tbody>
        ${rules.map(r => `<tr><td><code>${r.rule_id}</code></td><td>${r.precedence_order}</td><td style="white-space:normal;min-width:170px">${r.user_facing_label || r.output_class}</td><td>${fmt(r.matched_cells_n)}</td><td style="white-space:normal;min-width:230px">${r.logical_condition}</td><td style="white-space:normal;min-width:220px">${r.limitations_and_unresolved_deps}</td></tr>`).join('')}
      </tbody></table></div>
    </div>
    <div class="card"><h3>SYM-R06 Alternative Formulations Comparison (VAR-A Retained; No Arbitrary Cutoff Substituted)</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Alt ID</th><th>Alternative Definition</th><th>Cells</th><th>% Grid</th><th>Diff vs VAR-A</th><th>Crop-Only %</th><th>Built &gt;=50%</th><th>Decision</th></tr></thead><tbody>
        ${alts.map(a => `<tr><td><code>${a.alternative_id}</code></td><td style="white-space:normal;min-width:200px">${a.alternative_name}</td><td>${fmt(a.resulting_cell_count)}</td><td>${fmt(a.pct_of_243931_grid,2)}%</td><td>${a.difference_from_var_a_cells >= 0 ? '+' : ''}${fmt(a.difference_from_var_a_cells)} (${a.difference_from_var_a_pct}%)</td><td>${fmt(a.crop_only_share_pct,2)}%</td><td>${fmt(a.built_ge_50pct_cells_n)}</td><td style="white-space:normal;min-width:190px">${a.adoption_decision}</td></tr>`).join('')}
      </tbody></table></div>
    </div>
    <div class="card"><h3>Unit-Wise Screening Cell Distribution (${units.length} Units)</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Unit</th><th>Total Cells</th><th>1. Provisional Pool</th><th>2. Potential Search</th><th>3. Constraint Affected</th><th>4. Insufficient Evid</th><th>Govt SCR</th></tr></thead><tbody>
        ${units.map(u => `<tr><td>${u.analysis_unit_id}</td><td>${fmt(u.total_cells_n)}</td><td>${fmt(u.n_priority_search_corridor)} (${u.pct_priority_search_corridor}%)</td><td>${fmt(u.n_potential_search_area_additional_evidence_required)} (${u.pct_potential_search_area_additional_evidence_required}%)</td><td>${fmt(u.n_constraint_affected_area)} (${u.pct_constraint_affected_area}%)</td><td>${fmt(u.n_insufficient_evidence)} (${u.pct_insufficient_evidence}%)</td><td>${fmt(u.ind_a01_scr_govt_123,2)}</td></tr>`).join('')}
      </tbody></table></div>
    </div>`;
  document.getElementById('sens-var-select').addEventListener('change', (e) => {
    STATE.screeningVariant = e.target.value;
    renderScreening(el);
  });
}

function renderMethodology(el) {
  const cmp = STATE.payload.scoring_comparison;
  const demo = STATE.payload.scoring_synthetic_demo;
  el.innerHTML = `
    ${headerHTML('7. Methodology, Validation & Future Scoring Evaluation', 'Strict separation of implemented symbolic screening vs non-operational synthetic scoring prototype')}
    <div class="card"><h3>Future Multi-Criteria Scoring Feasibility Comparison</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Method</th><th>Feasible Today?</th><th>Key Assumptions &amp; Failure Risk</th><th>Recommended Role</th></tr></thead><tbody>
        ${cmp.map(c => `<tr><td><strong>${c.method_name}</strong></td><td>${statusBadge(c.feasible_on_current_data)}</td><td style="white-space:normal;min-width:260px">${c.limitations_and_risks}</td><td style="white-space:normal;min-width:220px">${c.recommended_role}</td></tr>`).join('')}
      </tbody></table></div>
    </div>
    <div class="card"><h3>Synthetic Prototype Demonstration (12 Synthetic Test Parcels — NOT Operational Data)</h3>
      <div class="warn-box" style="margin-bottom:10px"><strong>Demonstration Finding:</strong> Naive compensatory AHP/WLC placed <strong>3 hard-constraint-violating synthetic parcels (SYN-P09, SYN-P03, SYN-P04)</strong> into the Top-3! Constraint-First gating cleanly blocks unsafe sites prior to comparison.</div>
      <div class="tbl-wrap"><table><thead><tr><th>Synthetic ID</th><th>Hard Hazard Viol</th><th>Tenure Clear</th><th>Open %</th><th>Road m</th><th>Naive AHP Score (Rank)</th><th>Entropy Rank</th><th>TOPSIS Rank</th><th>Constraint Gate Passed?</th></tr></thead><tbody>
        ${demo.map(d => `<tr><td>${d.synthetic_parcel_id}</td><td>${d.hard_hazard_violation}</td><td>${d.tenure_verified_clear}</td><td>${d.open_cover_pct}</td><td>${d.road_dist_m}</td><td>${d.naive_ahp_wlc_score} (#${d.naive_ahp_rank})</td><td>#${d.entropy_wlc_rank}</td><td>#${d.topsis_rank}</td><td>${d.constraint_gate_passed ? '<span class="badge b-ver">PASS</span>' : '<span class="badge b-miss">VETOED</span>'}</td></tr>`).join('')}
      </tbody></table></div>
    </div>`;
}

function renderProvenance(el) {
  let inv = STATE.payload.data_inventory;
  let ev = STATE.payload.stage14_evidence_47;
  if (STATE.searchText) {
    const q = STATE.searchText.toLowerCase();
    inv = inv.filter(r => JSON.stringify(r).toLowerCase().includes(q));
    ev = ev.filter(r => JSON.stringify(r).toLowerCase().includes(q));
  }
  el.innerHTML = `
    ${headerHTML('8. Data Provenance & Stage 14 Evidence Matrix', 'Every artifact linked to exact SHA-256 checksum, CRS, row count, and technical vs legal status')}
    <div class="card"><h3>Integrated Stage 13 &amp; GeoPackage Assets (${inv.length} Displayed)</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Asset ID</th><th>File / Layer</th><th>Stage/Batch</th><th>Rows/Feats</th><th>CRS / Geometry</th><th>Status</th><th>SHA-256 (Prefix)</th></tr></thead><tbody>
        ${inv.map(r => `<tr><td>${r.asset_id}</td><td>${r.file_or_layer_name}</td><td>${r.batch_or_stage}</td><td>${fmt(r.rows_or_features)}</td><td>${r.crs_and_geometry}</td><td>${statusBadge(r.verification_status)}</td><td><code>${String(r.sha256).slice(0,16)}...</code></td></tr>`).join('')}
      </tbody></table></div>
    </div>
    <div class="card"><h3>Stage 14 Consolidated Public &amp; Restricted Evidence Register (${ev.length} Displayed of 47)</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Evidence ID</th><th>Document / Dataset</th><th>Custodian</th><th>Disposition</th><th>Legal Status</th><th>Condition / Limitation</th></tr></thead><tbody>
        ${ev.map(e => `<tr><td>${e.evidence_id}</td><td style="white-space:normal;min-width:200px">${e.source_title}</td><td>${e.issuing_authority}</td><td>${statusBadge(e.technical_disposition)}</td><td>${statusBadge(e.legal_use_status)}</td><td style="white-space:normal;min-width:230px">${e.known_limitations}</td></tr>`).join('')}
      </tbody></table></div>
    </div>`;
}

function renderExports(el) {
  const scopeVal = STATE.selectedMandal !== 'ALL' ? STATE.selectedMandal : (STATE.selectedUnit !== 'ALL' ? STATE.selectedUnit : 'district');
  el.innerHTML = `
    ${headerHTML('9. Export Centre (Live CSV & ReportLab PDF Downloads)', 'Server-generated downloads preserve Stage 13 provenance & mandatory screening-only disclaimers')}
    <div class="grid-2">
      <div class="card"><h3>Summary PDF Report Generator (Scope: <code>${scopeVal}</code>)</h3>
        <p style="font-size:12.5px; color:var(--muted); margin-bottom:14px;">Generates a multi-section ReportLab PDF summarizing KPIs, Govt vs Private SCR/PTR, 5-class symbolic screening results, and all unresolved hazard/legal/tenure disclosures.</p>
        <a class="btn btn-primary" href="/api/export/pdf?scope=${encodeURIComponent(scopeVal)}" target="_blank">Download Screening PDF Report (${scopeVal})</a>
        <a class="btn btn-sec" style="margin-left:8px" href="/api/export/pdf?scope=district" target="_blank">Download District Full PDF</a>
      </div>
      <div class="card"><h3>Validated CSV Table Exports</h3>
        <div style="display:flex; flex-wrap:wrap; gap:8px;">
          <a class="btn btn-sec" href="/api/export/csv?dataset=units_need">School-Need Units (17) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=mandals_pop">WorldPop &amp; Quarantine (18) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=road_acc">Unmerged Roads (17) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=land_env">Land/DSM/Env Units (17) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=symbolic_units">Symbolic Units (17) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=symbolic_mandals">Symbolic Mandals (18) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=symbolic_rules">Symbolic Rules (7) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=symbolic_r06_alternatives">SYM-R06 Alternatives (8) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=ind_d04_units">IND-D04 Disagreement (17 Units) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=school_linkage_17">UDISE vs APSDMA Unlinked Counts (17) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=ulb_govt_diag">ULB Govt Partial Layer Diagnostic CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=legal_lim07">Legal Status Register (LIM-07) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=master_official_evidence">Master Official Evidence (OEA) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=legal_rule_register">Legal Rule Register (12 Rules) CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=dept_requests">12-Dept Request Register CSV</a>
          <a class="btn btn-sec" href="/api/export/csv?dataset=provenance">Full Data Provenance CSV</a>
        </div>
      </div>
    </div>`;
}

function renderGovernance(el) {
  const g = STATE.payload.governance;
  const legalBanner = g.legal_status_banner || 'LEGAL RULES: INACTIVE — PENDING OFFICIAL EVIDENCE AND APPROVAL';
  const legalCats = [
    ['1. Ownership & Tenure Verification', 'CCLA Webland / Meebhoomi Adangal / 1-B ROR (REQ-S14-01)', 'INACTIVE / NOT_ACQUIRED', '0% verified across 18 mandals (partial 1,858 ULB layer unverified)'],
    ['2. Govt / Private Land Classification', 'CCLA Revenue Account / BSO / Tahsildar Records', 'INACTIVE / NOT_ACQUIRED', 'Prabhutva Bhumi / Kharij Khata / DKT Patta unverified'],
    ['3. Land-Use & Conversion Permissions', 'AP Agricultural Land Conversion (NALA) / Master Plan', 'INACTIVE / UNVERIFIED', '78.92% of VAR-A candidate pool is cropland cover only'],
    ['4. Registration & Encumbrances', 'IGRS Encumbrance Certificate (EC) & Mutation Trace', 'INACTIVE / NOT_ACQUIRED', 'Litigation, mortgage, and third-party alienation unverified'],
    ['5. Section 22-A Prohibited List', 'IGRS Prohibited Properties Register Sec. 22A(1)(a)-(e)', 'INACTIVE / NOT_ACQUIRED', 'Endowment, Waqf, Assigned, Govt-lock checks pending REQ-S14-01'],
    ['6. Court Cases & Land Disputes', 'Revenue / Civil Court Pending Stay & Dispute Registers', 'INACTIVE / NOT_ACQUIRED', 'Requires Collectorate / legal counsel clearance in WP14-05'],
    ['7. Forest & Protected Areas', 'FCA 1980 Sec. 2 / AP Forest Sec. 4 & 20 Notifications', 'INACTIVE_PHYSICAL_ONLY', 'Stage 9B RF polygon physical screen only; statutory certification pending REQ-S14-03'],
    ['8. Eco-Sensitive Zone (ESZ)', 'MoEFCC / APSAC GIS Boundaries + Uppalapadu Sanctuary', 'INACTIVE / NOT_ACQUIRED', 'Historical S.O. texts archived; Uppalapadu ESZ = NOT_VERIFIED'],
    ['9. FTL / MFL / WALTA / Flood2024', 'Irrigation FTL/MFL Shapefiles + APSDMA Flood2024', 'INACTIVE / UNRESOLVED', '11,596 IND-D04 hydro disagreement cells & Flood2024 HTTP 499 pending REQ-S14-02'],
    ['10. APBR Zoning & Setbacks (2017-2026)', 'APBR G.O.119..273 / G.O.157 / APCRDA / G.O.67 GP Rules', 'INACTIVE_PENDING_WP14_03', 'G.O.4/273/175/145 scans await REV-SLOT-A/B/ADJ; G.O.120 Gazette CAPTCHA-gated']
  ];
  el.innerHTML = `
    ${headerHTML('10. Limitations, Legal Status & Parcel-Readiness Gates', 'Preserves AUTH-S14-P1_Final.json, AUTH-S14-ACT-A-01.json, and active AUTH-S14-UI-DEV-01 constraints')}
    <div class="danger-box"><strong>${legalBanner}</strong><br/><strong>ACTIVE HARD PROHIBITIONS:</strong> <code>restricted_access_authorized = FALSE</code> | <code>legal_activation_authorized = FALSE</code> | <code>parcel_execution_authorized = FALSE</code> | <code>candidate_parcel_generation_authorized = FALSE</code> | <code>suitability_scoring_authorized = FALSE</code> | <code>WP14-03..WP14-09 = PROHIBITED</code>.</div>
    <div class="card"><h3>Parcel-Level Assessment Readiness &amp; Target 4-Class Output Model (Track 2 — BLOCKED PENDING EVIDENCE &amp; AUTH)</h3>
      <div class="warn-box" style="margin-bottom:10px"><strong>Parcel Interface Status:</strong> Current system executes <strong>Track 1 (100 m diagnostic zone screening)</strong> only. Individual cadastral parcel outputs (<strong><code>FEASIBLE</code></strong>, <strong><code>FEASIBLE_WITH_CONDITIONS</code></strong>, <strong><code>NOT_FEASIBLE</code></strong>, <strong><code>PENDING_VERIFICATION</code></strong>) remain disabled until <code>REQ-S14-01..06</code> cadastral FMB/tenure/flood/DTM/FTL datasets and <code>WP14-03..08</code> authorizations are granted. Missing evidence never implies legal clearance or zero risk.</div>
      <div class="tbl-wrap"><table><thead><tr><th>Legal Category</th><th>Required Authoritative Source</th><th>Activation Status</th><th>Blocking Evidence / Governance Gap</th></tr></thead><tbody>
        ${legalCats.map(r => `<tr><td><strong>${r[0]}</strong></td><td>${r[1]}</td><td>${statusBadge(r[2])}</td><td style="white-space:normal;min-width:240px">${r[3]}</td></tr>`).join('')}
      </tbody></table></div>
    </div>
    <div class="card"><h3>Mandatory Scientific Disclosures &amp; Remaining Human Sign-Offs</h3>
      <ul style="padding-left:20px; line-height:1.8; font-size:13px; color:#cbd5e1;">
        <li><strong>Legal Rules Inactive:</strong> Statutory APBR buffers/setbacks (G.O.119 through G.O.273) remain strictly <code>${g.legal_rule_status}</code> pending WP14-03.</li>
        <li><strong>No Zero-Risk Falsification:</strong> Missing APSDMA Flood2024 and Forest/MoEFCC ESZ GIS layers (HTTP 499) never imply absence of flood or ecological risk.</li>
        <li><strong>Candidate Pool != Available Land:</strong> Even <code>Provisional Diagnostic Candidate Pool</code> (<code>SYM-R06 VAR-A</code>, 37,183 cells) lacks verified CCLA tenure, IGRS Sec. 22A, vacancy, Flood2024/ESZ/DTM, and legal public ROW proof.</li>
        <li><strong>Zero Exclusions != Zero Legal Restrictions:</strong> <code>Excluded Area = 0 (0.00%)</code> occurs solely because APBR legal rules remain <code>INACTIVE</code>; statutory prohibitions are unverified.</li>
        <li><strong>DSM != DTM:</strong> Copernicus 30 m elevation tracks vegetation/rooftop canopy; HEM remains unresolved and EPSG:3855 is not Indian MSL.</li>
        <li><strong>Remaining Human Decisions (Track 2 Upgrades):</strong> <code>HUM-DEC-01</code> (user eGazette/LGD CAPTCHA), <code>HUM-DEC-02/03</code> (REV-SLOT-A/B/ADJ appointments), <code>HUM-DEC-04/05</code> (REQ-S14-01..06 transmission), and <code>HUM-DEC-06..14</code> (institutional releases &amp; WP14-03..09).</li>
      </ul>
    </div>`;
}

function renderParcelView(el) {
  const g = STATE.payload.governance;
  const legalBanner = g.legal_status_banner || 'LEGAL RULES: INACTIVE — PENDING OFFICIAL EVIDENCE AND APPROVAL';
  let rules = STATE.payload.legal_rule_register || [];
  let oea = STATE.payload.official_evidence_register || [];
  if (STATE.searchText) {
    const q = STATE.searchText.toLowerCase();
    rules = rules.filter(r => JSON.stringify(r).toLowerCase().includes(q));
    oea = oea.filter(r => JSON.stringify(r).toLowerCase().includes(q));
  }
  const mandalOpts = STATE.payload.mandals_18.map(m => `<option value="${m.mandal_lgd}">${m.mandal_name} (${m.mandal_lgd})</option>`).join('');
  el.innerHTML = `
    ${headerHTML('11. Cadastral Parcel Feasibility Architecture & Official Acquisition Readiness', 'Four-class constraint-first architecture (FEASIBLE / FEASIBLE_WITH_CONDITIONS / NOT_FEASIBLE / PENDING_VERIFICATION) — fails closed when official evidence or approval is absent')}
    <div class="danger-box"><strong>${legalBanner}</strong> | <code>Cadastral Polygons Acquired = 0%</code> | Never represent any unverified parcel as legally cleared.</div>
    <div class="card"><h3>Survey Number &amp; Subdivision Search (Read-Only <code>/api/parcel</code> Gate)</h3>
      <div style="display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-bottom:10px;">
        <select id="parcel-mandal" style="padding:6px;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:4px;">${mandalOpts}</select>
        <input id="parcel-village" type="text" placeholder="Revenue Village (optional)" style="padding:6px;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:4px;" />
        <input id="parcel-survey" type="text" placeholder="Survey / LP No. (e.g. 102)" value="102" style="padding:6px;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:4px;" />
        <input id="parcel-subdiv" type="text" placeholder="Subdiv (e.g. 1A)" value="1A" style="width:110px;padding:6px;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:4px;" />
        <button class="btn btn-primary" id="parcel-search-btn">Inspect Parcel Readiness</button>
      </div>
      <div id="parcel-result-box" class="cell-inspector">Enter a Mandal, Village &amp; Survey Number to inspect parcel-level evidence completeness, legal status &amp; four-class audit output.</div>
    </div>
    <div class="card"><h3>Structured Legal-Rule Register (${rules.length} Rules — Activation Locked Pending Human Legal Review &amp; Authorization)</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Rule ID</th><th>Domain</th><th>Statutory Authority</th><th>Action Class</th><th>Approval</th><th>Activation</th><th>Decision Logic &amp; Required Evidence</th></tr></thead><tbody>
        ${rules.map(r => `<tr><td><code>${r.rule_id}</code></td><td>${r.domain_category}</td><td style="white-space:normal;min-width:170px">${r.exact_statutory_reference}</td><td>${r.rule_action_class}</td><td>${statusBadge(r.approval_status)}</td><td>${statusBadge(r.activation_status)}</td><td style="white-space:normal;min-width:250px">${r.decision_logic}</td></tr>`).join('')}
      </tbody></table></div>
    </div>
    <div class="card"><h3>Master Official Evidence Acquisition Register (${oea.length} Tracked Datasets)</h3>
      <div class="tbl-wrap"><table><thead><tr><th>Evidence ID</th><th>Dataset Name</th><th>Custodian</th><th>Verification Status</th><th>Acquisition Status</th><th>Next Action</th></tr></thead><tbody>
        ${oea.map(o => `<tr><td><code>${o.evidence_id}</code></td><td style="white-space:normal;min-width:200px">${o.dataset_name}</td><td style="white-space:normal;min-width:160px">${o.responsible_authority}</td><td>${statusBadge(o.verification_status)}</td><td>${statusBadge(o.acquisition_report_status)}</td><td style="white-space:normal;min-width:190px">${o.next_required_action}</td></tr>`).join('')}
      </tbody></table></div>
    </div>`;

  const runLookup = async () => {
    const box = document.getElementById('parcel-result-box');
    const m = document.getElementById('parcel-mandal').value;
    const v = document.getElementById('parcel-village').value.trim();
    const s = document.getElementById('parcel-survey').value.trim();
    const sd = document.getElementById('parcel-subdiv').value.trim();
    if (!s) { box.innerHTML = '<span style="color:#f87171">Enter a Survey / LP Number to query parcel readiness.</span>'; return; }
    try {
      const r = await loadJSON(`/api/parcel?mandal_lgd=${encodeURIComponent(m)}&village=${encodeURIComponent(v)}&survey_no=${encodeURIComponent(s)}&subdiv_no=${encodeURIComponent(sd)}`);
      box.innerHTML = `
        <div><strong>Parcel UID:</strong> <code>${r.parcel_uid}</code> | <strong>4-Class Decision:</strong> <span class="badge b-unres">${r.parcel_decision}</span></div>
        <div><strong>Legal Rule Status:</strong> <code>${r.legal_rule_status}</code></div>
        <div><strong>Cadastral Boundaries:</strong> ${r.cadastral_boundary_status}</div>
        <div><strong>Evidence Completeness:</strong> ${r.evidence_completeness}</div>
        <div><strong>Ownership &amp; Tenure:</strong> ${r.ownership_tenure_status}</div>
        <div><strong>Registration &amp; Sec. 22-A:</strong> ${r.registration_sec22a_status}</div>
        <div><strong>Environmental / Hazard:</strong> ${r.environmental_constraints_status}</div>
        <div><strong>Road Access / ROW:</strong> ${r.road_accessibility_status}</div>
        <div><strong>Educational Need Context:</strong> ${r.educational_need_context}</div>
        <div><strong>Provenance &amp; Audit Trail:</strong> ${r.evidence_provenance} | ${r.audit_trail}</div>
        <div><strong>Doc References &amp; Dates:</strong> ${r.document_references_and_dates}</div>`;
    } catch (e) {
      box.innerHTML = `<span style="color:#ef4444">${e.message}</span>`;
    }
  };
  document.getElementById('parcel-search-btn').addEventListener('click', runLookup);
  runLookup();
}

function renderActiveView() {
  const el = document.getElementById('main-area');
  const v = STATE.activeView;
  if (v === 'overview') renderOverview(el);
  else if (v === 'map') renderMap(el);
  else if (v === 'school-need') renderSchoolNeed(el);
  else if (v === 'pop-acc') renderPopAcc(el);
  else if (v === 'land-env') renderLandEnv(el);
  else if (v === 'screening') renderScreening(el);
  else if (v === 'methodology') renderMethodology(el);
  else if (v === 'provenance') renderProvenance(el);
  else if (v === 'exports') renderExports(el);
  else if (v === 'governance') renderGovernance(el);
  else if (v === 'parcel') renderParcelView(el);
}

async function initApp() {
  STATE.payload = await loadJSON('/api/overview');
  document.getElementById('gov-banner-text').textContent = STATE.payload.governance.banner;
  document.getElementById('gov-auth-pill').textContent = STATE.payload.governance.authorization_id;

  const uSel = document.getElementById('unit-filter');
  STATE.payload.units_17.forEach(u => {
    const o = document.createElement('option');
    o.value = u.analysis_unit_id;
    o.textContent = `${u.analysis_unit_id} — ${u.analysis_unit_name}`;
    uSel.appendChild(o);
  });
  const mSel = document.getElementById('mandal-filter');
  STATE.payload.mandals_18.forEach(m => {
    const o = document.createElement('option');
    o.value = m.mandal_lgd;
    o.textContent = `${m.mandal_name} (${m.mandal_lgd})`;
    mSel.appendChild(o);
  });

  uSel.addEventListener('change', (e) => { STATE.selectedUnit = e.target.value; renderActiveView(); });
  mSel.addEventListener('change', (e) => { STATE.selectedMandal = e.target.value; renderActiveView(); });
  document.getElementById('search-input').addEventListener('input', (e) => { STATE.searchText = e.target.value.trim(); renderActiveView(); });

  document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      STATE.activeView = btn.dataset.view;
      renderActiveView();
    });
  });

  renderActiveView();
}

window.addEventListener('DOMContentLoaded', () => initApp().catch(err => {
  document.getElementById('main-area').innerHTML = `<div class="danger-box">Initialization error: ${err.message}</div>`;
}));
