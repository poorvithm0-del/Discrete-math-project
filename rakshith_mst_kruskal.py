"""
Infrastructure Optimization module (Rakshith)
Minimum Spanning Tree using Kruskal's algorithm + Disjoint Set (Union-Find).

Graph data comes from Ishan_network.py (keep both files in the same folder):
    from Ishan_network import BASELINE, TEST_NETWORKS, generate_random_network

Graph format (Ishan's dictionary structure):
    graph = {
        "A": {"B": 4, "C": 2},
        "B": {"A": 4, "C": 1},
        ...
    }
i.e. undirected adjacency dict: node -> {neighbour: cable_cost}.
"""


class DisjointSet:
    """Union-Find with path compression and union by rank."""

    def __init__(self, items):
        self.parent = {x: x for x in items}
        self.rank = {x: 0 for x in items}

    def find(self, x):
        # Path compression: point every node on the path straight at the root
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, a, b):
        """Merge the sets of a and b. Return False if already in the same set
        (i.e. adding edge a-b would create a cycle)."""
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def get_edges(graph):
    """Convert adjacency dict to a list of unique (cost, u, v) edges."""
    edges = []
    seen = set()
    for u, neighbours in graph.items():
        for v, cost in neighbours.items():
            key = frozenset((u, v))
            if key not in seen:
                seen.add(key)
                edges.append((cost, u, v))
    return edges


def kruskal_mst(graph):
    """
    Run Kruskal's algorithm.

    Returns (mst_edges, total_cost, is_connected)
      mst_edges    : list of (u, v, cost) chosen for the backbone
      total_cost   : sum of the chosen cable costs
      is_connected : False if the network has isolated/disconnected parts,
                     in which case mst_edges is a minimum spanning FOREST.
    """
    nodes = list(graph.keys())
    # Include nodes that appear only as neighbours
    for nbrs in graph.values():
        for v in nbrs:
            if v not in graph:
                nodes.append(v)
    nodes = list(dict.fromkeys(nodes))

    ds = DisjointSet(nodes)
    edges = sorted(get_edges(graph))  # sort by cost (ascending)

    needed = max(len(nodes) - 1, 0)  # edges required for a full spanning tree

    mst_edges = []
    total_cost = 0
    for cost, u, v in edges:
        if len(mst_edges) == needed:
            break
        if ds.union(u, v):  # no cycle -> accept edge
            mst_edges.append((u, v, cost))
            total_cost += cost

    is_connected = len(mst_edges) == needed
    return mst_edges, total_cost, is_connected


def print_mst(graph):
    mst_edges, total, connected = kruskal_mst(graph)
    print("Minimum Spanning Tree (cheapest cabling backbone):")
    for u, v, c in mst_edges:
        print(f"  {u} -- {v}  (cost {c})")
    print(f"Total cable cost: {total}")
    if not connected:
        print("WARNING: network is disconnected - showing minimum spanning forest.")
    return mst_edges, total, connected


# ----------------------------------------------------------------------
# Day 3 validation + Day 6 stress testing against Ishan's networks
# ----------------------------------------------------------------------

def prim_total_cost(graph):
    """Independent check: Prim's total cost (minimum spanning forest).
    Used only to cross-verify Kruskal's results on random networks."""
    import heapq
    seen, total = set(), 0
    for root in graph:
        if root in seen:
            continue
        seen.add(root)
        heap = [(c, v) for v, c in graph[root].items()]
        heapq.heapify(heap)
        while heap:
            c, v = heapq.heappop(heap)
            if v in seen:
                continue
            seen.add(v)
            total += c
            for w, cw in graph[v].items():
                if w not in seen:
                    heapq.heappush(heap, (cw, w))
    return total


if __name__ == "__main__":
    from Ishan_network import (TEST_NETWORKS, generate_random_network,
                               validate_graph)

    # Expected MST totals given by Ishan / verified by hand
    expected = {"baseline": 10, "sample_2": 11, "office": 20, "disconnected": 1}

    print("=== Hardcoded test networks ===")
    for name, g in TEST_NETWORKS.items():
        validate_graph(g)
        print(f"\n[{name}]")
        _, total, connected = print_mst(g)
        status = "PASS" if total == expected[name] else "FAIL"
        print(f"Expected {expected[name]} -> {status}")

    print("\n=== Edge cases ===")
    _, total, connected = kruskal_mst({})
    print("Empty graph:", "PASS" if (total == 0 and connected) else "FAIL")
    _, total, connected = kruskal_mst({"A": {}})
    print("Single computer:", "PASS" if (total == 0 and connected) else "FAIL")

    print("\n=== Random stress test (Kruskal vs Prim) ===")
    ok = True
    for seed in range(200):
        n = 2 + seed % 60
        g = generate_random_network(n, extra_edge_prob=0.2,
                                    connected=(seed % 4 != 0), seed=seed)
        _, total, _ = kruskal_mst(g)
        if total != prim_total_cost(g):
            ok = False
            print(f"MISMATCH at seed={seed}, n={n}")
    print("All 200 random networks match Prim's result" if ok else "Some tests FAILED")
