import networkx as nx

#Load the Graphs
def load_graphs():
    G1 = nx.read_edgelist('graph1_edges.txt', nodetype=int)
    G2 = nx.read_edgelist('graph2_edges.txt', nodetype=int)
    return G1, G2


#Compute Node Signatures
def compute_signatures(G):
    sig = {}

    for node in G.nodes():
        deg = G.degree(node)
        clust = nx.clustering(G, node)

        nbr_degs = sorted([G.degree(n) for n in G.neighbors(node)], reverse=True)
        nbr_degs = tuple(nbr_degs[:8])  # slightly richer

        sig[node] = (deg, clust, nbr_degs)

    return sig


#Similarity Function
def similarity(sig1, sig2):
    deg1, cl1, nbr1 = sig1
    deg2, cl2, nbr2 = sig2

    deg_score = abs(deg1 - deg2)
    clust_score = abs(cl1 - cl2)

    overlap = len(set(nbr1) & set(nbr2))
    nbr_score = -overlap

    return deg_score + 2 * clust_score + nbr_score


# Initial Matching WITH confidence
def initial_matching_with_confidence(G1, G2, sig1, sig2):
    matching = {}
    confidence = {}
    used_G2 = set()

    nodes_G1 = sorted(G1.nodes(), key=lambda x: G1.degree(x), reverse=True)

    for u1 in nodes_G1:
        scores = []

        for u2 in G2.nodes():
            if u2 in used_G2:
                continue

            score = similarity(sig1[u1], sig2[u2])
            scores.append((score, u2))

        scores.sort()

        if len(scores) < 2:
            continue

        best_score, best_u2 = scores[0]
        second_score = scores[1][0]

        gap = second_score - best_score  # confidence gap

        matching[u1] = best_u2
        confidence[u1] = gap
        used_G2.add(best_u2)

    return matching, confidence


#Extract high-confidence anchors (self-seeds)
def get_high_confidence_matches(matching, confidence, threshold=2.0):
    anchors = {}

    for u1 in matching:
        if confidence[u1] >= threshold:
            anchors[u1] = matching[u1]

    return anchors


# Neighbor Consistency
def neighbor_consistency(G1, G2, u1, u2, matching):
    score = 0
    for nbr in G1.neighbors(u1):
        if nbr in matching:
            if matching[nbr] in G2.neighbors(u2):
                score += 1
    return score


# Seed-FREE Expansion (from anchors)
def expand_matching(G1, G2, matching, iterations=6):
    matched_G2 = set(matching.values())

    for _ in range(iterations):
        updates = 0

        for u1 in G1.nodes():
            if u1 in matching:
                continue

            best = None
            best_score = 0

            for u2 in G2.nodes():
                if u2 in matched_G2:
                    continue

                score = neighbor_consistency(G1, G2, u1, u2, matching)

                if score > best_score:
                    best = u2
                    best_score = score

            if best is not None and best_score >= 2:
                matching[u1] = best
                matched_G2.add(best)
                updates += 1

        if updates == 0:
            break

    return matching


# Refinement (safe)
def refine_matching(G1, G2, matching):
    matched_G2 = set(matching.values())

    for u1 in G1.nodes():
        current = matching.get(u1)
        if current is None:
            continue

        best = current
        best_score = neighbor_consistency(G1, G2, u1, current, matching)

        for u2 in G2.nodes():
            if u2 in matched_G2 and u2 != current:
                continue

            score = neighbor_consistency(G1, G2, u1, u2, matching)

            if score > best_score:
                best = u2
                best_score = score

        matching[u1] = best

    return matching


# Complete mapping
def complete_matching(G1, G2, matching, sig1, sig2):
    unmatched_G1 = [n for n in G1.nodes() if n not in matching]
    used_G2 = set(matching.values())
    unmatched_G2 = [n for n in G2.nodes() if n not in used_G2]

    for u1 in unmatched_G1:
        best, best_score = None, float('inf')

        for u2 in unmatched_G2:
            score = similarity(sig1[u1], sig2[u2])
            if score < best_score:
                best = u2
                best_score = score

        matching[u1] = best
        unmatched_G2.remove(best)

    return matching


# Evaluation
def load_validation_set():
    validation_set = []
    with open('validation_seed_mapping.txt', 'r') as f:
        for line in f:
            node_G1, node_G2 = map(int, line.strip().split(','))
            validation_set.append((node_G1, node_G2))
    return validation_set


def compute_accuracy(node_matching, validation_set):
    correct_matches = sum(
        1 for node_G1, node_G2 in validation_set
        if node_matching.get(node_G1) == node_G2
    )
    return correct_matches / len(validation_set)

def compute_precision(node_matching, validation_set):
    true_mapping = dict(validation_set)

    tp = 0
    fp = 0

    for node_G1 in node_matching:
        if node_G1 in true_mapping:
            if node_matching[node_G1] == true_mapping[node_G1]:
                tp += 1
            else:
                fp += 1

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    return precision

# Output
def output_matched_pairs(node_matching):
    with open('seed_free_output.txt', 'w') as f:
        for node_G1, node_G2 in node_matching.items():
            f.write(f"{node_G1} {node_G2}\n")


# Main
def seed_free_de_anonymization():
    G1, G2 = load_graphs()

    sig1 = compute_signatures(G1)
    sig2 = compute_signatures(G2)

    # Initial matching + confidence
    matching, confidence = initial_matching_with_confidence(G1, G2, sig1, sig2)

    # Extract anchors (self-seeding)
    matching = get_high_confidence_matches(matching, confidence, threshold=2.0)

    # Expand structurally
    matching = expand_matching(G1, G2, matching)

    # Refine
    matching = refine_matching(G1, G2, matching)

    # Complete mapping
    matching = complete_matching(G1, G2, matching, sig1, sig2)

    validation_set = load_validation_set()
    accuracy = compute_accuracy(matching, validation_set)
    precision = compute_precision(matching, validation_set)

    print(f"Accuracy: {accuracy * 100:.2f}%")
    print(f"Precision: {precision * 100:.2f}%")


seed_free_de_anonymization()