const tempCtx = document.getElementById('tempChart').getContext('2d');
const vibrationCtx = document.getElementById('vibrationChart').getContext('2d');

let tempChart, vibrationChart;

function initCharts() {
    tempChart = new Chart(tempCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Temperature (°C)',
                data: [],
                borderColor: '#38bdf8',
                backgroundColor: 'rgba(56, 189, 248, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: { beginAtZero: false, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false } }
            },
            plugins: { legend: { display: false } }
        }
    });

    vibrationChart = new Chart(vibrationCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Vibration (mm/s)',
                data: [],
                borderColor: '#818cf8',
                backgroundColor: 'rgba(129, 140, 248, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false } }
            },
            plugins: { legend: { display: false } }
        }
    });
}

async function updateDashboard() {
    try {
        const response = await fetch('/api/dashboard/');
        const data = await response.json();

        const statusCardsContainer = document.getElementById('status-cards');
        statusCardsContainer.innerHTML = '';

        data.forEach(asset => {
            const card = document.createElement('div');
            card.className = 'card';
            card.innerHTML = `
                <div class="card-title">${asset.name} (${asset.machine_id})</div>
                <div class="card-value">${asset.latest_temp || '--'} °C</div>
                <div style="margin-top: 0.5rem; font-size: 0.875rem;">
                    <span class="status-indicator status-${asset.status.toLowerCase()}"></span>
                    <span class="status-${asset.status.toLowerCase()}">${asset.status}</span>
                </div>
                <div style="margin-top: 1rem; font-size: 0.75rem; color: var(--text-secondary);">
                    RUL Prediction: <strong style="color: var(--text-primary)">${asset.rul}</strong>
                </div>
            `;
            statusCardsContainer.appendChild(card);

            // Update Charts with the FIRST asset's data for demo
            if (data.indexOf(asset) === 0 && asset.history) {
                const labels = asset.history.map(h => new Date(h.timestamp).toLocaleTimeString()).reverse();
                const temps = asset.history.map(h => h.temperature).reverse();
                const vibes = asset.history.map(h => h.vibration).reverse();

                tempChart.data.labels = labels;
                tempChart.data.datasets[0].data = temps;
                tempChart.update('none');

                vibrationChart.data.labels = labels;
                vibrationChart.data.datasets[0].data = vibes;
                vibrationChart.update('none');
            }
        });
    } catch (error) {
        console.error('Error fetching dashboard data:', error);
    }
}

async function updateAlerts() {
    try {
        const response = await fetch('/api/alerts/');
        const data = await response.json();
        const alertList = document.getElementById('alerts-list');

        if (data.length === 0) {
            alertList.innerHTML = '<p style="color: var(--text-secondary)">No active alerts.</p>';
            return;
        }

        alertList.innerHTML = data.map(alert => `
            <div class="alert-item">
                <div>
                    <strong class="severity-${alert.severity}">${alert.severity}</strong>: ${alert.message}
                    <div style="font-size: 0.75rem; color: var(--text-secondary)">${alert.asset_name} - ${new Date(alert.timestamp).toLocaleString()}</div>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error fetching alerts:', error);
    }
}

initCharts();
updateDashboard();
updateAlerts();
setInterval(updateDashboard, 5000);
setInterval(updateAlerts, 5000);
