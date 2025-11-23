# Parte 2 - Grafos no metrô/RER de Île-de-France

Este projeto usa o dataset `metro_rer_idf.csv` para construir um grafo das estações de metrô/RER da região de Île-de-France, executar algoritmos clássicos de grafos (BFS, DFS, Dijkstra, Bellman–Ford), medir desempenho e gerar visualizações.

## 1. Dataset e modelagem do grafo

Arquivo de entrada: `metro_rer_idf.csv` com as colunas:

- `ligne`: nome da linha (ex.: `RER A 1`, `RER A 2`, ...).
- `station`: nome da estação.
- `ordre`: posição da estação ao longo da linha.
- `correspondance`: outras linhas que passam pela estação (não foi usada na modelagem do grafo, apenas informativa).
- `latitude`, `longitude`: coordenadas da estação.

### 1.1. Vértices e arestas

- **Vértices (V)**: estações físicas identificadas pelo nome (`station`).
- **Arestas (E)**: há uma aresta entre duas estações consecutivas na mesma `ligne` (ordens `ordre` e `ordre+1`).
- O grafo é tratado como **não-dirigido**: se existe uma ligação física entre duas estações, assumimos que ela pode ser percorrida em ambos os sentidos.

### 1.2. Pesos das arestas

- Cada aresta recebe como peso a **distância geográfica aproximada em quilômetros** entre as duas estações.
- A distância é calculada com a fórmula de Haversine (`haversine_km`).
- Logo, o grafo é **ponderado** com pesos **não negativos** (≥ 0).

### 1.3. Tamanho do grafo e graus

No script, após a construção do grafo, são calculados:

- `|V| = num_vertices`: número de estações (chaves do dicionário de adjacência).
- `|E| = num_edges`: número de arestas (contagem total de adjacências dividida por 2, pois o grafo é não-dirigido).
- Distribuição de graus:
  - `min_degree`, `max_degree`, `avg_degree`.
  - Um histograma da distribuição de graus é salvo em `out/degree_distribution.png`.

## 2. Arquivo principal

O código principal está em:

- `parte2_metro_grafos.py`

Ele lê o CSV, constrói o grafo, executa os algoritmos, mede tempos, gera visualizações e salva um relatório JSON.

### 2.1. Dependências

O script usa apenas bibliotecas padrão do Python e as bibliotecas de visualização/numéricas:

- Padrão: `csv`, `math`, `os`, `time`, `json`, `collections`, `typing`.
- Externas:
  - `numpy`
  - `matplotlib`

Instalação (recomendado usar um ambiente virtual):

```bash
pip install numpy matplotlib
```

## 3. Estrutura de dados do grafo

O grafo é representado por um dicionário de adjacência:

- `graph: Dict[str, List[Tuple[str, float]]]`
  - Chave: nome da estação.
  - Valor: lista de pares `(vizinho, peso)`.
- Também é mantido um dicionário `coords: Dict[str, Tuple[float, float]]` com `(latitude, longitude)` de cada estação.

## 4. Algoritmos implementados

### 4.1. BFS (Breadth-First Search)

Função principal:

- `bfs_layers(graph, source)`

Comportamento:

- Retorna um dicionário `dist` em que `dist[v]` é a distância em **número de arestas** da estação `source` até a estação `v`.
- Implementado com uma fila (`deque`) clássica.
- É adequado para grafos **não ponderados** ou com pesos iguais, pois fornece caminhos mínimos em número de passos.

No `main()`, o BFS é executado a partir de **3 fontes**:

- `"Cergy le Haut"`
- `"La Défense Grande Arche"`
- `"Châtelet – Les Halles"`

Para cada fonte, são registrados:

- `time_sec`: tempo de execução do BFS.
- `visited_count`: número de estações alcançadas.
- `max_layer`: maior camada (distância em número de arestas).

Esses resultados são armazenados em `report["bfs"]` dentro do JSON.

### 4.2. DFS (Depth-First Search) com detecção de ciclos

Funções principais:

- `dfs_visit(graph, u, visited, parent, cycles, order)`
- `dfs_with_cycles(graph, source)`

Comportamento:

- `dfs_with_cycles` chama `dfs_visit` recursivamente.
- Mantém:
  - `order`: ordem de visita dos vértices.
  - `parent`: pai de cada vértice na árvore de DFS.
  - `cycles`: lista de arestas que indicam ciclos (quando encontramos um vizinho já visitado que **não** é o pai direto).
