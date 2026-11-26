"""
Ishan_network.py  --  Data Architecture module (Ishan)

Single source of truth for network data. Everyone imports from here:

    from Ishan_network import BASELINE, TEST_NETWORKS, generate_random_network

Graph format (undirected adjacency dictionary):
    graph = {"A": {"B": 4, "C": 2}, "B": {"A": 4, "C": 1}, ...}
    node -> {neighbour: cable_cost}
Rules every graph here follows:
    * every node is a key (even an isolated one, with value {})
    * every edge is stored in BOTH directions with the same cost
    * costs are positive integers
"""

import random

# ----------------------------------------------------------------------
# 1. HARDCODED TEST NETWORKS
# ----------------------------------------------------------------------

# Baseline network (Day 1). Same data Poorvith's dummy network uses.
# Verified results: MST total = 10
#                   shortest B -> C = 1   (B, C)
#                   shortest A -> E = 10  (A, C, B, D, E)
BASELINE = {
    "A": {"B": 4, "C": 2},
    "B": {"A": 4, "C": 1, "D": 5},
    "C": {"A": 2, "B": 1, "D": 8, "E": 10},
    "D": {"B": 5, "C": 8, "E": 2},
    "E": {"C": 10, "D": 2},
}

# Test network 2: the sample graph used in Rakshith's Kruskal file.
# Expected MST: B-C(1), A-C(2), C-D(3), B-E(5)  -> total 11
SAMPLE_2 = {
    "A": {"B": 4, "C": 2, "D": 7},
    "B": {"A": 4, "C": 1, "E": 5},
    "C": {"A": 2, "B": 1, "D": 3, "E": 8},
    "D": {"A": 7, "C": 3, "E": 6},
    "E": {"B": 5, "C": 8, "D": 6},
}

# Test network 3: a larger "office" network with 8 computers.
# Verified results: MST total = 20, shortest A -> H costs 20.
# NOTE: several routes tie at cost 20 (e.g. A,B,C,D,F,H and
# A,B,C,D,E,F,H), so the printed route may differ but the cost is always 20.
OFFICE = {
    "A": {"B": 3, "C": 6},
    "B": {"A": 3, "C": 2, "D": 4},
    "C": {"A": 6, "B": 2, "D": 1, "E": 7},
    "D": {"B": 4, "C": 1, "E": 5, "F": 8},
    "E": {"C": 7, "D": 5, "F": 3, "G": 9},
    "F": {"D": 8, "E": 3, "G": 2, "H": 6},
    "G": {"E": 9, "F": 2, "H": 4},
    "H": {"F": 6, "G": 4},
}

# Edge case for the Day 6 stress test: computer "C" is not connected to anything.
DISCONNECTED = {
    "A": {"B": 1},
    "B": {"A": 1},
    "C": {},
}

TEST_NETWORKS = {
    "baseline": BASELINE,
    "sample_2": SAMPLE_2,
    "office": OFFICE,
    "disconnected": DISCONNECTED,
}


# ----------------------------------------------------------------------
# 2. RANDOM NETWORK GENERATOR
# ----------------------------------------------------------------------

def node_label(i):
    """0 -> A, 1 -> B, ... 25 -> Z, 26 -> AA, 27 -> AB, ..."""
    label = ""
    i += 1
    while i > 0:
        i, rem = divmod(i - 1, 26)
        label = chr(65 + rem) + label
    return label


def generate_random_network(num_nodes, extra_edge_prob=0.3,
                            min_cost=1, max_cost=20,
                            connected=True, seed=None):
    """
    Build a random undirected weighted network.

    num_nodes       : how many computers
    extra_edge_prob : chance (0..1) of adding each possible extra cable
                      on top of the base structure
    min_cost/max_cost : range of random cable costs (inclusive)
    connected       : True  -> guaranteed one connected network
                      False -> no guarantee, some computers may be isolated
    seed            : pass a number to get the SAME network every run
                      (so teammates can reproduce a bug)
    """
    if num_nodes < 1:
        raise ValueError("num_nodes must be at least 1")
    if not (0 <= extra_edge_prob <= 1):
        raise ValueError("extra_edge_prob must be between 0 and 1")
    if min_cost < 1 or max_cost < min_cost:
        raise ValueError("need 1 <= min_cost <= max_cost")

    rng = random.Random(seed)
    names = [node_label(i) for i in range(num_nodes)]
    graph = {name: {} for name in names}

    def add_edge(u, v):
        cost = rng.randint(min_cost, max_cost)
        graph[u][v] = cost
        graph[v][u] = cost

    if connected:
        # Attach each new node to a random earlier node. This builds a
        # random tree, which touches every node, so the network is connected.
        for i in range(1, num_nodes):
            add_edge(names[i], names[rng.randrange(i)])

    # Sprinkle extra cables so there are cycles (otherwise MST is trivial).
    for i in range(num_nodes):
        for j in range(i + 1, num_nodes):
            u, v = names[i], names[j]
            if v not in graph[u] and rng.random() < extra_edge_prob:
                add_edge(u, v)

    return graph


# ----------------------------------------------------------------------
# 3. HELPERS FOR TESTING AND CHECKING
# ----------------------------------------------------------------------

def validate_graph(graph):
    """Raise ValueError if the graph breaks the format rules above."""
    for u, nbrs in graph.items():
        for v, cost in nbrs.items():
            if v not in graph:
                raise ValueError(f"{v} (neighbour of {u}) is not a key")
            if u == v:
                raise ValueError(f"self-loop on {u}")
            if not isinstance(cost, int) or cost <= 0:
                raise ValueError(f"bad cost {cost} on {u}-{v}")
            if graph[v].get(u) != cost:
                raise ValueError(f"edge {u}-{v} is not stored symmetrically")
    return True


def is_connected(graph):
    """True if every computer can reach every other one."""
    if not graph:
        return True
    start = next(iter(graph))
    seen = {start}
    stack = [start]
    while stack:
        u = stack.pop()
        for v in graph[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == len(graph)


def count_edges(graph):
    return sum(len(n) for n in graph.values()) // 2


def describe(graph, name="network"):
    print(f"{name}: {len(graph)} computers, {count_edges(graph)} cables, "
          f"connected={is_connected(graph)}")


if __name__ == "__main__":
    for name, g in TEST_NETWORKS.items():
        validate_graph(g)
        describe(g, name)

    print()
    big = generate_random_network(30, extra_edge_prob=0.15, seed=42)
    validate_graph(big)
    describe(big, "random(30, seed=42)")
