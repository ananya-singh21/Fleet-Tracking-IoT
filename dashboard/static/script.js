
// Initialize Solapur map
const map = L.map("fleet-map").setView([17.6599, 75.9064], 13);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "&copy; OpenStreetMap contributors"
}).addTo(map);

// Store markers and latest truck data
const markers = {};
let previousTruckIds = new Set();
let alerts = [];

// Determine if a truck is online
function isTruckOnline(truck) {
    const lastUpdate = new Date(truck.timestamp).getTime();
    return Date.now() - lastUpdate <= 15000;
}

// Update dashboard
async function updateDashboard() {
    try {
        const response = await fetch("/api/trucks");

        if (!response.ok) {
            throw new Error("Could not fetch truck data");
        }

        const result = await response.json();
        const trucks = result.trucks || [];

        updateConnection(result.connected);
        updateStatistics(trucks);
        updateTruckTable(trucks);
        updateMap(trucks);
        updateAlerts(trucks);

        document.getElementById("last-updated").textContent =
            "Updated: " + new Date().toLocaleTimeString();

    } catch (error) {
        console.error("Dashboard update error:", error);
        document.getElementById("connection-status").textContent =
            "Data unavailable";
    }
}

// AWS connection status
function updateConnection(connected) {
    const status = document.getElementById("connection-status");
    const dot = document.querySelector(".status-dot");

    status.textContent = connected ? "Connected" : "Disconnected";
    dot.style.background = connected ? "#22c55e" : "#ef4444";
}

// Statistics
function updateStatistics(trucks) {
    const online = trucks.filter(isTruckOnline);
    const offline = trucks.length - online.length;

    const averageSpeed = online.length
        ? Math.round(
            online.reduce((sum, truck) => sum + truck.speed, 0) /
            online.length
        )
        : 0;

    document.getElementById("total-trucks").textContent = 10;
    document.getElementById("online-trucks").textContent = online.length;
    document.getElementById("offline-trucks").textContent =
        10 - online.length;
    document.getElementById("average-speed").textContent =
        averageSpeed + " km/h";
}

// Vehicle table
function updateTruckTable(trucks) {
    const table = document.getElementById("truck-table");

    if (!trucks.length) {
        table.innerHTML =
            '<tr><td colspan="6">Waiting for GPS data...</td></tr>';
        return;
    }

    table.innerHTML = trucks.map(truck => {
        const online = isTruckOnline(truck);

        return `
            <tr>
                <td class="vehicle-id">${truck.vehicle_id}</td>
                <td>${truck.latitude}</td>
                <td>${truck.longitude}</td>
                <td>${truck.speed} km/h</td>
                <td>${new Date(truck.timestamp).toLocaleTimeString()}</td>
                <td>
                    <span class="status ${online ? "online" : "offline"}">
                        ${online ? "Online" : "Offline"}
                    </span>
                </td>
            </tr>
        `;
    }).join("");
}

// Map markers
function updateMap(trucks) {
    trucks.forEach(truck => {
        const position = [
            Number(truck.latitude),
            Number(truck.longitude)
        ];

        const online = isTruckOnline(truck);

        const popup = `
            <b>${truck.vehicle_id}</b><br>
            Speed: ${truck.speed} km/h<br>
            Status: ${online ? "Online" : "Offline"}
        `;

        if (markers[truck.vehicle_id]) {
            markers[truck.vehicle_id]
                .setLatLng(position)
                .setPopupContent(popup);
        } else {
            markers[truck.vehicle_id] = L.marker(position)
                .addTo(map)
                .bindPopup(popup);
        }
    });
}

// Network alerts
function updateAlerts(trucks) {
    const alertList = document.getElementById("alert-list");

    const currentIds = new Set(
        trucks.filter(isTruckOnline).map(t => t.vehicle_id)
    );

    currentIds.forEach(id => {
        if (previousTruckIds.size && !previousTruckIds.has(id)) {
            alerts.unshift({
                message: id + " reconnected",
                time: new Date()
            });
        }
    });

    previousTruckIds.forEach(id => {
        if (!currentIds.has(id)) {
            alerts.unshift({
                message: id + " stopped reporting",
                time: new Date()
            });
        }
    });

    previousTruckIds = currentIds;

    alerts = alerts.slice(0, 8);

    if (!alerts.length) {
        alertList.innerHTML =
            '<p class="empty-message">No network alerts detected.</p>';
        return;
    }

    alertList.innerHTML = alerts.map(alert => `
        <div class="alert-item">
            <strong>${alert.message}</strong>
            <span>${alert.time.toLocaleTimeString()}</span>
        </div>
    `).join("");
}

// Refresh every 2 seconds
updateDashboard();
setInterval(updateDashboard, 2000);