- Não calcula caminhos mínimos, mas é útil para explorar a estrutura do grafo e detectar ciclos.

No `main()`, o DFS é executado para as mesmas 3 fontes do BFS. Para cada uma, são salvos:

- `time_sec`: tempo de execução.
- `visited_count`: número de vértices visitados.
- `found_cycle`: booleano indicando se algum ciclo foi detectado.

Os resultados ficam em `report["dfs"]` no JSON.

### 4.3. Dijkstra

Função principal:

- `dijkstra(graph, source, target)`

Implementação:

- Usa `heapq` (fila de prioridade) para obter complexidade eficiente.
- Mantém:
  - `dist[v]`: melhor distância conhecida de `source` até `v`.
  - `prev[v]`: predecessores para reconstrução de caminho.
- Para o destino `target`, retorna:
  - `distance`: distância mínima em quilômetros.
  - `path`: lista de estações no caminho mínimo.

No `main()`, Dijkstra é executado para **5 pares origem–destino**:

1. `"Cergy le Haut" → "Châtelet – Les Halles"`
2. `"Boissy Saint Léger" → "La Défense Grande Arche"`
3. `"Saint Germain en Laye" → "Paris-Gare de Lyon"`
4. `"Maisons Laffitte" → "Nation"`
5. `"Poissy" → "Auber"`

Para cada par, são registrados em `report["dijkstra"]`:

- `source`, `target`.
- `time_sec`: tempo de execução do algoritmo.
- `distance_km`: distância mínima em km (ou `null` se não houver caminho).
- `path_length`: número de vértices no caminho retornado.

### 4.4. Bellman–Ford

Funções principais:

- `bellman_ford(num_vertices, edges, source)`
- `run_bellman_ford_cases()`

A função `bellman_ford`:

- Recebe:
  - `num_vertices`: número de vértices numerados `0..n-1`.
  - `edges`: lista de arestas `(u, v, w)`.
  - `source`: vértice de origem.
- Executa:
  - `|V| - 1` iterações de relaxamento de arestas.
  - Uma iteração extra para verificar se ainda há atualização possível, o que indica **ciclo negativo**.
- Retorna:
  - `dist`: lista com distâncias mínimas (ou `inf`).
  - `has_negative_cycle`: booleano indicando se foi detectado algum ciclo negativo.

A função `run_bellman_ford_cases` cria **dois casos artificiais**:

1. **Caso sem ciclo negativo, mas com aresta negativa**:
   - Vértices: `0, 1, 2` (A, B, C).
   - Arestas:
     - `0 → 1` com peso `2.0`.
     - `1 → 2` com peso `-1.0`.
     - `0 → 2` com peso `3.0`.
   - Há peso negativo (`-1`), mas não há ciclo negativo.

2. **Caso com ciclo negativo**:
   - Vértices: `0, 1, 2`.
   - Arestas:
     - `0 → 1` com peso `1.0`.
     - `1 → 2` com peso `-2.0`.
     - `2 → 0` com peso `-1.0`.
   - O ciclo `0 → 1 → 2 → 0` tem soma de pesos negativa.

`run_bellman_ford_cases` retorna um dicionário com:

- `no_negative_cycle`: distâncias e flag `has_negative_cycle = False`.
- `with_negative_cycle`: distâncias e flag `has_negative_cycle = True`.
- Além disso, o tempo total de execução desses casos é armazenado como `time_sec` em `report["bellman_ford"]`.

Esses exemplos mostram o uso correto do Bellman–Ford em contextos com pesos negativos e a detecção de ciclos negativos.

## 5. Métricas de desempenho e relatório JSON

O script mede tempos com `time.perf_counter()` e armazena tudo em:

- `out/parte2_report.json`

Estrutura geral do JSON:

- `"dataset"`: informações sobre o grafo.
  - `num_vertices`
  - `num_edges`
  - `directed` (false)
  - `weighted` (true)
  - `weight_type` ("geodesic_km")
  - `build_time_sec`
  - `degree_info`: `min_degree`, `max_degree`, `avg_degree`.

- `"bfs"`: lista com resultados para cada fonte.
- `"dfs"`: lista com resultados para cada fonte.
- `"dijkstra"`: lista com resultados para cada par origem–destino.
- `"bellman_ford"`: resultados para os dois casos artificiais, incluindo detecção de ciclos negativos.
- `"heatmap"`: estações usadas e nome do arquivo de imagem.

