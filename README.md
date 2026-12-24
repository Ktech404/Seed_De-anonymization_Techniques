# Graph De-Anonymization: Seed-Based and Seed-Free Techniques

## 1. Project Overview

This project explores and implements two approaches to graph de-anonymization: **seed-based** and **seed-free deanonymization**.

Graph deanonymization is the process of identifying corresponding nodes across anonymized graphs by exploiting similarities in their underlying network structures. Even when identifying information is removed, structural characteristics such as node connectivity, neighborhood relationships, and centrality can provide enough information to recover node identities.

This presents a significant real-world privacy concern, particularly in social networks and other interconnected systems. Anonymized network datasets are frequently shared for research, analysis, and machine learning purposes. However, removing personal identifiers does not necessarily guarantee anonymity. By comparing structural patterns against other available network information, it may be possible to re-identify individuals and recover their relationships.

The objective of this project is to investigate how effectively node identities can be recovered across two graphs, G1 and G2, using structural similarities.

Both graphs are provided as edge lists, where each row represents a connection between two nodes. The objective is to produce a complete mapping between the nodes in G1 and G2, following the same format as the provided seed mapping file.

Two approaches are implemented:
- **Seed-Based Deanonymization:** Uses a partial predefined set of known node correspondences to guide the identification of remaining nodes.
- **Seed-Free Deanonymization:** Establishes node correspondences entirely through structural similarities, without requiring any predefined mappings.

## 2. Summary of Deanonymization Techniques

### Seed-Based Deanonymization

Seed-based deanonymization uses a predefined set of known node correspondences, referred to as *seeds* (contained in the ```seed.csv``` file), to guide the matching process between two graphs.By examining the relationships between already-matched nodes and their respective neighborhoods, the algorithm can progressively expand the mapping.

This approach benefits from having prior knowledge of some node identities, but it's results rely on the availability and quality of the initial seed mappings.

### Seed-Free Deanonymization

Seed-free deanonymization attempts to establish correspondences between two graphs without relying on any externally provided node mappings. Instead, nodes are compared using their structural characteristics, including degree, clustering coefficient, and neighborhood composition. The algorithm identifies highly confident candidate matches and uses these as anchors to guide further matching.

This approach is more challenging because it must establish its initial correspondences entirely from graph structure. However, it removes the requirement for prior knowledge of matched node identities.

## 3. Seed-Based Deanonymization

### Implementation

The seed-based implementation is contained in `seed_based_deAnon.py`.

The algorithm progressively expands an initial set of known node correspondences using structural similarity between nodes.

The implementation follows these steps:

1. **Graph Loading and Preprocessing:** Both graphs are loaded using NetworkX. Node properties, including degree centrality, are precomputed to avoid repeated calculations during similarity comparisons.

2. **Seed Initialization:** The known node correspondences are loaded from `seed.csv` and converted into a dictionary for efficient lookup.

3. **Structural Similarity Calculation:** A similarity function compares candidate nodes across the two graphs using several structural features:
   - **1-hop similarity:** Compares the number of already-matched neighboring nodes.
   - **2-hop similarity:** Examines similarities across extended neighborhoods.
   - **Degree similarity:** Considers differences in node connectivity.
   - **Centrality similarity:** Compares the structural importance of nodes using their centrality values.

   Neighbor matches are additionally weighted according to node degree, giving greater importance to highly connected nodes. These features are combined into a weighted similarity score.

4. **Iterative Mapping Expansion:** For each unmapped node in G1, candidate nodes in G2 are evaluated using the similarity function. The best candidates are selected based on their scores, with thresholds used to avoid low-confidence matches.

5. **Mapping Refinement:** Existing correspondences can be reassigned when better matches are identified. This allows the mapping to improve over successive iterations.

6. **Completion:** Any remaining unmatched nodes are assigned deterministically based on structural similarity, ensuring that a complete mapping is produced.

### Dependencies and Requirements

