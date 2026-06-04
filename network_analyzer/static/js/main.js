const ACCENT = '#00e5a0';
const ACCENT2 = '#ff4d6d';
const ACCENT3 = '#7ec8e3';
const GRID_COLOR = 'rgba(42,42,46,0.8)';
const TEXT_COLOR = '#6b6b72';

Chart.defaults.color = TEXT_COLOR;
Chart.defaults.borderColor = GRID_COLOR;
Chart.defaults.font.family = "'IBM Plex Mono', monospace";
Chart.defaults.font.size = 11;

let reportData = null;

function showSection(id, el) {
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.getElementById('section-' + id).classList.add('active');
  el.classList.add('active');

  const titles = {
    overview: ['Network Overview', 'Global KPI Summary'],
    sites: ['Site Analysis', 'Per-site performance breakdown'],
    anomalies: ['Anomaly Detection', 'Isolation Forest results'],
    technology: ['Technology Breakdown', '4G vs 5G comparison'],
  };
  document.getElementById('section-title').textContent = titles[id][0];
  document.getElementById('section-sub').textContent = titles[id][1];
  return false;
}

function gradeClass(g) {
  if (g === 'Excellent') return 'grade-excellent';
  if (g === 'Good') return 'grade-good';
  if (g === 'Needs Attention') return 'grade-needs';
  return 'grade-critical';
}

function buildOverviewCharts(report) {
  const sites = Object.entries(report.site_analysis);

  // Throughput bar chart
  new Chart(document.getElementById('throughputChart'), {
    type: 'bar',
    data: {
      labels: sites.map(([k]) => k.replace('SITE_', '')),
      datasets: [{
        label: 'Avg Throughput (Mbps)',
        data: sites.map(([, v]) => v.avg_throughput_mbps),
        backgroundColor: ACCENT + '33',
        borderColor: ACCENT,
        borderWidth: 1,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        y: { grid: { color: GRID_COLOR } },
        x: { grid: { display: false } }
      }
    }
  });

  // Latency doughnut
  new Chart(document.getElementById('latencyChart'), {
    type: 'doughnut',
    data: {
      labels: sites.map(([k]) => k.replace('SITE_', '')),
      datasets: [{
        data: sites.map(([, v]) => v.avg_latency_ms),
        backgroundColor: [ACCENT + '99', ACCENT2 + '99', ACCENT3 + '99', '#ffd16699', '#c77dff99'],
        borderColor: '#0e0e0f',
        borderWidth: 2,
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: 'bottom', labels: { boxWidth: 10, padding: 12 } }
      },
      cutout: '65%'
    }
  });
}

function buildSiteCharts(report) {
  const tbody = document.getElementById('sites-tbody');
  tbody.innerHTML = '';
  const sites = Object.entries(report.site_analysis);

  sites.forEach(([site, v]) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${site}</td>
      <td>${v.performance_score}</td>
      <td class="${gradeClass(v.grade)}">${v.grade}</td>
      <td>${v.avg_throughput_mbps} Mbps</td>
      <td>${v.avg_latency_ms} ms</td>
      <td>${v.avg_call_drop_rate_pct}%</td>
      <td class="${v.anomaly_count > 5 ? 'grade-critical' : 'grade-good'}">${v.anomaly_count}</td>
    `;
    tbody.appendChild(tr);
  });

  new Chart(document.getElementById('siteScoreChart'), {
    type: 'bar',
    data: {
      labels: sites.map(([k]) => k.replace('SITE_', '')),
      datasets: [{
        label: 'Performance Score',
        data: sites.map(([, v]) => v.performance_score),
        backgroundColor: sites.map(([, v]) =>
          v.performance_score >= 85 ? ACCENT + '66' :
          v.performance_score >= 70 ? ACCENT3 + '66' :
          v.performance_score >= 50 ? '#ffd16666' : ACCENT2 + '66'
        ),
        borderColor: sites.map(([, v]) =>
          v.performance_score >= 85 ? ACCENT :
          v.performance_score >= 70 ? ACCENT3 :
          v.performance_score >= 50 ? '#ffd166' : ACCENT2
        ),
        borderWidth: 1,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        y: { min: 0, max: 100, grid: { color: GRID_COLOR } },
        x: { grid: { display: false } }
      }
    }
  });
}

function buildAnomalyTable(report) {
  const tbody = document.getElementById('anomaly-tbody');
  tbody.innerHTML = '';
  report.anomalies.forEach(a => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${a.timestamp.slice(0, 16).replace('T', ' ')}</td>
      <td>${a.site_id}</td>
      <td>${a.technology}</td>
      <td>${a.throughput_mbps}</td>
      <td>${a.latency_ms}</td>
      <td>${a.call_drop_rate_pct}</td>
      <td class="grade-critical">${a.anomaly_score.toFixed(4)}</td>
    `;
    tbody.appendChild(tr);
  });
}

function buildTechCharts(report) {
  const tech = report.technology_breakdown;
  const labels = Object.keys(tech);
  const colors = [ACCENT, ACCENT3];

  new Chart(document.getElementById('techThroughputChart'), {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Avg Throughput (Mbps)',
        data: labels.map(t => tech[t].avg_throughput_mbps),
        backgroundColor: colors.map(c => c + '55'),
        borderColor: colors,
        borderWidth: 1,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        y: { grid: { color: GRID_COLOR } },
        x: { grid: { display: false } }
      }
    }
  });

  new Chart(document.getElementById('techLatencyChart'), {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Avg Latency (ms)',
        data: labels.map(t => tech[t].avg_latency_ms),
        backgroundColor: colors.map(c => c + '55'),
        borderColor: colors,
        borderWidth: 1,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        y: { grid: { color: GRID_COLOR } },
        x: { grid: { display: false } }
      }
    }
  });

  const cards = document.getElementById('tech-cards');
  cards.innerHTML = '';
  labels.forEach((t, i) => {
    const v = tech[t];
    cards.innerHTML += `
      <div class="kpi-card">
        <span class="kpi-label">${t}</span>
        <span class="kpi-value" style="color:${colors[i]}">${v.avg_throughput_mbps} Mbps</span>
        <span style="font-family:var(--font-mono);font-size:11px;color:var(--text-muted)">
          Latency: ${v.avg_latency_ms} ms &nbsp;|&nbsp; Anomaly: ${v.anomaly_rate_pct}%
        </span>
      </div>
    `;
  });
}

async function init() {
  const res = await fetch('/api/report');
  reportData = await res.json();

  const meta = reportData.meta;
  document.getElementById('total-records').textContent = meta.total_records;
  document.getElementById('total-sites').textContent = meta.total_sites;
  document.getElementById('total-anomalies').textContent = meta.total_anomalies_detected;
  document.getElementById('anomaly-rate').textContent = meta.anomaly_rate_pct + '%';
  document.getElementById('overall-score').textContent = meta.overall_network_score;
  document.getElementById('overall-grade').textContent = meta.overall_grade;

  buildOverviewCharts(reportData);
  buildSiteCharts(reportData);
  buildAnomalyTable(reportData);
  buildTechCharts(reportData);
}

document.addEventListener('DOMContentLoaded', init);
