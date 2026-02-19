// script.js — Clean and Fixed

const API_URL = "http://127.0.0.1:5000";
const animationTimeouts = {};
let graphData = {};

// ---------------------------------------
// 🧠 Helper: Status Messages + Fetch
// ---------------------------------------

function showMessage(message, isError = false) {
    const msg = document.getElementById("status-message");
    if (!msg) return;
    msg.textContent = message;
    msg.className = `text-sm text-center font-semibold h-5 ${
        isError ? "text-red-400" : "text-green-400"
    }`;
}

async function fetchAPI(endpoint, data) {
    try {
        const response = await fetch(`${API_URL}${endpoint}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data),
        });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return await response.json();
    } catch (err) {
        console.error(`❌ Fetch Error (${endpoint}):`, err);
        showMessage("Failed to connect to backend.", true);
        return null;
    }
}

// ---------------------------------------
// 🎛 Graph Controls
// ---------------------------------------

function addEdge() {
    const src = document.getElementById("source-node-input").value.trim().toUpperCase();
    const tgt = document.getElementById("target-node-input").value.trim().toUpperCase();
    const w = parseInt(document.getElementById("weight-input").value, 10);

    if (!src || !tgt || isNaN(w)) {
        showMessage("Source, Target, and Weight required.", true);
        return;
    }

    if (!graphData[src]) graphData[src] = [];
    if (!graphData[tgt]) graphData[tgt] = [];

    if (graphData[src].some(e => e[0] === tgt)) {
        showMessage(`Edge ${src} → ${tgt} exists.`, true);
        return;
    }

    graphData[src].push([tgt, w]);
    updateEdgeList();
    showMessage(`Added edge ${src} → ${tgt}`, false);

    document.getElementById("source-node-input").value = "";
    document.getElementById("target-node-input").value = "";
    document.getElementById("weight-input").value = "1";
}

function deleteEdge(src, tgt) {
    if (graphData[src]) {
        graphData[src] = graphData[src].filter(e => e[0] !== tgt);
        updateEdgeList();
        showMessage(`Deleted ${src} → ${tgt}`, false);
    }
}

function clearGraph() {
    graphData = {};
    updateEdgeList();
    showMessage("Graph cleared.", false);
}

function updateEdgeList() {
    const list = document.getElementById("edge-list");
    list.innerHTML = "";

    const edges = [];
    for (const s in graphData) {
        for (const [t, w] of graphData[s]) edges.push({ s, t, w });
    }

    if (edges.length === 0) {
        list.innerHTML = '<li class="text-gray-400 text-center">Graph empty.</li>';
        return;
    }

    edges.forEach(({ s, t, w }) => {
        const li = document.createElement("li");
        li.className = "flex justify-between bg-[#21262d] text-sm p-2 rounded-md";
        li.innerHTML = `<span>${s} → ${t} (w:${w})</span>
        <button class="text-red-400 font-bold" onclick="deleteEdge('${s}','${t}')">×</button>`;
        list.appendChild(li);
    });
}

// ---------------------------------------
// 🧩 Simulation + Comparison
// ---------------------------------------

function getUserInput() {
    const start = document.getElementById("start-node").value.trim().toUpperCase();
    const goal = document.getElementById("goal-node").value.trim().toUpperCase();

    if (Object.keys(graphData).length === 0) {
        showMessage("Graph is empty.", true);
        return null;
    }
    if (!graphData[start] || !graphData[goal]) {
        showMessage("Start/Goal node missing in graph.", true);
        return null;
    }
    return { graph: graphData, start, goal };
}

async function runSimulation() {
    const input = getUserInput();
    if (!input) return;

    const algo = document.getElementById("algo-select").value;
    const btn = document.getElementById("run-visualize-btn");
    btn.disabled = true;
    btn.textContent = "Running...";

    const frames = await fetchAPI("/api/run-simulation", { ...input, algorithm: algo });
    if (frames) visualize(input.graph, input.start, frames, "#simulation-graph", "#simulation-text", "sim");
    btn.disabled = false;
    btn.textContent = "Visualize Algorithm";
}

async function runComparison() {
    const input = getUserInput();
    if (!input) return;

    const btn = document.getElementById("run-compare-btn");
    btn.disabled = true;
    btn.textContent = "Running...";

    const results = await fetchAPI("/api/run-comparison", input);
    if (results) {
        for (const algo in results) {
            visualize(input.graph, input.start, results[algo], `#compare-graph-${algo}`, `#compare-text-${algo}`, algo);
        }
    }

    btn.disabled = false;
    btn.textContent = "Run Full Comparison";
}

