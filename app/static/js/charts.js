/**
 * CareCompanion Pro — Chart.js Renderer
 * Phase 4.3: Live vitals trend charts from /api/vitals/history
 * Sparklines gracefully show real DB data when available, static fallback otherwise.
 */

document.addEventListener('DOMContentLoaded', () => {
    initDonuts();
    initWeeklyTrendsChart();

    // Fetch real vitals history for sparklines (non-blocking)
    const patientId = document.body.dataset.patientId || null;
    fetchAndRenderSparklines(patientId);
});


// ── Vitals History Fetch ──────────────────────────────────────────────────────

async function fetchAndRenderSparklines(patientId) {
    try {
        const url = patientId
            ? `/api/vitals/history?patient_id=${patientId}&limit=7`
            : `/api/vitals/history?limit=7`;

        const res = await fetch(url);
        if (!res.ok) throw new Error('API unavailable');
        const records = await res.json();

        if (!records.length) {
            console.log('[Charts] No vitals history yet — using placeholder sparklines');
            initStaticSparklines();
            return;
        }

        // Oldest → newest for left-to-right trend display
        records.reverse();

        const hrData     = records.map(r => r.heart_rate ?? 72);
        const bpData     = records.map(r => parseInt((r.blood_pressure || '120/80').split('/')[0]));
        const spo2Data   = records.map(r => r.oxygen_level ?? 98);
        const tempData   = records.map(r => r.temperature ?? 36.6);
        const sleepData  = records.map(r => r.sleep ? parseInt(r.sleep) / 60 : 7.0);
        const stepsData  = records.map(r => r.steps ?? 4000);
        const labels     = records.map(r => {
            const d = new Date(r.timestamp);
            return `${d.getDate()} ${d.toLocaleString('default',{month:'short'})}`;
        });

        createSparkline('sparkline-hr',    hrData,   '#ef4444');
        createSparkline('sparkline-bp',    bpData,   '#3b82f6');
        createSparkline('sparkline-spo2',  spo2Data, '#8b5cf6');
        createSparkline('sparkline-temp',  tempData, '#f59e0b');
        createSparkline('sparkline-sleep', sleepData,'#6366f1');
        createSparkline('sparkline-steps', stepsData,'#10b981');

        // Patient view sparklines
        createSparkline('p-sparkline-hr',    hrData,   '#ef4444');
        createSparkline('p-sparkline-bp',    bpData,   '#3b82f6');
        createSparkline('p-sparkline-spo2',  spo2Data, '#8b5cf6');
        createSparkline('p-sparkline-temp',  tempData, '#f59e0b');
        createSparkline('p-sparkline-sleep', sleepData,'#6366f1');
        createSparkline('p-sparkline-steps', stepsData,'#10b981');

        // Full trend chart with real labels
        renderWeeklyTrendsFromData(labels, hrData, bpData, spo2Data);

    } catch (e) {
        console.warn('[Charts] Falling back to static sparklines:', e.message);
        initStaticSparklines();
    }
}


// ── Sparklines ────────────────────────────────────────────────────────────────

function createSparkline(elementId, data, color) {
    const ctx = document.getElementById(elementId);
    if (!ctx) return;

    // Destroy existing chart on the canvas if re-rendering
    if (ctx._ccChart) { ctx._ccChart.destroy(); }

    const chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.map((_, i) => i),
            datasets: [{
                data: data,
                borderColor: color || '#6366f1',
                borderWidth: 2,
                pointRadius: 0,
                fill: true,
                backgroundColor: (context) => {
                    const bg = context.chart.ctx.createLinearGradient(0, 0, 0, 30);
                    bg.addColorStop(0, (color || '#6366f1') + '33');
                    bg.addColorStop(1, 'rgba(255, 255, 255, 0)');
                    return bg;
                },
                tension: 0.45
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: { duration: 600 },
            plugins: { legend: { display: false }, tooltip: { enabled: false } },
            scales: { x: { display: false }, y: { display: false } }
        }
    });
    ctx._ccChart = chart;
}