## 6. Visualizações

As visualizações são salvas na pasta `out` (criada automaticamente):

1. `out/degree_distribution.png`
   - Histograma da distribuição de graus das estações.
   - Mostra quantas estações têm grau 1, 2, 3, etc.

2. `out/distance_heatmap.png`
   - Heatmap das distâncias mínimas entre um conjunto de estações importantes.
   - Foi selecionado um subconjunto de estações (se existirem no grafo):
     - `"Cergy le Haut"`
     - `"Cergy Saint-Christophe"`
     - `"La Défense Grande Arche"`
     - `"Charles de Gaulle – Étoile"`
     - `"Auber"`
     - `"Châtelet – Les Halles"`
     - `"Paris-Gare de Lyon"`
     - `"Nation"`
     - `"Vincennes"`
     - `"Boissy Saint Léger"`
   - Para cada par de estações, é calculada a menor distância pelo grafo (via Dijkstra) e exibida no mapa de calor.

## 7. Como executar

1. Certifique-se de que os arquivos estejam na mesma pasta:
   - `metro_rer_idf.csv`
   - `parte2_metro_grafos.py`

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

3. Execute o script:

```bash
python parte2_metro_grafos.py
```

4. Após a execução, serão gerados:

- Pasta `out/` (se não existir):
  - `parte2_report.json`
  - `degree_distribution.png`
  - `distance_heatmap.png` (se ao menos duas das estações selecionadas existirem no grafo).

## 8. Discussão crítica dos algoritmos e dos pesos

### 8.1. BFS

- **Quando usar**: quando o grafo é não-ponderado ou quando todos os pesos são iguais (por exemplo, cada aresta conta como 1 estação).
- **Vantagem**: encontra caminhos mínimos em número de passos (estações percorridas).
- **No contexto do metrô**: útil para estimar o número de estações ou baldeações necessárias, ignorando distâncias físicas.

### 8.2. DFS

- **Quando usar**: para explorar a estrutura do grafo, encontrar componentes conexas, detectar ciclos.
- **Não é adequado**: para encontrar caminhos mínimos.
- **No metrô**: mais útil para análise estrutural (existência de ciclos, conexidade) do que para planejamento de rotas.

### 8.3. Dijkstra

- **Quando usar**: grafos com pesos **não negativos** (caso deste projeto, com distâncias geográficas em km).
- **Vantagem**: encontra caminhos mínimos em relação ao peso (distância ou custo), de forma eficiente.
- **No metrô**: é o algoritmo natural para planejar rotas minimizando distância ou tempo de viagem (se os pesos representassem tempo médio de percurso).

### 8.4. Bellman–Ford

- **Quando usar**: grafos que podem ter pesos negativos e onde é importante detectar ciclos negativos.
- **Vantagem**: lida corretamente com pesos negativos e identifica se o grafo possui ciclos de custo total negativo.
- **Desvantagem**: é mais lento que Dijkstra (`O(|V||E|)`).
- **No metrô**: pesos negativos não fazem sentido físico para tempo ou distância, então o Bellman–Ford é mais utilizado aqui de forma **didática**, com exemplos artificiais.

### 8.5. Limitações do design de pesos

- Usar **distância geográfica** aproxima o custo real da viagem, mas não considera:
  - tempo de espera do trem,
  - tempo de baldeação,
  - diferenças de velocidade entre linhas.
- Usar pesos **iguais** (1 por aresta) simplifica para número de estações, mas ignora o fato de que algumas estações são muito mais distantes do que outras.
- Os pesos **negativos** usados nos exemplos de Bellman–Ford são artificiais, apenas para demonstrar o comportamento do algoritmo, e não representam a realidade da rede física.

## 9. Resumo

- O script constrói um grafo não-dirigido e ponderado das estações do metrô/RER de Île-de-France a partir do `metro_rer_idf.csv`.
- São executados BFS, DFS, Dijkstra e Bellman–Ford.
- São medidas métricas de desempenho (tempo) para cada algoritmo/tarefa.
- As principais estatísticas e resultados são salvos em `out/parte2_report.json`.
- São geradas visualizações de distribuição de graus e um heatmap de distâncias mínimas entre estações selecionadas.
- O README explica a lógica de modelagem, detalhes dos algoritmos e discute quando cada um é mais adequado, bem como as limitações do modelo de pesos adotado.