// ---------------------------------------
// 🧮 Visualization (D3.js)
// ---------------------------------------

function adjListToHierarchy(graph, start) {
    if (!graph[start]) return { id: start, children: [] };
    const root = { id: start, children: [] };
    const queue = [root];
    const visited = new Set([start]);

    while (queue.length) {
        const node = queue.shift();
        for (const [n, w] of graph[node.id] || []) {
            if (!visited.has(n)) {
                visited.add(n);
                const child = { id: n, children: [] };
                node.children.push(child);
                queue.push(child);
            }
        }
    }
    return root;
}

function visualize(graph, start, frames, containerSel, textSel, key) {
    const container = d3.select(containerSel);
    container.html("");
    if (!container.node()) return;

    // Clear any previous animations for this key
    if (animationTimeouts[key]) {
        clearTimeout(animationTimeouts[key]);
    }

    const width = container.node().clientWidth;
    const height = container.node().clientHeight;

    const svg = container
        .append("svg")
        .attr("width", width)
        .attr("height", height)
        .append("g")
        .attr("transform", "translate(20,20)");

    const layout = d3.tree().size([width - 40, height - 40]);
    const root = d3.hierarchy(adjListToHierarchy(graph, start));
    layout(root);

    // ✨ CHANGED: Using a custom path generator for slightly curved lines
    // This function creates a Bézier curve. A curveFactor of 0 is a straight line,
    // while 0.5 is a full S-curve. We use a small value for a gentle curve.
    function generateSlightlyCurvedPath(d) {
        const curveFactor = 0.2;
        const startX = d.source.x;
        const startY = d.source.y;
        const endX = d.target.x;
        const endY = d.target.y;
        
        const ctrlPointY1 = startY + (endY - startY) * curveFactor;
        const ctrlPointY2 = endY - (endY - startY) * curveFactor;

        return `M${startX},${startY} C${startX},${ctrlPointY1} ${endX},${ctrlPointY2} ${endX},${endY}`;
    }

    svg.append("g")
        .selectAll("path")
        .data(root.links())
        .join("path")
        .attr("d", generateSlightlyCurvedPath)
        .attr("fill", "none")
        .attr("stroke", "#30363d")
        .attr("stroke-width", 2);

    const nodes = svg
        .append("g")
        .selectAll("g")
        .data(root.descendants())
        .join("g")
        .attr("transform", d => `translate(${d.x},${d.y})`);

    nodes.append("circle").attr("r", 20).attr("fill", "#21262d");
    nodes.append("text").text(d => d.data.id).attr("dy", "0.3em");

    animateFrames(frames, nodes, textSel, key);
}

function animateFrames(frames, nodes, textSel, key) {
    let i = 0;
    const text = d3.select(textSel);

    function next() {
        if (i >= frames.length) return;
        const f = frames[i];
        text.text(f.text || "");
        nodes.select("circle")
            .transition()
            .duration(400)
            .attr("fill", d => {
                const id = d.data.id;
                if (f.path?.includes(id)) return "#2ea043"; // Path color
                if (f.current === id) return "#f8e71c";     // Current node color
                if (f.visited?.includes(id)) return "#79b8ff"; // Visited color
                if (f.frontier?.includes(id)) return "#58a6ff"; // Frontier color
                return "#21262d";                           // Default color
            })
            .attr("r", d => (f.current === d.data.id ? 25 : 20));
        i++;
        animationTimeouts[key] = setTimeout(next, 700);
    }
    next();
}

// ---------------------------------------
// 🚀 Initialize
// ---------------------------------------

document.addEventListener("DOMContentLoaded", () => {
    console.log("App initialized.");
    // Pre-populate with a default graph for demonstration
    graphData = { A: [["B", 1], ["C", 4]], B: [["D", 2], ["E", 5]], C: [["F", 3]], D: [], E: [["F", 1]], F: [] };
    updateEdgeList();

    document.getElementById("add-edge-btn").addEventListener("click", addEdge);
    document.getElementById("clear-graph-btn").addEventListener("click", clearGraph);
});