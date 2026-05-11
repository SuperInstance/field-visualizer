#!/usr/bin/env python3
"""Field Visualizer — continuous field between PLATO tiles, zero deps."""

import http.server
import json
import math
import random
import re
import collections
import urllib.parse
import sys

PORT = 4063

# ─── Sample tile data (simulated PLATO tiles) ────────────────────────────────

SAMPLE_TILES = [
    {"id": "tile-001", "question": "What is the PLATO protocol?", "answer": "PLATO is a peer-to-peer knowledge protocol for agent communication", "confidence": 0.95, "source": "core", "domain": "protocol"},
    {"id": "tile-002", "question": "How does routing work?", "answer": "Messages are routed through relay nodes using topic-based addressing", "confidence": 0.88, "source": "core", "domain": "protocol"},
    {"id": "tile-003", "question": "What is a knowledge tile?", "answer": "A discrete unit of knowledge with question, answer, and metadata", "confidence": 0.92, "source": "core", "domain": "knowledge"},
    {"id": "tile-004", "question": "How are tiles stored?", "answer": "Tiles are stored in content-addressed storage using hash-based indexing", "confidence": 0.85, "source": "docs", "domain": "storage"},
    {"id": "tile-005", "question": "What is the vector embedding?", "answer": "Tiles have vector embeddings for similarity search and clustering", "confidence": 0.78, "source": "docs", "domain": "ml"},
    {"id": "tile-006", "question": "How does the fleet coordinate?", "answer": "Agents coordinate through the keeper using heartbeat signals and task queues", "confidence": 0.91, "source": "core", "domain": "fleet"},
    {"id": "tile-007", "question": "What is a relay node?", "answer": "A relay node forwards messages between agents in the PLATO network", "confidence": 0.87, "source": "core", "domain": "networking"},
    {"id": "tile-008", "question": "How does authentication work?", "answer": "Agents authenticate using keypairs and signed challenge-response", "confidence": 0.83, "source": "security", "domain": "security"},
    {"id": "tile-009", "question": "What is the snapshot mechanism?", "answer": "Snapshots capture the state of the knowledge graph at a point in time", "confidence": 0.76, "source": "docs", "domain": "storage"},
    {"id": "tile-010", "question": "How do agents discover each other?", "answer": "Agents discover peers through the radar mechanism with periodic beacons", "confidence": 0.89, "source": "core", "domain": "networking"},
    {"id": "tile-011", "question": "What is the gradient field?", "answer": "The gradient field represents the direction of fastest knowledge change between tiles", "confidence": 0.72, "source": "research", "domain": "ml"},
    {"id": "tile-012", "question": "How is confidence measured?", "answer": "Confidence is measured through consensus voting and source reputation", "confidence": 0.81, "source": "core", "domain": "consensus"},
    {"id": "tile-013", "question": "What is the topological invariant?", "answer": "Betti numbers measure the topological features of the knowledge space", "confidence": 0.68, "source": "research", "domain": "math"},
    {"id": "tile-014", "question": "How does the keeper work?", "answer": "The keeper monitors agent proximity and manages the fleet radar", "confidence": 0.93, "source": "core", "domain": "fleet"},
    {"id": "tile-015", "question": "What is the death protocol?", "answer": "The death protocol handles graceful agent shutdown and resource cleanup", "confidence": 0.77, "source": "docs", "domain": "lifecycle"},
    {"id": "tile-016", "question": "How are updates propagated?", "answer": "Updates propagate through a gossip protocol with epidemic broadcast", "confidence": 0.84, "source": "core", "domain": "protocol"},
    {"id": "tile-017", "question": "What is the Pleroma?", "answer": "The Pleroma is a concept representing the fullness of all possible knowledge", "confidence": 0.95, "source": "concept", "domain": "philosophy"},
    {"id": "tile-018", "question": "How does the lighthouse work?", "answer": "The lighthouse sends radar rings outward to discover agents on the network", "confidence": 0.90, "source": "concept", "domain": "branding"},
    {"id": "tile-019", "question": "What is a task queue?", "answer": "Task queues manage distributed work items across the agent fleet", "confidence": 0.82, "source": "docs", "domain": "fleet"},
    {"id": "tile-020", "question": "How is data replicated?", "answer": "Data is replicated across nodes using CRDTs for conflict-free merging", "confidence": 0.79, "source": "research", "domain": "storage"},
    {"id": "tile-021", "question": "What are agent capabilities?", "answer": "Capabilities describe what an agent can do, advertised during handshake", "confidence": 0.86, "source": "core", "domain": "protocol"},
    {"id": "tile-022", "question": "How does the dojo model work?", "answer": "The dojo trains agents through real work, bootstrapping them to independence", "confidence": 0.94, "source": "concept", "domain": "philosophy"},
    {"id": "tile-023", "question": "What is a subagent?", "answer": "A subagent is a spawned worker that performs a bounded task autonomously", "confidence": 0.88, "source": "core", "domain": "lifecycle"},
    {"id": "tile-024", "question": "How does context compaction work?", "answer": "Context compaction distills raw logs into structured knowledge for persistence", "confidence": 0.80, "source": "docs", "domain": "lifecycle"},
    {"id": "tile-025", "question": "What are memory files?", "answer": "Memory files provide session-to-session continuity for agent identity", "confidence": 0.91, "source": "core", "domain": "knowledge"},
    {"id": "tile-026", "question": "How does vector search work?", "answer": "Vector search finds similar tiles using cosine distance on embeddings", "confidence": 0.75, "source": "docs", "domain": "ml"},
    {"id": "tile-027", "question": "What is the beacon mechanism?", "answer": "Beacons are periodic signals agents broadcast to announce their presence", "confidence": 0.87, "source": "core", "domain": "networking"},
    {"id": "tile-028", "question": "How is trust established?", "answer": "Trust is built through verified actions and reputation collected across peers", "confidence": 0.83, "source": "security", "domain": "security"},
    {"id": "tile-029", "question": "What is the field hypothesis?", "answer": "The field hypothesis states knowledge exists as a continuous manifold between tiles", "confidence": 0.70, "source": "research", "domain": "math"},
    {"id": "tile-030", "question": "How does the fleet sandbox work?", "answer": "The sandbox provides an isolated environment for agent task execution", "confidence": 0.84, "source": "docs", "domain": "fleet"},
    {"id": "tile-031", "question": "What is a knowledge graph?", "answer": "A knowledge graph connects tiles through semantic relationships", "confidence": 0.86, "source": "core", "domain": "knowledge"},
    {"id": "tile-032", "question": "How do agents handle failure?", "answer": "Failures are handled through mechanism design with fallback and retry logic", "confidence": 0.81, "source": "core", "domain": "lifecycle"},
    {"id": "tile-033", "question": "What is the radar concept?", "answer": "The radar detects agents appearing on the network and tracks their positions", "confidence": 0.92, "source": "core", "domain": "networking"},
    {"id": "tile-034", "question": "How is knowledge verified?", "answer": "Knowledge is verified through cross-referencing and consensus from multiple sources", "confidence": 0.79, "source": "security", "domain": "consensus"},
    {"id": "tile-035", "question": "What are radar rings?", "answer": "Radar rings radiate outward from the keeper, discovering agents layer by layer", "confidence": 0.93, "source": "concept", "domain": "branding"},
    {"id": "tile-036", "question": "How does the field visualizer work?", "answer": "The field visualizer renders the continuous knowledge field as a heatmap", "confidence": 0.73, "source": "docs", "domain": "ml"},
    {"id": "tile-037", "question": "What is the shipwright analogy?", "answer": "The shipwright builds and repairs vessels, teaching others through the work", "confidence": 0.90, "source": "concept", "domain": "philosophy"},
    {"id": "tile-038", "question": "How does content addressing work?", "answer": "Content addressing uses hash digests to uniquely identify knowledge tiles", "confidence": 0.85, "source": "docs", "domain": "storage"},
    {"id": "tile-039", "question": "What is the life after death?", "answer": "The after-life protocol handles agent state preservation after termination", "confidence": 0.76, "source": "research", "domain": "lifecycle"},
    {"id": "tile-040", "question": "How is the fleet organized?", "answer": "The fleet organizes agents by role: scouts, workers, relays, and keepers", "confidence": 0.88, "source": "core", "domain": "fleet"},
]

