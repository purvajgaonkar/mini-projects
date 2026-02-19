// --- Global State ---
let dashboardInterval;
const API_BASE_URL = window.location.origin;

// --- Helper Functions ---
function closeAllModals() {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => modal.remove());
}

// --- Enhanced UI Rendering ---
function renderNodeCard(node) {
    let driversHtml = "<p>No driver data</p>";
    if (node.drivers) {
        driversHtml = Object.entries(node.drivers)
            .map(([name, data]) => `<div class='driver ${data.status}'>${name}: ${data.status}</div>`)
            .join("");
    }
    
    // Enhanced mutex state display
    let mutexState = node.ricart_agrawala_state || "Idle";
    let mutexClass = "state-idle";
    let mutexIcon = "✅";
    
    if (mutexState.includes("Critical Section")) {
        mutexClass = "state-critical";
        mutexIcon = "🚨";
    } else if (mutexState.includes("Requesting")) {
        mutexClass = "state-requesting";
        mutexIcon = "⏳";
    }
    
    // Queue information
    let queueInfo = "";
    if (node.request_queue_size > 0) {
        queueInfo = `
            <div class="queue-info">
                <strong>Waiting Nodes:</strong> ${node.request_queue_size}
                ${node.request_queue && node.request_queue.length > 0 ? 
                    `<br><small>${node.request_queue.join(', ')}</small>` : ''}
            </div>
        `;
    }
    
    // Replies information
    let repliesInfo = "";
    if (node.replies_received && node.expected_replies) {
        repliesInfo = `
            <div class="replies-info">
                <strong>Permissions:</strong> ${node.replies_received.length}/${node.expected_replies}
            </div>
        `;
    }
    
    return `
        <div class="card ${node.status === 'down' ? 'down' : 'active'}">
            <h3>${mutexIcon} Node: ${node.node_id} ${node.is_master ? '👑' : ''}</h3>
            <div class="status ${node.status}">Status: ${node.status}</div>
            <div class="time">Time: ${node.current_time || "-"}</div>
            <div class="state ${mutexClass}">
                <strong>Mutex State:</strong> ${mutexState}
                ${node.state_details ? `<br><small>${node.state_details}</small>` : ''}
            </div>
            ${queueInfo}
            ${repliesInfo}
            <div class="node-stats">
                <div><strong>Drivers Free:</strong> ${node.drivers_available || 0}/3</div>
                <div><strong>Total Rides:</strong> ${node.total_rides || 0}</div>
            </div>
            <h4>Drivers</h4>
            <div class="drivers-container">${driversHtml}</div>
        </div>
    `;
}

function renderAdminControls() { 
    return `
        <div class="welcome-msg">Welcome, Admin!</div>
        <button onclick="triggerDeadlock()">Simulate Deadlock</button>
        <button class="resolve-btn" onclick="resolveDeadlock()">Resolve Deadlock</button>
        <button onclick="showLBStatus()">Load Balancer Status</button>
    `; 
}

function renderUserControls(username) { 
    return `
        <div class="welcome-msg">Welcome, ${username}!</div>
        <button onclick="bookRide(this)">Book a Ride</button>
        <button onclick="loadMyRides()">My Rides</button>
    `; 
}

function renderDriverControls(username) { 
    return `
        <div class="welcome-msg">Welcome, Driver ${username}!</div>
        <button onclick="loadMyRides()">My Rides</button>
    `; 
}

async function updateDashboard() {
    try {
        const response = await fetch(`${API_BASE_URL}/get_dashboard_data`);
        if (!response.ok) {
            if (response.status === 401 || response.status === 403) window.location.href = '/';
            return;
        }
        const { user, nodes } = await response.json();
        document.getElementById('userInfo').innerHTML = `<span>Logged in as: <strong>${user.username} (${user.role})</strong></span> <a href="#" onclick="logout()">Logout</a>`;
        const controlsEl = document.getElementById('controls');
        if (user.role === 'admin') controlsEl.innerHTML = renderAdminControls();
        else if (user.role === 'user') controlsEl.innerHTML = renderUserControls(user.username);
        else if (user.role === 'driver') controlsEl.innerHTML = renderDriverControls(user.username);
        document.getElementById("statusContainer").innerHTML = nodes.map(renderNodeCard).join("");
    } catch (err) {
        console.error("Error fetching dashboard data:", err);
        document.getElementById("statusContainer").innerHTML = "<p class='error-message'>Error loading system status.</p>";
    }
}

