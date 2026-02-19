from flask import Flask, request, jsonify
import threading
import time
import requests
import random
from datetime import datetime, timedelta
from collections import deque
import json
import argparse

app = Flask(__name__)

# --- Node State & Data Store ---
node_id = None; port = None; peer_nodes = {}; is_master = False; master_node_id = None
lock = threading.Lock()
drivers = {"D1": {"status": "free"}, "D2": {"status": "free"}, "D3": {"status": "free"}}
rides = {} 
vector_clock = {} 

# --- Logging ---
event_logs = deque(maxlen=200)
def log_event(message):
    entry = f"[{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] [{node_id}] {message}"
    print(entry)
    event_logs.appendleft(entry)

# --- Vector Clocks ---
def tick_vector_clock():
    with lock: vector_clock[node_id] += 1
def merge_vector_clocks(received_vc):
    with lock:
        for nid, timestamp in received_vc.items(): vector_clock[nid] = max(vector_clock.get(nid, 0), timestamp)

# --- Ricart-Agrawala State ---
request_queue = []; is_in_cs = False; is_requesting_cs = False; cs_timestamp = None
replies_received = set(); expected_replies_count = 0; cs_lock_event = threading.Event()

# --- State Synchronization ---
def broadcast_state_update():
    tick_vector_clock()
    payload = {"drivers": drivers, "rides": rides, "vector_clock": vector_clock.copy()}
    log_event(f"🔄 Broadcasting full state update")
    for peer_url in peer_nodes.values():
        try: requests.post(f"{peer_url}/update_state", json=payload, timeout=0.5)
        except requests.RequestException: pass

@app.route('/update_state', methods=['POST'])
def update_state():
    global drivers, rides
    data = request.json
    merge_vector_clocks(data.get('vector_clock', {}))
    with lock:
        drivers = data.get('drivers', drivers)
        rides = data.get('rides', rides)
    log_event(f"🔄 State synchronized from broadcast.")
    return jsonify({"status": "ok"})

# --- Algorithm Implementations ---
def run_berkeley_master():
    while True:
        time.sleep(10)
        if not is_master: 
            continue
            
        log_event(f"🕐 Master 👑 Starting Berkeley clock synchronization")
        time_diffs = {}
        successful_nodes = 0
        
        # Get master's current time
        master_time = datetime.now()
        
        # Collect times from all peers
        for peer_id, peer_url in peer_nodes.items():
            if peer_id == node_id: 
                continue
            try:
                res = requests.get(f"{peer_url}/get_time", timeout=2)
                if res.status_code == 200:
                    peer_time_str = res.json()["time"]
                    peer_time = datetime.fromisoformat(peer_time_str)
                    
                    # Calculate difference (peer - master)
                    time_diff = peer_time - master_time
                    time_diffs[peer_id] = time_diff
                    successful_nodes += 1
                    log_event(f"🕐 Node {peer_id} time diff: {time_diff.total_seconds():.2f}s")
                else:
                    log_event(f"❌ Node {peer_id} returned error")
            except Exception as e:
                log_event(f"❌ Failed to get time from {peer_id}: {e}")
        
        # Include master in average calculation
        time_diffs[node_id] = timedelta(0)
        total_nodes = successful_nodes + 1
        
        if total_nodes < 2:
            log_event(f"🕐 Not enough nodes for sync ({total_nodes} nodes)")
            continue
        
        # Calculate average time difference
        total_delta = sum(time_diffs.values(), timedelta(0))
        average_delta = total_delta / total_nodes
        log_event(f"🕐 Average time adjustment: {average_delta.total_seconds():.2f}s")
        
        # Send adjustments to all nodes
        for peer_id, peer_url in peer_nodes.items():
            try:
                if peer_id == node_id:
                    adjustment = -average_delta
                else:
                    peer_diff = time_diffs.get(peer_id, timedelta(0))
                    adjustment = average_delta - peer_diff
                
                adjustment_seconds = adjustment.total_seconds()
                log_event(f"🕐 Sending to {peer_id}: adjust by {adjustment_seconds:.2f}s")
                
                if peer_id != node_id:
                    requests.post(f"{peer_url}/adjust_time", 
                                json={"adjustment": adjustment_seconds}, 
                                timeout=2)
                
            except Exception as e:
                log_event(f"❌ Failed to adjust {peer_id}: {e}")