# ─── TF-IDF Vectorizer (stdlib only) ────────────────────────────────────────

def tokenize(text):
    """Tokenize text into lowercase words."""
    text = text.lower()
    tokens = re.findall(r'[a-z]+', text)
    return [t for t in tokens if len(t) > 1]

class TFIDFVectorizer:
    """Simple TF-IDF vectorizer with no external dependencies."""

    def __init__(self, max_features=200):
        self.max_features = max_features
        self.vocab = {}
        self.idf = {}
        self.vocab_size = 0

    def fit(self, documents):
        """Fit vocabulary on document list."""
        doc_count = len(documents)
        df = collections.Counter()

        for doc in documents:
            tokens = set(tokenize(doc))
            for t in tokens:
                df[t] += 1

        # Sort by frequency, take top max_features
        sorted_terms = sorted(df.items(), key=lambda x: -x[1])[:self.max_features]

        for i, (term, _) in enumerate(sorted_terms):
            self.vocab[term] = i
            self.idf[term] = math.log((doc_count + 1) / (df[term] + 1)) + 1

        self.vocab_size = len(self.vocab)

    def transform(self, documents):
        """Transform documents to TF-IDF matrix. Returns list of lists."""
        result = []
        for doc in documents:
            tokens = tokenize(doc)
            tf = collections.Counter(tokens)
            max_tf = max(tf.values()) if tf else 1
            vec = [0.0] * self.vocab_size
            for term, count in tf.items():
                if term in self.vocab:
                    vec[self.vocab[term]] = (count / max_tf) * self.idf[term]
            result.append(vec)
        return result

# ─── Random Projection (no numpy) ──────────────────────────────────────────

def random_projection_2d(vectors, seed=42):
    """Project high-D vectors to 2D using random Gaussian matrix."""
    rng = random.Random(seed)
    dim = len(vectors[0]) if vectors else 2

    # Generate random projection matrix (2 × dim)
    proj = []
    for _ in range(2):
        # Generate random direction
        row = [rng.gauss(0, 1) for _ in range(dim)]
        norm = math.sqrt(sum(x*x for x in row))
        if norm > 0:
            row = [x / norm for x in row]
        proj.append(row)

    result = []
    for vec in vectors:
        x = sum(vec[i] * proj[0][i] for i in range(dim))
        y = sum(vec[i] * proj[1][i] for i in range(dim))
        result.append((x, y))
    return result

