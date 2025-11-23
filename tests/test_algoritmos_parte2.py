import math

from parte2_metro_grafos import (
    bfs_layers,
    dfs_with_cycles,
    dijkstra,
    bellman_ford,
    run_bellman_ford_cases,
    Graph,
)


def build_small_graph_bfs_dfs() -> Graph:
    # Grafo simples:
    # A - B - C
    # |   |
    # D   E
    graph: Graph = {
        "A": [("B", 1.0), ("D", 1.0)],
        "B": [("A", 1.0), ("C", 1.0), ("E", 1.0)],
        "C": [("B", 1.0)],
        "D": [("A", 1.0)],
        "E": [("B", 1.0)],
    }
    return graph


def test_bfs_levels_on_small_graph():
    graph = build_small_graph_bfs_dfs()
    dist = bfs_layers(graph, "A")

    # Distâncias esperadas em número de arestas
    # A:0, B:1, D:1, C:2, E:2
    assert dist["A"] == 0
    assert dist["B"] == 1
    assert dist["D"] == 1
    assert dist["C"] == 2
    assert dist["E"] == 2


def test_dfs_cycle_detection_on_small_graph():
    # Grafo com ciclo simples A-B-C-A
    graph: Graph = {
        "A": [("B", 1.0), ("C", 1.0)],
        "B": [("A", 1.0), ("C", 1.0)],
        "C": [("A", 1.0), ("B", 1.0)],
    }

    info = dfs_with_cycles(graph, "A")
    cycles = info["cycles"]

    # Deve detectar pelo menos um ciclo
    assert len(cycles) > 0
    # Todos os vértices devem ser visitados
    assert set(info["order"]) == {"A", "B", "C"}


def build_small_graph_dijkstra_positive() -> Graph:
    # Grafo com pesos positivos
    # A -1- B -2- C
    #  \
    #   5
    #    \
    #     C
    graph: Graph = {
        "A": [("B", 1.0), ("C", 5.0)],
        "B": [("A", 1.0), ("C", 2.0)],
        "C": [("A", 5.0), ("B", 2.0)],
    }
    return graph


def test_dijkstra_positive_weights_path():
    graph = build_small_graph_dijkstra_positive()
    dist, path = dijkstra(graph, "A", "C")

    # Caminho ótimo deve ser A -> B -> C com custo 3
    assert math.isclose(dist, 3.0)
    assert path == ["A", "B", "C"]


def test_dijkstra_rejects_negative_weight():
    # Grafo com aresta de peso negativo, Dijkstra deve recusar
    graph: Graph = {
        "A": [("B", -1.0)],
        "B": [("A", -1.0)],
    }

    try:
        dijkstra(graph, "A", "B")
        assert False, "Dijkstra deveria ter levantado ValueError para peso negativo"
    except ValueError:
        # Comportamento esperado
        pass


def test_bellman_ford_cases():
    # Usa os casos artificiais já definidos no módulo principal
    bf_info = run_bellman_ford_cases()

    no_neg = bf_info["no_negative_cycle"]
    with_neg = bf_info["with_negative_cycle"]

    # Caso sem ciclo negativo deve ter has_negative_cycle = False
    assert no_neg["has_negative_cycle"] is False
    # Distâncias esperadas para edges1 definidos em run_bellman_ford_cases
    # 0 -> 0 = 0, 0 -> 1 = 2, 0 -> 2 = 1 (via 0-1-2)
    dist_no_neg = no_neg["distances"]
    assert len(dist_no_neg) == 3
    assert math.isclose(dist_no_neg[0], 0.0)
    assert math.isclose(dist_no_neg[1], 2.0)
    assert math.isclose(dist_no_neg[2], 1.0)

    # Caso com ciclo negativo deve ter has_negative_cycle = True
    assert with_neg["has_negative_cycle"] is True


def test_bellman_ford_direct_call():
    # Teste direto de bellman_ford em um grafo pequeno sem ciclo negativo
    edges = [
        (0, 1, 4.0),
        (0, 2, 5.0),
        (1, 2, -2.0),
    ]
    dist, has_neg_cycle = bellman_ford(3, edges, 0)

    # Não há ciclo negativo nesse grafo
    assert has_neg_cycle is False
    # Melhor caminho para 2 é 0 -> 1 -> 2 com custo 2
    assert math.isclose(dist[0], 0.0)
    assert math.isclose(dist[1], 4.0)
    assert math.isclose(dist[2], 2.0)