async function updateEventLogs() {
    try {
        const res = await fetch(`${API_BASE_URL}/logs`);
        const data = await res.json();
        const logs = data.logs || [];
        const logList = document.getElementById('eventLogs');
        if (logList) {
            logList.innerHTML = logs.map(log => `<li>${log}</li>`).join('');
        }
    } catch (err) {
        // Silently fail on log update
    }
}

// --- Ride Management Functions ---
async function bookRide(button) {
    button.disabled = true;
    button.textContent = "Booking...";
    try {
        const res = await fetch(`${API_BASE_URL}/book_ride`, { 
            method: "POST", 
            headers: {'Content-Type': 'application/json'}, 
            body: '{}' 
        });
        const data = await res.json();
        
        if (data.status === 'success') {
            alert(`✅ Ride Booked Successfully!\n\nRide ID: ${data.ride.id}\nDriver: ${data.ride.driver}\nStatus: ${data.ride.status}`);
        } else {
            alert(`❌ Ride Booking Failed!\n\nReason: ${data.message || data.msg}`);
        }
    } catch (err) {
        alert("Error booking ride. The load balancer or a node may be down.");
        console.error(err);
    } finally {
        button.disabled = false;
        button.textContent = "Book a Ride";
        updateDashboard();
    }
}

async function loadMyRides() {
    try {
        const response = await fetch(`${API_BASE_URL}/my_rides`);
        const data = await response.json();
        showRidesModal(data.rides);
    } catch (err) {
        alert('Error loading rides');
        console.error(err);
    }
}