@app.route('/get_time', methods=['GET'])
def get_time(): 
    current_time = datetime.now()
    log_event(f"🕐 Time request received: {current_time.isoformat()}")
    return jsonify({"time": current_time.isoformat(), "node_id": node_id})

@app.route('/adjust_time', methods=['POST'])
def adjust_time():
    adjustment = request.json.get('adjustment', 0)
    log_event(f"🕐 Clock adjustment received: {adjustment:.2f} seconds")
    return jsonify({"status": "adjusted", "adjustment": adjustment, "node_id": node_id})

# --- Enhanced Ricart-Agrawala Algorithm ---
@app.route('/ra_request', methods=['POST'])
def handle_ra_request():
    data = request.json
    req_node_id = data['node_id']
    req_timestamp = data['timestamp']
    
    log_event(f"📨 RA_REQUEST from {req_node_id} (timestamp: {req_timestamp:.6f})")
    
    with lock:
        # Calculate priority comparison
        my_priority = (cs_timestamp if cs_timestamp else 0, node_id)
        req_priority = (req_timestamp, req_node_id)
        
        should_defer = is_in_cs or (is_requesting_cs and req_priority > my_priority)
        
        if should_defer:
            request_queue.append(req_node_id)
            reason = "in CS" if is_in_cs else f"my TS {cs_timestamp:.6f} < req TS {req_timestamp:.6f}" if cs_timestamp and cs_timestamp < req_timestamp else f"my ID {node_id} < req ID {req_node_id}"
            log_event(f"⏳ DEFER reply to {req_node_id} - {reason}")
        else:
            try:
                requests.post(f"{peer_nodes[req_node_id]}/ra_reply", 
                            json={"node_id": node_id, "timestamp": time.time()}, 
                            timeout=1)
                log_event(f"✅ IMMEDIATE reply to {req_node_id} - my priority higher")
            except Exception as e:
                log_event(f"❌ Failed to reply to {req_node_id}: {e}")
    
    return jsonify({"status": "processed", "deferred": should_defer})

@app.route('/ra_reply', methods=['POST'])
def handle_ra_reply():
    data = request.json
    reply_node_id = data['node_id']
    
    with lock:
        replies_received.add(reply_node_id)
        log_event(f"✅ Received RA reply from {reply_node_id} (have {len(replies_received)}/{expected_replies_count})")
        
        if is_requesting_cs and len(replies_received) >= expected_replies_count:
            log_event(f"🎉 ALL REPLIES RECEIVED! Entering critical section")
            cs_lock_event.set()
    
    return jsonify({"status": "acknowledged"})

# --- Bully Algorithm ---
def check_master_health():
    while True:
        time.sleep(7)
        if is_master or not master_node_id or master_node_id not in peer_nodes: continue
        try: requests.get(f"{peer_nodes[master_node_id]}/status", timeout=4)
        except requests.RequestException:
            log_event(f"🚨 Master {master_node_id} is down! Starting election.")
            run_bully_election()

def run_bully_election():
    higher_nodes = [p_id for p_id in peer_nodes if p_id > node_id]
    if not higher_nodes:
        announce_victory()
        return
    responded = False
    for p_id in higher_nodes:
        try:
            res = requests.get(f"{peer_nodes[p_id]}/election", timeout=2)
            if res.ok: responded = True
        except: pass
    if not responded: announce_victory()

def announce_victory():
    global is_master, master_node_id
    log_event(f"👑 Bully: I have won the election!")
    is_master, master_node_id = True, node_id
    for peer_id, peer_url in peer_nodes.items():
        if peer_id != node_id:
            try: requests.post(f"{peer_url}/announce_master", json={"master_id": node_id}, timeout=1)
            except: pass

@app.route('/election', methods=['GET'])
def handle_election():
    threading.Thread(target=run_bully_election).start()
    return jsonify({"status": "election_started"})

@app.route('/announce_master', methods=['POST'])
def set_master():
    global is_master, master_node_id
    new_master = request.json['master_id']
    master_node_id, is_master = new_master, (node_id == new_master)
    log_event(f"👑 Bully: New master is {master_node_id}.")
    return jsonify({"status": "master updated"})

def run_master_heartbeat():
    while True:
        time.sleep(5)
        if is_master:
            for peer_url in peer_nodes.values():
                try: requests.post(f"{peer_url}/master_heartbeat", json={"master_id": node_id}, timeout=2)
                except: pass

