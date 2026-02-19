from flask import Flask, render_template, jsonify, request, session
import requests
import re
from datetime import datetime
import os
from database import db

app = Flask(__name__)
app.secret_key = os.environ.get('UI_SECRET_KEY','supersecretkey')

# --- Configuration ---
NODE_URLS = [
    "http://127.0.0.1:5001",
    "http://127.0.0.1:5002",
    "http://127.0.0.1:5003",
]
LOAD_BALANCER_URL = "http://127.0.0.1:6000/send_ride"

# --- Enhanced Authentication Routes ---
@app.route("/")
def home():
    if 'user_id' in session:
        return render_template("index.html")
    return render_template("login.html")

@app.route("/signup")
def signup():
    return render_template("signup.html")

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    
    user = db.authenticate_user(username, password)
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        return jsonify({"status": "success", "role": user['role']})
    return jsonify({"status": "error", "message": "Invalid credentials"}), 401

@app.route("/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    email = data.get("email")
    role = data.get("role", "user")
    
    if role not in ['user', 'driver']:
        return jsonify({"status": "error", "message": "Invalid role"}), 400
    
    user_id = db.create_user(username, password, email, role)
    if user_id:
        return jsonify({"status": "success", "message": "Registration successful"})
    return jsonify({"status": "error", "message": "Username or email already exists"}), 400

@app.route("/logout")
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    session.pop('role', None)
    return jsonify({"status": "success"})

# --- Simplified Ride Management ---
@app.route("/book_ride", methods=["POST"])
def book_ride():
    if session.get('role') != 'user':
        return jsonify({"status": "error", "msg": "Only users can book rides"}), 403
    
    try:
        payload = {
            "user_id": session['user_id'],
            "username": session['username']
        }
        res = requests.post(LOAD_BALANCER_URL, json=payload, timeout=10)
        return jsonify(res.json())
    except requests.RequestException as e:
        return jsonify({"status": "error", "msg": str(e)})

# REMOVED: cancel_ride endpoint

@app.route("/accept_ride", methods=["POST"])
def accept_ride():
    if session.get('role') != 'driver':
        return jsonify({"status": "error", "msg": "Only drivers can accept rides"}), 403
    
    ride_id = request.json.get('ride_id')
    driver_id = session['user_id']
    
    for url in NODE_URLS:
        try:
            res = requests.post(f"{url}/accept_ride", 
                               json={"ride_id": ride_id, "driver_id": driver_id}, 
                               timeout=2)
            if res.status_code == 200:
                return jsonify(res.json())
        except:
            continue
    
    return jsonify({"status": "error", "msg": "Could not accept ride"})

# REMOVED: complete_ride endpoint

@app.route("/my_rides")
def get_my_rides():
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 403
    
    user_rides = []
    seen_ride_ids = set()
    
    for url in NODE_URLS:
        try:
            res = requests.get(f"{url}/get_rides", timeout=1)
            if res.status_code == 200:
                rides_data = res.json().get('rides', {})
                for ride_id, ride in rides_data.items():
                    if ride_id in seen_ride_ids:
                        continue
                    seen_ride_ids.add(ride_id)
                    
                    if session['role'] == 'user' and ride.get('user_id') == session['user_id']:
                        ride['id'] = ride_id
                        user_rides.append(ride)
                    elif session['role'] == 'driver':
                        if (ride['status'] == 'PENDING') or (ride.get('driver_id') == session['user_id']):
                            ride['id'] = ride_id
                            user_rides.append(ride)
        except:
            continue
    
    return jsonify({"rides": user_rides})

# --- Admin Functions (Keep same) ---
@app.route('/trigger_deadlock', methods=['POST'])
def trigger_deadlock():
    if session.get('role') != 'admin':
        return jsonify({"status": "error", "msg": "Admin only"}), 403
    
    active_nodes = []
    for url in NODE_URLS:
        try:
            if requests.get(f"{url}/status", timeout=0.5).ok:
                active_nodes.append(url)
        except:
            pass
            
    if len(active_nodes) < 2:
        return jsonify({"status": "error", "msg": "Need at least 2 active nodes."})

    node_A_url, node_B_url = active_nodes[0], active_nodes[1]
    
    try:
        node_A_id = requests.get(f"{node_A_url}/status").json()['node_id']
        node_B_id = requests.get(f"{node_B_url}/status").json()['node_id']
    except:
        return jsonify({"status": "error", "msg": "Could not get node IDs"})

    payload_A = {"node_to_lock": node_B_id, "resource_to_lock": "D1", "resource_to_wait_for": "D2"}
    payload_B = {"node_to_lock": node_A_id, "resource_to_lock": "D2", "resource_to_wait_for": "D1"}
    
    try:
        requests.post(f"{node_A_url}/simulate_deadlock", json=payload_A, timeout=1)
        requests.post(f"{node_B_url}/simulate_deadlock", json=payload_B, timeout=1)
        return jsonify({"status": "success", "msg": "Deadlock simulation triggered."})
    except Exception as e:
        return jsonify({"status": "error", "msg": str(e)})

@app.route('/trigger_resolve_deadlock', methods=['POST'])
def trigger_resolve_deadlock():
    if session.get('role') != 'admin':
        return jsonify({"status": "error", "msg": "Admin only"}), 403
    
    for url in NODE_URLS:
        try: 
            requests.post(f"{url}/resolve_deadlock", timeout=1)
        except: 
            pass
    return jsonify({"status": "success", "msg": "Deadlock resolution sent."})

# --- Dashboard and Logs (Keep same) ---
@app.route("/get_dashboard_data")
def get_dashboard_data():
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 403

    statuses = []
    for url in NODE_URLS:
        try:
            res = requests.get(f"{url}/status", timeout=1)
            data = res.json()
            data["url"] = url
            data["status"] = "active"
            
            try:
                dashboard_res = requests.get(f"{url}/get_dashboard_data", timeout=1)
                dashboard_data = dashboard_res.json()
                data["drivers"] = dashboard_data.get("drivers", {})
                data["rides"] = dashboard_data.get("rides", {})
            except:
                data["drivers"] = {}
                data["rides"] = {}
            
            try:
                deadlock_res = requests.get(f"{url}/deadlock_info", timeout=1)
                data["deadlock_info"] = deadlock_res.json()
            except:
                data["deadlock_info"] = {"locks_held": {}, "waiting_for": {}}
                
            statuses.append(data)
        except requests.RequestException:
            statuses.append({
                "node_id": url.split(':')[-1], 
                "url": url, 
                "status": "down",
                "drivers": {},
                "rides": {},
                "deadlock_info": {"locks_held": {}, "waiting_for": {}}
            })
    
    return jsonify({
        "user": {"username": session.get("username"), "role": session.get("role")},
        "nodes": statuses
    })

@app.route('/logs', methods=['GET'])
def get_aggregated_logs():
    all_logs = []
    for url in NODE_URLS:
        try:
            res = requests.get(f"{url}/logs", timeout=1)
            node_logs = res.json().get("logs", [])
            all_logs.extend(node_logs)
        except Exception as e:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            all_logs.append(f"[{timestamp}] [{url.split(':')[-1]}] UI Gateway failed to fetch logs: {e}")
            
    def get_log_time(log_entry):
        match = re.search(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]", log_entry)
        return datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S") if match else datetime.min

    all_logs.sort(key=get_log_time, reverse=True)
    return jsonify({"logs": all_logs[:100]})

if __name__ == "__main__":
    print("🌐 UI Gateway running on http://127.0.0.1:8000")
    app.run(host="0.0.0.0", port=8000, debug=True)