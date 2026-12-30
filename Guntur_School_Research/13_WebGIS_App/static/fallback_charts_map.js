/**
 * Zero-dependency HTML5 Canvas Fallbacks for Offline / Air-Gapped Operation
 * Ensures charts and interactive GeoJSON + Raster GIS map remain functional
 * even if Leaflet or Chart.js CDNs are unreachable.
 */

window.drawBarChartAuto = function (canvas, labels, datasets, title, opts = {}) {
  if (!canvas) return;
  if (window.Chart) {
    if (canvas._chartInst) canvas._chartInst.destroy();
    const barValuePlugin = {
      id: 'barValueLabels',
      afterDatasetsDraw(chart) {
        if (!opts.showBarValues) return;
        const { ctx } = chart;
        const yZero = chart.scales.y.getPixelForValue(0);
        ctx.save();
        ctx.textAlign = 'center';
        ctx.textBaseline = 'bottom';
        chart.data.datasets.forEach((ds, dsIdx) => {
          const meta = chart.getDatasetMeta(dsIdx);
          meta.data.forEach((bar, i) => {
            const val = Number(ds.data[i] ?? 0);
            const pctVal = Array.isArray(opts.pctList)
              ? Number(opts.pctList[i])
              : (opts.totalForPct ? (100 * val / opts.totalForPct) : null);
            const yTop = Math.min(bar.y, yZero);
            ctx.fillStyle = val === 0 ? '#fca5a5' : '#f8fafc';
            ctx.font = 'bold 11px sans-serif';
            ctx.fillText(val.toLocaleString(), bar.x, pctVal !== null ? yTop - 14 : yTop - 4);
            if (pctVal !== null && !Number.isNaN(pctVal)) {
              ctx.fillStyle = val === 0 ? '#fca5a5' : '#cbd5e1';
              ctx.font = '10px sans-serif';
              ctx.fillText(`(${pctVal.toFixed(2)}%)`, bar.x, yTop - 2);
            }
          });
        });
        ctx.restore();
      }
    };
    canvas._chartInst = new window.Chart(canvas.getContext('2d'), {
      type: 'bar',
      data: { labels, datasets },
      plugins: [barValuePlugin],
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { labels: { color: '#cbd5e1', font: { size: 11 } } },
          title: { display: Boolean(title), text: title, color: '#e2e8f0' }
        },
        scales: {
          x: {
            ticks: {
              color: '#cbd5e1',
              font: { size: opts.horizontalLabels ? 10.5 : 10 },
              maxRotation: opts.horizontalLabels ? 0 : 45,
              minRotation: 0,
              autoSkip: opts.horizontalLabels ? false : true
            },
            grid: { color: '#1e293b' }
          },
          y: {
            grace: opts.showBarValues ? '18%' : undefined,
            ticks: { color: '#94a3b8', font: { size: 10 } },
            grid: { color: '#334155' }
          }
        }
      }
    });
    return;
  }

  // Offline Canvas fallback renderer
  const ctx = canvas.getContext('2d');
  const W = canvas.width = canvas.parentElement.clientWidth || 520;
  const H = canvas.height = canvas.parentElement.clientHeight || 260;
  ctx.fillStyle = '#0f172a';
  ctx.fillRect(0, 0, W, H);
  const padL = 48, padR = 16, padT = opts.showBarValues ? 36 : 30, padB = opts.horizontalLabels ? 52 : 46;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  let maxV = 1;
  datasets.forEach(ds => ds.data.forEach(v => { if (Number(v) > maxV) maxV = Number(v); }));
  if (opts.showBarValues) maxV = maxV * 1.22;
  ctx.strokeStyle = '#334155';
  ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, H - padB); ctx.lineTo(W - padR, H - padB); ctx.stroke();
  ctx.fillStyle = '#e2e8f0'; ctx.font = '12px sans-serif';
  if (title) ctx.fillText(title + ' [Offline Canvas]', padL, 18);

  const nGrp = labels.length || 1;
  const nDs = datasets.length || 1;
  const grpW = plotW / nGrp;
  const barW = Math.max(4, (grpW * 0.78) / nDs);
  labels.forEach((lbl, i) => {
    datasets.forEach((ds, j) => {
      const val = Number(ds.data[i] || 0);
      const bh = (val / maxV) * plotH;
      const x = padL + i * grpW + grpW * 0.11 + j * barW;
      const y = H - padB - bh;
      ctx.fillStyle = Array.isArray(ds.backgroundColor) ? ds.backgroundColor[i] : (ds.backgroundColor || '#38bdf8');
      if (bh > 0) ctx.fillRect(x, y, Math.max(2, barW - 2), bh);
      if (opts.showBarValues) {
        const cx = x + Math.max(2, barW - 2) / 2;
        const pctVal = Array.isArray(opts.pctList) ? Number(opts.pctList[i]) : (opts.totalForPct ? (100 * val / opts.totalForPct) : null);
        ctx.save();
        ctx.textAlign = 'center';
        ctx.fillStyle = val === 0 ? '#fca5a5' : '#f8fafc';
        ctx.font = 'bold 10px sans-serif';
        ctx.fillText(val.toLocaleString(), cx, pctVal !== null ? y - 14 : y - 4);
        if (pctVal !== null && !Number.isNaN(pctVal)) {
          ctx.fillStyle = val === 0 ? '#fca5a5' : '#cbd5e1';
          ctx.font = '9.5px sans-serif';
          ctx.fillText(`(${pctVal.toFixed(2)}%)`, cx, y - 3);
        }
        ctx.restore();
      }
    });
    ctx.save();
    ctx.fillStyle = '#cbd5e1';
    ctx.font = '9.5px sans-serif';
    ctx.textAlign = 'center';
    const cx = padL + i * grpW + grpW / 2;
    const lines = Array.isArray(lbl) ? lbl : [String(lbl).slice(0, 14)];
    lines.forEach((ln, li) => ctx.fillText(String(ln), cx, H - padB + 14 + li * 12));
    ctx.restore();
  });
};