@app.route('/master_heartbeat', methods=['POST'])
def handle_master_heartbeat():
    global is_master, master_node_id
    heartbeat_master_id = request.json.get('master_id')
    if heartbeat_master_id: master_node_id = heartbeat_master_id
    if is_master and heartbeat_master_id > node_id:
        log_event(f"💔 Stepping down. A higher master ({heartbeat_master_id}) is active.")
        is_master = False
    return jsonify({"status": "heartbeat_received"})

# --- Enhanced Ride Management ---
@app.route("/request_ride", methods=["POST"])
def request_ride():
    return book_ride()

@app.route("/book_ride", methods=["POST"])
def book_ride():
    global is_requesting_cs, is_in_cs, cs_timestamp, replies_received, expected_replies_count
    
    log_event(f"🎯 BOOK_RIDE request received from user {request.json.get('user_id')}")
    
    if is_requesting_cs or is_in_cs: 
        log_event(f"🚫 REJECTED - Node busy (requesting: {is_requesting_cs}, in CS: {is_in_cs})")
        return jsonify({"status": "error", "message": "Node is busy processing another request."}), 409
    
    # Phase 1: Request Critical Section
    with lock:
        is_requesting_cs = True
        cs_timestamp = time.time()
        replies_received = set()
        expected_replies_count = 0
        cs_lock_event.clear()
    
    log_event(f"🔒 PHASE 1: Requesting CS (My Timestamp: {cs_timestamp:.6f})")
    
    # Send requests to all peers
    active_peers = 0
    for peer_id, peer_url in peer_nodes.items():
        if peer_id != node_id:
            try:
                log_event(f"   📤 Requesting permission from {peer_id}")
                requests.post(f"{peer_url}/ra_request", 
                            json={"node_id": node_id, "timestamp": cs_timestamp}, 
                            timeout=1)
                expected_replies_count += 1
                active_peers += 1
            except Exception as e:
                log_event(f"   ❌ {peer_id} unreachable")
    
    log_event(f"   📊 Waiting for {expected_replies_count}/{active_peers} peers")
    
    if expected_replies_count == 0:
        log_event(f"🎉 No peers active - entering CS immediately")
        cs_lock_event.set()
    
    # Phase 2: Wait for permissions
    log_event(f"⏳ PHASE 2: Waiting for permissions...")
    lock_acquired = cs_lock_event.wait(timeout=10)
    
    if not lock_acquired:
        is_requesting_cs = False
        log_event(f"⏰ TIMEOUT - Failed to acquire CS lock")
        return jsonify({"status": "error", "message": "Distributed lock timeout - system busy."})
    
    # Phase 3: Enter Critical Section
    log_event(f"🎉 PHASE 3: CS ACQUIRED! Processing ride booking...")
    is_in_cs, is_requesting_cs = True, False
    
    response_data = {}
    try:
        with lock:
            user_data = request.json
            free_drivers = [did for did, d in drivers.items() if d['status'] == 'free']
            log_event(f"   🔍 Checking drivers: {free_drivers}")
            
            if free_drivers:
                ride_id = f"R{int(time.time())}"
                selected_driver = free_drivers[0]
                
                rides[ride_id] = {
                    "id": ride_id,
                    "user_id": user_data.get('user_id'),
                    "username": user_data.get('username', 'unknown'),
                    "driver": selected_driver,
                    "driver_id": None,
                    "status": "PENDING",
                    "created_at": datetime.now().isoformat()
                }
                drivers[selected_driver]['status'] = 'pending_acceptance'
                
                log_event(f"   ✅ CREATED: Ride {ride_id} with driver {selected_driver}")
                log_event(f"   📊 Updated drivers: {drivers}")
                response_data = {"status": "success", "ride": rides[ride_id]}
            else:
                log_event(f"   ❌ NO_DRIVERS: All drivers busy")
                response_data = {"status": "error", "message": "No drivers available"}
                
    except Exception as e:
        log_event(f"💥 ERROR in CS: {e}")
        response_data = {"status": "error", "message": str(e)}
    
    # Phase 4: Release Critical Section
    log_event(f"🔓 PHASE 4: Releasing CS and notifying waiting nodes")
    broadcast_state_update()
    
    is_in_cs = False
    with lock:
        if request_queue:
            log_event(f"   📤 Notifying {len(request_queue)} waiting nodes: {request_queue}")
            notified_count = 0
            for req_node_id in request_queue:
                try:
                    requests.post(f"{peer_nodes[req_node_id]}/ra_reply", 
                                json={"node_id": node_id}, 
                                timeout=1)
                    notified_count += 1
                    log_event(f"   ✅ Notified {req_node_id}")
                except Exception as e:
                    log_event(f"   ❌ Failed to notify {req_node_id}: {e}")
            log_event(f"   📊 Successfully notified {notified_count}/{len(request_queue)} nodes")
        else:
            log_event(f"   ✅ No nodes waiting in queue")
        request_queue.clear()
    
    log_event(f"🎊 BOOK_RIDE process completed")
    return jsonify(response_data)

