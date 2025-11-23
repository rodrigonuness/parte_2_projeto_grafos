import csv
import math
import os
import time
import json
from collections import deque, defaultdict
from typing import Dict, List, Tuple, Any

import numpy as np
import matplotlib.pyplot as plt


Graph = Dict[str, List[Tuple[str, float]]]


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c


def load_graph_from_csv(path: str) -> Tuple[Graph, Dict[str, Tuple[float, float]]]:
    stations_coords: Dict[str, Tuple[float, float]] = {}
    lines: Dict[str, List[Tuple[int, str]]] = defaultdict(list)

    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            line = row["ligne"].strip()
            station = row["station"].strip()
            ordre = int(row["ordre"])
            lat = float(row["latitude"])
            lon = float(row["longitude"])
            if station not in stations_coords:
                stations_coords[station] = (lat, lon)
            lines[line].append((ordre, station))

    graph: Graph = defaultdict(list)

    for line, ordered_stations in lines.items():
        ordered_stations.sort(key=lambda x: x[0])
        for i in range(len(ordered_stations) - 1):
            _, u = ordered_stations[i]
            _, v = ordered_stations[i + 1]
            lat_u, lon_u = stations_coords[u]
            lat_v, lon_v = stations_coords[v]
            w = haversine_km(lat_u, lon_u, lat_v, lon_v)
            graph[u].append((v, w))
            graph[v].append((u, w))

    for station in stations_coords.keys():
        graph.setdefault(station, [])

    return graph, stations_coords


def compute_degree_distribution(graph: Graph) -> Dict[str, Any]:
    degrees = {v: len(neighbors) for v, neighbors in graph.items()}
    values = list(degrees.values())
    return {
        "degrees": degrees,
        "min_degree": int(min(values)),
        "max_degree": int(max(values)),
        "avg_degree": float(sum(values) / len(values)),
    }