function showRidesModal(rides) {
    closeAllModals(); // Close any existing modals first
    
    const modal = document.createElement('div');
    modal.className = 'modal';
    modal.style.cssText = `
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        background: rgba(0,0,0,0.8); display: flex; align-items: center;
        justify-content: center; z-index: 1000;
    `;
    
    const userInfo = document.getElementById('userInfo').textContent;
    const role = userInfo.includes('driver') ? 'driver' : 'user';
    
    rides.sort((a, b) => {
        const statusOrder = { 'PENDING': 1, 'ACCEPTED': 2, 'COMPLETED': 3, 'CANCELLED': 4 };
        return statusOrder[a.status] - statusOrder[b.status] || 
               new Date(b.created_at) - new Date(a.created_at);
    });
    
    modal.innerHTML = `
        <div style="background: #222; padding: 20px; border-radius: 8px; max-width: 700px; max-height: 80vh; overflow-y: auto;">
            <h2 style="color: #ffd700; margin-top: 0;">My Rides</h2>
            ${rides.length === 0 ? '<p>No rides found</p>' : ''}
            ${rides.map(ride => {
                const cardClass = `ride-card ${ride.status.toLowerCase()}`;
                return `
                <div class="${cardClass}">
                    <h4>Ride ${ride.id}</h4>
                    <p><strong>Status:</strong> <span class="status-${ride.status.toLowerCase()}">${ride.status}</span></p>
                    <p><strong>Driver:</strong> ${ride.driver}</p>
                    <p><strong>Created:</strong> ${new Date(ride.created_at).toLocaleString()}</p>
                    ${ride.accepted_at ? `<p><strong>Accepted:</strong> ${new Date(ride.accepted_at).toLocaleString()}</p>` : ''}
                    ${renderRideActions(ride, role)}
                </div>
            `}).join('')}
            <button onclick="closeAllModals()" style="margin-top: 15px; width: 100%;">Close</button>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    modal.addEventListener('click', function(e) {
        if (e.target === modal) {
            closeAllModals();
        }
    });
}

function renderRideActions(ride, role) {
    if (role === 'user') {
        if (ride.status === 'PENDING') {
            return `<div class="auto-complete-info">⏳ Waiting for driver acceptance</div>`;
        } else if (ride.status === 'ACCEPTED') {
            return `<div class="completed-info">✅ Ride Accepted by Driver</div>`;
        }
    } else if (role === 'driver') {
        if (ride.status === 'PENDING') {
            return `<button onclick="acceptRide('${ride.id}')" class="accept-btn">Accept Ride</button>`;
        } else if (ride.status === 'ACCEPTED') {
            return `<div class="completed-info">✅ Ride Accepted</div>`;
        }
    }
    return '';
}

async function acceptRide(rideId) {
    try {
        const response = await fetch(`${API_BASE_URL}/accept_ride`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ ride_id: rideId })
        });
        const data = await response.json();
        
        if (data.status === 'success') {
            alert(`✅ ${data.message || 'Ride accepted successfully!'}`);
        } else {
            alert(`❌ ${data.msg || data.message || 'Failed to accept ride'}`);
        }
        
        closeAllModals();
        updateDashboard();
        
    } catch (err) {
        console.error('Error accepting ride:', err);
        alert('❌ Network error: Could not accept ride. Please try again.');
    }
}

// --- Admin Functions ---
async function triggerDeadlock() {
    if (!confirm("This will attempt to create a deadlock between two nodes. Continue?")) return;
    const res = await fetch(`${API_BASE_URL}/trigger_deadlock`, { method: "POST" });
    const data = await res.json();
    alert(data.msg);
}

async function resolveDeadlock() {
    const res = await fetch(`${API_BASE_URL}/trigger_resolve_deadlock`, { method: "POST" });
    const data = await res.json();
    alert(data.msg);
}

async function showLBStatus() {
    try {
        const response = await fetch('http://localhost:6000/lb_status');
        const data = await response.json();
        
        closeAllModals(); // Close any existing modals first
        
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.innerHTML = `
            <div style="background: #222; padding: 20px; border-radius: 8px; max-width: 800px; max-height: 80vh; overflow-y: auto;">
                <h2 style="color: #ffd700;">Load Balancer Status</h2>
                <div class="lb-log">
                    <h4>📊 Overview</h4>
                    <p><strong>Total Requests:</strong> ${data.load_balancer.total_requests}</p>
                    <p><strong>Healthy Nodes:</strong> ${data.load_balancer.healthy_nodes_count}/${data.load_balancer.total_nodes}</p>
                </div>
                <div class="lb-log">
                    <h4>🖥️ Node Status</h4>
                    ${Object.entries(data.nodes).map(([url, node]) => `
                        <div style="margin: 10px 0; padding: 10px; background: #2a2a2a; border-radius: 5px;">
                            <strong>${node.node_id}</strong> (${url})<br>
                            Status: <span class="status-${node.status}">${node.status}</span><br>
                            Mutex: ${node.mutex_state}<br>
                            Drivers: ${node.drivers_available}/3 available<br>
                            Response: ${node.last_response_time}ms
                        </div>
                    `).join('')}
                </div>
                <button onclick="closeAllModals()" style="margin-top: 15px; width: 100%;">Close</button>
            </div>
        `;
        document.body.appendChild(modal);
        
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                closeAllModals();
            }
        });
    } catch (err) {
        alert('Error loading LB status');
    }
}

// --- Authentication ---
async function logout() {
    await fetch(`${API_BASE_URL}/logout`);
    window.location.href = '/';
}

// --- Initialization ---
document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('statusContainer')) {
        updateDashboard();
        updateEventLogs();
        setInterval(() => {
            updateDashboard();
            updateEventLogs();
        }, 2000); // Update every 2 seconds for real-time feel
    }
});