@app.route("/accept_ride", methods=["POST"])
def accept_ride():
    data = request.json
    ride_id = data.get('ride_id')
    driver_id = data.get('driver_id')
    
    log_event(f"🎯 ACCEPT_RIDE request: ride={ride_id}, driver={driver_id}")
    
    with lock:
        ride = rides.get(ride_id)
        if ride and ride['status'] == 'PENDING':
            ride['status'] = 'ACCEPTED'
            ride['driver_id'] = driver_id
            ride['accepted_at'] = datetime.now().isoformat()
            drivers[ride['driver']]['status'] = 'busy'
            
            log_event(f"✅ Driver {driver_id} accepted ride {ride_id}")
            log_event(f"📊 Driver {ride['driver']} status: busy")
            broadcast_state_update()
            
            return jsonify({"status": "success", "message": "Ride accepted"})
        else:
            status = ride.get('status') if ride else 'NOT_FOUND'
            log_event(f"❌ Cannot accept ride {ride_id}. Status: {status}")
    
    return jsonify({"status": "error", "message": "Ride not available for acceptance"})

# --- Enhanced Status Endpoint ---
@app.route('/status')
def status(): 
    current_time = datetime.now().strftime('%H:%M:%S.%f')[:-3]  # Include milliseconds
    
    # Enhanced mutex state detection
    if is_in_cs: 
        state = "In Critical Section 🚨"
        state_details = f"Processing ride booking in CS"
    elif is_requesting_cs: 
        replies_info = f"{len(replies_received)}/{expected_replies_count}"
        state = f"Requesting CS ⏳ (Replies: {replies_info})"
        state_details = f"Waiting for permissions from peers"
    else:
        state = "Idle ✅"
        state_details = "Ready for requests"
    
    # Get pending requests info
    pending_requests = []
    for req_node_id in request_queue:
        pending_requests.append(f"Node {req_node_id}")
    
    # Count available drivers
    available_drivers = len([d for d in drivers.values() if d['status'] == 'free'])
    
    return jsonify({
        "node_id": node_id, 
        "is_master": is_master,
        "current_time": current_time,
        "ricart_agrawala_state": state,
        "state_details": state_details,
        "request_queue": pending_requests,
        "request_queue_size": len(request_queue),
        "replies_received": list(replies_received),
        "expected_replies": expected_replies_count,
        "cs_timestamp": cs_timestamp,
        "is_requesting_cs": is_requesting_cs,
        "is_in_cs": is_in_cs,
        "vector_clock": vector_clock,
        "drivers_available": available_drivers,
        "total_rides": len(rides),
        "drivers": drivers
    })

@app.route("/get_rides", methods=["GET"])
def get_all_rides():
    return jsonify({"rides": rides})

@app.route('/get_dashboard_data')
def get_dashboard_data(): 
    return jsonify({"drivers": drivers, "rides": rides})

@app.route('/logs', methods=['GET'])
def get_logs(): 
    return jsonify({"logs": list(event_logs)})

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--id", type=str, required=True)
    parser.add_argument("--peers", nargs="*", default=[])
    args = parser.parse_args()
    
    port, node_id = args.port, args.id
    all_node_ids = sorted([p.split(':')[0] for p in args.peers] + [node_id])
    vector_clock.update({nid: 0 for nid in all_node_ids})
    
    for peer_str in args.peers:
        p_id, p_port = peer_str.split(':')
        peer_nodes[p_id] = f"http://127.0.0.1:{p_port}"
    
    master_node_id = max(all_node_ids)
    is_master = (node_id == master_node_id)
    
    log_event(f"🚗 Node service starting. Is Master: {is_master}. Initial VC: {vector_clock}")
    
    threading.Thread(target=run_berkeley_master, daemon=True).start()
    threading.Thread(target=check_master_health, daemon=True).start()
    if is_master: 
        threading.Thread(target=run_master_heartbeat, daemon=True).start()
    
    app.run(host="0.0.0.0", port=port, threaded=True, debug=False)