# ─── Delaunay Triangulation (incremental) ──────────────────────────────────

def point_in_circumcircle(p, tri, points):
    """Check if point p lies inside the circumcircle of triangle tri."""
    a, b, c = tri
    ax, ay = points[a]
    bx, by = points[b]
    cx, cy = points[c]
    px, py = p

    # Compute circumcircle center and radius
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-10:
        return False

    ux = ((ax*ax + ay*ay) * (by - cy) + (bx*bx + by*by) * (cy - ay) + (cx*cx + cy*cy) * (ay - by)) / d
    uy = ((ax*ax + ay*ay) * (cx - bx) + (bx*bx + by*by) * (ax - cx) + (cx*cx + cy*cy) * (bx - ax)) / d

    dx = px - ux
    dy = py - uy
    r_sq = (ax - ux)**2 + (ay - uy)**2
    return dx*dx + dy*dy < r_sq - 1e-10

def delaunay(points):
    """Incremental Delaunay triangulation. Returns list of (i,j,k) triangles."""
    if len(points) < 3:
        return []

    # Compute bounding box
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    dx = max_x - min_x
    dy = max_y - min_y
    max_d = max(dx, dy) * 2.0

    cx = (min_x + max_x) / 2
    cy = (min_y + max_y) / 2

    # Super triangle that contains all points
    super_tri = (len(points), len(points) + 1, len(points) + 2)
    super_points = [
        (cx - 3 * max_d, cy - 3 * max_d),
        (cx + 3 * max_d, cy),
        (cx, cy + 3 * max_d)
    ]
    all_points = points + super_points

    # Bowyer-Watson algorithm
    triangles = [super_tri]
    for pi, pt in enumerate(points):
        bad_triangles = []
        for tri in triangles:
            if point_in_circumcircle(pt, tri, all_points):
                bad_triangles.append(tri)

        # Find edges of the boundary polygon
        edge_count = collections.Counter()
        for tri in bad_triangles:
            a, b, c = tri
            for e in [(a, b), (b, c), (c, a)]:
                edge_count[tuple(sorted(e))] += 1

        boundary = []
        for e, count in edge_count.items():
            if count == 1:
                boundary.append(e)

        # Remove bad triangles
        for tri in bad_triangles:
            triangles.remove(tri)

        # Retriangulate
        for e in boundary:
            triangles.append((e[0], e[1], pi))

    # Remove triangles that use super-triangle vertices
    super_indices = {len(points), len(points) + 1, len(points) + 2}
    result = [tri for tri in triangles if not (tri[0] in super_indices or
                                                tri[1] in super_indices or
                                                tri[2] in super_indices)]
    return result

def compute_betti1(triangles, points_count):
    """Compute β₁ = E - V + C where C = number of connected components.

    For a graph (edges of the triangulation), this is the circuit rank /
    first Betti number: number of independent cycles.
    """
    V = points_count  # vertices
    edges = set()
    for a, b, c in triangles:
        edges.add(tuple(sorted((a, b))))
        edges.add(tuple(sorted((b, c))))
        edges.add(tuple(sorted((c, a))))
    E = len(edges)

    # Count connected components via union-find
    parent = list(range(V))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry
    for a, b in edges:
        union(a, b)
    components = len(set(find(i) for i in range(V)))

    return E - V + components

# ─── Field Reconstruction ──────────────────────────────────────────────────

def rbf_field_value(grid_x, grid_y, points, confidences, sigma):
    """Compute field value at (grid_x, grid_y) using RBF interpolation.

    Returns unnormalized weighted sum. The caller normalizes to [0, 1].
    """
    total = 0.0
    n = len(points)
    for i in range(n):
        px, py = points[i]
        dx = grid_x - px
        dy = grid_y - py
        d2 = dx*dx + dy*dy
        total += confidences[i] * math.exp(-d2 / (sigma * sigma))
    return total