function initStaticSparklines() {
    createSparkline('sparkline-hr',    [70, 72, 71, 74, 73, 72, 72], '#ef4444');
    createSparkline('sparkline-bp',    [125, 122, 124, 121, 120, 120, 120], '#3b82f6');
    createSparkline('sparkline-spo2',  [97, 98, 97, 98, 98, 98, 98], '#8b5cf6');
    createSparkline('sparkline-temp',  [36.8, 36.7, 36.6, 36.6, 36.6, 36.6], '#f59e0b');
    createSparkline('sparkline-sleep', [6.5, 6.8, 7.0, 7.1, 7.25, 7.0, 7.1], '#6366f1');
    createSparkline('sparkline-steps', [3800, 4100, 4200, 4400, 4532, 4200, 4600], '#10b981');

    createSparkline('p-sparkline-hr',    [70, 72, 71, 74, 73, 72, 72], '#ef4444');
    createSparkline('p-sparkline-bp',    [125, 122, 124, 121, 120, 120, 120], '#3b82f6');
    createSparkline('p-sparkline-spo2',  [97, 98, 97, 98, 98, 98, 98], '#8b5cf6');
    createSparkline('p-sparkline-temp',  [36.8, 36.7, 36.6, 36.6, 36.6, 36.6], '#f59e0b');
    createSparkline('p-sparkline-sleep', [6.5, 6.8, 7.0, 7.1, 7.25, 7.0, 7.1], '#6366f1');
    createSparkline('p-sparkline-steps', [3800, 4100, 4200, 4400, 4532, 4200, 4600], '#10b981');
}


// ── Donut / Ring Charts ───────────────────────────────────────────────────────

function initDonuts() {
    createDonutChart('waterDonut', 75, '#06b6d4');
    createDonutChart('patientScoreDonut', 85, '#10b981');
    createDonutChart('medAdherenceDonut', 92, '#10b981');
    createDonutChart('doctorRiskDonut', 78, '#ef4444');
}

function createDonutChart(id, val, color) {
    const ctx = document.getElementById(id);
    if (!ctx) return;
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [val, 100 - val],
                backgroundColor: [color, '#e2e8f0'],
                borderWidth: 0
            }]
        },
        options: {
            cutout: '78%',
            responsive: false,
            animation: { duration: 800 },
            plugins: { legend: { display: false }, tooltip: { enabled: false } }
        }
    });
}


// ── Weekly Trend Chart (multi-line) ──────────────────────────────────────────

function initWeeklyTrendsChart() {
    // Rendered with static labels initially — replaced by real data when fetched
    const staticLabels = ['Day 7', 'Day 6', 'Day 5', 'Day 4', 'Day 3', 'Day 2', 'Today'];
    renderWeeklyTrendsFromData(
        staticLabels,
        [68, 70, 74, 71, 72, 70, 72],
        [125, 122, 124, 121, 120, 119, 120],
        [97, 97, 98, 98, 98, 97, 98]
    );
}

function renderWeeklyTrendsFromData(labels, hrData, bpData, spo2Data) {
    const ctx = document.getElementById('weeklyTrendsChart');
    if (!ctx) return;
    if (ctx._ccChart) { ctx._ccChart.destroy(); }

    ctx._ccChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [
                {
                    label: 'Heart Rate (bpm)',
                    data: hrData,
                    borderColor: '#6366f1',
                    borderWidth: 2.5,
                    pointBackgroundColor: '#ffffff',
                    pointBorderColor: '#6366f1',
                    pointBorderWidth: 2,
                    pointRadius: 4,
                    fill: true,
                    backgroundColor: (ctx) => {
                        const g = ctx.chart.ctx.createLinearGradient(0, 0, 0, 200);
                        g.addColorStop(0, 'rgba(99,102,241,0.2)');
                        g.addColorStop(1, 'rgba(99,102,241,0)');
                        return g;
                    },
                    tension: 0.4,
                    yAxisID: 'y'
                },
                {
                    label: 'Systolic BP (mmHg)',
                    data: bpData,
                    borderColor: '#3b82f6',
                    borderWidth: 2,
                    pointRadius: 3,
                    fill: false,
                    tension: 0.4,
                    borderDash: [5, 3],
                    yAxisID: 'y'
                },
                {
                    label: 'SpO₂ (%)',
                    data: spo2Data,
                    borderColor: '#10b981',
                    borderWidth: 2,
                    pointRadius: 3,
                    fill: false,
                    tension: 0.4,
                    yAxisID: 'y2'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            animation: { duration: 800 },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: { font: { size: 11, family: 'Plus Jakarta Sans' }, boxWidth: 12, padding: 16 }
                },
                tooltip: {
                    backgroundColor: '#1e1b4b',
                    padding: 12,
                    cornerRadius: 10,
                    titleFont: { size: 12 },
                    bodyFont: { size: 11 }
                }
            },
            scales: {
                x: { grid: { display: false }, ticks: { font: { size: 11 } } },
                y:  { min: 55, max: 180, grid: { color: '#f1f5f9' }, ticks: { font: { size: 11 } }, title: { display: true, text: 'HR / BP', font: { size: 10 } } },
                y2: { min: 88, max: 100, position: 'right', grid: { display: false }, ticks: { font: { size: 11 } }, title: { display: true, text: 'SpO₂ %', font: { size: 10 } } }
            }
        }
    });
}