The seed-based implementation requires Python and the following libraries:
```
networkX
pandas
math
```

Install the external dependencies using:

```bash
pip install networkx pandas
```

The `math` module is included in Python's standard library.

**Input files:**

The following files are required:

- `graph1_edges.txt` – Edge list representing G1.
- `graph2_edges.txt` – Edge list representing G2.
- `seed.csv` – Initial known node correspondences.
- `validation_seed_mapping.txt` – Validation mappings used for evaluation.

Ensure that the input files are located in the same directory as the Python implementation.


The output file of pairs matched by the algorithm is named:
- `seed_based_output.txt`

### Running the Implementation

From the project directory, execute:

```bash
python seed_based_deAnon.py
```

The program loads the two graphs and the initial seed mappings, then performs the iterative deanonymization process to produce a complete node mapping.

If using different input files or filenames, update the corresponding file paths in the correct script's file.

## 4. Seed-Free Deanonymization

### Implementation

The seed-free implementation is contained in `seed_free_deAnon.py`.

Unlike the seed-based approach, this implementation does not require an externally supplied set of known node correspondences.

The implementation follows these steps:

1. **Graph Loading and Preprocessing:** Both graphs are loaded using NetworkX.

2. **Structural Signature Generation:** A structural signature is calculated for each node, consisting of:
   - Node degree.
   - Clustering coefficient.
   - Degrees of neighboring nodes.

   These features provide a representation of each node's structural role within its graph.

3. **Initial Matching:** Nodes across the two graphs are compared using their structural signatures. A similarity score is calculated for candidate correspondences, alongside a confidence value reflecting how distinct the best candidate is from alternative matches.

4. **Automatic Anchor Selection:** High-confidence matches are selected and treated as anchors. These automatically generated correspondences provide the initial reference points for expanding the mapping.

5. **Mapping Expansion:** Additional node correspondences are established through neighbor consistency, prioritizing nodes whose neighboring relationships align with the existing mapping.

6. **Iterative Refinement:** Existing matches are revisited to identify potentially better correspondences. This allows earlier assignments to be corrected as the mapping develops.

7. **Completion:** Remaining unmatched nodes are assigned using the original structural signature similarity, ensuring that a complete mapping is produced.

### Dependencies and Requirements

The seed-free implementation requires Python and the following library:
```
networkX
```

Install the dependency using:

```bash
pip install networkx
```

**Input files:**

The following files are required:

- `graph1_edges.txt` – Edge list representing G1.
- `graph2_edges.txt` – Edge list representing G2.
- `validation_seed_mapping.txt` – Validation mappings used for evaluation.

Unlike the seed-based implementation, no external seed mapping is required.

Ensure that the input files are located in the same directory as the Python implementation.

The output file of pairs matched by the algorithm is named:
- `seed_free_output.txt`

### Running the Implementation

From the project directory, execute:

```bash
python seed_free_deAnon.py
```

The program loads both graphs, calculates their structural signatures, identifies high-confidence correspondences, and progressively expands and refines the mapping.

If using different input files or filenames, update the corresponding file paths in the script.

## 5. Project Structure

The repo contains the following files :

```text
.
├── graph1_edges.txt
├── graph2_edges.txt
├── seed.csv
├── validation_seed_mapping.txt
├── seed_based_deAnon.py
├── seed_free_deAnon.py
└── README.md
```

- `graph1_edges.txt` and `graph2_edges.txt` contain the input graphs as edge lists.
- `seed.csv` contains the known node correspondences required by the seed-based implementation.
- `validation_seed_mapping.txt` contains the validation mappings.
- `seed_based_deAnon.py` implements the seed-based approach.
- `seed_free_deAnon.py` implements the seed-free approach.
- `README.md` provides project documentation and execution instructions.
- `seed_free_output.txt` AND `seed_based_output.txt` are the generated output files from running the corresponding algorithms.


The validation file and any other input paths should be adjusted in the relevant Python script if using alternative datasets.