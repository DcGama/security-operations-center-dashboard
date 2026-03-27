const ctx = document.getElementById('chart');
const chart = new Chart(ctx, {
    type: 'bar',
    data: { labels: [], datasets: [{ label: 'IPs', data: [] }] }
});

const map = L.map('map').setView([0,0], 2);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);

async function update() {
    const res = await fetch('/api/data');
    const data = await res.json();

    // ALERTAS
    let alertHTML = "";
    data.alerts.forEach(a => {
        alertHTML += `<p style="color:red">🚨 ${a.type} - ${a.ip}</p>`;
    });
    document.getElementById("alerts").innerHTML = alertHTML;

    // TOP IPS
    let counts = {};
    data.logs.forEach(l => {
        counts[l.ip] = (counts[l.ip] || 0) + 1;
    });

    chart.data.labels = Object.keys(counts);
    chart.data.datasets[0].data = Object.values(counts);
    chart.update();

    // MAPA
    data.logs.slice(-10).forEach(l => {
        if (l.lat && l.lon) {
            L.marker([l.lat, l.lon]).addTo(map);
        }
    });
}

setInterval(update, 2000);