// Helper for rendering micro sparkline SVG/Canvas charts
function createSparkline(elementId, data, color) {
    const ctx = document.getElementById(elementId);
    if (!ctx) return;

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.map((_, i) => i),
            datasets: [{
                data: data,
                borderColor: color || '#6366f1',
                borderWidth: 2,
                pointRadius: 0,
                fill: true,
                backgroundColor: (context) => {
                    const bg = context.chart.ctx.createLinearGradient(0, 0, 0, 30);
                    bg.addColorStop(0, color ? color + '33' : 'rgba(99, 102, 241, 0.2)');
                    bg.addColorStop(1, 'rgba(255, 255, 255, 0)');
                    return bg;
                },
                tension: 0.45
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false }, tooltip: { enabled: false } },
            scales: { x: { display: false }, y: { display: false } }
        }
    });
}

function initSparklines() {
    createSparkline('sparkline-hr', [70, 72, 71, 74, 73, 72, 72], '#ef4444');
    createSparkline('sparkline-bp', [125, 122, 124, 121, 120, 120], '#3b82f6');
    createSparkline('sparkline-spo2', [97, 98, 97, 98, 98, 98], '#8b5cf6');
    createSparkline('sparkline-temp', [36.8, 36.7, 36.6, 36.6, 36.6], '#f59e0b');
    createSparkline('sparkline-sleep', [6.5, 6.8, 7.0, 7.1, 7.25], '#6366f1');
    createSparkline('sparkline-steps', [3800, 4100, 4200, 4400, 4532], '#10b981');

    // Patient view sparklines
    createSparkline('p-sparkline-hr', [70, 72, 71, 74, 73, 72, 72], '#ef4444');
    createSparkline('p-sparkline-bp', [125, 122, 124, 121, 120, 120], '#3b82f6');
    createSparkline('p-sparkline-spo2', [97, 98, 97, 98, 98, 98], '#8b5cf6');
    createSparkline('p-sparkline-temp', [36.8, 36.7, 36.6, 36.6, 36.6], '#f59e0b');
    createSparkline('p-sparkline-sleep', [6.5, 6.8, 7.0, 7.1, 7.25], '#6366f1');
    createSparkline('p-sparkline-steps', [3800, 4100, 4200, 4400, 4532], '#10b981');
}

function initDonuts() {
    createDonutChart('waterDonut', 75, '#06b6d4');
    createDonutChart('patientScoreDonut', 85, '#10b981');
    createDonutChart('medAdherenceDonut', 92, '#10b981');
    createDonutChart('doctorRiskDonut', 78, '#ef4444');
}

function createDonutChart(id, val, color) {
    const ctx = document.getElementById(id);
    if (!ctx) return;

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [val, 100 - val],
                backgroundColor: [color, '#e2e8f0'],
                borderWidth: 0
            }]
        },
        options: {
            cutout: '78%',
            responsive: false,
            plugins: { legend: { display: false }, tooltip: { enabled: false } }
        }
    });
}

function initWeeklyTrendsChart() {
    const ctx = document.getElementById('weeklyTrendsChart');
    if (!ctx) return;

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['10 May', '11 May', '12 May', '13 May', '14 May', '15 May', '16 May'],
            datasets: [{
                label: 'Heart Rate (bpm)',
                data: [68, 70, 74, 71, 72, 70, 72],
                borderColor: '#6366f1',
                borderWidth: 3,
                pointBackgroundColor: '#ffffff',
                pointBorderColor: '#6366f1',
                pointBorderWidth: 2,
                pointRadius: 4,
                fill: true,
                backgroundColor: (context) => {
                    const bg = context.chart.ctx.createLinearGradient(0, 0, 0, 180);
                    bg.addColorStop(0, 'rgba(99, 102, 241, 0.25)');
                    bg.addColorStop(1, 'rgba(99, 102, 241, 0)');
                    return bg;
                },
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1e1b4b',
                    padding: 10,
                    cornerRadius: 8
                }
            },
            scales: {
                x: { grid: { display: false } },
                y: { min: 60, max: 90 }
            }
        }
    });
}