window.OfflineCanvasGIS = class {
  constructor(container, boundsWgs84, onCellClick) {
    this.container = container;
    this.bounds = boundsWgs84; // [[latMin, lonMin], [latMax, lonMax]]
    this.onCellClick = onCellClick;
    this.layers = {};
    this.canvas = document.createElement('canvas');
    this.canvas.style.width = '100%';
    this.canvas.style.height = '100%';
    this.canvas.style.cursor = 'crosshair';
    container.innerHTML = '';
    container.appendChild(this.canvas);
    this.canvas.addEventListener('click', (ev) => {
      const rect = this.canvas.getBoundingClientRect();
      const nx = (ev.clientX - rect.left) / rect.width;
      const ny = (ev.clientY - rect.top) / rect.height;
      const [[latMin, lonMin], [latMax, lonMax]] = this.bounds;
      const lon = lonMin + nx * (lonMax - lonMin);
      const lat = latMax - ny * (latMax - latMin);
      if (this.onCellClick) this.onCellClick(lat, lon);
    });
  }
  setLayer(key, visible, data, style) {
    this.layers[key] = { visible, data, style };
    this.render();
  }
  proj(lon, lat, W, H) {
    const [[latMin, lonMin], [latMax, lonMax]] = this.bounds;
    return [((lon - lonMin) / (lonMax - lonMin)) * W, ((latMax - lat) / (latMax - latMin)) * H];
  }
  render() {
    const W = this.canvas.width = this.container.clientWidth || 720;
    const H = this.canvas.height = this.container.clientHeight || 520;
    const ctx = this.canvas.getContext('2d');
    ctx.fillStyle = '#0b1120';
    ctx.fillRect(0, 0, W, H);
    Object.entries(this.layers).forEach(([k, lyr]) => {
      if (!lyr.visible || !lyr.data) return;
      if (lyr.style.type === 'image' && lyr.data.complete) {
        ctx.drawImage(lyr.data, 0, 0, W, H);
        return;
      }
      if (lyr.data.type === 'FeatureCollection') {
        lyr.data.features.forEach(ft => {
          const g = ft.geometry; if (!g) return;
          if (g.type === 'Point') {
            const [x, y] = this.proj(g.coordinates[0], g.coordinates[1], W, H);
            ctx.fillStyle = lyr.style.color || '#38bdf8';
            ctx.beginPath(); ctx.arc(x, y, 2.2, 0, Math.PI * 2); ctx.fill();
          } else {
            const drawRing = (ring) => {
              ctx.beginPath();
              ring.forEach((pt, idx) => {
                const [x, y] = this.proj(pt[0], pt[1], W, H);
                if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
              });
              if (g.type.includes('Polygon')) {
                ctx.closePath();
                if (lyr.style.fillColor) { ctx.fillStyle = lyr.style.fillColor; ctx.fill(); }
              }
              ctx.strokeStyle = lyr.style.color || '#94a3b8';
              ctx.lineWidth = lyr.style.weight || 1;
              ctx.stroke();
            };
            if (g.type === 'LineString') drawRing(g.coordinates);
            else if (g.type === 'MultiLineString' || g.type === 'Polygon') g.coordinates.forEach(drawRing);
            else if (g.type === 'MultiPolygon') g.coordinates.forEach(p => p.forEach(drawRing));
          }
        });
      }
    });
    ctx.fillStyle = '#cbd5e1'; ctx.font = '11px sans-serif';
    ctx.fillText('Offline Canvas GIS Mode (Click anywhere inside Guntur to query 100 m SQLite grid)', 12, 20);
  }
};
