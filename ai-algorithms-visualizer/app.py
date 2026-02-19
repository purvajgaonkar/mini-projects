from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import heapq
from collections import deque

app = Flask(__name__)
CORS(app)  # ✅ Enables CORS for all routes (fixes blocked requests)

# ===============================
# 🔹 ALGORITHM IMPLEMENTATIONS
# ===============================

def bfs_animated(graph, start, goal):
    frames = []
    visited = set()
    queue = deque([(start, [start])])
    frames.append({"current": None, "frontier": [start], "visited": [], "path": [], "text": "Starting BFS."})

    while queue:
        node, path = queue.popleft()
        if node in visited:
            continue
        visited.add(node)
        frames.append({
            "current": node,
            "frontier": [n for n, _ in queue],
            "visited": list(visited),
            "path": path,
            "text": f"Visiting {node}."
        })
        if node == goal:
            frames.append({
                "current": node, "frontier": [],
                "visited": list(visited), "path": path,
                "text": f"Goal {goal} reached!"
            })
            return frames
        for neighbor, cost in graph.get(node, []):
            if neighbor not in visited and all(neighbor != n for n, _ in queue):
                queue.append((neighbor, path + [neighbor]))
        frames.append({
            "current": node,
            "frontier": [n for n, _ in queue],
            "visited": list(visited),
            "path": path,
            "text": f"Adding neighbors of {node}."
        })
    frames.append({"text": f"Goal {goal} not found."})
    return frames


def dfs_animated(graph, start, goal):
    frames = []
    visited = set()
    stack = [(start, [start])]
    frames.append({"current": None, "frontier": [start], "visited": [], "path": [], "text": "Starting DFS."})

    while stack:
        node, path = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        frames.append({
            "current": node,
            "frontier": [n for n, _ in stack],
            "visited": list(visited),
            "path": path,
            "text": f"Visiting {node}."
        })
        if node == goal:
            frames.append({
                "current": node, "frontier": [],
                "visited": list(visited), "path": path,
                "text": f"Goal {goal} reached!"
            })
            return frames
        for neighbor, cost in reversed(graph.get(node, [])):
            if neighbor not in visited:
                stack.append((neighbor, path + [neighbor]))
        frames.append({
            "current": node,
            "frontier": [n for n, _ in stack],
            "visited": list(visited),
            "path": path,
            "text": f"Adding neighbors of {node}."
        })
    frames.append({"text": f"Goal {goal} not found."})
    return frames


def astar_animated(graph, start, goal):
    def heuristic(a, b):
        # A simple heuristic for alphabetical nodes
        return abs(ord(a) - ord(b))

    frames = []
    visited = set()
    # Priority queue: (f_score, counter, node, path)
    pq = [(heuristic(start, goal), 0, start, [start])]
    g_scores = {node: float('inf') for node in graph}
    g_scores[start] = 0
    counter = 1 # for tie-breaking
    frames.append({"current": None, "frontier": [start], "visited": [], "path": [], "text": "Starting A* Search."})

    while pq:
        _, _, node, path = heapq.heappop(pq)
        if node in visited:
            continue
        visited.add(node)

        # Get scores for display
        g_val = g_scores.get(node, 0)
        h_val = heuristic(node, goal)
        f_val = g_val + h_val

        frames.append({
            "current": node,
            "frontier": [n for _, _, n, _ in pq],
            "visited": list(visited),
            "path": path,
            "text": f"Visiting {node} (g={g_val}, h={h_val}, f={f_val})" # ✨ CHANGED
        })
        if node == goal:
            frames.append({
                "current": node, "frontier": [],
                "visited": list(visited), "path": path,
                "text": f"Goal {goal} reached! Path cost: {g_val}" # ✨ CHANGED
            })
            return frames
            
        for neighbor, cost in graph.get(node, []):
            tentative_g = g_scores[node] + cost
            if tentative_g < g_scores.get(neighbor, float('inf')):
                g_scores[neighbor] = tentative_g
                f_score = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(pq, (f_score, counter, neighbor, path + [neighbor]))
                counter += 1
        frames.append({
            "current": node,
            "frontier": [n for _, _, n, _ in pq],
            "visited": list(visited),
            "path": path,
            "text": f"Updating neighbors of {node}."
        })
    frames.append({"text": f"Goal {goal} not found."})
    return frames


def iddfs_animated(graph, start, goal, max_depth=10):
    frames = []
    for depth in range(max_depth):
        frames.append({"text": f"Depth Limit = {depth}"})
        visited = set()
        stack = [(start, [start])]
        # Use a separate visited set for each depth iteration to allow revisiting nodes
        iter_visited = set()

        while stack:
            node, path = stack.pop()

            if node in iter_visited and all(p_node != node for p_node in path[:-1]):
                 continue
            iter_visited.add(node)

            frames.append({
                "current": node,
                "frontier": [n for n, _ in stack],
                "visited": list(iter_visited),
                "path": path,
                "text": f"Exploring {node} (depth {len(path)-1})."
            })
            if node == goal:
                frames.append({
                    "current": node, "frontier": [],
                    "visited": list(iter_visited), "path": path,
                    "text": f"Goal found at depth {depth}!"
                })
                return frames
            if len(path) - 1 < depth:
                for neighbor, cost in reversed(graph.get(node, [])):
                    stack.append((neighbor, path + [neighbor]))

    frames.append({"text": f"Goal {goal} not found within depth limit."})
    return frames


ALGO_MAP = {
    "bfs": bfs_animated,
    "dfs": dfs_animated,
    "astar": astar_animated,
    "iddfs": iddfs_animated
}

# ===============================
# 🔹 ROUTES
# ===============================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/run-simulation', methods=['POST'])
def run_simulation():
    data = request.json
    algo_func = ALGO_MAP.get(data.get("algorithm"))
    if not algo_func:
        return jsonify({"error": "Algorithm not found"}), 404
    frames = algo_func(data.get("graph"), data.get("start"), data.get("goal"))
    return jsonify(frames)

@app.route('/api/run-comparison', methods=['POST'])
def run_comparison():
    data = request.json
    results = {}
    for algo_key, algo_func in ALGO_MAP.items():
        results[algo_key] = algo_func(data.get("graph"), data.get("start"), data.get("goal"))
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True, port=5000)