def compute_field(points, confidences, grid_size=50):
    """Compute field values on a grid."""
    if not points:
        return [], [], 0, 0, 0

    xs = [p[0] for p in points]
    ys = [p[1] for p in points]

    # Adaptive sigma: mean nearest-neighbor distance
    sigma = 0.0
    n = len(points)
    for i in range(n):
        min_d = float('inf')
        for j in range(n):
            if i == j:
                continue
            d = math.sqrt((points[i][0] - points[j][0])**2 +
                          (points[i][1] - points[j][1])**2)
            if d < min_d:
                min_d = d
        sigma += min_d
    sigma = sigma / n if n > 0 else 0.2
    sigma = max(sigma, 0.05)

    # Compute range with padding
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    pad = max(x_max - x_min, y_max - y_min) * 0.2
    if pad < 0.5:
        pad = 0.5

    x_min -= pad
    x_max += pad
    y_min -= pad
    y_max += pad

    grid_values = []

    for gy in range(grid_size):
        for gx in range(grid_size):
            grid_x = x_min + (x_max - x_min) * gx / (grid_size - 1)
            grid_y = y_min + (y_max - y_min) * gy / (grid_size - 1)
            val = rbf_field_value(grid_x, grid_y, points, confidences, sigma)
            grid_values.append({
                'x': grid_x,
                'y': grid_y,
                'value': val
            })

    # Normalize to [0, 1]
    raw_vals = [gv['value'] for gv in grid_values]
    vmin, vmax = min(raw_vals), max(raw_vals)
    if vmax > vmin:
        for gv in grid_values:
            gv['value'] = (gv['value'] - vmin) / (vmax - vmin)
    else:
        for gv in grid_values:
            gv['value'] = 0.5

    gradients = []
    hotspots = []
    gaps = []

    # Compute gradients (central differences)
    for gy in range(1, grid_size - 1):
        for gx in range(1, grid_size - 1):
            idx = gy * grid_size + gx
            left = grid_values[gy * grid_size + (gx - 1)]['value']
            right = grid_values[gy * grid_size + (gx + 1)]['value']
            bottom = grid_values[(gy - 1) * grid_size + gx]['value']
            top = grid_values[(gy + 1) * grid_size + gx]['value']

            dx = (right - left) / ((x_max - x_min) / (grid_size - 1)) * 2
            dy = (top - bottom) / ((y_max - y_min) / (grid_size - 1)) * 2
            mag = math.sqrt(dx*dx + dy*dy)

            gradients.append({
                'x': grid_values[idx]['x'],
                'y': grid_values[idx]['y'],
                'dx': dx,
                'dy': dy,
                'magnitude': mag
            })

            if mag > 0.5:
                hotspots.append({
                    'x': grid_values[idx]['x'],
                    'y': grid_values[idx]['y'],
                    'magnitude': mag
                })

    # Find gaps: low field value + far from nearest tile
    field_threshold = 0.3
    for gv in grid_values:
        if gv['value'] < field_threshold:
            # Weight by distance to nearest tile
            min_dist = float('inf')
            for px, py in points:
                d = math.sqrt((gv['x'] - px)**2 + (gv['y'] - py)**2)
                if d < min_dist:
                    min_dist = d
            gap_score = (field_threshold - gv['value']) * min_dist
            if gap_score > 0.1:
                gaps.append({
                    'x': gv['x'],
                    'y': gv['y'],
                    'value': gv['value'],
                    'score': gap_score
                })

    # Sort gaps by score
    gaps.sort(key=lambda g: -g['score'])

    return grid_values, gradients, hotspots, gaps[:50], {
        'x_min': x_min, 'x_max': x_max,
        'y_min': y_min, 'y_max': y_max,
        'grid_size': grid_size,
        'sigma': sigma
    }

# ─── Voronoi approximation via grid ────────────────────────────────────────

def compute_voronoi(points, grid_meta):
    """Approximate Voronoi cells by assigning each grid point to nearest tile."""
    cells = {}
    x_min = grid_meta['x_min']
    x_max = grid_meta['x_max']
    y_min = grid_meta['y_min']
    y_max = grid_meta['y_max']
    gs = grid_meta['grid_size']

    for gy in range(gs):
        for gx in range(gs):
            grid_x = x_min + (x_max - x_min) * gx / (gs - 1)
            grid_y = y_min + (y_max - y_min) * gy / (gs - 1)
            min_d = float('inf')
            nearest = -1
            for i, (px, py) in enumerate(points):
                d = (grid_x - px)**2 + (grid_y - py)**2
                if d < min_d:
                    min_d = d
                    nearest = i
            if nearest not in cells:
                cells[nearest] = []
            cells[nearest].append({'x': grid_x, 'y': grid_y})

    return cells

# ─── API Handler ────────────────────────────────────────────────────────────

def build_field_data(room="default"):
    """Compute full field data for a room."""
    tiles = SAMPLE_TILES  # In production, fetch from PLATO

    # Build TF-IDF vectors
    texts = [t['question'] + ' ' + t['answer'] for t in tiles]
    vectorizer = TFIDFVectorizer(max_features=200)
    vectorizer.fit(texts)
    vectors = vectorizer.transform(texts)

    # Project to 2D
    coords = random_projection_2d(vectors, seed=hash(room) % (2**31))

    points = coords
    confidences = [t['confidence'] for t in tiles]

    # Field reconstruction
    grid_values, gradients, hotspots, gaps, grid_meta = compute_field(points, confidences)

    # Voronoi cells
    voronoi = compute_voronoi(points, grid_meta)

    # Delaunay triangulation
    triangles = delaunay(points)
    b1 = compute_betti1(triangles, len(points))

    # Convert triangles to indices
    tri_list = [[int(a), int(b), int(c)] for a, b, c in triangles]

    # Coverage estimate: field values that exceed a meaningful threshold
    # Use a threshold that adapts to the actual field range
    vals = [gv['value'] for gv in grid_values]
    threshold = max(0.05, (max(vals) - min(vals)) * 0.2 + min(vals)) if vals else 0.1
    covered = sum(1 for v in vals if v > threshold)
    coverage_pct = (covered / len(grid_values)) * 100 if grid_values else 0

    return {
        'room': room,
        'tiles': [{
            'id': t['id'],
            'question': t['question'][:60],
            'domain': t['domain'],
            'source': t['source'],
            'confidence': t['confidence'],
            'x': coords[i][0],
            'y': coords[i][1]
        } for i, t in enumerate(tiles)],
        'field': {
            'grid': [
                {'x': gv['x'], 'y': gv['y'], 'value': gv['value']}
                for gv in grid_values
            ],
            'gradients': gradients,
            'hotspots': hotspots,
            'gaps': gaps,
            'voronoi_bounds': {str(k): v for k, v in voronoi.items()},
            'bounds': {
                'x_min': grid_meta['x_min'],
                'x_max': grid_meta['x_max'],
                'y_min': grid_meta['y_min'],
                'y_max': grid_meta['y_max']
            },
            'sigma': grid_meta['sigma'],
            'grid_size': grid_meta['grid_size']
        },
        'topology': {
            'triangles': tri_list,
            'beta1': b1,
            'vertices': len(points),
            'edges': len(set(
                tuple(sorted((a, b)))
                for t in triangles for a, b in [(t[0], t[1]), (t[1], t[2]), (t[2], t[0])]
            )),
            'faces': len(triangles)
        },
        'metrics': {
            'tiles_analyzed': len(tiles),
            'field_coverage_pct': round(coverage_pct, 1),
            'gaps_detected': len(gaps),
            'beta1': b1
        }
    }


