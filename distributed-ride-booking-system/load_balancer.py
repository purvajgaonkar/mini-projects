from flask import Flask, request, jsonify
import itertools
import requests
import argparse
import threading
import time
from datetime import datetime

app = Flask(__name__)

backends = []
balancer_cycle = None
healthy_backends = set()
request_count = 0
node_stats = {}

def log_lb(message):
    """Load balancer specific logging"""
    entry = f"[{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] [LOAD_BALANCER] {message}"
    print(entry)

def health_check():
    """Periodically check backend health with detailed logging"""
    while True:
        log_lb("🩺 Starting health check cycle...")
        healthy_count = 0
        
        for backend in backends:
            try:
                start_time = time.time()
                res = requests.get(f"{backend}/status", timeout=2)
                response_time = (time.time() - start_time) * 1000
                
                if res.status_code == 200:
                    status_data = res.json()
                    node_id = status_data.get('node_id', 'unknown')
                    
                    if backend not in healthy_backends:
                        log_lb(f"✅ {backend} ({node_id}) is now HEALTHY (response: {response_time:.1f}ms)")
                        healthy_backends.add(backend)
                    else:
                        log_lb(f"💚 {backend} ({node_id}) remains healthy (response: {response_time:.1f}ms)")
                    
                    # Update node statistics
                    node_stats[backend] = {
                        'node_id': node_id,
                        'is_master': status_data.get('is_master', False),
                        'response_time': response_time,
                        'last_seen': datetime.now(),
                        'mutex_state': status_data.get('ricart_agrawala_state', 'unknown'),
                        'drivers_available': status_data.get('drivers_available', 0),
                        'total_rides': status_data.get('total_rides', 0)
                    }
                    healthy_count += 1
                    
                else:
                    if backend in healthy_backends:
                        log_lb(f"❌ {backend} returned error {res.status_code} - marking UNHEALTHY")
                    healthy_backends.discard(backend)
                    
            except Exception as e:
                if backend in healthy_backends:
                    log_lb(f"🚨 {backend} failed health check: {e} - marking UNHEALTHY")
                healthy_backends.discard(backend)
        
        log_lb(f"📊 Health check complete: {healthy_count}/{len(backends)} nodes healthy")
        time.sleep(5)

@app.route("/send_ride", methods=["POST"])
def send_ride():
    if not healthy_backends:
        return jsonify({'error':'No healthy backends available'}), 503
    global balancer_cycle, request_count
    
    request_count += 1
    current_request = request_count
    client_data = request.json
    
    log_lb(f"🎯 INCOMING Request #{current_request} from user {client_data.get('user_id', 'unknown')}")
    
    # Use only healthy backends
    available_backends = [b for b in backends if b in healthy_backends]
    
    if not available_backends:
        log_lb(f"🚨 CRITICAL: No healthy backends available for request #{current_request}")
        return jsonify({"status": "error", "msg": "No healthy backend nodes available."}), 503
    
    # Create new cycle with only healthy backends
    balancer_cycle = itertools.cycle(available_backends)
    selected_backend = next(balancer_cycle)
    
    # Get node info for logging
    node_info = node_stats.get(selected_backend, {})
    node_id = node_info.get('node_id', 'unknown')
    mutex_state = node_info.get('mutex_state', 'unknown')
    drivers_available = node_info.get('drivers_available', 0)
    
    log_lb(f"🔄 Request #{current_request} → Routing to {selected_backend} ({node_id})")
    log_lb(f"   📊 Node state: {mutex_state}, Drivers: {drivers_available}/3 available")
    
    try:
        start_time = time.time()
        log_lb(f"   📤 Sending ride request to {node_id}...")
        
        res = requests.post(f"{selected_backend}/request_ride", json=request.json, timeout=10)
        response_time = (time.time() - start_time) * 1000
        
        result = res.json()
        
        if result.get('status') == 'success':
            log_lb(f"   ✅ SUCCESS: {node_id} processed request #{current_request} in {response_time:.1f}ms")
            log_lb(f"   🚗 Ride created: {result.get('ride', {}).get('id', 'unknown')}")
        else:
            log_lb(f"   ⚠️  PARTIAL: {node_id} returned error: {result.get('message', 'unknown')}")
            
        return jsonify(result)
        
    except requests.RequestException as e:
        log_lb(f"   ❌ FAILED: {node_id} failed for request #{current_request}: {str(e)}")
        healthy_backends.discard(selected_backend)
        return jsonify({"status": "error", "msg": f"Backend {selected_backend} failed: {str(e)}"}), 504

@app.route("/health", methods=["GET"])
def health():
    """Enhanced health endpoint with detailed status"""
    healthy_nodes = []
    for backend in healthy_backends:
        node_info = node_stats.get(backend, {})
        healthy_nodes.append({
            'url': backend,
            'node_id': node_info.get('node_id', 'unknown'),
            'is_master': node_info.get('is_master', False),
            'response_time': node_info.get('response_time', 0),
            'mutex_state': node_info.get('mutex_state', 'unknown'),
            'drivers_available': node_info.get('drivers_available', 0)
        })
    
    return jsonify({
        "status": "healthy",
        "total_backends": len(backends),
        "healthy_backends": len(healthy_backends),
        "total_requests_processed": request_count,
        "healthy_nodes": healthy_nodes,
        "unhealthy_nodes": [b for b in backends if b not in healthy_backends]
    })

@app.route("/lb_status", methods=["GET"])
def lb_status():
    """Load balancer status page for monitoring"""
    status_info = {
        "load_balancer": {
            "status": "running",
            "total_requests": request_count,
            "healthy_nodes_count": len(healthy_backends),
            "total_nodes": len(backends)
        },
        "nodes": {}
    }
    
    for backend in backends:
        node_info = node_stats.get(backend, {})
        status_info["nodes"][backend] = {
            "status": "healthy" if backend in healthy_backends else "unhealthy",
            "node_id": node_info.get('node_id', 'unknown'),
            "is_master": node_info.get('is_master', False),
            "last_response_time": node_info.get('response_time', 0),
            "mutex_state": node_info.get('mutex_state', 'unknown'),
            "drivers_available": node_info.get('drivers_available', 0),
            "total_rides": node_info.get('total_rides', 0),
            "last_seen": node_info.get('last_seen', 'never').strftime('%H:%M:%S') if hasattr(node_info.get('last_seen', 'never'), 'strftime') else 'never'
        }
    
    return jsonify(status_info)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--backends", nargs="+", required=True)
    parser.add_argument("--port", type=int, default=6000)
    args = parser.parse_args()

    backends = args.backends
    healthy_backends = set(backends)
    balancer_cycle = itertools.cycle(backends)
    
    log_lb(f"⚖️ Load Balancer starting on port {args.port}")
    log_lb(f"📡 Managing backends: {backends}")
    
    # Start health check thread
    threading.Thread(target=health_check, daemon=True).start()
    
    log_lb("🚀 Load Balancer ready to accept requests")
    
    app.run(host="0.0.0.0", port=args.port, debug=False)