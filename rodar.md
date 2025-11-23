# Como rodar o programa da Parte 2

Este guia explica, de forma **prática e direta**, como executar o programa da parte 2 e um resumo de como ele funciona.

---

## 1. Arquivos importantes

Na pasta `parte_2` você deve ter, pelo menos:

- `metro_rer_idf.csv`  
  Dataset com as estações e linhas do metrô/RER de Île-de-France.

- `parte2_metro_grafos.py`  
  Script principal em Python. Ele:
  - lê o CSV,
  - constrói o grafo das estações,
  - executa BFS, DFS, Dijkstra e Bellman–Ford,
  - mede tempos de execução,
  - gera visualizações e o relatório em JSON.

- `README_parte2.md`  
  Documento com a explicação teórica e detalhada de tudo o que foi feito.

- (será criada automaticamente) pasta `out/`  
  Onde serão salvos o relatório JSON e as figuras.

---

## 2. Pré-requisitos

Você precisa ter:

- **Python 3** instalado (3.8+ recomendado).
- As bibliotecas Python:
  - `numpy`
  - `matplotlib`

### 2.1. Instalando dependências

No terminal, dentro da pasta do projeto (onde está o `parte2_metro_grafos.py`), execute:

```bash
pip install numpy matplotlib
```

Se você usa ambiente virtual (virtualenv, venv, etc.), ative-o antes de rodar o comando.

---

## 3. Como executar o programa

1. Abra o terminal na pasta que contém:
   - `metro_rer_idf.csv`
   - `parte2_metro_grafos.py`

2. Execute o script Python:

```bash
python parte2_metro_grafos.py
```

3. Após a execução, será criada (se ainda não existir) a pasta:

- `out/`

Dentro dela você encontrará:

- `parte2_report.json`  
  Arquivo com o resumo das métricas, tamanhos do grafo e resultados dos algoritmos.

- `degree_distribution.png`  
  Histograma da distribuição de graus das estações do grafo.

- `distance_heatmap.png` (se gerado)  
  Heatmap das distâncias mínimas entre algumas estações selecionadas.

Se não houver erros, isso significa que todo o pipeline rodou com sucesso.

---

## 4. Resumo de como o programa funciona

### 4.1. Construção do grafo

1. O script lê o arquivo `metro_rer_idf.csv` usando `csv.DictReader`.
2. Cada linha do CSV contém:
   - `ligne` (nome da linha),
   - `station` (nome da estação),
   - `ordre` (posição da estação na linha),
   - `latitude`, `longitude`.
3. Para cada linha (`ligne`), as estações são ordenadas por `ordre`.
4. Entre cada par de estações consecutivas na mesma linha, é criada uma aresta.
5. O grafo é **não-dirigido**: se há conexão entre A e B, o script adiciona aresta A→B e B→A.
6. O peso de cada aresta é a distância geográfica aproximada (em quilômetros) entre as duas estações, calculada pela fórmula de Haversine.

Resultado: um grafo `graph` onde:

- chave = nome da estação (string),
- valor = lista de tuplas `(vizinho, peso)`.

Também é guardado um dicionário com as coordenadas de cada estação.

### 4.2. Cálculo da distribuição de graus

- Para cada estação, o grau é o número de vizinhos.
- O programa calcula:
  - grau mínimo,
  - grau máximo,
  - grau médio.
- Gera um histograma e salva em `out/degree_distribution.png`.

### 4.3. BFS e DFS

O script escolhe três estações de origem (se existirem no grafo):

- `Cergy le Haut`
- `La Défense Grande Arche`
- `Châtelet – Les Halles`

Para cada uma:

- **BFS** (`bfs_layers`):
  - calcula a distância em número de arestas (camadas) até cada estação alcançada;
  - registra tempo de execução, número de vértices visitados e a maior camada alcançada.

- **DFS** (`dfs_with_cycles`):
  - faz uma busca em profundidade a partir da origem;
  - guarda a ordem de visita dos vértices e detecta ciclos simples pela presença de arestas para vértices já visitados que não são o pai na árvore;
  - registra tempo de execução, número de vértices visitados e se foi encontrado algum ciclo.

Essas informações vão para as seções `"bfs"` e `"dfs"` do `parte2_report.json`.

### 4.4. Dijkstra

O script executa Dijkstra para pelo menos 5 pares origem–destino (apenas se as estações estiverem no grafo), por exemplo:

- `Cergy le Haut → Châtelet – Les Halles`
- `Boissy Saint Léger → La Défense Grande Arche`
- `Saint Germain en Laye → Paris-Gare de Lyon`
- `Maisons Laffitte → Nation`
- `Poissy → Auber`

Para cada par, o programa:

- calcula a **distância mínima em quilômetros** via Dijkstra (pesos ≥ 0);
- reconstrói o caminho mínimo (sequência de estações);
- mede o tempo de execução.

Esses dados entram na seção `"dijkstra"` do JSON.

### 4.5. Bellman–Ford

O programa não aplica Bellman–Ford diretamente no grafo real do metrô (onde não há pesos negativos), e sim em **dois pequenos grafos artificiais**, para fins didáticos:

1. **Caso com peso negativo, mas sem ciclo negativo**:
   - mostra que o algoritmo funciona mesmo quando há arestas de peso negativo, desde que não exista ciclo negativo.

2. **Caso com ciclo negativo**:
   - constrói um pequeno grafo com um ciclo de peso total negativo;
   - Bellman–Ford detecta esse ciclo negativo.

Os resultados (distâncias e flags indicando presença ou não de ciclo negativo), além do tempo de execução, são salvos na seção `"bellman_ford"` do JSON.

### 4.6. Heatmap de distâncias

- O programa escolhe um conjunto de estações importantes (se existirem no grafo).
- Calcula a matriz de distâncias mínimas entre todas elas (usando Dijkstra como sub-rotina).
- Gera um **heatmap** com essa matriz e salva em `out/distance_heatmap.png`.

---

## 5. Onde ver os resultados

Depois de rodar `python parte2_metro_grafos.py`:

- Abra `out/parte2_report.json` para ver:
  - tamanho do grafo,
  - estatísticas de grau,
  - tempos e resultados de BFS, DFS, Dijkstra e Bellman–Ford,
  - lista de estações usadas no heatmap.

- Abra as imagens em `out/` para ver as visualizações:
  - `degree_distribution.png`
  - `distance_heatmap.png` (se gerado)

Se precisar de uma explicação **mais teórica/detalhada** (por exemplo, para escrever o relatório do trabalho), consulte `README_parte2.md`.