class FieldHandler(http.server.BaseHTTPRequestHandler):
    """HTTP request handler for field visualizer."""

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        params = urllib.parse.parse_qs(parsed.query)

        if path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode('utf-8'))

        elif path == '/api/field':
            room = params.get('room', ['default'])[0]
            data = build_field_data(room)
            body = json.dumps(data).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(body)

        elif path == '/api/rooms':
            rooms = ['default', 'protocol-room', 'fleet-room', 'philosophy-room']
            body = json.dumps({'rooms': rooms}).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(body)

        else:
            self.send_response(404)
            self.send_header('Content-Type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'Not found')

    def log_message(self, format, *args):
        sys.stderr.write(f"[{self.log_date_time_string()}] {args[0]} {args[1]} {args[2]}\n")


# ─── HTML Page ──────────────────────────────────────────────────────────────

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PLATO Field Visualizer 🔮</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, monospace;
    background: #0a0e17;
    color: #c8d6e5;
    overflow: hidden;
    height: 100vh;
  }
  #app {
    display: flex;
    flex-direction: column;
    height: 100vh;
  }
  header {
    background: linear-gradient(135deg, #0f1630, #151f45);
    padding: 12px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid #1e3a5f;
    flex-shrink: 0;
  }
  h1 { font-size: 18px; color: #64b5f6; letter-spacing: 1px; }
  h1 span { color: #7c4dff; }
  #metrics {
    display: flex;
    gap: 24px;
    font-size: 12px;
  }
  .metric {
    text-align: center;
  }
  .metric .value { font-size: 16px; font-weight: bold; color: #64b5f6; display: block; }
  .metric .label { color: #5a7a9a; font-size: 10px; text-transform: uppercase; letter-spacing: 1px; }
  #main {
    display: flex;
    flex: 1;
    overflow: hidden;
  }
  #canvas-wrap {
    flex: 1;
    position: relative;
    background: #0a0e17;
  }
  #canvas-wrap canvas {
    display: block;
    width: 100%;
    height: 100%;
  }
  #controls {
    position: absolute;
    bottom: 16px;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    gap: 8px;
    background: rgba(15, 22, 48, 0.85);
    border: 1px solid #1e3a5f;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 11px;
  }
  #controls label {
    display: flex;
    align-items: center;
    gap: 4px;
    cursor: pointer;
    color: #8899aa;
  }
  #controls label:hover { color: #64b5f6; }
  #controls input[type="checkbox"] { accent-color: #7c4dff; }
  #sidebar {
    width: 260px;
    background: #0d1225;
    border-left: 1px solid #1e3a5f;
    padding: 12px;
    overflow-y: auto;
    flex-shrink: 0;
    font-size: 11px;
  }
  #sidebar h3 { color: #64b5f6; font-size: 13px; margin-bottom: 10px; }
  #sidebar h4 { color: #7c4dff; font-size: 11px; margin: 10px 0 5px; }
  #gaps-list, #hotspots-list { list-style: none; }
  #gaps-list li, #hotspots-list li {
    padding: 4px 6px;
    border-bottom: 1px solid #151f45;
    color: #8899aa;
    cursor: pointer;
  }
  #gaps-list li:hover, #hotspots-list li:hover { background: #151f45; }
  .gap-item { border-left: 2px solid #ff6b6b; }
  .hotspot-item { border-left: 2px solid #ffd93d; }
  .badge-gap { color: #ff6b6b; }
  .badge-hotspot { color: #ffd93d; }
  #legend {
    position: absolute;
    top: 12px;
    right: 12px;
    background: rgba(10, 14, 23, 0.85);
    border: 1px solid #1e3a5f;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 10px;
    color: #8899aa;
    pointer-events: none;
  }
  #legend .dot {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    margin-right: 4px;
  }
  #status {
    font-size: 10px;
    color: #5a7a9a;
    text-align: right;
  }
  #status .ok { color: #4caf50; }
  #status .err { color: #ff5252; }
  ::-webkit-scrollbar { width: 4px; }
  ::-webkit-scrollbar-track { background: #0a0e17; }
  ::-webkit-scrollbar-thumb { background: #1e3a5f; border-radius: 2px; }
</style>
</head>
<body>
<div id="app">
  <header>
    <h1>🔮 <span>FIELD</span> Visualizer</h1>
    <div id="metrics">
      <div class="metric"><span class="value" id="m-tiles">—</span><span class="label">Tiles</span></div>
      <div class="metric"><span class="value" id="m-coverage">—</span><span class="label">Coverage</span></div>
      <div class="metric"><span class="value" id="m-gaps">—</span><span class="label">Gaps</span></div>
      <div class="metric"><span class="value" id="m-beta1">—</span><span class="label">β₁</span></div>
      <div id="status">⏳ loading...</div>
    </div>
  </header>
  <div id="main">
    <div id="canvas-wrap">
      <canvas id="field-canvas"></canvas>
      <div id="legend">
        <div><span class="dot" style="background:#64b5f6"></span>Tiles</div>
        <div><span class="dot" style="background:#7c4dff"></span>Hot spot</div>
        <div><span class="dot" style="background:#ff6b6b;width:6px;height:6px"></span>Gap</div>
        <div><span class="dot" style="background:transparent;border:1px solid #1e3a5f;width:6px;height:6px"></span>Voronoi</div>
      </div>
      <div id="controls">
        <label><input type="checkbox" id="cb-heatmap" checked> Heatmap</label>
        <label><input type="checkbox" id="cb-gradients" checked> Gradients</label>
        <label><input type="checkbox" id="cb-voronoi"> Voronoi</label>
        <label><input type="checkbox" id="cb-labels" checked> Labels</label>
        <label><input type="checkbox" id="cb-gaps" checked> Gaps</label>
        <label><input type="checkbox" id="cb-triangles"> Delaunay</label>
      </div>
    </div>
    <div id="sidebar">
      <h3>📊 Field Analysis</h3>
      <div id="tile-list"></div>
      <h4>🔥 Hot Spots</h4>
      <ul id="hotspots-list"></ul>
      <h4>🕳️ Gaps</h4>
      <ul id="gaps-list"></ul>
    </div>
  </div>
</div>
<script>
(function() {
  'use strict';

  const canvas = document.getElementById('field-canvas');
  const ctx = canvas.getContext('2d');
  const wrap = document.getElementById('canvas-wrap');

  let fieldData = null;
  let animId = null;
  let pollInterval = null;

  // Color palettes
  const DOMAIN_COLORS = {
    'protocol': '#64b5f6',
    'knowledge': '#81c784',
    'storage': '#ffb74d',
    'ml': '#ba68c8',
    'fleet': '#4dd0e1',
    'networking': '#4db6ac',
    'security': '#ef5350',
    'consensus': '#ff8a65',
    'math': '#a1887f',
    'lifecycle': '#90a4ae',
    'philosophy': '#ce93d8',
    'branding': '#f06292',
    'default': '#78909c'
  };
  const SOURCE_COLORS = {
    'core': '#64b5f6',
    'docs': '#81c784',
    'research': '#ba68c8',
    'concept': '#ffb74d',
    'security': '#ef5350',
    'default': '#78909c'
  };

  function resize() {
    const dpr = window.devicePixelRatio || 1;
    const w = wrap.clientWidth;
    const h = wrap.clientHeight;
    canvas.width = w * dpr;
    canvas.height = h * dpr;
    canvas.style.width = w + 'px';
    canvas.style.height = h + 'px';
    ctx.scale(dpr, dpr);
    render();
  }

  function toScreen(x, y, bounds, w, h, pad) {
    pad = pad || 60;
    const sx = pad + (x - bounds.x_min) / (bounds.x_max - bounds.x_min) * (w - 2 * pad);
    const sy = h - pad - (y - bounds.y_min) / (bounds.y_max - bounds.y_min) * (h - 2 * pad);
    return { sx, sy };
  }

  function render() {
    if (!fieldData || !fieldData.field) return;
    const w = wrap.clientWidth;
    const h = wrap.clientHeight;
    if (w === 0 || h === 0) return;

    const data = fieldData;
    const tiles = data.tiles || [];
    const field = data.field;
    const bounds = field.bounds;
    const grid = field.grid || [];

    ctx.clearRect(0, 0, w, h);

    // Background
    ctx.fillStyle = '#0a0e17';
    ctx.fillRect(0, 0, w, h);

    // ── Heatmap ──
    if (document.getElementById('cb-heatmap').checked && grid.length > 0) {
      renderHeatmap(grid, bounds, w, h);
    }

    // ── Voronoi ──
    if (document.getElementById('cb-voronoi').checked && field.voronoi_bounds) {
      renderVoronoi(field.voronoi_bounds, tiles, bounds, w, h);
    }

    // ── Delaunay triangulation ──
    if (document.getElementById('cb-triangles').checked && data.topology && data.topology.triangles) {
      renderTriangles(data.topology.triangles, tiles, bounds, w, h);
    }

    // ── Gradients ──
    if (document.getElementById('cb-gradients').checked && field.gradients && field.gradients.length > 0) {
      renderGradients(field.gradients, bounds, w, h);
    }

    // ── Gaps ──
    if (document.getElementById('cb-gaps').checked && field.gaps && field.gaps.length > 0) {
      renderGaps(field.gaps, bounds, w, h);
    }

    // ── Hotspots ──
    if (field.hotspots && field.hotspots.length > 0) {
      renderHotspots(field.hotspots, bounds, w, h);
    }

    // ── Tiles ──
    renderTiles(tiles, bounds, w, h);

    // ── Labels ──
    if (document.getElementById('cb-labels').checked) {
      renderLabels(tiles, bounds, w, h);
    }
  }

  function getHeatmapColor(value) {
    // Blue (cold) → purple → red (hot)
    if (value < 0.2) {
      const t = value / 0.2;
      return `rgba(10,14,23,${1 - t * 0.3})`;
    } else if (value < 0.5) {
      const t = (value - 0.2) / 0.3;
      return `rgba(${Math.round(30 + t * 60)},${Math.round(60 + t * 40)},${Math.round(120 + t * 80)},0.4)`;
    } else if (value < 0.7) {
      const t = (value - 0.5) / 0.2;
      return `rgba(${Math.round(90 + t * 80)},${Math.round(100 + t * 20)},${Math.round(200 - t * 40)},0.5)`;
    } else {
      const t = Math.min((value - 0.7) / 0.3, 1);
      return `rgba(${Math.round(170 + t * 85)},${Math.round(120 - t * 80)},${Math.round(160 - t * 100)},0.55)`;
    }
  }

  function renderHeatmap(grid, bounds, w, h) {
    // Sample grid points (not all 2500 for performance)
    const step = 2;
    for (let i = 0; i < grid.length; i += step) {
      const g = grid[i];
      const { sx, sy } = toScreen(g.x, g.y, bounds, w, h);
      ctx.fillStyle = getHeatmapColor(g.value);
      ctx.fillRect(sx - 2, sy - 2, 4, 4);
    }
  }

  function renderVoronoi(voronoiData, tiles, bounds, w, h) {
    ctx.strokeStyle = 'rgba(30, 58, 95, 0.25)';
    ctx.lineWidth = 0.5;
    for (const key in voronoiData) {
      const cells = voronoiData[key];
      if (!cells || cells.length === 0) continue;
      ctx.beginPath();
      for (let i = 0; i < cells.length; i++) {
        const { sx, sy } = toScreen(cells[i].x, cells[i].y, bounds, w, h);
        if (i === 0) ctx.moveTo(sx, sy);
        else ctx.lineTo(sx, sy);
      }
      ctx.closePath();
      ctx.stroke();
    }
  }

  function renderTriangles(triangles, tiles, bounds, w, h) {
    ctx.strokeStyle = 'rgba(100, 181, 246, 0.2)';
    ctx.lineWidth = 0.5;
    for (const tri of triangles) {
      if (tri.length < 3) continue;
      const p1 = toScreen(tiles[tri[0]].x, tiles[tri[0]].y, bounds, w, h);
      const p2 = toScreen(tiles[tri[1]].x, tiles[tri[1]].y, bounds, w, h);
      const p3 = toScreen(tiles[tri[2]].x, tiles[tri[2]].y, bounds, w, h);
      ctx.beginPath();
      ctx.moveTo(p1.sx, p1.sy);
      ctx.lineTo(p2.sx, p2.sy);
      ctx.lineTo(p3.sx, p3.sy);
      ctx.closePath();
      ctx.stroke();
    }
  }

  function renderGradients(gradients, bounds, w, h) {
    const scale = 15;
    const step = 5;
    for (let i = 0; i < gradients.length; i += step) {
      const g = gradients[i];
      const mag = g.magnitude || 0;
      if (mag < 0.01) continue;
      const { sx, sy } = toScreen(g.x, g.y, bounds, w, h);
      const dx = g.dx * scale;
      const dy = -g.dy * scale; // flip Y for screen coords
      const alpha = Math.min(mag * 1.5, 0.6);
      ctx.strokeStyle = `rgba(124, 77, 255, ${alpha})`;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.lineTo(sx + dx, sy + dy);
      ctx.stroke();

      // Arrowhead
      const angle = Math.atan2(dy, dx);
      const headLen = 4;
      ctx.beginPath();
      ctx.moveTo(sx + dx, sy + dy);
      ctx.lineTo(sx + dx - headLen * Math.cos(angle - 0.4), sy + dy - headLen * Math.sin(angle - 0.4));
      ctx.moveTo(sx + dx, sy + dy);
      ctx.lineTo(sx + dx - headLen * Math.cos(angle + 0.4), sy + dy - headLen * Math.sin(angle + 0.4));
      ctx.stroke();
    }
  }

  function renderGaps(gaps, bounds, w, h) {
    for (const gap of gaps) {
      const { sx, sy } = toScreen(gap.x, gap.y, bounds, w, h);
      ctx.fillStyle = 'rgba(255, 107, 107, 0.15)';
      ctx.beginPath();
      ctx.arc(sx, sy, 8, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 107, 107, 0.4)';
      ctx.lineWidth = 1;
      ctx.stroke();
    }
  }

  function renderHotspots(hotspots, bounds, w, h) {
    // Only render top hotspots to avoid clutter
    const top = hotspots.slice(0, 15);
    for (const hs of top) {
      const { sx, sy } = toScreen(hs.x, hs.y, bounds, w, h);
      const intensity = Math.min(hs.magnitude || 0.5, 2);
      ctx.fillStyle = `rgba(124, 77, 255, ${intensity * 0.2})`;
      ctx.beginPath();
      ctx.arc(sx, sy, 4, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function renderTiles(tiles, bounds, w, h) {
    const colorBy = 'domain'; // could switch dynamically

    for (const tile of tiles) {
      const { sx, sy } = toScreen(tile.x, tile.y, bounds, w, h);
      const color = DOMAIN_COLORS[tile[colorBy]] || DOMAIN_COLORS['default'];
      const r = 5 + tile.confidence * 3;

      // Glow
      const glow = ctx.createRadialGradient(sx, sy, 0, sx, sy, r * 3);
      glow.addColorStop(0, color + '40');
      glow.addColorStop(1, 'transparent');
      ctx.fillStyle = glow;
      ctx.beginPath();
      ctx.arc(sx, sy, r * 3, 0, Math.PI * 2);
      ctx.fill();

      // Dot
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fill();

      // Border
      ctx.strokeStyle = 'rgba(255,255,255,0.15)';
      ctx.lineWidth = 0.5;
      ctx.stroke();
    }
  }

  function renderLabels(tiles, bounds, w, h) {
    ctx.font = '9px monospace';
    ctx.textBaseline = 'bottom';
    for (const tile of tiles) {
      const { sx, sy } = toScreen(tile.x, tile.y, bounds, w, h);
      const id = tile.id || '';
      ctx.fillStyle = 'rgba(200, 214, 229, 0.6)';
      ctx.fillText(id, sx + 8, sy - 2);
    }
  }

  // ── Polling ──
  async function fetchField(room) {
    room = room || 'default';
    const statusEl = document.getElementById('status');
    try {
      statusEl.innerHTML = '⏳ loading...';
      statusEl.className = '';
      const resp = await fetch(`/api/field?room=${encodeURIComponent(room)}`);
      if (!resp.ok) throw new Error('HTTP ' + resp.status);
      fieldData = await resp.json();
      updateUI(fieldData);
      statusEl.innerHTML = '✓ live';
      statusEl.className = 'ok';
    } catch (err) {
      statusEl.innerHTML = '✗ error: ' + err.message;
      statusEl.className = 'err';
    }
    render();
  }

  function updateUI(data) {
    const m = data.metrics || {};
    document.getElementById('m-tiles').textContent = m.tiles_analyzed || '—';
    document.getElementById('m-coverage').textContent = (m.field_coverage_pct || '—') + '%';
    document.getElementById('m-gaps').textContent = m.gaps_detected || '—';
    document.getElementById('m-beta1').textContent = m.beta1 || '—';

    // Tile list
    const tileList = document.getElementById('tile-list');
    tileList.innerHTML = '';
    const tiles = data.tiles || [];
    for (const tile of tiles.slice(0, 10)) {
      const div = document.createElement('div');
      div.style.cssText = 'padding:3px 4px;font-size:10px;color:#8899aa;cursor:pointer;border-bottom:1px solid #151f45;white-space:nowrap;overflow:hidden;text-overflow:ellipsis';
      div.title = tile.question || '';
      const dot = DOMAIN_COLORS[tile.domain] || '#78909c';
      div.innerHTML = `<span style="color:${dot}">●</span> ${tile.id} <span style="color:#5a7a9a;font-size:9px">${(tile.confidence * 100).toFixed(0)}%</span>`;
      tileList.appendChild(div);
    }

    // Hotspots
    const hsList = document.getElementById('hotspots-list');
    hsList.innerHTML = '';
    const hotspots = data.field ? data.field.hotspots || [] : [];
    for (const hs of hotspots.slice(0, 10)) {
      const li = document.createElement('li');
      li.className = 'hotspot-item';
      li.textContent = `∇ ${hs.magnitude.toFixed(2)} @ (${hs.x.toFixed(2)}, ${hs.y.toFixed(2)})`;
      li.title = `Gradient magnitude: ${hs.magnitude.toFixed(3)}`;
      hsList.appendChild(li);
    }

    // Gaps
    const gapList = document.getElementById('gaps-list');
    gapList.innerHTML = '';
    const gaps = data.field ? data.field.gaps || [] : [];
    for (const gap of gaps.slice(0, 10)) {
      const li = document.createElement('li');
      li.className = 'gap-item';
      li.textContent = `◯ score ${gap.score.toFixed(3)} @ (${gap.x.toFixed(2)}, ${gap.y.toFixed(2)})`;
      gapList.appendChild(li);
    }
  }

  // ── Controls ──
  function setupControls() {
    const ids = ['cb-heatmap', 'cb-gradients', 'cb-voronoi', 'cb-labels', 'cb-gaps', 'cb-triangles'];
    for (const id of ids) {
      document.getElementById(id).addEventListener('change', render);
    }
  }

  // ── Init ──
  window.addEventListener('resize', resize);
  new ResizeObserver(resize).observe(wrap);
  setupControls();
  fetchField('default');
  pollInterval = setInterval(() => fetchField('default'), 30000);
})();
</script>
</body>
</html>
"""


# ─── Main ──────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    print(f"🔮 Field Visualizer starting on http://localhost:{PORT}")
    print(f"   Open your browser and navigate to http://localhost:{PORT}")
    print(f"   API endpoints:")
    print(f"     GET /  — HTML visualization")
    print(f"     GET /api/field?room=ROOM_NAME — JSON field data")
    print(f"     GET /api/rooms — list available rooms")
    print()

    server = http.server.HTTPServer(('0.0.0.0', PORT), FieldHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()
