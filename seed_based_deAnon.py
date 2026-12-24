import networkx as nx
import pandas as pd
import math

# Load the graphs
G1 = nx.read_edgelist("graph1_edges.txt", nodetype=int)
G2 = nx.read_edgelist("graph2_edges.txt", nodetype=int)

# Precompute centrality (IMPORTANT optimization)
centrality_G1 = nx.degree_centrality(G1)
centrality_G2 = nx.degree_centrality(G2)

# Load the initial seed mappings
seeds = pd.read_csv("seed.csv", sep=",", header=None)
seed_dict = dict(zip(seeds[0], seeds[1]))

reverse_seed_dict = {v: k for k, v in seed_dict.items()}


# Improved similarity function
def similarity(v, u, G1, G2, mapping):
    neighbors_v = set(G1.neighbors(v))
    neighbors_u = set(G2.neighbors(u))

    # --- 1-hop neighborhood ---
    matched = 0
    for x in neighbors_v:
        if x in mapping and mapping[x] in neighbors_u:
            matched += 1 + 0.1 * G1.degree(x)  # weighted neighbors

    denom = math.sqrt(len(neighbors_v) * len(neighbors_u)) + 1e-5
    neighborhood_similarity = matched / denom

    # --- 2-hop neighborhood ---
    two_hop_v = set()
    for nbr in neighbors_v:
        two_hop_v.update(G1.neighbors(nbr))

    two_hop_u = set()
    for nbr in neighbors_u:
        two_hop_u.update(G2.neighbors(nbr))

    two_hop_matched = 0
    for x in two_hop_v:
        if x in mapping and mapping[x] in two_hop_u:
            two_hop_matched += 1

    two_hop_score = two_hop_matched / (math.sqrt(len(two_hop_v) * len(two_hop_u)) + 1e-5)

    # --- Degree similarity ---
    degree_v = len(neighbors_v)
    degree_u = len(neighbors_u)
    if max(degree_v, degree_u) > 0:
        degree_similarity = 1 - abs(degree_v - degree_u) / max(degree_v, degree_u)
    else:
        degree_similarity = 1

    # --- Centrality similarity ---
    centrality_v = centrality_G1.get(v, 0)
    centrality_u = centrality_G2.get(u, 0)
    centrality_similarity = 1 - abs(centrality_v - centrality_u)

    # --- Final weighted score (IMPROVED WEIGHTS) ---
    combined_similarity = (
        0.55 * neighborhood_similarity +
        0.25 * two_hop_score +
        0.15 * degree_similarity +
        0.05 * centrality_similarity
    )

    return combined_similarity


# Mapping process
def perform_mapping(mapping, G1, G2, threshold=0.05, revisit=False, iteration=0):
    unmapped_G1 = set(G1.nodes()) - set(mapping.keys())
    unmapped_G2 = set(G2.nodes()) - set(mapping.values())

    updated_mapping = mapping.copy()
    revisited_nodes = []

    for v in unmapped_G1:
        candidates = []

        for u in unmapped_G2:
            score = similarity(v, u, G1, G2, updated_mapping)
            candidates.append((u, score))

        if not candidates:
            continue

        # Sort candidates by score
        candidates.sort(key=lambda x: x[1], reverse=True)

        # --- Confidence-based selection ---
        if len(candidates) >= 2:
            best_u, best_score = candidates[0]
            second_score = candidates[1][1]

            if best_score - second_score > 0.05:
                best_match = best_u
            else:
                best_match = best_u  # still assign, but less confident
        else:
            best_match = candidates[0][0]
            best_score = candidates[0][1]

        # Skip weak matches
        if best_score < threshold:
            continue

        # Allow reassignment only if better
        if v in updated_mapping:
            old_u = updated_mapping[v]
            if best_score <= similarity(v, old_u, G1, G2, updated_mapping):
                continue

        # Assign match
        if best_match in unmapped_G2:
            updated_mapping[v] = best_match
            unmapped_G2.remove(best_match)
            revisited_nodes.append(v)

    # Ensure all nodes are mapped (NO randomn asigning, deterministic)
    remaining_G1 = set(G1.nodes()) - set(updated_mapping.keys())
    remaining_G2 = set(G2.nodes()) - set(updated_mapping.values())

    for v in remaining_G1:
        if not remaining_G2:
            break

        # pick best remaining (not random)
        best_u = None
        best_score = -1

        for u in remaining_G2:
            score = similarity(v, u, G1, G2, updated_mapping)
            if score > best_score:
                best_score = score
                best_u = u

        updated_mapping[v] = best_u
        remaining_G2.remove(best_u)

    return updated_mapping, revisited_nodes


# Accuracy
def calculate_accuracy(mapping, true_mapping):
    correct = 0
    total = 0
    for v in mapping:
        if v in true_mapping:
            total += 1
            if mapping[v] == true_mapping[v]:
                correct += 1
    return correct / total if total > 0 else 0


# Precision
def calculate_precision(mapping, true_mapping):
    tp = 0
    total = 0

    for v in mapping:
        if v in true_mapping:
            total += 1
            if mapping[v] == true_mapping[v]:
                tp += 1

    return tp / total if total > 0 else 0


# Load validation set
validation = pd.read_csv("validation_seed_mapping.txt", sep=",", header=None)
true_mapping = dict(zip(validation[0], validation[1]))


# Main loop
target_accuracy = 0.80
accuracy = 0
precision = 0

mapping = seed_dict.copy()

iteration = 0
max_iterations = 50
max_accuracy = 0
max_precision = 0

while accuracy < target_accuracy and iteration < max_iterations:
    iteration += 1

    mapping, revisited_nodes = perform_mapping(mapping, G1, G2, threshold=0.05)

    accuracy = calculate_accuracy(mapping, true_mapping)
    precision = calculate_precision(mapping, true_mapping)

    max_accuracy = max(max_accuracy, accuracy)
    max_precision = max(max_precision, precision)

# Output
with open("seed_based_output.txt", "w") as f:
    for k, v in mapping.items():
        f.write(f"{k} {v}\n")

print(f"Seed-based De-anonymization Accuracy: {max_accuracy * 100:.2f}%")
print(f"Seed-based De-anonymization Precision: {max_precision * 100:.2f}%")