def bfs_layers(graph: Graph, source: str) -> Dict[str, int]:
    dist = {source: 0}
    q = deque([source])
    while q:
        u = q.popleft()
        for v, _ in graph[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def dfs_visit(graph: Graph, u: str, visited: Dict[str, bool], parent: Dict[str, str], cycles: List[Tuple[str, str]], order: List[str]):
    visited[u] = True
    order.append(u)
    for v, _ in graph[u]:
        if not visited.get(v, False):
            parent[v] = u
            dfs_visit(graph, v, visited, parent, cycles, order)
        elif parent.get(u) != v:
            cycles.append((u, v))


def dfs_with_cycles(graph: Graph, source: str) -> Dict[str, Any]:
    visited: Dict[str, bool] = {}
    parent: Dict[str, str] = {}
    cycles: List[Tuple[str, str]] = []
    order: List[str] = []
    dfs_visit(graph, source, visited, parent, cycles, order)
    return {"order": order, "cycles": cycles}


def dijkstra(graph: Graph, source: str, target: str) -> Tuple[float, List[str]]:
    import heapq

    dist = {v: math.inf for v in graph}
    prev: Dict[str, str] = {}
    dist[source] = 0.0
    heap = [(0.0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        if u == target:
            break
        for v, w in graph[u]:
            if w < 0:
                raise ValueError("Dijkstra não suporta arestas com peso negativo")
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))

    if dist[target] == math.inf:
        return math.inf, []

    path = [target]
    while path[-1] != source:
        path.append(prev[path[-1]])
    path.reverse()
    return dist[target], path


def bellman_ford(num_vertices: int, edges: List[Tuple[int, int, float]], source: int) -> Tuple[List[float], bool]:
    dist = [math.inf] * num_vertices
    dist[source] = 0.0

    for _ in range(num_vertices - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] != math.inf and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                updated = True
        if not updated:
            break

    has_negative_cycle = False
    for u, v, w in edges:
        if dist[u] != math.inf and dist[u] + w < dist[v]:
            has_negative_cycle = True
            break

    return dist, has_negative_cycle


def run_bellman_ford_cases() -> Dict[str, Any]:
    edges1 = [
        (0, 1, 2.0),
        (1, 2, -1.0),
        (0, 2, 3.0),
    ]
    dist1, neg_cycle1 = bellman_ford(3, edges1, 0)

    edges2 = [
        (0, 1, 1.0),
        (1, 2, -2.0),
        (2, 0, -1.0),
    ]
    dist2, neg_cycle2 = bellman_ford(3, edges2, 0)

    return {
        "no_negative_cycle": {
            "distances": dist1,
            "has_negative_cycle": neg_cycle1,
        },
        "with_negative_cycle": {
            "distances": dist2,
            "has_negative_cycle": neg_cycle2,
        },
    }


def ensure_out_dir(base: str) -> str:
    out_dir = os.path.join(base, "out")
    os.makedirs(out_dir, exist_ok=True)
    return out_dir


def plot_degree_distribution(degree_info: Dict[str, Any], out_dir: str):
    degrees = list(degree_info["degrees"].values())
    plt.figure(figsize=(8, 4))
    plt.hist(degrees, bins=range(1, max(degrees) + 2), edgecolor="black", align="left")
    plt.xlabel("Grau da estação")
    plt.ylabel("Número de estações")
    plt.title("Distribuição de graus das estações")
    plt.grid(axis="y", alpha=0.3)
    path = os.path.join(out_dir, "degree_distribution.png")
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def compute_distance_matrix(graph: Graph, stations: List[str]) -> np.ndarray:
    n = len(stations)
    mat = np.full((n, n), np.inf)
    for i in range(n):
        mat[i, i] = 0.0
    for i in range(n):
        src = stations[i]
        dist = single_source_dijkstra_all(graph, src)
        for j in range(n):
            dst = stations[j]
            if dst in dist:
                mat[i, j] = dist[dst]
    return mat


def single_source_dijkstra_all(graph: Graph, source: str) -> Dict[str, float]:
    import heapq

    dist = {v: math.inf for v in graph}
    dist[source] = 0.0
    heap = [(0.0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist


def plot_distance_heatmap(graph: Graph, stations: List[str], out_dir: str):
    mat = compute_distance_matrix(graph, stations)
    plt.figure(figsize=(8, 6))
    masked = np.ma.masked_invalid(mat)
    im = plt.imshow(masked, cmap="hot", interpolation="nearest")
    plt.colorbar(im, label="Distância mínima (km)")
    plt.xticks(range(len(stations)), stations, rotation=90, fontsize=6)
    plt.yticks(range(len(stations)), stations, fontsize=6)
    plt.title("Heatmap de distâncias mínimas entre estações selecionadas")
    plt.tight_layout()
    path = os.path.join(out_dir, "distance_heatmap.png")
    plt.savefig(path)
    plt.close()


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "metro_rer_idf.csv")
    out_dir = ensure_out_dir(base_dir)

    report: Dict[str, Any] = {}

    t0 = time.perf_counter()
    graph, coords = load_graph_from_csv(csv_path)
    t1 = time.perf_counter()

    degree_info = compute_degree_distribution(graph)
    report["dataset"] = {
        "num_vertices": len(graph),
        "num_edges": int(sum(len(neigh) for neigh in graph.values()) // 2),
        "directed": False,
        "weighted": True,
        "weight_type": "geodesic_km",
        "build_time_sec": t1 - t0,
        "degree_info": {
            "min_degree": degree_info["min_degree"],
            "max_degree": degree_info["max_degree"],
            "avg_degree": degree_info["avg_degree"],
        },
    }

    plot_degree_distribution(degree_info, out_dir)

    bfs_sources = [
        "Cergy le Haut",
        "La Défense Grande Arche",
        "Châtelet – Les Halles",
    ]

    bfs_results = []
    dfs_results = []

    for src in bfs_sources:
        if src not in graph:
            continue
        t_bfs0 = time.perf_counter()
        dist_layers = bfs_layers(graph, src)
        t_bfs1 = time.perf_counter()
        bfs_results.append({
            "source": src,
            "time_sec": t_bfs1 - t_bfs0,
            "visited_count": len(dist_layers),
            "max_layer": max(dist_layers.values()) if dist_layers else 0,
        })

        t_dfs0 = time.perf_counter()
        dfs_info = dfs_with_cycles(graph, src)
        t_dfs1 = time.perf_counter()
        dfs_results.append({
            "source": src,
            "time_sec": t_dfs1 - t_dfs0,
            "visited_count": len(dfs_info["order"]),
            "found_cycle": len(dfs_info["cycles"]) > 0,
        })

    report["bfs"] = bfs_results
    report["dfs"] = dfs_results

    dijkstra_pairs = [
        ("Cergy le Haut", "Châtelet – Les Halles"),
        ("Boissy Saint Léger", "La Défense Grande Arche"),
        ("Saint Germain en Laye", "Paris-Gare de Lyon"),
        ("Maisons Laffitte", "Nation"),
        ("Poissy", "Auber"),
    ]

    dijkstra_results = []
    for src, dst in dijkstra_pairs:
        if src not in graph or dst not in graph:
            continue
        t_d0 = time.perf_counter()
        dist, path = dijkstra(graph, src, dst)
        t_d1 = time.perf_counter()
        dijkstra_results.append({
            "source": src,
            "target": dst,
            "time_sec": t_d1 - t_d0,
            "distance_km": None if math.isinf(dist) else dist,
            "path_length": len(path),
        })

    report["dijkstra"] = dijkstra_results

    t_bf0 = time.perf_counter()
    bf_info = run_bellman_ford_cases()
    t_bf1 = time.perf_counter()
    bf_info["time_sec"] = t_bf1 - t_bf0
    report["bellman_ford"] = bf_info

    heatmap_stations = [
        s for s in [
            "Cergy le Haut",
            "Cergy Saint-Christophe",
            "La Défense Grande Arche",
            "Charles de Gaulle – Étoile",
            "Auber",
            "Châtelet – Les Halles",
            "Paris-Gare de Lyon",
            "Nation",
            "Vincennes",
            "Boissy Saint Léger",
        ] if s in graph
    ]

    if len(heatmap_stations) >= 2:
        plot_distance_heatmap(graph, heatmap_stations, out_dir)
        report["heatmap"] = {
            "stations": heatmap_stations,
            "file": "distance_heatmap.png",
        }

    report_path = os.path.join(out_dir, "parte2_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
