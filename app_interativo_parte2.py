import os
import json

import streamlit as st
import streamlit.components.v1 as components

from pyvis.network import Network

from parte2_metro_grafos import load_graph_from_csv, Graph


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "metro_rer_idf.csv")
REPORT_PATH = os.path.join(BASE_DIR, "out", "parte2_report.json")
OUT_DIR = os.path.join(BASE_DIR, "out")
GRAFO_HTML = os.path.join(OUT_DIR, "grafo_interativo.html")


def carregar_report():
    if not os.path.exists(REPORT_PATH):
        return None
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def construir_rede_pyvis(graph: Graph, height: str = "600px", width: str = "100%") -> str:
    net = Network(height=height, width=width, bgcolor="#ffffff", font_color="#000000")
    net.barnes_hut()

    for node in graph.keys():
        net.add_node(node, label=node)

    seen_edges = set()
    for u, neighbors in graph.items():
        for v, w in neighbors:
            if (v, u) in seen_edges or (u, v) in seen_edges:
                continue
            seen_edges.add((u, v))
            net.add_edge(u, v, value=w, title=f"distância ~ {w:.2f} km")

    os.makedirs(OUT_DIR, exist_ok=True)
    # Apenas gera o HTML estático sem tentar abrir navegador ou integrar com notebook
    net.write_html(GRAFO_HTML, open_browser=False, notebook=False)
    return GRAFO_HTML


def main():
    st.set_page_config(page_title="Grafo Interativo - Parte 2", layout="wide")
    st.title("Grafo Interativo - Parte 2 (Metro/RER Île-de-France)")

    st.markdown(
        """
        Esta aplicação lê o **grafo** a partir do `metro_rer_idf.csv` e o **relatório**
        gerado em `out/parte2_report.json`, permitindo visualizar o grafo de forma
        interativa no navegador.
        """
    )

    col1, col2 = st.columns(2)

    with col1:
        st.header("Resumo do relatório (JSON)")
        report = carregar_report()
        if report is None:
            st.warning("Arquivo out/parte2_report.json não encontrado. Rode primeiro `python parte2_metro_grafos.py`.")
        else:
            st.json(report.get("dataset", {}))
            st.subheader("Tempos - Dijkstra")
            st.json(report.get("dijkstra", []))

    with col2:
        st.header("Configuração do grafo interativo")
        st.markdown("Você pode filtrar por linha (prefixo do nome da estação) ou visualizar o grafo completo.")

    if not os.path.exists(CSV_PATH):
        st.error("Arquivo metro_rer_idf.csv não encontrado na pasta base.")
        return

    graph, _ = load_graph_from_csv(CSV_PATH)

    all_stations = sorted(graph.keys())

    st.sidebar.header("Opções de visualização")
    prefix = st.sidebar.text_input(
        "Filtrar estações pelo início do nome (opcional)",
        value="",
        help="Exemplo: 'Cergy', 'La Défense', 'Châtelet'"
    )

    max_nodes = st.sidebar.slider(
        "Máximo de estações a exibir",
        min_value=50,
        max_value=min(800, len(all_stations)),
        value=min(300, len(all_stations)),
        step=50,
    )

    if prefix:
        filtered_nodes = [s for s in all_stations if s.lower().startswith(prefix.lower())]
        if not filtered_nodes:
            st.sidebar.warning("Nenhuma estação encontrada com esse prefixo; mostrando todas.")
            filtered_nodes = all_stations
    else:
        filtered_nodes = all_stations

    filtered_nodes = filtered_nodes[:max_nodes]

    subgraph: Graph = {}
    filtered_set = set(filtered_nodes)
    for u in filtered_nodes:
        sub_neighbors = [(v, w) for (v, w) in graph[u] if v in filtered_set]
        subgraph[u] = sub_neighbors

    st.header("Grafo Interativo")
    st.markdown("Use o mouse para arrastar nós, dar zoom e inspecionar as conexões.")

    html_path = construir_rede_pyvis(subgraph)

    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            html_content = f.read()
        components.html(html_content, height=600, scrolling=True)
    else:
        st.error("Não foi possível gerar o arquivo HTML do grafo interativo.")


if __name__ == "__main__":
    main()
